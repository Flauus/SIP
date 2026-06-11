from fastapi import APIRouter, Depends, HTTPException, Query
from sqlmodel import Session, select, func
from typing import Optional
from app.core.database import get_session
from app.core.security import get_current_user, require_roles
from app.models.models import Feligres
from app.schemas.schemas import FeligresCreate, FeligresUpdate, FeligresRead, PaginatedResponse
from datetime import datetime

router = APIRouter(prefix="/feligreses", tags=["Feligreses"])


@router.get("/", response_model=PaginatedResponse)
async def listar_feligreses(
    page: int = Query(1, ge=1),
    size: int = Query(20, ge=1, le=100),
    buscar: Optional[str] = None,
    activo: Optional[bool] = None,
    session: Session = Depends(get_session),
    _=Depends(get_current_user),
):
    query = select(Feligres)
    count_query = select(func.count(Feligres.id))

    if buscar:
        pattern = f"%{buscar}%"
        query = query.where(
            (Feligres.nombre.ilike(pattern)) | (Feligres.apellidos.ilike(pattern))
        )
        count_query = count_query.where(
            (Feligres.nombre.ilike(pattern)) | (Feligres.apellidos.ilike(pattern))
        )
    if activo is not None:
        query = query.where(Feligres.activo == activo)
        count_query = count_query.where(Feligres.activo == activo)

    total = session.exec(count_query).one()
    offset = (page - 1) * size
    items = session.exec(query.offset(offset).limit(size)).all()

    return PaginatedResponse(
        items=[FeligresRead.model_validate(f) for f in items],
        total=total,
        page=page,
        size=size,
        pages=(total + size - 1) // size,
    )


@router.post("/", response_model=FeligresRead, status_code=201)
async def crear_feligres(
    body: FeligresCreate,
    session: Session = Depends(get_session),
    _=Depends(require_roles("admin", "parroco", "secretaria")),
):
    feligres = Feligres(**body.model_dump())
    session.add(feligres)
    session.commit()
    session.refresh(feligres)
    return feligres


@router.get("/{feligres_id}", response_model=FeligresRead)
async def obtener_feligres(
    feligres_id: int,
    session: Session = Depends(get_session),
    _=Depends(get_current_user),
):
    feligres = session.get(Feligres, feligres_id)
    if not feligres:
        raise HTTPException(status_code=404, detail="Feligrés no encontrado")
    return feligres


@router.patch("/{feligres_id}", response_model=FeligresRead)
async def actualizar_feligres(
    feligres_id: int,
    body: FeligresUpdate,
    session: Session = Depends(get_session),
    _=Depends(require_roles("admin", "parroco", "secretaria")),
):
    feligres = session.get(Feligres, feligres_id)
    if not feligres:
        raise HTTPException(status_code=404, detail="Feligrés no encontrado")

    for key, value in body.model_dump(exclude_unset=True).items():
        setattr(feligres, key, value)
    feligres.actualizado_en = datetime.utcnow()
    session.add(feligres)
    session.commit()
    session.refresh(feligres)
    return feligres


@router.delete("/{feligres_id}")
async def eliminar_feligres(
    feligres_id: int,
    session: Session = Depends(get_session),
    _=Depends(require_roles("admin", "parroco")),
):
    feligres = session.get(Feligres, feligres_id)
    if not feligres:
        raise HTTPException(status_code=404, detail="Feligrés no encontrado")
    feligres.activo = False
    feligres.actualizado_en = datetime.utcnow()
    session.add(feligres)
    session.commit()
    return {"detail": "Feligrés desactivado"}


@router.get("/{feligres_id}/sacramentos")
async def sacramentos_de_feligres(
    feligres_id: int,
    session: Session = Depends(get_session),
    _=Depends(get_current_user),
):
    from app.models.models import Sacramento
    from app.schemas.schemas import SacramentoRead
    feligres = session.get(Feligres, feligres_id)
    if not feligres:
        raise HTTPException(status_code=404, detail="Feligrés no encontrado")
    sacramentos = session.exec(
        select(Sacramento).where(Sacramento.feligres_id == feligres_id)
    ).all()
    return [SacramentoRead.model_validate(s) for s in sacramentos]


@router.get("/{feligres_id}/grupos")
async def grupos_de_feligres(
    feligres_id: int,
    session: Session = Depends(get_session),
    _=Depends(get_current_user),
):
    from app.models.models import MiembroGrupo, Grupo
    memberships = session.exec(
        select(MiembroGrupo).where(
            MiembroGrupo.feligres_id == feligres_id,
            MiembroGrupo.activo == True
        )
    ).all()
    result = []
    for m in memberships:
        grupo = session.get(Grupo, m.grupo_id)
        if grupo:
            result.append({"grupo": grupo.nombre, "rol": m.rol_en_grupo, "desde": m.fecha_ingreso})
    return result
