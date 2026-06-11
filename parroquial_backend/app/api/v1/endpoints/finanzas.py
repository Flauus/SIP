from fastapi import APIRouter, Depends, HTTPException, Query
from sqlmodel import Session, select, func
from typing import Optional
from datetime import date, datetime
from app.core.database import get_session
from app.core.security import get_current_user, require_roles
from app.models.models import MovimientoFinanciero, CategoriaFinanciera, TipoMovimientoEnum, Usuario
from app.schemas.schemas import (
    MovimientoCreate, MovimientoRead,
    CategoriaFinancieraCreate, ResumenFinanciero, PaginatedResponse
)

router = APIRouter(prefix="/finanzas", tags=["Finanzas"])


# ─── CATEGORÍAS ──────────────────────────────────────────────────────────────

@router.get("/categorias")
async def listar_categorias(
    session: Session = Depends(get_session),
    _=Depends(get_current_user),
):
    cats = session.exec(select(CategoriaFinanciera)).all()
    return cats


@router.post("/categorias", status_code=201)
async def crear_categoria(
    body: CategoriaFinancieraCreate,
    session: Session = Depends(get_session),
    _=Depends(require_roles("admin", "parroco", "secretaria")),
):
    cat = CategoriaFinanciera(**body.model_dump())
    session.add(cat)
    session.commit()
    session.refresh(cat)
    return cat


@router.delete("/categorias/{cat_id}")
async def eliminar_categoria(
    cat_id: int,
    session: Session = Depends(get_session),
    _=Depends(require_roles("admin", "parroco")),
):
    cat = session.get(CategoriaFinanciera, cat_id)
    if not cat:
        raise HTTPException(status_code=404, detail="Categoría no encontrada")
    session.delete(cat)
    session.commit()
    return {"detail": "Categoría eliminada"}


# ─── MOVIMIENTOS ─────────────────────────────────────────────────────────────

@router.get("/movimientos", response_model=PaginatedResponse)
async def listar_movimientos(
    page: int = Query(1, ge=1),
    size: int = Query(20, ge=1, le=100),
    tipo: Optional[TipoMovimientoEnum] = None,
    fecha_desde: Optional[date] = None,
    fecha_hasta: Optional[date] = None,
    session: Session = Depends(get_session),
    _=Depends(get_current_user),
):
    query = select(MovimientoFinanciero).order_by(MovimientoFinanciero.fecha.desc())
    count_q = select(func.count(MovimientoFinanciero.id))

    if tipo:
        query = query.where(MovimientoFinanciero.tipo == tipo)
        count_q = count_q.where(MovimientoFinanciero.tipo == tipo)
    if fecha_desde:
        query = query.where(MovimientoFinanciero.fecha >= fecha_desde)
        count_q = count_q.where(MovimientoFinanciero.fecha >= fecha_desde)
    if fecha_hasta:
        query = query.where(MovimientoFinanciero.fecha <= fecha_hasta)
        count_q = count_q.where(MovimientoFinanciero.fecha <= fecha_hasta)

    total = session.exec(count_q).one()
    items = session.exec(query.offset((page - 1) * size).limit(size)).all()

    return PaginatedResponse(
        items=[MovimientoRead.model_validate(m) for m in items],
        total=total, page=page, size=size,
        pages=(total + size - 1) // size,
    )


@router.post("/movimientos", response_model=MovimientoRead, status_code=201)
async def crear_movimiento(
    body: MovimientoCreate,
    session: Session = Depends(get_session),
    current_user: Usuario = Depends(require_roles("admin", "parroco", "secretaria")),
):
    mov = MovimientoFinanciero(**body.model_dump(), registrado_por_id=current_user.id)
    session.add(mov)
    session.commit()
    session.refresh(mov)
    return mov


