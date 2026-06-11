"""
Sacramentos: CRUD · Catecúmenos
"""
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlmodel import Session, select, func
from typing import Optional

from app.core.database import get_session
from app.core.security import get_current_user, require_admin_secretaria
from app.models.feligres import (
    Sacramento, SacramentoCreate, SacramentoRead, SacramentoUpdate, TipoSacramento,
    Catecumeno, CatecumenoCreate, CatecumenoRead, CatecumenoUpdate,
)
from app.models.usuario import Usuario

router = APIRouter(prefix="/sacramentos", tags=["Sacramentos"])
cat_router = APIRouter(prefix="/catecumenos", tags=["Catecúmenos"])


# ─── Sacramentos ─────────────────────────────────────────────────────────────

@router.get("", response_model=list[SacramentoRead])
def listar(
    feligres_id: Optional[int] = None,
    tipo: Optional[TipoSacramento] = None,
    skip: int = 0,
    limit: int = Query(default=50, le=200),
    session: Session = Depends(get_session),
    _: Usuario = Depends(get_current_user),
):
    stmt = select(Sacramento)
    if feligres_id:
        stmt = stmt.where(Sacramento.feligres_id == feligres_id)
    if tipo:
        stmt = stmt.where(Sacramento.tipo == tipo)
    return session.exec(stmt.offset(skip).limit(limit)).all()


@router.post("", response_model=SacramentoRead, status_code=201)
def crear(
    data: SacramentoCreate,
    session: Session = Depends(get_session),
    _: Usuario = Depends(require_admin_secretaria),
):
    sacramento = Sacramento(**data.model_dump())
    session.add(sacramento)
    session.commit()
    session.refresh(sacramento)
    return sacramento


@router.get("/{sid}", response_model=SacramentoRead)
def obtener(
    sid: int,
    session: Session = Depends(get_session),
    _: Usuario = Depends(get_current_user),
):
    s = session.get(Sacramento, sid)
    if not s:
        raise HTTPException(404, "Sacramento no encontrado")
    return s


@router.put("/{sid}", response_model=SacramentoRead)
def actualizar(
    sid: int,
    data: SacramentoUpdate,
    session: Session = Depends(get_session),
    _: Usuario = Depends(require_admin_secretaria),
):
    s = session.get(Sacramento, sid)
    if not s:
        raise HTTPException(404, "Sacramento no encontrado")
    for field, value in data.model_dump(exclude_none=True).items():
        setattr(s, field, value)
    session.add(s)
    session.commit()
    session.refresh(s)
    return s


@router.delete("/{sid}", status_code=204)
def eliminar(
    sid: int,
    session: Session = Depends(get_session),
    _: Usuario = Depends(require_admin_secretaria),
):
    s = session.get(Sacramento, sid)
    if not s:
        raise HTTPException(404, "Sacramento no encontrado")
    session.delete(s)
    session.commit()


@router.get("/stats/resumen")
def resumen_stats(
    session: Session = Depends(get_session),
    _: Usuario = Depends(get_current_user),
):
    stats = {}
    for tipo in TipoSacramento:
        count = session.exec(
            select(func.count()).select_from(Sacramento).where(Sacramento.tipo == tipo)
        ).one()
        stats[tipo.value] = count
    return stats


# ─── Catecúmenos ─────────────────────────────────────────────────────────────

@cat_router.get("", response_model=list[CatecumenoRead])
def listar_cat(
    nivel: Optional[str] = None,
    año: Optional[int] = None,
    skip: int = 0,
    limit: int = 50,
    session: Session = Depends(get_session),
    _: Usuario = Depends(get_current_user),
):
    stmt = select(Catecumeno)
    if nivel:
        stmt = stmt.where(Catecumeno.nivel == nivel)
    if año:
        stmt = stmt.where(Catecumeno.año == año)
    return session.exec(stmt.offset(skip).limit(limit)).all()


@cat_router.post("", response_model=CatecumenoRead, status_code=201)
def crear_cat(
    data: CatecumenoCreate,
    session: Session = Depends(get_session),
    _: Usuario = Depends(require_admin_secretaria),
):
    c = Catecumeno(**data.model_dump())
    session.add(c)
    session.commit()
    session.refresh(c)
    return c


@cat_router.get("/{cid}", response_model=CatecumenoRead)
def obtener_cat(
    cid: int,
    session: Session = Depends(get_session),
    _: Usuario = Depends(get_current_user),
):
    c = session.get(Catecumeno, cid)
    if not c:
        raise HTTPException(404, "Catecúmeno no encontrado")
    return c


@cat_router.put("/{cid}", response_model=CatecumenoRead)
def actualizar_cat(
    cid: int,
    data: CatecumenoUpdate,
    session: Session = Depends(get_session),
    _: Usuario = Depends(require_admin_secretaria),
):
    c = session.get(Catecumeno, cid)
    if not c:
        raise HTTPException(404, "Catecúmeno no encontrado")
    for field, value in data.model_dump(exclude_none=True).items():
        setattr(c, field, value)
    session.add(c)
    session.commit()
    session.refresh(c)
    return c
