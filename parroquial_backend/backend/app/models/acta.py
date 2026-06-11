"""
Modelo: Actas parroquiales
"""
from sqlmodel import SQLModel, Field, Relationship
from typing import Optional, TYPE_CHECKING
from datetime import date, datetime, timezone
from enum import Enum

if TYPE_CHECKING:
    from app.models.usuario import Usuario


class TipoActa(str, Enum):
    REUNION = "reunion"
    ASAMBLEA = "asamblea"
    CONSEJO = "consejo"
    COMPROMISO = "compromiso"
    OTRO = "otro"


class EstadoActa(str, Enum):
    BORRADOR = "borrador"
    FIRMADA = "firmada"
    ARCHIVADA = "archivada"


class ActaBase(SQLModel):
    titulo: str = Field(min_length=3, max_length=200)
    tipo: TipoActa = Field(default=TipoActa.REUNION)
    fecha: date
    lugar: Optional[str] = None
    participantes: Optional[str] = None   # JSON string o texto libre
    contenido: str
    acuerdos: Optional[str] = None
    estado: EstadoActa = Field(default=EstadoActa.BORRADOR)
    numero: Optional[str] = None


class Acta(ActaBase, table=True):
    __tablename__ = "actas"

    id: Optional[int] = Field(default=None, primary_key=True)
    autor_id: Optional[int] = Field(default=None, foreign_key="usuarios.id")
    pdf_url: Optional[str] = None
    creado_en: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    actualizado_en: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

    autor: Optional["Usuario"] = Relationship(back_populates="actas")


class ActaCreate(ActaBase):
    pass


class ActaRead(ActaBase):
    id: int
    autor_id: Optional[int]
    pdf_url: Optional[str]
    creado_en: datetime


class ActaUpdate(SQLModel):
    titulo: Optional[str] = None
    contenido: Optional[str] = None
    acuerdos: Optional[str] = None
    estado: Optional[EstadoActa] = None
    participantes: Optional[str] = None
