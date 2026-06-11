"""
Actas parroquiales: CRUD + PDF
"""
from fastapi import APIRouter, Depends, HTTPException, Query
from fastapi.responses import FileResponse
from sqlmodel import Session, select, func
from typing import Optional
from datetime import date, datetime, timezone
import os

from app.core.database import get_session
from app.core.security import get_current_user, require_admin_secretaria
from app.models.acta import Acta, ActaCreate, ActaRead, ActaUpdate, EstadoActa
from app.models.usuario import Usuario

router = APIRouter(prefix="/actas", tags=["Actas"])


@router.get("", response_model=list[ActaRead])
def listar(
    tipo: Optional[str] = None,
    estado: Optional[EstadoActa] = None,
    fecha_desde: Optional[date] = None,
    fecha_hasta: Optional[date] = None,
    skip: int = 0,
    limit: int = Query(default=20, le=100),
    session: Session = Depends(get_session),
    _: Usuario = Depends(get_current_user),
):
    stmt = select(Acta).order_by(Acta.fecha.desc())
    if tipo:
        stmt = stmt.where(Acta.tipo == tipo)
    if estado:
        stmt = stmt.where(Acta.estado == estado)
    if fecha_desde:
        stmt = stmt.where(Acta.fecha >= fecha_desde)
    if fecha_hasta:
        stmt = stmt.where(Acta.fecha <= fecha_hasta)
    return session.exec(stmt.offset(skip).limit(limit)).all()


@router.post("", response_model=ActaRead, status_code=201)
def crear(
    data: ActaCreate,
    session: Session = Depends(get_session),
    current_user: Usuario = Depends(require_admin_secretaria),
):
    # Generar número de acta
    count = session.exec(select(func.count()).select_from(Acta)).one()
    numero = f"ACTA-{datetime.now().year}-{count + 1:04d}"
    acta = Acta(**data.model_dump(), autor_id=current_user.id, numero=numero)
    session.add(acta)
    session.commit()
    session.refresh(acta)
    return acta


@router.get("/{aid}", response_model=ActaRead)
def obtener(
    aid: int,
    session: Session = Depends(get_session),
    _: Usuario = Depends(get_current_user),
):
    a = session.get(Acta, aid)
    if not a:
        raise HTTPException(404, "Acta no encontrada")
    return a


@router.put("/{aid}", response_model=ActaRead)
def actualizar(
    aid: int,
    data: ActaUpdate,
    session: Session = Depends(get_session),
    _: Usuario = Depends(require_admin_secretaria),
):
    a = session.get(Acta, aid)
    if not a:
        raise HTTPException(404, "Acta no encontrada")
    for f, v in data.model_dump(exclude_none=True).items():
        setattr(a, f, v)
    a.actualizado_en = datetime.now(timezone.utc)
    session.add(a)
    session.commit()
    session.refresh(a)
    return a


@router.delete("/{aid}", status_code=204)
def eliminar(
    aid: int,
    session: Session = Depends(get_session),
    _: Usuario = Depends(require_admin_secretaria),
):
    a = session.get(Acta, aid)
    if not a:
        raise HTTPException(404, "Acta no encontrada")
    session.delete(a)
    session.commit()


@router.post("/{aid}/firmar", response_model=ActaRead)
def firmar(
    aid: int,
    session: Session = Depends(get_session),
    _: Usuario = Depends(require_admin_secretaria),
):
    a = session.get(Acta, aid)
    if not a:
        raise HTTPException(404, "Acta no encontrada")
    a.estado = EstadoActa.FIRMADA
    a.actualizado_en = datetime.now(timezone.utc)
    session.add(a)
    session.commit()
    session.refresh(a)
    return a


@router.get("/{aid}/pdf")
def descargar_pdf(
    aid: int,
    session: Session = Depends(get_session),
    _: Usuario = Depends(get_current_user),
):
    """Genera y descarga el PDF del acta."""
    a = session.get(Acta, aid)
    if not a:
        raise HTTPException(404, "Acta no encontrada")
    from app.utils.pdf_generator import generar_pdf_acta
    pdf_path = generar_pdf_acta(a)
    return FileResponse(pdf_path, media_type="application/pdf", filename=f"acta_{a.numero}.pdf")
