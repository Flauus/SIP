"""
Reportes y estadísticas parroquiales
"""
from fastapi import APIRouter, Depends, Query
from sqlmodel import Session, select, func
from typing import Optional
from datetime import date, datetime
from sqlalchemy import extract

from app.core.database import get_session
from app.core.security import get_current_user
from app.models.feligres import Feligres, Sacramento, TipoSacramento
from app.models.grupo import Grupo, GrupoMiembro, Sesion, Asistencia, EstadoAsistencia
from app.models.finanza import Transaccion, TipoTransaccion
from app.models.acta import Acta
from app.models.usuario import Usuario

router = APIRouter(prefix="/reportes", tags=["Reportes"])


@router.get("/dashboard")
def dashboard_kpis(
    session: Session = Depends(get_session),
    _: Usuario = Depends(get_current_user),
):
    """KPIs principales del dashboard."""
    total_feligreses = session.exec(select(func.count()).select_from(Feligres)).one()
    feligreses_activos = session.exec(
        select(func.count()).select_from(Feligres).where(Feligres.activo == True)
    ).one()
    total_grupos = session.exec(
        select(func.count()).select_from(Grupo).where(Grupo.activo == True)
    ).one()

    año_actual = datetime.now().year
    mes_actual = datetime.now().month

    ingresos_mes = session.exec(
        select(func.sum(Transaccion.monto)).where(
            Transaccion.tipo == TipoTransaccion.INGRESO,
            extract("year", Transaccion.fecha) == año_actual,
            extract("month", Transaccion.fecha) == mes_actual,
        )
    ).one() or 0

    egresos_mes = session.exec(
        select(func.sum(Transaccion.monto)).where(
            Transaccion.tipo == TipoTransaccion.EGRESO,
            extract("year", Transaccion.fecha) == año_actual,
            extract("month", Transaccion.fecha) == mes_actual,
        )
    ).one() or 0

    sacramentos_año = session.exec(
        select(func.count()).select_from(Sacramento).where(
            extract("year", Sacramento.fecha) == año_actual
        )
    ).one()

    actas_pendientes = session.exec(
        select(func.count()).select_from(Acta).where(Acta.estado == "borrador")
    ).one()

    return {
        "feligreses": {"total": total_feligreses, "activos": feligreses_activos},
        "grupos": total_grupos,
        "finanzas_mes": {
            "ingresos": float(ingresos_mes),
            "egresos": float(egresos_mes),
            "balance": float(ingresos_mes - egresos_mes),
        },
        "sacramentos_año": sacramentos_año,
        "actas_pendientes": actas_pendientes,
    }


@router.get("/feligreses")
def reporte_feligreses(
    session: Session = Depends(get_session),
    _: Usuario = Depends(get_current_user),
):
    """Estadísticas demográficas de feligreses."""
    from app.models.feligres import SexoEnum, EstadoCivilEnum
    por_sexo = []
    for sexo in SexoEnum:
        c = session.exec(
            select(func.count()).select_from(Feligres).where(Feligres.sexo == sexo)
        ).one()
        por_sexo.append({"sexo": sexo.value, "total": c})

    por_estado_civil = []
    for ec in EstadoCivilEnum:
        c = session.exec(
            select(func.count()).select_from(Feligres).where(Feligres.estado_civil == ec)
        ).one()
        por_estado_civil.append({"estado_civil": ec.value, "total": c})

    nuevos_por_mes = []
    año = datetime.now().year
    for mes in range(1, 13):
        c = session.exec(
            select(func.count()).select_from(Feligres).where(
                extract("year", Feligres.creado_en) == año,
                extract("month", Feligres.creado_en) == mes,
            )
        ).one()
        nuevos_por_mes.append({"mes": mes, "nuevos": c})

    return {
        "por_sexo": por_sexo,
        "por_estado_civil": por_estado_civil,
        "nuevos_por_mes": nuevos_por_mes,
    }


@router.get("/sacramentos")
def reporte_sacramentos(
    año: Optional[int] = None,
    session: Session = Depends(get_session),
    _: Usuario = Depends(get_current_user),
):
    año = año or datetime.now().year
    por_tipo = []
    for tipo in TipoSacramento:
        c = session.exec(
            select(func.count()).select_from(Sacramento).where(
                Sacramento.tipo == tipo,
                extract("year", Sacramento.fecha) == año,
            )
        ).one()
        por_tipo.append({"tipo": tipo.value, "total": c})

    por_mes = []
    for mes in range(1, 13):
        c = session.exec(
            select(func.count()).select_from(Sacramento).where(
                extract("year", Sacramento.fecha) == año,
                extract("month", Sacramento.fecha) == mes,
            )
        ).one()
        por_mes.append({"mes": mes, "total": c})

    return {"año": año, "por_tipo": por_tipo, "por_mes": por_mes}


