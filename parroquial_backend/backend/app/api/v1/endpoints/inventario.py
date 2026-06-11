"""
Inventario: Bienes parroquiales
"""
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlmodel import Session, select, func
from typing import Optional

from app.core.database import get_session
from app.core.security import get_current_user, require_admin_secretaria
from app.models.finanza import Bien, BienCreate, BienRead, BienUpdate, CategoriaInventario, EstadoBien
from app.models.usuario import Usuario

router = APIRouter(prefix="/inventario", tags=["Inventario"])


@router.get("", response_model=list[BienRead])
def listar(
    categoria: Optional[CategoriaInventario] = None,
    estado: Optional[EstadoBien] = None,
    q: Optional[str] = None,
    skip: int = 0,
    limit: int = Query(default=50, le=200),
    session: Session = Depends(get_session),
    _: Usuario = Depends(get_current_user),
):
    stmt = select(Bien)
    if categoria:
        stmt = stmt.where(Bien.categoria == categoria)
    if estado:
        stmt = stmt.where(Bien.estado == estado)
    if q:
        stmt = stmt.where(Bien.nombre.ilike(f"%{q}%"))
    return session.exec(stmt.offset(skip).limit(limit)).all()


@router.post("", response_model=BienRead, status_code=201)
def crear(
    data: BienCreate,
    session: Session = Depends(get_session),
    _: Usuario = Depends(require_admin_secretaria),
):
    b = Bien(**data.model_dump())
    session.add(b)
    session.commit()
    session.refresh(b)
    return b


@router.get("/stats")
def stats(
    session: Session = Depends(get_session),
    _: Usuario = Depends(get_current_user),
):
    total = session.exec(select(func.count()).select_from(Bien)).one()
    por_estado = {}
    for e in EstadoBien:
        c = session.exec(select(func.count()).select_from(Bien).where(Bien.estado == e)).one()
        por_estado[e.value] = c
    valor_total = session.exec(select(func.sum(Bien.valor_adquisicion))).one() or 0
    return {"total": total, "por_estado": por_estado, "valor_total": float(valor_total)}


@router.get("/{bid}", response_model=BienRead)
def obtener(
    bid: int,
    session: Session = Depends(get_session),
    _: Usuario = Depends(get_current_user),
):
    b = session.get(Bien, bid)
    if not b:
        raise HTTPException(404, "Bien no encontrado")
    return b


@router.put("/{bid}", response_model=BienRead)
def actualizar(
    bid: int,
    data: BienUpdate,
    session: Session = Depends(get_session),
    _: Usuario = Depends(require_admin_secretaria),
):
    b = session.get(Bien, bid)
    if not b:
        raise HTTPException(404, "Bien no encontrado")
    for f, v in data.model_dump(exclude_none=True).items():
        setattr(b, f, v)
    session.add(b)
    session.commit()
    session.refresh(b)
    return b


@router.delete("/{bid}", status_code=204)
def eliminar(
    bid: int,
    session: Session = Depends(get_session),
    _: Usuario = Depends(require_admin_secretaria),
):
    b = session.get(Bien, bid)
    if not b:
        raise HTTPException(404, "Bien no encontrado")
    b.estado = EstadoBien.DADO_DE_BAJA
    session.add(b)
    session.commit()


@router.post("/{bid}/dar-de-baja", status_code=200)
def dar_de_baja(
    bid: int,
    motivo: Optional[str] = None,
    session: Session = Depends(get_session),
    _: Usuario = Depends(require_admin_secretaria),
):
    b = session.get(Bien, bid)
    if not b:
        raise HTTPException(404, "Bien no encontrado")
    b.estado = EstadoBien.DADO_DE_BAJA
    if motivo:
        b.notas = f"{b.notas or ''}\nBaja: {motivo}".strip()
    session.add(b)
    session.commit()
    return {"ok": True, "bien_id": bid}
