import qrcode
import io
import base64
import uuid
from datetime import date, datetime
from fastapi import APIRouter, Depends, HTTPException, Response
from fastapi.responses import StreamingResponse
from sqlmodel import Session, select
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Image, Table, TableStyle
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT
from app.core.database import get_session
from app.core.security import get_current_user, require_roles
from app.core.config import settings
from app.models.models import Constancia, Feligres, Sacramento, Usuario
from app.schemas.schemas import ConstanciaRequest, ConstanciaRead

router = APIRouter(prefix="/constancias", tags=["Constancias"])

SACRAMENTO_LABELS = {
    "bautismo": "Bautismo",
    "primera_comunion": "Primera Comunión",
    "confirmacion": "Confirmación",
    "matrimonio": "Matrimonio",
    "orden_sacerdotal": "Orden Sacerdotal",
    "uncion_enfermos": "Unción de Enfermos",
}


def _generar_qr(texto: str) -> str:
    qr = qrcode.QRCode(version=1, box_size=4, border=2)
    qr.add_data(texto)
    qr.make(fit=True)
    img = qr.make_image(fill_color="black", back_color="white")
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return base64.b64encode(buf.getvalue()).decode()


def _generar_pdf_constancia(feligres: Feligres, constancia: Constancia, sacramento: Sacramento = None) -> bytes:
    buf = io.BytesIO()
    doc = SimpleDocTemplate(buf, pagesize=letter, topMargin=0.75*inch, bottomMargin=0.75*inch)
    styles = getSampleStyleSheet()

    title_style = ParagraphStyle("title", parent=styles["Title"], fontSize=18, spaceAfter=6, alignment=TA_CENTER)
    subtitle_style = ParagraphStyle("subtitle", parent=styles["Normal"], fontSize=12, spaceAfter=4, alignment=TA_CENTER)
    body_style = ParagraphStyle("body", parent=styles["Normal"], fontSize=11, spaceAfter=6, alignment=TA_LEFT)
    center_style = ParagraphStyle("center", parent=styles["Normal"], fontSize=11, alignment=TA_CENTER)

    story = []

    # Encabezado
    story.append(Paragraph(settings.PARISH_NAME.upper(), title_style))
    story.append(Paragraph(settings.PARISH_ADDRESS, subtitle_style))
    story.append(Paragraph(f"Tel: {settings.PARISH_PHONE}", subtitle_style))
    story.append(Spacer(1, 0.3*inch))

    # Título constancia
    tipo_label = SACRAMENTO_LABELS.get(constancia.tipo, constancia.tipo.upper())
    story.append(Paragraph(f"CONSTANCIA DE {tipo_label.upper()}", title_style))
    story.append(Paragraph(f"Folio: {constancia.folio}", center_style))
    story.append(Spacer(1, 0.2*inch))

    # Cuerpo
    nombre_completo = f"{feligres.nombre} {feligres.apellidos}"
    story.append(Paragraph(
        f"Se hace constar que <b>{nombre_completo}</b> ha recibido el Sacramento de <b>{tipo_label}</b>",
        body_style
    ))

    if sacramento:
        story.append(Paragraph(f"Fecha del sacramento: <b>{sacramento.fecha.strftime('%d de %B de %Y')}</b>", body_style))
        if sacramento.lugar:
            story.append(Paragraph(f"Lugar: <b>{sacramento.lugar}</b>", body_style))
        if sacramento.ministro:
            story.append(Paragraph(f"Ministro celebrante: <b>{sacramento.ministro}</b>", body_style))
        if sacramento.padrino:
            story.append(Paragraph(f"Padrino: <b>{sacramento.padrino}</b>", body_style))
        if sacramento.madrina:
            story.append(Paragraph(f"Madrina: <b>{sacramento.madrina}</b>", body_style))
        if sacramento.libro:
            story.append(Paragraph(f"Libro: {sacramento.libro} &nbsp; Folio: {sacramento.folio or 'N/A'}", body_style))

    story.append(Spacer(1, 0.3*inch))
    story.append(Paragraph(
        f"Se expide la presente constancia en {settings.PARISH_ADDRESS}, a los {date.today().strftime('%d días del mes de %B del año %Y')}.",
        body_style
    ))

    story.append(Spacer(1, 0.5*inch))

    # QR
    if constancia.qr_code:
        qr_bytes = base64.b64decode(constancia.qr_code)
        qr_img = Image(io.BytesIO(qr_bytes), width=1.2*inch, height=1.2*inch)
        story.append(qr_img)
        story.append(Paragraph("Escanea para verificar autenticidad", center_style))

    story.append(Spacer(1, 0.5*inch))

    # Firma
    story.append(Paragraph("_" * 40, center_style))
    story.append(Paragraph("Párroco", center_style))
    story.append(Paragraph(settings.PARISH_NAME, center_style))

    doc.build(story)
    return buf.getvalue()