@router.get("/grupos")
def reporte_grupos(
    session: Session = Depends(get_session),
    _: Usuario = Depends(get_current_user),
):
    grupos = session.exec(select(Grupo).where(Grupo.activo == True)).all()
    result = []
    for g in grupos:
        miembros = session.exec(
            select(func.count()).select_from(GrupoMiembro).where(
                GrupoMiembro.grupo_id == g.id, GrupoMiembro.activo == True
            )
        ).one()
        sesiones_total = session.exec(
            select(func.count()).select_from(Sesion).where(Sesion.grupo_id == g.id)
        ).one()
        result.append({
            "id": g.id,
            "nombre": g.nombre,
            "tipo": g.tipo.value,
            "miembros": miembros,
            "sesiones": sesiones_total,
        })
    return result


@router.get("/finanzas")
def reporte_finanzas(
    año: Optional[int] = None,
    session: Session = Depends(get_session),
    _: Usuario = Depends(get_current_user),
):
    año = año or datetime.now().year
    meses = []
    for mes in range(1, 13):
        ing = session.exec(
            select(func.sum(Transaccion.monto)).where(
                Transaccion.tipo == TipoTransaccion.INGRESO,
                extract("year", Transaccion.fecha) == año,
                extract("month", Transaccion.fecha) == mes,
            )
        ).one() or 0
        eg = session.exec(
            select(func.sum(Transaccion.monto)).where(
                Transaccion.tipo == TipoTransaccion.EGRESO,
                extract("year", Transaccion.fecha) == año,
                extract("month", Transaccion.fecha) == mes,
            )
        ).one() or 0
        meses.append({"mes": mes, "ingresos": float(ing), "egresos": float(eg), "balance": float(ing - eg)})
    return {"año": año, "meses": meses}


@router.get("/asistencia")
def reporte_asistencia(
    grupo_id: Optional[int] = None,
    fecha_desde: Optional[date] = None,
    fecha_hasta: Optional[date] = None,
    session: Session = Depends(get_session),
    _: Usuario = Depends(get_current_user),
):
    stmt = select(Sesion)
    if grupo_id:
        stmt = stmt.where(Sesion.grupo_id == grupo_id)
    if fecha_desde:
        stmt = stmt.where(Sesion.fecha >= fecha_desde)
    if fecha_hasta:
        stmt = stmt.where(Sesion.fecha <= fecha_hasta)
    sesiones = session.exec(stmt.order_by(Sesion.fecha)).all()

    result = []
    for s in sesiones:
        total = session.exec(
            select(func.count()).select_from(Asistencia).where(Asistencia.sesion_id == s.id)
        ).one()
        presentes = session.exec(
            select(func.count()).select_from(Asistencia).where(
                Asistencia.sesion_id == s.id, Asistencia.estado == EstadoAsistencia.PRESENTE
            )
        ).one()
        result.append({
            "sesion_id": s.id,
            "fecha": str(s.fecha),
            "tema": s.tema,
            "total_registros": total,
            "presentes": presentes,
            "porcentaje": round(presentes / total * 100, 1) if total else 0,
        })
    return result


@router.get("/inventario")
def reporte_inventario(
    session: Session = Depends(get_session),
    _: Usuario = Depends(get_current_user),
):
    from app.models.finanza import Bien, CategoriaInventario, EstadoBien
    por_categoria = []
    for cat in CategoriaInventario:
        c = session.exec(
            select(func.count()).select_from(Bien).where(Bien.categoria == cat)
        ).one()
        v = session.exec(
            select(func.sum(Bien.valor_adquisicion)).where(Bien.categoria == cat)
        ).one() or 0
        por_categoria.append({"categoria": cat.value, "cantidad": c, "valor": float(v)})

    por_estado = []
    for estado in EstadoBien:
        c = session.exec(
            select(func.count()).select_from(Bien).where(Bien.estado == estado)
        ).one()
        por_estado.append({"estado": estado.value, "cantidad": c})

    return {"por_categoria": por_categoria, "por_estado": por_estado}
