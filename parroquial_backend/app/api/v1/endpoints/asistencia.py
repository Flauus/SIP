from fastapi import APIRouter, Depends, HTTPException, Query
from sqlmodel import Session, select, func
from typing import Optional
from app.core.database import get_session
from app.core.security import get_current_user, require_roles
from app.models.models import Asistencia, SesionGrupo, Feligres, MiembroGrupo, Grupo
from app.schemas.schemas import AsistenciaCreate, AsistenciaBulkCreate, AsistenciaRead

router = APIRouter(prefix="/asistencia", tags=["Asistencia"])


@router.get("/sesion/{sesion_id}")
async def asistencia_sesion(
    sesion_id: int,
    session: Session = Depends(get_session),
    _=Depends(get_current_user),
):
    sesion = session.get(SesionGrupo, sesion_id)
    if not sesion:
        raise HTTPException(status_code=404, detail="Sesión no encontrada")

    asistencias = session.exec(
        select(Asistencia).where(Asistencia.sesion_id == sesion_id)
    ).all()

    result = []
    for a in asistencias:
        f = session.get(Feligres, a.feligres_id)
        result.append({
            "id": a.id,
            "feligres_id": a.feligres_id,
            "nombre": f"{f.nombre} {f.apellidos}" if f else "Desconocido",
            "presente": a.presente,
            "justificada": a.justificada,
            "nota": a.nota,
        })
    return result


@router.post("/", response_model=AsistenciaRead, status_code=201)
async def registrar_asistencia(
    body: AsistenciaCreate,
    session: Session = Depends(get_session),
    _=Depends(require_roles("admin", "parroco", "secretaria", "catequista")),
):
    if not session.get(SesionGrupo, body.sesion_id):
        raise HTTPException(status_code=404, detail="Sesión no encontrada")
    if not session.get(Feligres, body.feligres_id):
        raise HTTPException(status_code=404, detail="Feligrés no encontrado")

    # Evitar duplicados
    existing = session.exec(
        select(Asistencia).where(
            Asistencia.sesion_id == body.sesion_id,
            Asistencia.feligres_id == body.feligres_id,
        )
    ).first()
    if existing:
        for k, v in body.model_dump(exclude_unset=True).items():
            setattr(existing, k, v)
        session.add(existing)
        session.commit()
        session.refresh(existing)
        return existing

    a = Asistencia(**body.model_dump())
    session.add(a)
    session.commit()
    session.refresh(a)
    return a


@router.post("/bulk", status_code=201)
async def registrar_asistencia_bulk(
    body: AsistenciaBulkCreate,
    session: Session = Depends(get_session),
    _=Depends(require_roles("admin", "parroco", "secretaria", "catequista")),
):
    if not session.get(SesionGrupo, body.sesion_id):
        raise HTTPException(status_code=404, detail="Sesión no encontrada")

    creados = 0
    for reg in body.registros:
        existing = session.exec(
            select(Asistencia).where(
                Asistencia.sesion_id == body.sesion_id,
                Asistencia.feligres_id == reg.feligres_id,
            )
        ).first()
        if existing:
            existing.presente = reg.presente
            existing.justificada = reg.justificada
            existing.nota = reg.nota
            session.add(existing)
        else:
            rd = reg.model_dump()
            rd["sesion_id"] = body.sesion_id
            a = Asistencia(**rd)
            session.add(a)
            creados += 1

    session.commit()
    return {"detail": f"Asistencia registrada. {creados} nuevos, {len(body.registros) - creados} actualizados"}


@router.get("/reporte/grupo/{grupo_id}")
async def reporte_asistencia_grupo(
    grupo_id: int,
    session: Session = Depends(get_session),
    _=Depends(get_current_user),
):
    grupo = session.get(Grupo, grupo_id)
    if not grupo:
        raise HTTPException(status_code=404, detail="Grupo no encontrado")

    sesiones = session.exec(
        select(SesionGrupo).where(SesionGrupo.grupo_id == grupo_id)
    ).all()

    total_sesiones = len(sesiones)
    sesion_ids = [s.id for s in sesiones]

    if not sesion_ids:
        return {"grupo": grupo.nombre, "total_sesiones": 0, "feligreses": []}

    miembros = session.exec(
        select(MiembroGrupo).where(
            MiembroGrupo.grupo_id == grupo_id,
            MiembroGrupo.activo == True
        )
    ).all()

    result = []
    for m in miembros:
        f = session.get(Feligres, m.feligres_id)
        if not f:
            continue
        presentes = session.exec(
            select(func.count(Asistencia.id)).where(
                Asistencia.feligres_id == m.feligres_id,
                Asistencia.sesion_id.in_(sesion_ids),
                Asistencia.presente == True,
            )
        ).one()
        porcentaje = round(presentes / total_sesiones * 100, 1) if total_sesiones > 0 else 0
        result.append({
            "feligres_id": f.id,
            "nombre": f"{f.nombre} {f.apellidos}",
            "presentes": presentes,
            "total": total_sesiones,
            "porcentaje": porcentaje,
        })

    return {"grupo": grupo.nombre, "total_sesiones": total_sesiones, "feligreses": result}


@router.delete("/{asistencia_id}")
async def eliminar_asistencia(
    asistencia_id: int,
    session: Session = Depends(get_session),
    _=Depends(require_roles("admin", "parroco")),
):
    a = session.get(Asistencia, asistencia_id)
    if not a:
        raise HTTPException(status_code=404, detail="Asistencia no encontrada")
    session.delete(a)
    session.commit()
    return {"detail": "Asistencia eliminada"}
