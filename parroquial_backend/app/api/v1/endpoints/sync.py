from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks
from sqlmodel import Session, select, func
from datetime import datetime
from typing import Optional
from app.core.database import get_session
from app.core.security import require_roles
from app.models.models import SyncLog
from app.schemas.schemas import SyncStatus

router = APIRouter(prefix="/sync", tags=["Sync"])


async def _ejecutar_sync(session_factory):
    """Tarea de background: marca logs pendientes como sincronizados (simulación)."""
    from app.core.database import engine
    from sqlmodel import Session
    with Session(engine) as session:
        pendientes = session.exec(
            select(SyncLog).where(SyncLog.sincronizado == False, SyncLog.intentos < 5)
        ).all()
        for log in pendientes:
            try:
                # Aquí iría la lógica real de replicación a MySQL remoto
                # Por ahora marcamos como sincronizado
                log.sincronizado = True
                log.sincronizado_en = datetime.utcnow()
                log.intentos += 1
                session.add(log)
            except Exception as e:
                log.intentos += 1
                log.error_msg = str(e)
                session.add(log)
        session.commit()


@router.get("/status", response_model=SyncStatus)
async def sync_status(
    session: Session = Depends(get_session),
    _=Depends(require_roles("admin", "parroco", "secretaria")),
):
    pendientes = session.exec(
        select(func.count(SyncLog.id)).where(SyncLog.sincronizado == False)
    ).one()
    sincronizados = session.exec(
        select(func.count(SyncLog.id)).where(SyncLog.sincronizado == True)
    ).one()
    errores = session.exec(
        select(func.count(SyncLog.id)).where(SyncLog.intentos >= 5, SyncLog.sincronizado == False)
    ).one()

    ultimo = session.exec(
        select(SyncLog.sincronizado_en)
        .where(SyncLog.sincronizado == True)
        .order_by(SyncLog.sincronizado_en.desc())
    ).first()

    return SyncStatus(
        pendientes=pendientes,
        sincronizados=sincronizados,
        errores=errores,
        ultimo_sync=ultimo,
    )


@router.post("/ejecutar")
async def ejecutar_sync(
    background_tasks: BackgroundTasks,
    _=Depends(require_roles("admin", "parroco")),
):
    from app.core.database import engine
    background_tasks.add_task(_ejecutar_sync, engine)
    return {"detail": "Sincronización iniciada en segundo plano"}


@router.get("/logs")
async def listar_logs(
    limite: int = 50,
    solo_errores: bool = False,
    session: Session = Depends(get_session),
    _=Depends(require_roles("admin", "parroco")),
):
    query = select(SyncLog).order_by(SyncLog.creado_en.desc()).limit(limite)
    if solo_errores:
        query = query.where(SyncLog.intentos >= 5, SyncLog.sincronizado == False)
    logs = session.exec(query).all()
    return logs


@router.delete("/logs/limpiar")
async def limpiar_logs_sincronizados(
    session: Session = Depends(get_session),
    _=Depends(require_roles("admin")),
):
    logs = session.exec(select(SyncLog).where(SyncLog.sincronizado == True)).all()
    for log in logs:
        session.delete(log)
    session.commit()
    return {"detail": f"{len(logs)} logs eliminados"}
