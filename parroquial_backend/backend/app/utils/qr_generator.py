"""
Generador de códigos QR para feligreses
"""
import os
from datetime import datetime

QR_DIR = "generated_qr"
os.makedirs(QR_DIR, exist_ok=True)


def generar_qr_feligres(feligres) -> str:
    try:
        import qrcode
        from app.core.config import settings

        data = (
            f"PARROQUIA:{settings.PARROQUIA_NOMBRE}\n"
            f"FELIGRES:{feligres.nombre} {feligres.apellido}\n"
            f"CODIGO:{feligres.codigo or feligres.id}\n"
            f"GENERADO:{datetime.now().strftime('%Y-%m-%d')}"
        )
        qr = qrcode.QRCode(version=1, error_correction=qrcode.constants.ERROR_CORRECT_H, box_size=10, border=4)
        qr.add_data(data)
        qr.make(fit=True)
        img = qr.make_image(fill_color="black", back_color="white")

        filename = f"qr_{feligres.codigo or feligres.id}_{datetime.now().timestamp():.0f}.png"
        path = os.path.join(QR_DIR, filename)
        img.save(path)
        return path
    except ImportError:
        # Fallback: archivo de texto
        filename = f"qr_{feligres.id}.txt"
        path = os.path.join(QR_DIR, filename)
        with open(path, "w") as f:
            f.write(f"QR para {feligres.nombre} {feligres.apellido} ({feligres.codigo})")
        return path
