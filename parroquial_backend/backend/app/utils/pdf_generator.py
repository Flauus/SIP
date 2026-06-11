"""
Generador de PDF: constancias sacramentales y actas
"""
import os
from datetime import datetime

try:
    from reportlab.lib.pagesizes import letter
    from reportlab.lib import colors
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    from reportlab.lib.units import cm
    from reportlab.platypus import (
        SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, HRFlowable
    )
    from reportlab.lib.enums import TA_CENTER, TA_LEFT
    REPORTLAB = True
except ImportError:
    REPORTLAB = False

PDF_DIR = "generated_pdfs"
os.makedirs(PDF_DIR, exist_ok=True)


def _doc_base(filename: str):
    path = os.path.join(PDF_DIR, filename)
    doc = SimpleDocTemplate(
        path,
        pagesize=letter,
        rightMargin=2 * cm, leftMargin=2 * cm,
        topMargin=2 * cm, bottomMargin=2 * cm,
    )
    return doc, path


def generar_constancia_sacramento(feligres, sacramento) -> str:
    if not REPORTLAB:
        return _fallback_txt(f"constancia_{sacramento.tipo.value}_{feligres.id}.txt", feligres, sacramento)

    from app.core.config import settings
    doc, path = _doc_base(f"constancia_{sacramento.tipo.value}_{feligres.id}_{datetime.now().timestamp():.0f}.pdf")
    styles = getSampleStyleSheet()
    titulo_style = ParagraphStyle("Titulo", parent=styles["Heading1"], alignment=TA_CENTER, fontSize=18)
    sub_style = ParagraphStyle("Sub", parent=styles["Normal"], alignment=TA_CENTER, fontSize=12)
    body_style = ParagraphStyle("Body", parent=styles["Normal"], fontSize=11, leading=18)

    content = [
        Paragraph(settings.PARROQUIA_NOMBRE, titulo_style),
        Spacer(1, 0.3 * cm),
        HRFlowable(width="100%", thickness=1, color=colors.darkblue),
        Spacer(1, 0.5 * cm),
        Paragraph(f"CONSTANCIA DE {sacramento.tipo.value.upper().replace('_', ' ')}", sub_style),
        Spacer(1, 1 * cm),
        Paragraph(f"Se hace constar que <b>{feligres.nombre} {feligres.apellido}</b> "
                  f"(C&oacute;digo: {feligres.codigo or 'N/A'}) recibió el sacramento de "
                  f"<b>{sacramento.tipo.value.replace('_', ' ').title()}</b> "
                  f"el d&iacute;a <b>{sacramento.fecha}</b>"
                  + (f" en <b>{sacramento.lugar}</b>" if sacramento.lugar else "") + ".",
                  body_style),
        Spacer(1, 0.5 * cm),
    ]

    data = [
        ["Ministro", sacramento.ministro or "—"],
        ["Padrino", sacramento.padrino or "—"],
        ["Madrina", sacramento.madrina or "—"],
        ["Libro", sacramento.libro or "—"],
        ["Folio", sacramento.folio or "—"],
    ]
    t = Table(data, colWidths=[4 * cm, 10 * cm])
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (0, -1), colors.lightgrey),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
        ("FONTNAME", (0, 0), (0, -1), "Helvetica-Bold"),
        ("FONTSIZE", (0, 0), (-1, -1), 10),
    ]))
    content.append(t)
    content.append(Spacer(1, 2 * cm))
    content.append(Paragraph(f"Expedida el {datetime.now().strftime('%d/%m/%Y')}", sub_style))
    content.append(Spacer(1, 1.5 * cm))
    content.append(HRFlowable(width="50%", thickness=1, color=colors.black))
    content.append(Paragraph("Firma y Sello Parroquial", sub_style))

    doc.build(content)
    return path


def generar_constancia_membresia(feligres) -> str:
    if not REPORTLAB:
        return _fallback_txt(f"membresia_{feligres.id}.txt", feligres)

    from app.core.config import settings
    doc, path = _doc_base(f"membresia_{feligres.id}_{datetime.now().timestamp():.0f}.pdf")
    styles = getSampleStyleSheet()
    titulo_style = ParagraphStyle("Titulo", parent=styles["Heading1"], alignment=TA_CENTER, fontSize=18)
    sub_style = ParagraphStyle("Sub", parent=styles["Normal"], alignment=TA_CENTER, fontSize=12)

    content = [
        Paragraph(settings.PARROQUIA_NOMBRE, titulo_style),
        Spacer(1, 0.5 * cm),
        Paragraph("CONSTANCIA DE MEMBRESÍA", sub_style),
        Spacer(1, 1 * cm),
        Paragraph(
            f"Se hace constar que <b>{feligres.nombre} {feligres.apellido}</b> "
            f"es feligrés activo de esta parroquia desde el {feligres.creado_en.strftime('%d/%m/%Y')}.",
            ParagraphStyle("Body", parent=styles["Normal"], fontSize=11, leading=18),
        ),
        Spacer(1, 2 * cm),
        Paragraph(f"Expedida el {datetime.now().strftime('%d/%m/%Y')}", sub_style),
    ]
    doc.build(content)
    return path


def generar_pdf_acta(acta) -> str:
    if not REPORTLAB:
        return _fallback_txt(f"acta_{acta.id}.txt", acta)

    from app.core.config import settings
    doc, path = _doc_base(f"acta_{acta.numero or acta.id}_{datetime.now().timestamp():.0f}.pdf")
    styles = getSampleStyleSheet()
    titulo_style = ParagraphStyle("Titulo", parent=styles["Heading1"], alignment=TA_CENTER, fontSize=16)

    content = [
        Paragraph(settings.PARROQUIA_NOMBRE, titulo_style),
        Spacer(1, 0.3 * cm),
        Paragraph(f"ACTA Nº {acta.numero}", ParagraphStyle("Sub", parent=styles["Normal"], alignment=TA_CENTER, fontSize=13)),
        Spacer(1, 0.5 * cm),
        Paragraph(f"<b>Título:</b> {acta.titulo}", styles["Normal"]),
        Paragraph(f"<b>Fecha:</b> {acta.fecha}", styles["Normal"]),
        Paragraph(f"<b>Lugar:</b> {acta.lugar or 'No especificado'}", styles["Normal"]),
        Spacer(1, 0.5 * cm),
        Paragraph("<b>Contenido:</b>", styles["Heading3"]),
        Paragraph(acta.contenido, styles["Normal"]),
        Spacer(1, 0.5 * cm),
    ]
    if acta.acuerdos:
        content += [
            Paragraph("<b>Acuerdos:</b>", styles["Heading3"]),
            Paragraph(acta.acuerdos, styles["Normal"]),
        ]
    doc.build(content)
    return path


def _fallback_txt(filename: str, *objects) -> str:
    """Fallback si ReportLab no está disponible."""
    path = os.path.join(PDF_DIR, filename)
    with open(path, "w") as f:
        for obj in objects:
            f.write(str(vars(obj) if hasattr(obj, "__dict__") else obj) + "\n")
    return path
