from fastapi import APIRouter, Depends, HTTPException, Query
from sqlmodel import Session, select, func
from typing import Optional
from app.core.database import get_session
from app.core.security import get_current_user, require_roles
from app.models.models import Grupo, MiembroGrupo, SesionGrupo, Feligres, TipoGrupoEnum
from app.schemas.schemas import (
    GrupoCreate, GrupoUpdate, GrupoRead,
    MiembroGrupoCreate, SesionGrupoCreate, SesionGrupoRead, PaginatedResponse
)
from datetime import datetime

router = APIRouter(prefix="/grupos", tags=["Grupos"])


@router.get("/", response_model=PaginatedResponse)
async def listar_grupos(
    page: int = Query(1, ge=1),
    size: int = Query(20, ge=1, le=100),
    tipo: Optional[TipoGrupoEnum] = None,
    activo: Optional[bool] = None,
    session: Session = Depends(get_session),
    _=Depends(get_current_user),
):
    query = select(Grupo)
    count_q = select(func.count(Grupo.id))
    if tipo:
        query = query.where(Grupo.tipo == tipo)
        count_q = count_q.where(Grupo.tipo == tipo)
    if activo is not None:
        query = query.where(Grupo.activo == activo)
        count_q = count_q.where(Grupo.activo == activo)

    total = session.exec(count_q).one()
    items = session.exec(query.offset((page - 1) * size).limit(size)).all()

    return PaginatedResponse(
        items=[GrupoRead.model_validate(g) for g in items],
        total=total, page=page, size=size,
        pages=(total + size - 1) // size,
    )


@router.post("/", response_model=GrupoRead, status_code=201)
async def crear_grupo(
    body: GrupoCreate,
    session: Session = Depends(get_session),
    _=Depends(require_roles("admin", "parroco", "secretaria")),
):
    grupo = Grupo(**body.model_dump())
    session.add(grupo)
    session.commit()
    session.refresh(grupo)
    return grupo


@router.get("/{grupo_id}", response_model=GrupoRead)
async def obtener_grupo(
    grupo_id: int,
    session: Session = Depends(get_session),
    _=Depends(get_current_user),
):
    g = session.get(Grupo, grupo_id)
    if not g:
        raise HTTPException(status_code=404, detail="Grupo no encontrado")
    return g


@router.patch("/{grupo_id}", response_model=GrupoRead)
async def actualizar_grupo(
    grupo_id: int,
    body: GrupoUpdate,
    session: Session = Depends(get_session),
    _=Depends(require_roles("admin", "parroco", "secretaria")),
):
    g = session.get(Grupo, grupo_id)
    if not g:
        raise HTTPException(status_code=404, detail="Grupo no encontrado")
    for k, v in body.model_dump(exclude_unset=True).items():
        setattr(g, k, v)
    session.add(g)
    session.commit()
    session.refresh(g)
    return g


@router.delete("/{grupo_id}")
async def eliminar_grupo(
    grupo_id: int,
    session: Session = Depends(get_session),
    _=Depends(require_roles("admin", "parroco")),
):
    g = session.get(Grupo, grupo_id)
    if not g:
        raise HTTPException(status_code=404, detail="Grupo no encontrado")
    g.activo = False
    session.add(g)
    session.commit()
    return {"detail": "Grupo desactivado"}


# ─── MIEMBROS ────────────────────────────────────────────────────────────────

@router.get("/{grupo_id}/miembros")
async def listar_miembros(
    grupo_id: int,
    session: Session = Depends(get_session),
    _=Depends(get_current_user),
):
    if not session.get(Grupo, grupo_id):
        raise HTTPException(status_code=404, detail="Grupo no encontrado")
    miembros = session.exec(
        select(MiembroGrupo).where(
            MiembroGrupo.grupo_id == grupo_id,
            MiembroGrupo.activo == True
        )
    ).all()
    result = []
    for m in miembros:
        f = session.get(Feligres, m.feligres_id)
        if f:
            result.append({
                "miembro_id": m.id,
                "feligres_id": f.id,
                "nombre": f"{f.nombre} {f.apellidos}",
                "rol_en_grupo": m.rol_en_grupo,
                "fecha_ingreso": m.fecha_ingreso,
            })
    return result


@router.post("/{grupo_id}/miembros", status_code=201)
async def agregar_miembro(
    grupo_id: int,
    body: MiembroGrupoCreate,
    session: Session = Depends(get_session),
    _=Depends(require_roles("admin", "parroco", "secretaria", "catequista")),
):
    if not session.get(Grupo, grupo_id):
        raise HTTPException(status_code=404, detail="Grupo no encontrado")
    if not session.get(Feligres, body.feligres_id):
        raise HTTPException(status_code=404, detail="Feligrés no encontrado")

    # Check if already member
    existing = session.exec(
        select(MiembroGrupo).where(
            MiembroGrupo.grupo_id == grupo_id,
            MiembroGrupo.feligres_id == body.feligres_id,
            MiembroGrupo.activo == True
        )
    ).first()
    if existing:
        raise HTTPException(status_code=400, detail="El feligrés ya es miembro del grupo")

    data = body.model_dump()
    data["grupo_id"] = grupo_id
    miembro = MiembroGrupo(**data)
    session.add(miembro)
    session.commit()
    session.refresh(miembro)
    return {"detail": "Miembro agregado", "miembro_id": miembro.id}


@router.delete("/{grupo_id}/miembros/{miembro_id}")
async def remover_miembro(
    grupo_id: int,
    miembro_id: int,
    session: Session = Depends(get_session),
    _=Depends(require_roles("admin", "parroco", "secretaria")),
):
    m = session.exec(
        select(MiembroGrupo).where(
            MiembroGrupo.id == miembro_id,
            MiembroGrupo.grupo_id == grupo_id
        )
    ).first()
    if not m:
        raise HTTPException(status_code=404, detail="Miembro no encontrado")
    m.activo = False
    session.add(m)
    session.commit()
    return {"detail": "Miembro removido"}


# ─── SESIONES ────────────────────────────────────────────────────────────────

@router.get("/{grupo_id}/sesiones", response_model=list)
async def listar_sesiones(
    grupo_id: int,
    session: Session = Depends(get_session),
    _=Depends(get_current_user),
):
    if not session.get(Grupo, grupo_id):
        raise HTTPException(status_code=404, detail="Grupo no encontrado")
    sesiones = session.exec(
        select(SesionGrupo).where(SesionGrupo.grupo_id == grupo_id)
        .order_by(SesionGrupo.fecha.desc())
    ).all()
    return [SesionGrupoRead.model_validate(s) for s in sesiones]


@router.post("/{grupo_id}/sesiones", status_code=201)
async def crear_sesion(
    grupo_id: int,
    body: SesionGrupoCreate,
    session: Session = Depends(get_session),
    _=Depends(require_roles("admin", "parroco", "secretaria", "catequista")),
):
    if not session.get(Grupo, grupo_id):
        raise HTTPException(status_code=404, detail="Grupo no encontrado")
    sesion = SesionGrupo(grupo_id=grupo_id, fecha=body.fecha, tema=body.tema, observaciones=body.observaciones)
    session.add(sesion)
    session.commit()
    session.refresh(sesion)
    return SesionGrupoRead.model_validate(sesion)
