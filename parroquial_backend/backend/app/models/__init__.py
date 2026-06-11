"""
Registro de todos los modelos — importar aquí para que SQLModel los detecte
"""
from app.models.usuario import Usuario, RolEnum
from app.models.feligres import Feligres, Sacramento, Catecumeno
from app.models.grupo import Grupo, GrupoMiembro, Sesion, Asistencia
from app.models.finanza import Transaccion, Contribucion, Presupuesto, Bien
from app.models.acta import Acta

__all__ = [
    "Usuario", "RolEnum",
    "Feligres", "Sacramento", "Catecumeno",
    "Grupo", "GrupoMiembro", "Sesion", "Asistencia",
    "Transaccion", "Contribucion", "Presupuesto", "Bien",
    "Acta",
]
