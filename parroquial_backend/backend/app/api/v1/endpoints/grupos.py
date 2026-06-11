"""
Grupos parroquiales + Asistencia
"""
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlmodel import Session, select, func
from typing import Optional, List
from datetime import date

from app.core.database import get_session
from app.core.security import get_current_user, require_admin_secretaria
from app.models.grupo import (
    Grupo, GrupoCreate, GrupoRead, GrupoUpdate,
    GrupoMiembro,
    Sesion, SesionCreate, SesionRead, SesionUpdate,
    Asistencia, AsistenciaCreate, AsistenciaRead, AsistenciaBulk, EstadoAsistencia,
)
from app.models.usuario import Usuario

router = APIRouter(prefix="/grupos", tags=["Grupos"])
asistencia_router = APIRouter(prefix="/asistencia", tags=["Asistencia"])


# ─── Grupos ──────────────────────────────────────────────────────────────────

@router.get("", response_model=list[GrupoRead])
def listar_grupos(
    tipo: Optional[str] = None,
    activo: Optional[bool] = None,
    session: Session = Depends(get_session),
    _: Usuario = Depends(get_current_user),
):
    stmt = select(Grupo)
    if tipo:
        stmt = stmt.where(Grupo.tipo == tipo)
    if activo is not None:
        stmt = stmt.where(Grupo.activo == activo)
    grupos = session.exec(stmt).all()
    result = []
    for g in grupos:
        total = session.exec(
            select(func.count()).select_from(GrupoMiembro)
            .where(GrupoMiembro.grupo_id == g.id, GrupoMiembro.activo == True)
        ).one()
        gread = GrupoRead.model_validate(g)
        gread.total_miembros = total
        result.append(gread)
    return result


@router.post("", response_model=GrupoRead, status_code=201)
def crear_grupo(
    data: GrupoCreate,
    session: Session = Depends(get_session),
    _: Usuario = Depends(require_admin_secretaria),
):
    g = Grupo(**data.model_dump())
    session.add(g)
    session.commit()
    session.refresh(g)
    return g


@router.get("/{gid}", response_model=GrupoRead)
def obtener_grupo(
    gid: int,
    session: Session = Depends(get_session),
    _: Usuario = Depends(get_current_user),
):
    g = session.get(Grupo, gid)
    if not g:
        raise HTTPException(404, "Grupo no encontrado")
    return g


@router.put("/{gid}", response_model=GrupoRead)
def actualizar_grupo(
    gid: int,
    data: GrupoUpdate,
    session: Session = Depends(get_session),
    _: Usuario = Depends(require_admin_secretaria),
):
    g = session.get(Grupo, gid)
    if not g:
        raise HTTPException(404, "Grupo no encontrado")
    for f, v in data.model_dump(exclude_none=True).items():
        setattr(g, f, v)
    session.add(g)
    session.commit()
    session.refresh(g)
    return g


@router.delete("/{gid}", status_code=204)
def eliminar_grupo(
    gid: int,
    session: Session = Depends(get_session),
    _: Usuario = Depends(require_admin_secretaria),
):
    g = session.get(Grupo, gid)
    if not g:
        raise HTTPException(404, "Grupo no encontrado")
    g.activo = False
    session.add(g)
    session.commit()


@router.get("/{gid}/miembros")
def listar_miembros(
    gid: int,
    session: Session = Depends(get_session),
    _: Usuario = Depends(get_current_user),
):
    miembros = session.exec(
        select(GrupoMiembro).where(GrupoMiembro.grupo_id == gid)
    ).all()
    return miembros


@router.post("/{gid}/miembros", status_code=201)
def agregar_miembro(
    gid: int,
    feligres_id: int,
    session: Session = Depends(get_session),
    _: Usuario = Depends(require_admin_secretaria),
):
    existing = session.exec(
        select(GrupoMiembro).where(
            GrupoMiembro.grupo_id == gid,
            GrupoMiembro.feligres_id == feligres_id,
        )
    ).first()
    if existing:
        existing.activo = True
        session.add(existing)
    else:
        m = GrupoMiembro(grupo_id=gid, feligres_id=feligres_id)
        session.add(m)
    session.commit()
    return {"ok": True}


@router.delete("/{gid}/miembros/{fid}", status_code=204)
def remover_miembro(
    gid: int,
    fid: int,
    session: Session = Depends(get_session),
    _: Usuario = Depends(require_admin_secretaria),
):
    m = session.exec(
        select(GrupoMiembro).where(GrupoMiembro.grupo_id == gid, GrupoMiembro.feligres_id == fid)
    ).first()
    if m:
        m.activo = False
        session.add(m)
        session.commit()


# ─── Sesiones ────────────────────────────────────────────────────────────────