@router.post("/", response_model=ConstanciaRead, status_code=201)
async def emitir_constancia(
    body: ConstanciaRequest,
    session: Session = Depends(get_session),
    current_user: Usuario = Depends(require_roles("admin", "parroco", "secretaria")),
):
    feligres = session.get(Feligres, body.feligres_id)
    if not feligres:
        raise HTTPException(status_code=404, detail="Feligrés no encontrado")

    folio = f"C{datetime.now().strftime('%Y%m%d%H%M%S')}-{uuid.uuid4().hex[:6].upper()}"
    qr_data = f"PARROQUIAL:{folio}:{body.feligres_id}:{body.tipo}"
    qr_b64 = _generar_qr(qr_data)

    constancia = Constancia(
        folio=folio,
        feligres_id=body.feligres_id,
        tipo=body.tipo,
        sacramento_id=body.sacramento_id,
        qr_code=qr_b64,
        emitida_por_id=current_user.id,
    )
    session.add(constancia)
    session.commit()
    session.refresh(constancia)
    return constancia


@router.get("/{constancia_id}/pdf")
async def descargar_pdf(
    constancia_id: int,
    session: Session = Depends(get_session),
    _=Depends(get_current_user),
):
    constancia = session.get(Constancia, constancia_id)
    if not constancia:
        raise HTTPException(status_code=404, detail="Constancia no encontrada")
    if not constancia.vigente:
        raise HTTPException(status_code=400, detail="Constancia inválida")

    feligres = session.get(Feligres, constancia.feligres_id)
    sacramento = session.get(Sacramento, constancia.sacramento_id) if constancia.sacramento_id else None

    pdf_bytes = _generar_pdf_constancia(feligres, constancia, sacramento)

    return StreamingResponse(
        io.BytesIO(pdf_bytes),
        media_type="application/pdf",
        headers={"Content-Disposition": f"attachment; filename=constancia_{constancia.folio}.pdf"},
    )


@router.get("/verificar/{folio}")
async def verificar_constancia(folio: str, session: Session = Depends(get_session)):
    constancia = session.exec(select(Constancia).where(Constancia.folio == folio)).first()
    if not constancia:
        return {"valida": False, "mensaje": "Constancia no encontrada"}
    feligres = session.get(Feligres, constancia.feligres_id)
    return {
        "valida": constancia.vigente,
        "folio": constancia.folio,
        "tipo": constancia.tipo,
        "feligres": f"{feligres.nombre} {feligres.apellidos}" if feligres else "Desconocido",
        "emitida_en": constancia.emitida_en.isoformat(),
    }


@router.delete("/{constancia_id}/invalidar")
async def invalidar_constancia(
    constancia_id: int,
    session: Session = Depends(get_session),
    _=Depends(require_roles("admin", "parroco")),
):
    constancia = session.get(Constancia, constancia_id)
    if not constancia:
        raise HTTPException(status_code=404, detail="Constancia no encontrada")
    constancia.vigente = False
    session.add(constancia)
    session.commit()
    return {"detail": "Constancia invalidada"}


@router.get("/feligres/{feligres_id}")
async def constancias_feligres(
    feligres_id: int,
    session: Session = Depends(get_session),
    _=Depends(get_current_user),
):
    constancias = session.exec(
        select(Constancia).where(Constancia.feligres_id == feligres_id)
        .order_by(Constancia.emitida_en.desc())
    ).all()
    return [ConstanciaRead.model_validate(c) for c in constancias]
