"""
Modelos: Grupos parroquiales · Catequesis · Asistencia
"""
from sqlmodel import SQLModel, Field, Relationship
from typing import Optional, List, TYPE_CHECKING
from datetime import date, datetime, timezone
from enum import Enum

if TYPE_CHECKING:
    from app.models.feligres import Feligres


class TipoGrupo(str, Enum):
    PARROQUIAL = "parroquial"
    CATEQUESIS = "catequesis"
    MOVIMIENTO = "movimiento"
    CORO = "coro"
    ACOLITADO = "acolitado"
    OTRO = "otro"


# ─── Grupo ───────────────────────────────────────────────────────────────────

class GrupoBase(SQLModel):
    nombre: str = Field(min_length=2, max_length=100, index=True)
    tipo: TipoGrupo = Field(default=TipoGrupo.PARROQUIAL)
    descripcion: Optional[str] = None
    responsable: Optional[str] = None
    dia_reunion: Optional[str] = None
    hora_reunion: Optional[str] = None
    lugar: Optional[str] = None
    activo: bool = Field(default=True)


class Grupo(GrupoBase, table=True):
    __tablename__ = "grupos"

    id: Optional[int] = Field(default=None, primary_key=True)
    creado_en: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

    miembros: List["GrupoMiembro"] = Relationship(back_populates="grupo")
    sesiones: List["Sesion"] = Relationship(back_populates="grupo")


class GrupoCreate(GrupoBase):
    pass


class GrupoRead(GrupoBase):
    id: int
    creado_en: datetime
    total_miembros: int = 0


class GrupoUpdate(SQLModel):
    nombre: Optional[str] = None
    descripcion: Optional[str] = None
    responsable: Optional[str] = None
    dia_reunion: Optional[str] = None
    hora_reunion: Optional[str] = None
    lugar: Optional[str] = None
    activo: Optional[bool] = None


# ─── GrupoMiembro ────────────────────────────────────────────────────────────

class GrupoMiembro(SQLModel, table=True):
    __tablename__ = "grupo_miembros"

    id: Optional[int] = Field(default=None, primary_key=True)
    grupo_id: int = Field(foreign_key="grupos.id", index=True)
    feligres_id: int = Field(foreign_key="feligreses.id", index=True)
    fecha_ingreso: date = Field(default_factory=date.today)
    activo: bool = Field(default=True)
    rol_en_grupo: Optional[str] = None

    grupo: Optional[Grupo] = Relationship(back_populates="miembros")
    feligres: Optional["Feligres"] = Relationship(back_populates="membresías")


# ─── Sesión ──────────────────────────────────────────────────────────────────

class SesionBase(SQLModel):
    grupo_id: int = Field(foreign_key="grupos.id")
    fecha: date
    tema: Optional[str] = None
    descripcion: Optional[str] = None
    duracion_min: Optional[int] = None


class Sesion(SesionBase, table=True):
    __tablename__ = "sesiones"

    id: Optional[int] = Field(default=None, primary_key=True)
    creado_en: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

    grupo: Optional[Grupo] = Relationship(back_populates="sesiones")
    asistencias: List["Asistencia"] = Relationship(back_populates="sesion")


class SesionCreate(SesionBase):
    pass


class SesionRead(SesionBase):
    id: int
    creado_en: datetime
    presentes: int = 0


class SesionUpdate(SQLModel):
    tema: Optional[str] = None
    descripcion: Optional[str] = None
    duracion_min: Optional[int] = None


# ─── Asistencia ──────────────────────────────────────────────────────────────

class EstadoAsistencia(str, Enum):
    PRESENTE = "presente"
    AUSENTE = "ausente"
    JUSTIFICADO = "justificado"
    TARDANZA = "tardanza"


class AsistenciaBase(SQLModel):
    sesion_id: int = Field(foreign_key="sesiones.id")
    feligres_id: int = Field(foreign_key="feligreses.id")
    estado: EstadoAsistencia = Field(default=EstadoAsistencia.PRESENTE)
    notas: Optional[str] = None


class Asistencia(AsistenciaBase, table=True):
    __tablename__ = "asistencias"

    id: Optional[int] = Field(default=None, primary_key=True)
    registrado_en: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

    sesion: Optional[Sesion] = Relationship(back_populates="asistencias")
    feligres: Optional["Feligres"] = Relationship(back_populates="asistencias")


class AsistenciaCreate(AsistenciaBase):
    pass


class AsistenciaRead(AsistenciaBase):
    id: int
    registrado_en: datetime


class AsistenciaBulk(SQLModel):
    sesion_id: int
    registros: List[AsistenciaCreate]
