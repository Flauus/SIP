"""
Modelos: Feligrés · Sacramentos · Catecúmenos
"""
from sqlmodel import SQLModel, Field, Relationship
from typing import Optional, List, TYPE_CHECKING
from datetime import date, datetime, timezone
from enum import Enum

if TYPE_CHECKING:
    from app.models.grupo import GrupoMiembro
    from app.models.asistencia import Asistencia
    from app.models.finanza import Contribucion


class SexoEnum(str, Enum):
    M = "M"
    F = "F"


class EstadoCivilEnum(str, Enum):
    SOLTERO = "soltero"
    CASADO = "casado"
    VIUDO = "viudo"
    DIVORCIADO = "divorciado"
    UNION_LIBRE = "union_libre"


class EstadoCatecumeno(str, Enum):
    INSCRITO = "inscrito"
    EN_PROCESO = "en_proceso"
    COMPLETADO = "completado"
    SUSPENDIDO = "suspendido"


# ─── Feligrés ────────────────────────────────────────────────────────────────

class FeligresBase(SQLModel):
    nombre: str = Field(min_length=2, max_length=150, index=True)
    apellido: str = Field(min_length=2, max_length=150, index=True)
    fecha_nacimiento: Optional[date] = None
    sexo: Optional[SexoEnum] = None
    estado_civil: Optional[EstadoCivilEnum] = None
    direccion: Optional[str] = None
    telefono: Optional[str] = None
    email: Optional[str] = None
    foto_url: Optional[str] = None
    activo: bool = Field(default=True)
    notas: Optional[str] = None


class Feligres(FeligresBase, table=True):
    __tablename__ = "feligreses"

    id: Optional[int] = Field(default=None, primary_key=True)
    codigo: Optional[str] = Field(default=None, unique=True, index=True)
    creado_en: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

    sacramentos: List["Sacramento"] = Relationship(back_populates="feligres")
    membresías: List["GrupoMiembro"] = Relationship(back_populates="feligres")
    asistencias: List["Asistencia"] = Relationship(back_populates="feligres")
    contribuciones: List["Contribucion"] = Relationship(back_populates="feligres")


class FeligresCreate(FeligresBase):
    pass


class FeligresRead(FeligresBase):
    id: int
    codigo: Optional[str]
    creado_en: datetime


class FeligresUpdate(SQLModel):
    nombre: Optional[str] = None
    apellido: Optional[str] = None
    fecha_nacimiento: Optional[date] = None
    sexo: Optional[SexoEnum] = None
    estado_civil: Optional[EstadoCivilEnum] = None
    direccion: Optional[str] = None
    telefono: Optional[str] = None
    email: Optional[str] = None
    activo: Optional[bool] = None
    notas: Optional[str] = None


# ─── Sacramento ──────────────────────────────────────────────────────────────

class TipoSacramento(str, Enum):
    BAUTISMO = "bautismo"
    PRIMERA_COMUNION = "primera_comunion"
    CONFIRMACION = "confirmacion"
    MATRIMONIO = "matrimonio"
    ORDEN_SACERDOTAL = "orden_sacerdotal"
    UNCION = "uncion"


class SacramentoBase(SQLModel):
    tipo: TipoSacramento
    fecha: date
    ministro: Optional[str] = None
    padrino: Optional[str] = None
    madrina: Optional[str] = None
    lugar: Optional[str] = None
    libro: Optional[str] = None
    folio: Optional[str] = None
    partida: Optional[str] = None
    notas: Optional[str] = None


class Sacramento(SacramentoBase, table=True):
    __tablename__ = "sacramentos"

    id: Optional[int] = Field(default=None, primary_key=True)
    feligres_id: int = Field(foreign_key="feligreses.id", index=True)
    creado_en: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

    feligres: Optional[Feligres] = Relationship(back_populates="sacramentos")


class SacramentoCreate(SacramentoBase):
    feligres_id: int


class SacramentoRead(SacramentoBase):
    id: int
    feligres_id: int
    creado_en: datetime


class SacramentoUpdate(SQLModel):
    fecha: Optional[date] = None
    ministro: Optional[str] = None
    padrino: Optional[str] = None
    madrina: Optional[str] = None
    lugar: Optional[str] = None
    libro: Optional[str] = None
    folio: Optional[str] = None
    notas: Optional[str] = None


# ─── Catecúmeno ──────────────────────────────────────────────────────────────

class CatecumenoBase(SQLModel):
    feligres_id: int = Field(foreign_key="feligreses.id")
    nivel: str = Field(max_length=50)
    año: int
    estado: EstadoCatecumeno = Field(default=EstadoCatecumeno.INSCRITO)
    fecha_inicio: Optional[date] = None
    fecha_fin: Optional[date] = None
    notas: Optional[str] = None


class Catecumeno(CatecumenoBase, table=True):
    __tablename__ = "catecumenos"

    id: Optional[int] = Field(default=None, primary_key=True)
    creado_en: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

    feligres: Optional[Feligres] = Relationship()


class CatecumenoCreate(CatecumenoBase):
    pass


class CatecumenoRead(CatecumenoBase):
    id: int
    creado_en: datetime


class CatecumenoUpdate(SQLModel):
    nivel: Optional[str] = None
    estado: Optional[EstadoCatecumeno] = None
    fecha_fin: Optional[date] = None
    notas: Optional[str] = None
