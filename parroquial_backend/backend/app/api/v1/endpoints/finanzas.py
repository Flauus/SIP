"""
Finanzas: Transacciones · Contribuciones · Presupuesto · Balance
"""
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlmodel import Session, select, func
from typing import Optional
from datetime import date

from app.core.database import get_session
from app.core.security import get_current_user, require_admin_secretaria
from app.models.finanza import (
    Transaccion, TransaccionCreate, TransaccionRead, TransaccionUpdate, TipoTransaccion,
    Contribucion, ContribucionCreate, ContribucionRead,
    Presupuesto, CategoriaFinanza,
)
from app.models.usuario import Usuario

router = APIRouter(prefix="/finanzas", tags=["Finanzas"])


# ─── Transacciones ───────────────────────────────────────────────────────────

@router.get("/transacciones", response_model=list[TransaccionRead])
def listar_transacciones(
    tipo: Optional[TipoTransaccion] = None,
    categoria: Optional[CategoriaFinanza] = None,
    fecha_desde: Optional[date] = None,
    fecha_hasta: Optional[date] = None,
    skip: int = 0,
    limit: int = Query(default=50, le=500),
    session: Session = Depends(get_session),
    _: Usuario = Depends(get_current_user),
):
    stmt = select(Transaccion).order_by(Transaccion.fecha.desc())
    if tipo:
        stmt = stmt.where(Transaccion.tipo == tipo)
    if categoria:
        stmt = stmt.where(Transaccion.categoria == categoria)
    if fecha_desde:
        stmt = stmt.where(Transaccion.fecha >= fecha_desde)
    if fecha_hasta:
        stmt = stmt.where(Transaccion.fecha <= fecha_hasta)
    return session.exec(stmt.offset(skip).limit(limit)).all()


@router.post("/transacciones", response_model=TransaccionRead, status_code=201)
def crear_transaccion(
    data: TransaccionCreate,
    session: Session = Depends(get_session),
    current_user: Usuario = Depends(require_admin_secretaria),
):
    t = Transaccion(**data.model_dump(), creado_por=current_user.id)
    session.add(t)
    session.commit()
    session.refresh(t)
    return t


@router.get("/transacciones/{tid}", response_model=TransaccionRead)
def obtener_transaccion(
    tid: int,
    session: Session = Depends(get_session),
    _: Usuario = Depends(get_current_user),
):
    t = session.get(Transaccion, tid)
    if not t:
        raise HTTPException(404, "Transacción no encontrada")
    return t


@router.put("/transacciones/{tid}", response_model=TransaccionRead)
def actualizar_transaccion(
    tid: int,
    data: TransaccionUpdate,
    session: Session = Depends(get_session),
    _: Usuario = Depends(require_admin_secretaria),
):
    t = session.get(Transaccion, tid)
    if not t:
        raise HTTPException(404, "Transacción no encontrada")
    for f, v in data.model_dump(exclude_none=True).items():
        setattr(t, f, v)
    session.add(t)
    session.commit()
    session.refresh(t)
    return t


@router.delete("/transacciones/{tid}", status_code=204)
def eliminar_transaccion(
    tid: int,
    session: Session = Depends(get_session),
    _: Usuario = Depends(require_admin_secretaria),
):
    t = session.get(Transaccion, tid)
    if not t:
        raise HTTPException(404, "Transacción no encontrada")
    session.delete(t)
    session.commit()


@router.get("/balance")
def balance(
    año: Optional[int] = None,
    mes: Optional[int] = None,
    session: Session = Depends(get_session),
    _: Usuario = Depends(get_current_user),
):
    from sqlalchemy import extract
    stmt_ing = select(func.sum(Transaccion.monto)).where(Transaccion.tipo == TipoTransaccion.INGRESO)
    stmt_eg = select(func.sum(Transaccion.monto)).where(Transaccion.tipo == TipoTransaccion.EGRESO)
    if año:
        stmt_ing = stmt_ing.where(extract("year", Transaccion.fecha) == año)
        stmt_eg = stmt_eg.where(extract("year", Transaccion.fecha) == año)
    if mes:
        stmt_ing = stmt_ing.where(extract("month", Transaccion.fecha) == mes)
        stmt_eg = stmt_eg.where(extract("month", Transaccion.fecha) == mes)
    ingresos = session.exec(stmt_ing).one() or 0
    egresos = session.exec(stmt_eg).one() or 0
    return {
        "ingresos": float(ingresos),
        "egresos": float(egresos),
        "balance": float(ingresos - egresos),
        "filtro": {"año": año, "mes": mes},
    }


@router.get("/stats/por-categoria")
def stats_categoria(
    tipo: Optional[TipoTransaccion] = None,
    session: Session = Depends(get_session),
    _: Usuario = Depends(get_current_user),
):
    stmt = select(Transaccion.categoria, func.sum(Transaccion.monto)).group_by(Transaccion.categoria)
    if tipo:
        stmt = stmt.where(Transaccion.tipo == tipo)
    rows = session.exec(stmt).all()
    return [{"categoria": r[0], "total": float(r[1] or 0)} for r in rows]


# ─── Contribuciones ──────────────────────────────────────────────────────────

@router.get("/contribuciones", response_model=list[ContribucionRead])
def listar_contribuciones(
    feligres_id: Optional[int] = None,
    skip: int = 0,
    limit: int = 50,
    session: Session = Depends(get_session),
    _: Usuario = Depends(get_current_user),
):
    stmt = select(Contribucion)
    if feligres_id:
        stmt = stmt.where(Contribucion.feligres_id == feligres_id)
    return session.exec(stmt.offset(skip).limit(limit)).all()


@router.post("/contribuciones", response_model=ContribucionRead, status_code=201)
def crear_contribucion(
    data: ContribucionCreate,
    session: Session = Depends(get_session),
    _: Usuario = Depends(require_admin_secretaria),
):
    c = Contribucion(**data.model_dump())
    session.add(c)
    session.commit()
    session.refresh(c)
    return c


# ─── Presupuesto ─────────────────────────────────────────────────────────────

@router.get("/presupuesto/{año}")
def ver_presupuesto(
    año: int,
    session: Session = Depends(get_session),
    _: Usuario = Depends(get_current_user),
):
    presupuestos = session.exec(
        select(Presupuesto).where(Presupuesto.año == año)
    ).all()
    return presupuestos


@router.post("/presupuesto", status_code=201)
def crear_presupuesto(
    año: int,
    mes: int,
    categoria: CategoriaFinanza,
    monto: float,
    session: Session = Depends(get_session),
    _: Usuario = Depends(require_admin_secretaria),
):
    p = Presupuesto(año=año, mes=mes, categoria=categoria, monto_planificado=monto)
    session.add(p)
    session.commit()
    session.refresh(p)
    return p
