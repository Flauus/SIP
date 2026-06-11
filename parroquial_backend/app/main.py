from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from contextlib import asynccontextmanager
import logging

from app.core.config import settings
from app.core.database import create_db_and_tables
from app.api.v1.router import api_router

logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info(f"🚀 Iniciando {settings.APP_NAME} v{settings.APP_VERSION}")
    logger.info(f"📦 Base de datos: {settings.DATABASE_TYPE.upper()}")
    create_db_and_tables()
    yield
    logger.info("👋 Cerrando aplicación")


app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description="""
## Sistema de Gestión Parroquial v5.0

API REST completa para la administración parroquial.

### Módulos disponibles
- 🔐 **Auth** — JWT + RBAC (admin, párroco, secretaria, catequista, feligrés)
- 👥 **Feligreses** — Registro y gestión del padrón parroquial
- ⛪ **Sacramentos** — Bautismo, Primera Comunión, Confirmación, Matrimonio, etc.
- 📚 **Catecúmenos** — Seguimiento de catecúmenos por grupo y nivel
- 🏘️ **Grupos** — Grupos parroquiales, catequéticos, juveniles, coro
- ✅ **Asistencia** — Control de asistencia por sesión con registro bulk
- 💰 **Finanzas** — Movimientos, categorías, resúmenes mensuales y anuales
- 📦 **Inventario** — Bienes parroquiales con estados y valoración
- 📋 **Actas** — Creación, edición, firma de actas
- 📄 **Constancias** — Generación de PDF + código QR verificable
- 📊 **Reportes** — KPIs, estadísticas, gráficas
- 🔄 **Sync** — Cola de sincronización SQLite ↔ MySQL
    """,
    docs_url="/docs",
    redoc_url="/redoc",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(api_router)


@app.get("/", tags=["Health"])
async def root():
    return {
        "app": settings.APP_NAME,
        "version": settings.APP_VERSION,
        "status": "running",
        "db": settings.DATABASE_TYPE,
        "docs": "/docs",
    }


@app.get("/health", tags=["Health"])
async def health():
    try:
        from app.core.database import engine
        from sqlmodel import Session, text
        with Session(engine) as session:
            session.exec(text("SELECT 1"))
        db_ok = True
    except Exception as e:
        db_ok = False

    return JSONResponse(
        status_code=200 if db_ok else 503,
        content={"status": "ok" if db_ok else "degraded", "db": db_ok},
    )
