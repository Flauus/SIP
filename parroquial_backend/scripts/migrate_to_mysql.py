"""
migrate_to_mysql.py — Migra datos de SQLite a MySQL
Uso: python scripts/migrate_to_mysql.py

Requiere:
  - .env con DATABASE_TYPE=sqlite (origen)
  - Variables MYSQL_* configuradas (destino)
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from sqlmodel import create_engine, Session, SQLModel, select
from app.core.config import settings
from app.models.models import (
    Usuario, Feligres, Sacramento, Catecumeno,
    Grupo, MiembroGrupo, SesionGrupo, Asistencia,
    CategoriaFinanciera, MovimientoFinanciero,
    CategoriaInventario, ItemInventario,
    Acta, Constancia, SyncLog,
)

SQLITE_URL = settings.SQLITE_URL
MYSQL_URL = (
    f"mysql+pymysql://{settings.MYSQL_USER}:{settings.MYSQL_PASSWORD}"
    f"@{settings.MYSQL_HOST}:{settings.MYSQL_PORT}/{settings.MYSQL_DB}"
)

TABLAS = [
    Usuario, Feligres, Sacramento, Catecumeno,
    Grupo, MiembroGrupo, SesionGrupo, Asistencia,
    CategoriaFinanciera, MovimientoFinanciero,
    CategoriaInventario, ItemInventario,
    Acta, Constancia, SyncLog,
]

def migrate():
    print(f"📦 Origen:  {SQLITE_URL}")
    print(f"🎯 Destino: mysql://.../{settings.MYSQL_DB}")
    print()

    src_engine = create_engine(SQLITE_URL, connect_args={"check_same_thread": False})
    dst_engine = create_engine(MYSQL_URL)

    # Crear tablas en MySQL
    SQLModel.metadata.create_all(dst_engine)
    print("✅ Tablas creadas en MySQL")

    with Session(src_engine) as src, Session(dst_engine) as dst:
        for Model in TABLAS:
            rows = src.exec(select(Model)).all()
            count = 0
            for row in rows:
                # Detach del session origen
                src.expunge(row)
                # Agregar a destino (merge por si ya existe)
                dst.merge(row)
                count += 1
            if count:
                dst.commit()
                print(f"  ✅ {Model.__tablename__}: {count} registros migrados")
            else:
                print(f"  ⏭️  {Model.__tablename__}: vacío")

    print()
    print("🎉 Migración completada")

if __name__ == "__main__":
    migrate()