@router.get("/{gid}/sesiones", response_model=list[SesionRead])
def listar_sesiones(
    gid: int,
    session: Session = Depends(get_session),
    _: Usuario = Depends(get_current_user),
):
    sesiones = session.exec(
        select(Sesion).where(Sesion.grupo_id == gid).order_by(Sesion.fecha.desc())
    ).all()
    result = []
    for s in sesiones:
        presentes = session.exec(
            select(func.count()).select_from(Asistencia).where(
                Asistencia.sesion_id == s.id, Asistencia.estado == EstadoAsistencia.PRESENTE
            )
        ).one()
        sread = SesionRead.model_validate(s)
        sread.presentes = presentes
        result.append(sread)
    return result


@router.post("/{gid}/sesiones", response_model=SesionRead, status_code=201)
def crear_sesion(
    gid: int,
    data: SesionCreate,
    session: Session = Depends(get_session),
    _: Usuario = Depends(require_admin_secretaria),
):
    s = Sesion(**data.model_dump(), grupo_id=gid)
    session.add(s)
    session.commit()
    session.refresh(s)
    return s


# ─── Asistencia ──────────────────────────────────────────────────────────────

@asistencia_router.get("/{sesion_id}", response_model=list[AsistenciaRead])
def listar_asistencia(
    sesion_id: int,
    session: Session = Depends(get_session),
    _: Usuario = Depends(get_current_user),
):
    return session.exec(
        select(Asistencia).where(Asistencia.sesion_id == sesion_id)
    ).all()


@asistencia_router.post("", response_model=AsistenciaRead, status_code=201)
def registrar_asistencia(
    data: AsistenciaCreate,
    session: Session = Depends(get_session),
    _: Usuario = Depends(get_current_user),
):
    existing = session.exec(
        select(Asistencia).where(
            Asistencia.sesion_id == data.sesion_id,
            Asistencia.feligres_id == data.feligres_id,
        )
    ).first()
    if existing:
        existing.estado = data.estado
        session.add(existing)
        session.commit()
        session.refresh(existing)
        return existing
    a = Asistencia(**data.model_dump())
    session.add(a)
    session.commit()
    session.refresh(a)
    return a


@asistencia_router.post("/bulk", status_code=201)
def registrar_bulk(
    data: AsistenciaBulk,
    session: Session = Depends(get_session),
    _: Usuario = Depends(get_current_user),
):
    created = 0
    for reg in data.registros:
        existing = session.exec(
            select(Asistencia).where(
                Asistencia.sesion_id == reg.sesion_id,
                Asistencia.feligres_id == reg.feligres_id,
            )
        ).first()
        if existing:
            existing.estado = reg.estado
            session.add(existing)
        else:
            session.add(Asistencia(**reg.model_dump()))
            created += 1
    session.commit()
    return {"registrados": len(data.registros), "nuevos": created}


@asistencia_router.get("/feligres/{fid}/historial")
def historial_feligres(
    fid: int,
    skip: int = 0,
    limit: int = 50,
    session: Session = Depends(get_session),
    _: Usuario = Depends(get_current_user),
):
    asistencias = session.exec(
        select(Asistencia).where(Asistencia.feligres_id == fid).offset(skip).limit(limit)
    ).all()
    total = session.exec(
        select(func.count()).select_from(Asistencia).where(Asistencia.feligres_id == fid)
    ).one()
    presentes = session.exec(
        select(func.count()).select_from(Asistencia).where(
            Asistencia.feligres_id == fid, Asistencia.estado == EstadoAsistencia.PRESENTE
        )
    ).one()
    return {
        "total": total,
        "presentes": presentes,
        "porcentaje": round(presentes / total * 100, 1) if total else 0,
        "registros": asistencias,
    }


@asistencia_router.get("/sesion/{sid}/stats")
def stats_sesion(
    sid: int,
    session: Session = Depends(get_session),
    _: Usuario = Depends(get_current_user),
):
    stats = {}
    for estado in EstadoAsistencia:
        count = session.exec(
            select(func.count()).select_from(Asistencia).where(
                Asistencia.sesion_id == sid, Asistencia.estado == estado
            )
        ).one()
        stats[estado.value] = count
    return stats


@asistencia_router.delete("/{aid}", status_code=204)
def eliminar_asistencia(
    aid: int,
    session: Session = Depends(get_session),
    _: Usuario = Depends(require_admin_secretaria),
):
    a = session.get(Asistencia, aid)
    if a:
        session.delete(a)
        session.commit()


@asistencia_router.put("/{aid}", response_model=AsistenciaRead)
def actualizar_asistencia(
    aid: int,
    estado: EstadoAsistencia,
    session: Session = Depends(get_session),
    _: Usuario = Depends(get_current_user),
):
    a = session.get(Asistencia, aid)
    if not a:
        raise HTTPException(404, "Registro no encontrado")
    a.estado = estado
    session.add(a)
    session.commit()
    session.refresh(a)
    return a