@router.get("/movimientos/{mov_id}", response_model=MovimientoRead)
async def obtener_movimiento(
    mov_id: int,
    session: Session = Depends(get_session),
    _=Depends(get_current_user),
):
    m = session.get(MovimientoFinanciero, mov_id)
    if not m:
        raise HTTPException(status_code=404, detail="Movimiento no encontrado")
    return m


@router.delete("/movimientos/{mov_id}")
async def eliminar_movimiento(
    mov_id: int,
    session: Session = Depends(get_session),
    _=Depends(require_roles("admin", "parroco")),
):
    m = session.get(MovimientoFinanciero, mov_id)
    if not m:
        raise HTTPException(status_code=404, detail="Movimiento no encontrado")
    session.delete(m)
    session.commit()
    return {"detail": "Movimiento eliminado"}


# ─── RESUMEN / REPORTES ───────────────────────────────────────────────────────

@router.get("/resumen/mes-actual", response_model=ResumenFinanciero)
async def resumen_mes_actual(
    session: Session = Depends(get_session),
    _=Depends(get_current_user),
):
    hoy = date.today()
    primer_dia = hoy.replace(day=1)

    ingresos = session.exec(
        select(func.coalesce(func.sum(MovimientoFinanciero.monto), 0.0)).where(
            MovimientoFinanciero.tipo == TipoMovimientoEnum.ingreso,
            MovimientoFinanciero.fecha >= primer_dia,
        )
    ).one()

    egresos = session.exec(
        select(func.coalesce(func.sum(MovimientoFinanciero.monto), 0.0)).where(
            MovimientoFinanciero.tipo == TipoMovimientoEnum.egreso,
            MovimientoFinanciero.fecha >= primer_dia,
        )
    ).one()

    return ResumenFinanciero(
        total_ingresos=float(ingresos),
        total_egresos=float(egresos),
        saldo=float(ingresos) - float(egresos),
        periodo=primer_dia.strftime("%B %Y"),
    )


@router.get("/resumen/anual")
async def resumen_anual(
    anio: int = Query(default=None),
    session: Session = Depends(get_session),
    _=Depends(get_current_user),
):
    if not anio:
        anio = date.today().year

    result = []
    for mes in range(1, 13):
        from calendar import monthrange
        primer_dia = date(anio, mes, 1)
        ultimo_dia = date(anio, mes, monthrange(anio, mes)[1])

        ingresos = session.exec(
            select(func.coalesce(func.sum(MovimientoFinanciero.monto), 0.0)).where(
                MovimientoFinanciero.tipo == TipoMovimientoEnum.ingreso,
                MovimientoFinanciero.fecha >= primer_dia,
                MovimientoFinanciero.fecha <= ultimo_dia,
            )
        ).one()

        egresos = session.exec(
            select(func.coalesce(func.sum(MovimientoFinanciero.monto), 0.0)).where(
                MovimientoFinanciero.tipo == TipoMovimientoEnum.egreso,
                MovimientoFinanciero.fecha >= primer_dia,
                MovimientoFinanciero.fecha <= ultimo_dia,
            )
        ).one()

        result.append({
            "mes": mes,
            "nombre_mes": primer_dia.strftime("%B"),
            "ingresos": float(ingresos),
            "egresos": float(egresos),
            "saldo": float(ingresos) - float(egresos),
        })

    return {"anio": anio, "meses": result}


@router.get("/resumen/por-categoria")
async def resumen_por_categoria(
    session: Session = Depends(get_session),
    _=Depends(get_current_user),
):
    result = session.exec(
        select(
            CategoriaFinanciera.nombre,
            MovimientoFinanciero.tipo,
            func.coalesce(func.sum(MovimientoFinanciero.monto), 0.0).label("total")
        )
        .join(MovimientoFinanciero, isouter=True)
        .group_by(CategoriaFinanciera.nombre, MovimientoFinanciero.tipo)
    ).all()

    return [{"categoria": r[0], "tipo": r[1], "total": float(r[2])} for r in result]
