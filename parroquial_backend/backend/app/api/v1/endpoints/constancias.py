"""
Constancias: generación PDF + QR para sacramentos
"""
from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import FileResponse
from sqlmodel import Session, select
from datetime import date
import os

from app.core.database import get_session
from app.core.security import get_current_user, require_admin_secretaria
from app.models.feligres import Feligres, Sacramento, TipoSacramento
from app.models.usuario import Usuario

router = APIRouter(prefix="/constancias", tags=["Constancias"])


@router.get("/bautismo/{feligres_id}")
def constancia_bautismo(
    feligres_id: int,
    session: Session = Depends(get_session),
    _: Usuario = Depends(get_current_user),
):
    return _generar_constancia(feligres_id, TipoSacramento.BAUTISMO, session)


@router.get("/comunion/{feligres_id}")
def constancia_comunion(
    feligres_id: int,
    session: Session = Depends(get_session),
    _: Usuario = Depends(get_current_user),
):
    return _generar_constancia(feligres_id, TipoSacramento.PRIMERA_COMUNION, session)


@router.get("/confirmacion/{feligres_id}")
def constancia_confirmacion(
    feligres_id: int,
    session: Session = Depends(get_session),
    _: Usuario = Depends(get_current_user),
):
    return _generar_constancia(feligres_id, TipoSacramento.CONFIRMACION, session)


@router.get("/matrimonio/{feligres_id}")
def constancia_matrimonio(
    feligres_id: int,
    session: Session = Depends(get_session),
    _: Usuario = Depends(get_current_user),
):
    return _generar_constancia(feligres_id, TipoSacramento.MATRIMONIO, session)


@router.get("/membresia/{feligres_id}")
def constancia_membresia(
    feligres_id: int,
    session: Session = Depends(get_session),
    _: Usuario = Depends(get_current_user),
):
    f = session.get(Feligres, feligres_id)
    if not f:
        raise HTTPException(404, "Feligrés no encontrado")
    from app.utils.pdf_generator import generar_constancia_membresia
    pdf_path = generar_constancia_membresia(f)
    return FileResponse(
        pdf_path,
        media_type="application/pdf",
        filename=f"membresia_{f.codigo}.pdf",
    )


@router.get("/qr/{feligres_id}")
def generar_qr(
    feligres_id: int,
    session: Session = Depends(get_session),
    _: Usuario = Depends(get_current_user),
):
    f = session.get(Feligres, feligres_id)
    if not f:
        raise HTTPException(404, "Feligrés no encontrado")
    from app.utils.qr_generator import generar_qr_feligres
    qr_path = generar_qr_feligres(f)
    return FileResponse(qr_path, media_type="image/png", filename=f"qr_{f.codigo}.png")


def _generar_constancia(feligres_id: int, tipo: TipoSacramento, session: Session):
    f = session.get(Feligres, feligres_id)
    if not f:
        raise HTTPException(404, "Feligrés no encontrado")
    sacramento = session.exec(
        select(Sacramento).where(
            Sacramento.feligres_id == feligres_id,
            Sacramento.tipo == tipo,
        )
    ).first()
    if not sacramento:
        raise HTTPException(404, f"Sacramento {tipo.value} no registrado para este feligrés")
    from app.utils.pdf_generator import generar_constancia_sacramento
    pdf_path = generar_constancia_sacramento(f, sacramento)
    return FileResponse(
        pdf_path,
        media_type="application/pdf",
        filename=f"constancia_{tipo.value}_{f.codigo}.pdf",
    )
