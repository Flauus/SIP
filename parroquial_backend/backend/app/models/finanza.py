"""
Modelos: Finanzas · Inventario
"""
from sqlmodel import SQLModel, Field, Relationship
from typing import Optional, List, TYPE_CHECKING
from datetime import date, datetime, timezone
from decimal import Decimal
from enum import Enum

if TYPE_CHECKING:
    from app.models.feligres import Feligres


# ─── Finanzas ────────────────────────────────────────────────────────────────

class TipoTransaccion(str, Enum):
    INGRESO = "ingreso"
    EGRESO = "egreso"


class CategoriaFinanza(str, Enum):
    DIEZMO = "diezmo"
    OFRENDA = "ofrenda"
    DONACION = "donacion"
    COLECTA = "colecta"
    SERVICIO = "servicio"
    MANTENIMIENTO = "mantenimiento"
    SALARIO = "salario"
    LITURGIA = "liturgia"
    OTRO = "otro"


class TransaccionBase(SQLModel):
    tipo: TipoTransaccion
    categoria: CategoriaFinanza
    monto: float = Field(gt=0)
    descripcion: Optional[str] = None
    fecha: date
    referencia: Optional[str] = None
    comprobante_url: Optional[str] = None
    notas: Optional[str] = None


class Transaccion(TransaccionBase, table=True):
    __tablename__ = "transacciones"

    id: Optional[int] = Field(default=None, primary_key=True)
    creado_en: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    creado_por: Optional[int] = Field(default=None, foreign_key="usuarios.id")


class TransaccionCreate(TransaccionBase):
    pass


class TransaccionRead(TransaccionBase):
    id: int
    creado_en: datetime
    creado_por: Optional[int]


class TransaccionUpdate(SQLModel):
    descripcion: Optional[str] = None
    monto: Optional[float] = None
    notas: Optional[str] = None


class ContribucionBase(SQLModel):
    feligres_id: int = Field(foreign_key="feligreses.id")
    monto: float = Field(gt=0)
    concepto: str
    fecha: date
    notas: Optional[str] = None


class Contribucion(ContribucionBase, table=True):
    __tablename__ = "contribuciones"

    id: Optional[int] = Field(default=None, primary_key=True)
    creado_en: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

    feligres: Optional["Feligres"] = Relationship(back_populates="contribuciones")


class ContribucionCreate(ContribucionBase):
    pass


class ContribucionRead(ContribucionBase):
    id: int
    creado_en: datetime


# ─── Presupuesto ─────────────────────────────────────────────────────────────

class Presupuesto(SQLModel, table=True):
    __tablename__ = "presupuestos"

    id: Optional[int] = Field(default=None, primary_key=True)
    año: int
    mes: int = Field(ge=1, le=12)
    categoria: CategoriaFinanza
    monto_planificado: float
    notas: Optional[str] = None
    creado_en: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))


# ─── Inventario ──────────────────────────────────────────────────────────────

class CategoriaInventario(str, Enum):
    LITURGICO = "liturgico"
    MOBILIARIO = "mobiliario"
    ELECTRONICO = "electronico"
    VEHICULO = "vehiculo"
    INMUEBLE = "inmueble"
    OFICINA = "oficina"
    OTRO = "otro"


class EstadoBien(str, Enum):
    BUENO = "bueno"
    REGULAR = "regular"
    MALO = "malo"
    DADO_DE_BAJA = "dado_de_baja"


class BienBase(SQLModel):
    nombre: str = Field(min_length=2, max_length=150, index=True)
    categoria: CategoriaInventario
    descripcion: Optional[str] = None
    codigo: Optional[str] = Field(default=None, unique=True)
    ubicacion: Optional[str] = None
    estado: EstadoBien = Field(default=EstadoBien.BUENO)
    valor_adquisicion: Optional[float] = None
    fecha_adquisicion: Optional[date] = None
    proveedor: Optional[str] = None
    numero_serie: Optional[str] = None
    foto_url: Optional[str] = None
    notas: Optional[str] = None


class Bien(BienBase, table=True):
    __tablename__ = "bienes"

    id: Optional[int] = Field(default=None, primary_key=True)
    creado_en: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    actualizado_en: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))


class BienCreate(BienBase):
    pass


class BienRead(BienBase):
    id: int
    creado_en: datetime


class BienUpdate(SQLModel):
    nombre: Optional[str] = None
    descripcion: Optional[str] = None
    ubicacion: Optional[str] = None
    estado: Optional[EstadoBien] = None
    valor_adquisicion: Optional[float] = None
    notas: Optional[str] = None
