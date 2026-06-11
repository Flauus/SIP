from sqlmodel import SQLModel, create_engine, Session
from sqlalchemy import event
from app.core.config import get_database_url, settings
import logging

logger = logging.getLogger(__name__)

connect_args = {}
if settings.DATABASE_TYPE == "sqlite":
    connect_args = {"check_same_thread": False}

engine = create_engine(
    get_database_url(),
    echo=settings.DEBUG,
    connect_args=connect_args,
)


@event.listens_for(engine, "connect")
def set_sqlite_pragma(dbapi_connection, connection_record):
    if settings.DATABASE_TYPE == "sqlite":
        cursor = dbapi_connection.cursor()
        cursor.execute("PRAGMA foreign_keys=ON")
        cursor.close()


def create_db_and_tables():
    SQLModel.metadata.create_all(engine)
    logger.info("✅ Tablas creadas/verificadas")


def get_session():
    with Session(engine) as session:
        yield session
