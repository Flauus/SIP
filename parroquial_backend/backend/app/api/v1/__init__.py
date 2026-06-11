"""
Router principal API v1 — registra todos los módulos
"""
from fastapi import APIRouter
from app.api.v1.endpoints import (
    auth, feligreses, sacramentos, grupos, finanzas,
    inventario, actas, constancias, reportes, sync,
)

api_router = APIRouter(prefix="/api/v1")

api_router.include_router(auth.router)
api_router.include_router(feligreses.router)
api_router.include_router(sacramentos.router)
api_router.include_router(sacramentos.cat_router)
api_router.include_router(grupos.router)
api_router.include_router(grupos.asistencia_router)
api_router.include_router(finanzas.router)
api_router.include_router(inventario.router)
api_router.include_router(actas.router)
api_router.include_router(constancias.router)
api_router.include_router(reportes.router)
api_router.include_router(sync.router)
