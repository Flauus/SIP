from fastapi import APIRouter, Depends, HTTPException, Query
from sqlmodel import Session, select, func
from typing import Optional
from app.core.database import get_session
from app.core.security import get_current_user, require_roles
from app.models.models import Sacramento, Catecumeno, Feligres, SacramentoEnum
from app.schemas.schemas import (
    SacramentoCreate, SacramentoRead, CatecumenoCreate, CatecumenoRead, PaginatedResponse
)

router = APIRouter(prefix="/sacramentos", tags=["Sacramentos"])


@router.get("/", response_model=PaginatedResponse)
async def listar_sacramentos(
    page: int = Query(1, ge=1),
    size: int = Query(20, ge=1, le=100),
    tipo: Optional[SacramentoEnum] = None,
    feligres_id: Optional[int] = None,
    session: Session = Depends(get_session),
    _=Depends(get_current_user),
):
    query = select(Sacramento)
    count_q = select(func.count(Sacramento.id))

    if tipo:
        query = query.where(Sacramento.tipo == tipo)
        count_q = count_q.where(Sacramento.tipo == tipo)
    if feligres_id:
        query = query.where(Sacramento.feligres_id == feligres_id)
        count_q = count_q.where(Sacramento.feligres_id == feligres_id)

    total = session.exec(count_q).one()
    items = session.exec(query.offset((page - 1) * size).limit(size)).all()

    return PaginatedResponse(
        items=[SacramentoRead.model_validate(s) for s in items],
        total=total, page=page, size=size,
        pages=(total + size - 1) // size,
    )


@router.post("/", response_model=SacramentoRead, status_code=201)
async def registrar_sacramento(
    body: SacramentoCreate,
    session: Session = Depends(get_session),
    _=Depends(require_roles("admin", "parroco", "secretaria")),
):
    if not session.get(Feligres, body.feligres_id):
        raise HTTPException(status_code=404, detail="Feligrés no encontrado")
    sacramento = Sacramento(**body.model_dump())
    session.add(sacramento)
    session.commit()
    session.refresh(sacramento)
    return sacramento


@router.get("/{sacramento_id}", response_model=SacramentoRead)
async def obtener_sacramento(
    sacramento_id: int,
    session: Session = Depends(get_session),
    _=Depends(get_current_user),
):
    s = session.get(Sacramento, sacramento_id)
    if not s:
        raise HTTPException(status_code=404, detail="Sacramento no encontrado")
    return s


@router.patch("/{sacramento_id}", response_model=SacramentoRead)
async def actualizar_sacramento(
    sacramento_id: int,
    body: SacramentoCreate,
    session: Session = Depends(get_session),
    _=Depends(require_roles("admin", "parroco", "secretaria")),
):
    s = session.get(Sacramento, sacramento_id)
    if not s:
        raise HTTPException(status_code=404, detail="Sacramento no encontrado")
    for k, v in body.model_dump(exclude_unset=True).items():
        setattr(s, k, v)
    session.add(s)
    session.commit()
    session.refresh(s)
    return s


@router.delete("/{sacramento_id}")
async def eliminar_sacramento(
    sacramento_id: int,
    session: Session = Depends(get_session),
    _=Depends(require_roles("admin", "parroco")),
):
    s = session.get(Sacramento, sacramento_id)
    if not s:
        raise HTTPException(status_code=404, detail="Sacramento no encontrado")
    session.delete(s)
    session.commit()
    return {"detail": "Sacramento eliminado"}


@router.get("/estadisticas/por-tipo")
async def estadisticas_por_tipo(
    session: Session = Depends(get_session),
    _=Depends(get_current_user),
):
    from sqlalchemy import text
    result = session.exec(
        select(Sacramento.tipo, func.count(Sacramento.id).label("cantidad"))
        .group_by(Sacramento.tipo)
    ).all()
    return [{"tipo": r[0], "cantidad": r[1]} for r in result]


# ─── CATECÚMENOS ──────────────────────────────────────────────────────────────

cat_router = APIRouter(prefix="/catecumenos", tags=["Catecúmenos"])


@cat_router.get("/", response_model=PaginatedResponse)
async def listar_catecumenos(
    page: int = Query(1, ge=1),
    size: int = Query(20, ge=1, le=100),
    estado: Optional[str] = None,
    sacramento_tipo: Optional[SacramentoEnum] = None,
    session: Session = Depends(get_session),
    _=Depends(get_current_user),
):
    query = select(Catecumeno)
    count_q = select(func.count(Catecumeno.id))

    if estado:
        query = query.where(Catecumeno.estado == estado)
        count_q = count_q.where(Catecumeno.estado == estado)
    if sacramento_tipo:
        query = query.where(Catecumeno.sacramento_tipo == sacramento_tipo)
        count_q = count_q.where(Catecumeno.sacramento_tipo == sacramento_tipo)

    total = session.exec(count_q).one()
    items = session.exec(query.offset((page - 1) * size).limit(size)).all()

    return PaginatedResponse(
        items=[CatecumenoRead.model_validate(c) for c in items],
        total=total, page=page, size=size,
        pages=(total + size - 1) // size,
    )


@cat_router.post("/", response_model=CatecumenoRead, status_code=201)
async def crear_catecumeno(
    body: CatecumenoCreate,
    session: Session = Depends(get_session),
    _=Depends(require_roles("admin", "parroco", "secretaria", "catequista")),
):
    if not session.get(Feligres, body.feligres_id):
        raise HTTPException(status_code=404, detail="Feligrés no encontrado")
    cat = Catecumeno(**body.model_dump())
    session.add(cat)
    session.commit()
    session.refresh(cat)
    return cat


@cat_router.patch("/{cat_id}")
async def actualizar_catecumeno(
    cat_id: int,
    body: CatecumenoCreate,
    session: Session = Depends(get_session),
    _=Depends(require_roles("admin", "parroco", "secretaria", "catequista")),
):
    cat = session.get(Catecumeno, cat_id)
    if not cat:
        raise HTTPException(status_code=404, detail="Catecúmeno no encontrado")
    for k, v in body.model_dump(exclude_unset=True).items():
        setattr(cat, k, v)
    session.add(cat)
    session.commit()
    session.refresh(cat)
    return cat


@cat_router.delete("/{cat_id}")
async def eliminar_catecumeno(
    cat_id: int,
    session: Session = Depends(get_session),
    _=Depends(require_roles("admin", "parroco")),
):
    cat = session.get(Catecumeno, cat_id)
    if not cat:
        raise HTTPException(status_code=404, detail="Catecúmeno no encontrado")
    session.delete(cat)
    session.commit()
    return {"detail": "Catecúmeno eliminado"}
