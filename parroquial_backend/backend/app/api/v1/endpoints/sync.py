"""
Sincronización SQLite (local) ↔ MySQL (remota)
"""
from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks
from sqlmodel import Session, text
from datetime import datetime
import logging

from app.core.database import get_session, engine
from app.core.security import require_admin
from app.core.config import settings
from app.models.usuario import Usuario

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/sync", tags=["Sincronización"])

_sync_status = {
    "ultimo_sync": None,
    "estado": "idle",
    "errores": [],
    "registros_enviados": 0,
    "registros_recibidos": 0,
}


@router.get("/status")
def sync_status(_: Usuario = Depends(require_admin)):
    return {
        **_sync_status,
        "db_actual": settings.DB_TYPE,
        "sqlite_url": settings.SQLITE_URL,
        "mysql_host": settings.MYSQL_HOST,
    }


@router.post("/sqlite-to-mysql")
def sync_to_mysql(
    background_tasks: BackgroundTasks,
    _: Usuario = Depends(require_admin),
):
    """Exporta la BD SQLite local hacia MySQL remoto."""
    if settings.DB_TYPE == "mysql":
        raise HTTPException(400, "Ya estás usando MySQL como base de datos principal")
    _sync_status["estado"] = "en_proceso"
    background_tasks.add_task(_do_sync_sqlite_to_mysql)
    return {"message": "Sincronización iniciada en background", "estado": "en_proceso"}


@router.post("/mysql-to-sqlite")
def sync_from_mysql(
    background_tasks: BackgroundTasks,
    _: Usuario = Depends(require_admin),
):
    """Descarga datos desde MySQL a la copia local SQLite."""
    _sync_status["estado"] = "en_proceso"
    background_tasks.add_task(_do_sync_mysql_to_sqlite)
    return {"message": "Descarga iniciada en background", "estado": "en_proceso"}


@router.post("/backup-sqlite")
def backup_sqlite(_: Usuario = Depends(require_admin)):
    """Genera un backup del archivo SQLite."""
    import shutil, os
    from datetime import datetime
    if settings.DB_TYPE != "sqlite":
        raise HTTPException(400, "Solo aplica para base de datos SQLite")
    db_path = settings.SQLITE_URL.replace("sqlite:///", "")
    if not os.path.exists(db_path):
        raise HTTPException(404, "Archivo SQLite no encontrado")
    backup_name = f"backup_{datetime.now().strftime('%Y%m%d_%H%M%S')}.db"
    backup_path = os.path.join("backups", backup_name)
    os.makedirs("backups", exist_ok=True)
    shutil.copy2(db_path, backup_path)
    size_mb = os.path.getsize(backup_path) / 1024 / 1024
    return {"backup": backup_name, "tamaño_mb": round(size_mb, 2), "ruta": backup_path}


def _do_sync_sqlite_to_mysql():
    """Background task: copia tablas de SQLite a MySQL."""
    try:
        from sqlalchemy import create_engine as ce, inspect, text as tx
        from sqlmodel import SQLModel

        mysql_url = (
            f"mysql+pymysql://{settings.MYSQL_USER}:{settings.MYSQL_PASSWORD}"
            f"@{settings.MYSQL_HOST}:{settings.MYSQL_PORT}/{settings.MYSQL_DB}"
        )
        mysql_engine = ce(mysql_url)
        sqlite_engine = ce(settings.SQLITE_URL, connect_args={"check_same_thread": False})

        # Crear tablas en MySQL si no existen
        SQLModel.metadata.create_all(mysql_engine)

        inspector = inspect(sqlite_engine)
        total = 0
        for table_name in inspector.get_table_names():
            with sqlite_engine.connect() as src, mysql_engine.connect() as dst:
                rows = src.execute(tx(f"SELECT * FROM {table_name}")).fetchall()
                if rows:
                    cols = [c["name"] for c in inspector.get_columns(table_name)]
                    placeholders = ", ".join([f":{c}" for c in cols])
                    col_names = ", ".join(cols)
                    insert_sql = f"INSERT IGNORE INTO {table_name} ({col_names}) VALUES ({placeholders})"
                    data = [dict(zip(cols, row)) for row in rows]
                    dst.execute(tx(insert_sql), data)
                    dst.commit()
                    total += len(rows)

        _sync_status.update({
            "estado": "completado",
            "ultimo_sync": datetime.now().isoformat(),
            "registros_enviados": total,
            "errores": [],
        })
        logger.info("Sync SQLite→MySQL completado: %d registros", total)
    except Exception as e:
        _sync_status.update({"estado": "error", "errores": [str(e)]})
        logger.error("Error sync SQLite→MySQL: %s", e)


def _do_sync_mysql_to_sqlite():
    """Background task: descarga desde MySQL a SQLite."""
    try:
        from sqlalchemy import create_engine as ce, inspect, text as tx
        from sqlmodel import SQLModel

        mysql_url = (
            f"mysql+pymysql://{settings.MYSQL_USER}:{settings.MYSQL_PASSWORD}"
            f"@{settings.MYSQL_HOST}:{settings.MYSQL_PORT}/{settings.MYSQL_DB}"
        )
        mysql_engine = ce(mysql_url)
        sqlite_engine = ce(settings.SQLITE_URL, connect_args={"check_same_thread": False})

        inspector = inspect(mysql_engine)
        total = 0
        for table_name in inspector.get_table_names():
            with mysql_engine.connect() as src, sqlite_engine.connect() as dst:
                rows = src.execute(tx(f"SELECT * FROM {table_name}")).fetchall()
                if rows:
                    cols = [c["name"] for c in inspector.get_columns(table_name)]
                    placeholders = ", ".join(["?" for _ in cols])
                    col_names = ", ".join(cols)
                    insert_sql = f"INSERT OR IGNORE INTO {table_name} ({col_names}) VALUES ({placeholders})"
                    dst.execute(tx(insert_sql), [tuple(row) for row in rows])
                    dst.commit()
                    total += len(rows)

        _sync_status.update({
            "estado": "completado",
            "ultimo_sync": datetime.now().isoformat(),
            "registros_recibidos": total,
            "errores": [],
        })
    except Exception as e:
        _sync_status.update({"estado": "error", "errores": [str(e)]})
        logger.error("Error sync MySQL→SQLite: %s", e)
