"""
Sistema Parroquial v5.0 — Punto de entrada principal
FastAPI · SQLModel · SQLite/MySQL · JWT · RBAC
"""
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
import logging
import os

from app.core.config import settings
from app.core.database import create_db_and_tables
from app.api.v1 import api_router

logging.basicConfig(
    level=logging.DEBUG if settings.DEBUG else logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Startup y shutdown del servidor."""
    logger.info("🚀 Iniciando %s v%s", settings.APP_NAME, settings.APP_VERSION)
    logger.info("🗄  Base de datos: %s", settings.DB_TYPE.upper())

    # Importar todos los modelos antes de crear tablas
    from app.models import (  # noqa: F401
        Usuario, Feligres, Sacramento, Catecumeno,
        Grupo, GrupoMiembro, Sesion, Asistencia,
        Transaccion, Contribucion, Presupuesto, Bien,
        Acta,
    )
    create_db_and_tables()

    # Crear usuario admin por defecto si no existe
    await _seed_admin()

    # Crear directorios de archivos
    for d in [settings.UPLOAD_DIR, "generated_pdfs", "generated_qr", "backups"]:
        os.makedirs(d, exist_ok=True)

    logger.info("✅ Servidor listo — %d endpoints registrados", len(app.routes))
    yield
    logger.info("👋 Servidor detenido")


async def _seed_admin():
    from sqlmodel import Session, select
    from app.core.database import engine
    from app.models.usuario import Usuario
    from app.core.security import hash_password

    with Session(engine) as session:
        existing = session.exec(select(Usuario).where(Usuario.email == "admin@parroquia.mx")).first()
        if not existing:
            admin = Usuario(
                nombre="Administrador",
                email="admin@parroquia.mx",
                rol="admin",
                hashed_password=hash_password("Admin1234!"),
            )
            session.add(admin)
            session.commit()
            logger.info("👤 Admin creado: admin@parroquia.mx / Admin1234!")


# ─── App ─────────────────────────────────────────────────────────────────────

app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description="Sistema de gestión parroquial — Backend API",
    lifespan=lifespan,
    docs_url="/docs",
    redoc_url="/redoc",
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Ajustar en producción
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Archivos estáticos
os.makedirs(settings.UPLOAD_DIR, exist_ok=True)
app.mount("/static", StaticFiles(directory=settings.UPLOAD_DIR), name="static")

# Routers
app.include_router(api_router)


# ─── Health ───────────────────────────────────────────────────────────────────

@app.get("/", tags=["Root"])
def root():
    return {
        "app": settings.APP_NAME,
        "version": settings.APP_VERSION,
        "status": "running",
        "db": settings.DB_TYPE,
        "docs": "/docs",
    }


@app.get("/health", tags=["Health"])
def health():
    from sqlmodel import Session, text
    from app.core.database import engine
    try:
        with Session(engine) as s:
            s.exec(text("SELECT 1"))
        db_ok = True
    except Exception:
        db_ok = False
    return {
        "status": "healthy" if db_ok else "degraded",
        "database": "ok" if db_ok else "error",
        "db_type": settings.DB_TYPE,
    }
