from fastapi import APIRouter, Depends, Query
from sqlmodel import Session, select, func
from datetime import date
from typing import Optional
from app.core.database import get_session
from app.core.security import get_current_user, require_roles
from app.models.models import (
    Feligres, Sacramento, Grupo, MiembroGrupo, Catecumeno,
    MovimientoFinanciero, ItemInventario, Asistencia, SesionGrupo,
    TipoMovimientoEnum
)
from app.schemas.schemas import KPIDashboard

router = APIRouter(prefix="/reportes", tags=["Reportes"])


@router.get("/dashboard", response_model=KPIDashboard)
async def kpi_dashboard(
    session: Session = Depends(get_session),
    _=Depends(get_current_user),
):
    hoy = date.today()
    primer_dia_mes = hoy.replace(day=1)

    total_feligreses = session.exec(select(func.count(Feligres.id))).one()
    feligreses_activos = session.exec(
        select(func.count(Feligres.id)).where(Feligres.activo == True)
    ).one()
    total_sacramentos = session.exec(select(func.count(Sacramento.id))).one()
    total_grupos = session.exec(
        select(func.count(Grupo.id)).where(Grupo.activo == True)
    ).one()
    miembros_grupos = session.exec(
        select(func.count(MiembroGrupo.id)).where(MiembroGrupo.activo == True)
    ).one()
    catecumenos_activos = session.exec(
        select(func.count(Catecumeno.id)).where(Catecumeno.estado == "activo")
    ).one()
    items_inventario = session.exec(select(func.count(ItemInventario.id))).one()

    ingresos_mes = session.exec(
        select(func.coalesce(func.sum(MovimientoFinanciero.monto), 0.0)).where(
            MovimientoFinanciero.tipo == TipoMovimientoEnum.ingreso,
            MovimientoFinanciero.fecha >= primer_dia_mes,
        )
    ).one()
    egresos_mes = session.exec(
        select(func.coalesce(func.sum(MovimientoFinanciero.monto), 0.0)).where(
            MovimientoFinanciero.tipo == TipoMovimientoEnum.egreso,
            MovimientoFinanciero.fecha >= primer_dia_mes,
        )
    ).one()

    return KPIDashboard(
        total_feligreses=total_feligreses,
        feligreses_activos=feligreses_activos,
        total_sacramentos=total_sacramentos,
        total_grupos=total_grupos,
        miembros_grupos=miembros_grupos,
        total_ingresos_mes=float(ingresos_mes),
        total_egresos_mes=float(egresos_mes),
        saldo_mes=float(ingresos_mes) - float(egresos_mes),
        catecumenos_activos=catecumenos_activos,
        items_inventario=items_inventario,
    )


@router.get("/sacramentos/distribucion")
async def reporte_sacramentos(
    anio: Optional[int] = None,
    session: Session = Depends(get_session),
    _=Depends(get_current_user),
):
    query = select(Sacramento.tipo, func.count(Sacramento.id).label("cantidad")).group_by(Sacramento.tipo)
    if anio:
        from sqlalchemy import extract
        query = query.where(extract("year", Sacramento.fecha) == anio)

    result = session.exec(query).all()
    total = sum(r[1] for r in result)
    return [
        {
            "tipo": r[0],
            "cantidad": r[1],
            "porcentaje": round(r[1] / total * 100, 1) if total > 0 else 0,
        }
        for r in result
    ]


@router.get("/feligreses/crecimiento")
async def reporte_crecimiento_feligreses(
    anios: int = Query(default=3, ge=1, le=10),
    session: Session = Depends(get_session),
    _=Depends(get_current_user),
):
    anio_actual = date.today().year
    result = []
    for anio in range(anio_actual - anios + 1, anio_actual + 1):
        from sqlalchemy import extract
        count = session.exec(
            select(func.count(Feligres.id)).where(
                extract("year", Feligres.creado_en) == anio
            )
        ).one()
        result.append({"anio": anio, "nuevos_feligreses": count})
    return result


@router.get("/asistencia/promedio-grupos")
async def reporte_asistencia_grupos(
    session: Session = Depends(get_session),
    _=Depends(get_current_user),
):
    grupos = session.exec(select(Grupo).where(Grupo.activo == True)).all()
    result = []
    for g in grupos:
        sesiones = session.exec(
            select(SesionGrupo).where(SesionGrupo.grupo_id == g.id)
        ).all()
        total_sesiones = len(sesiones)
        if total_sesiones == 0:
            result.append({"grupo": g.nombre, "tipo": g.tipo, "sesiones": 0, "promedio_asistencia": 0})
            continue

        sesion_ids = [s.id for s in sesiones]
        total_presentes = session.exec(
            select(func.count(Asistencia.id)).where(
                Asistencia.sesion_id.in_(sesion_ids),
                Asistencia.presente == True,
            )
        ).one()

        miembros_count = session.exec(
            select(func.count(MiembroGrupo.id)).where(
                MiembroGrupo.grupo_id == g.id,
                MiembroGrupo.activo == True,
            )
        ).one()

        promedio = round(total_presentes / total_sesiones, 1) if total_sesiones > 0 else 0
        result.append({
            "grupo_id": g.id,
            "grupo": g.nombre,
            "tipo": g.tipo,
            "total_sesiones": total_sesiones,
            "total_miembros": miembros_count,
            "promedio_asistencia": promedio,
        })
    return result


@router.get("/finanzas/tendencia-mensual")
async def tendencia_financiera(
    meses: int = Query(default=6, ge=1, le=24),
    session: Session = Depends(get_session),
    _=Depends(get_current_user),
):
    from calendar import monthrange
    hoy = date.today()
    result = []

    for i in range(meses - 1, -1, -1):
        # Go back i months
        mes = hoy.month - i
        anio = hoy.year
        while mes <= 0:
            mes += 12
            anio -= 1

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
            "anio": anio,
            "etiqueta": primer_dia.strftime("%b %Y"),
            "ingresos": float(ingresos),
            "egresos": float(egresos),
            "saldo": float(ingresos) - float(egresos),
        })

    return result


@router.get("/catequesis/avance")
async def reporte_catequesis(
    session: Session = Depends(get_session),
    _=Depends(get_current_user),
):
    result = session.exec(
        select(
            Catecumeno.sacramento_tipo,
            Catecumeno.estado,
            func.count(Catecumeno.id).label("cantidad")
        ).group_by(Catecumeno.sacramento_tipo, Catecumeno.estado)
    ).all()

    return [{"tipo": r[0], "estado": r[1], "cantidad": r[2]} for r in result]


@router.get("/inventario/por-estado")
async def reporte_inventario(
    session: Session = Depends(get_session),
    _=Depends(get_current_user),
):
    result = session.exec(
        select(
            ItemInventario.estado,
            func.count(ItemInventario.id).label("cantidad"),
            func.coalesce(func.sum(ItemInventario.valor_estimado), 0.0).label("valor"),
        ).group_by(ItemInventario.estado)
    ).all()

    return [{"estado": r[0], "cantidad": r[1], "valor_total": float(r[2])} for r in result]
