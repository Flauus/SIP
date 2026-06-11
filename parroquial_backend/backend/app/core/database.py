"""
Base de datos: SQLModel · SQLite (local) · MySQL (producción)
"""
from sqlmodel import SQLModel, Session, create_engine
from sqlalchemy import event
from app.core.config import settings
import logging

logger = logging.getLogger(__name__)

# ─── Motor ───────────────────────────────────────────────────────────────────

_connect_args = {}
if settings.DB_TYPE == "sqlite":
    _connect_args = {"check_same_thread": False}

engine = create_engine(
    settings.DATABASE_URL,
    echo=settings.DEBUG,
    connect_args=_connect_args,
)

# Habilitar WAL en SQLite para mejor concurrencia
if settings.DB_TYPE == "sqlite":
    @event.listens_for(engine, "connect")
    def set_sqlite_pragma(dbapi_conn, _):
        cursor = dbapi_conn.cursor()
        cursor.execute("PRAGMA journal_mode=WAL")
        cursor.execute("PRAGMA foreign_keys=ON")
        cursor.close()


# ─── Sesión ───────────────────────────────────────────────────────────────────

def get_session():
    with Session(engine) as session:
        yield session


# ─── Init ─────────────────────────────────────────────────────────────────────

def create_db_and_tables():
    """Crea todas las tablas si no existen."""
    SQLModel.metadata.create_all(engine)
    logger.info("✅ Tablas verificadas/creadas en %s", settings.DB_TYPE)
