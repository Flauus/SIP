from sqlmodel import SQLModel, Field, Relationship
from typing import Optional, List
from datetime import datetime, date
from enum import Enum


# ─── ENUMS ───────────────────────────────────────────────────────────────────

class RolEnum(str, Enum):
    admin = "admin"
    parroco = "parroco"
    secretaria = "secretaria"
    catequista = "catequista"
    feligres = "feligres"


class SacramentoEnum(str, Enum):
    bautismo = "bautismo"
    primera_comunion = "primera_comunion"
    confirmacion = "confirmacion"
    matrimonio = "matrimonio"
    orden_sacerdotal = "orden_sacerdotal"
    uncion = "uncion_enfermos"


class EstadoCivilEnum(str, Enum):
    soltero = "soltero"
    casado = "casado"
    viudo = "viudo"
    divorciado = "divorciado"


class TipoGrupoEnum(str, Enum):
    parroquial = "parroquial"
    catequesis = "catequesis"
    juvenil = "juvenil"
    coro = "coro"
    otro = "otro"


class TipoMovimientoEnum(str, Enum):
    ingreso = "ingreso"
    egreso = "egreso"


class EstadoInventarioEnum(str, Enum):
    bueno = "bueno"
    regular = "regular"
    malo = "malo"
    baja = "baja"


# ─── USUARIO ─────────────────────────────────────────────────────────────────

class Usuario(SQLModel, table=True):
    __tablename__ = "usuarios"
    id: Optional[int] = Field(default=None, primary_key=True)
    nombre: str = Field(max_length=100)
    apellidos: str = Field(max_length=100)
    email: str = Field(unique=True, max_length=150)
    password_hash: str
    rol: RolEnum = Field(default=RolEnum.feligres)
    activo: bool = Field(default=True)
    creado_en: datetime = Field(default_factory=datetime.utcnow)
    ultimo_acceso: Optional[datetime] = None


# ─── FELIGRÉS ─────────────────────────────────────────────────────────────────

class Feligres(SQLModel, table=True):
    __tablename__ = "feligreses"
    id: Optional[int] = Field(default=None, primary_key=True)
    nombre: str = Field(max_length=100)
    apellidos: str = Field(max_length=100)
    fecha_nacimiento: Optional[date] = None
    lugar_nacimiento: Optional[str] = Field(default=None, max_length=200)
    estado_civil: Optional[EstadoCivilEnum] = None
    telefono: Optional[str] = Field(default=None, max_length=20)
    email: Optional[str] = Field(default=None, max_length=150)
    direccion: Optional[str] = Field(default=None, max_length=300)
    colonia: Optional[str] = Field(default=None, max_length=100)
    foto_url: Optional[str] = None
    notas: Optional[str] = None
    activo: bool = Field(default=True)
    creado_en: datetime = Field(default_factory=datetime.utcnow)
    actualizado_en: datetime = Field(default_factory=datetime.utcnow)

    sacramentos: List["Sacramento"] = Relationship(back_populates="feligres")
    membresias: List["MiembroGrupo"] = Relationship(back_populates="feligres")
    asistencias: List["Asistencia"] = Relationship(back_populates="feligres")


# ─── SACRAMENTOS ──────────────────────────────────────────────────────────────

class Sacramento(SQLModel, table=True):
    __tablename__ = "sacramentos"
    id: Optional[int] = Field(default=None, primary_key=True)
    feligres_id: int = Field(foreign_key="feligreses.id")
    tipo: SacramentoEnum
    fecha: date
    lugar: Optional[str] = Field(default=None, max_length=200)
    ministro: Optional[str] = Field(default=None, max_length=150)
    padrino: Optional[str] = Field(default=None, max_length=150)
    madrina: Optional[str] = Field(default=None, max_length=150)
    libro: Optional[str] = Field(default=None, max_length=50)
    folio: Optional[str] = Field(default=None, max_length=50)
    acta_numero: Optional[str] = Field(default=None, max_length=50)
    notas: Optional[str] = None
    creado_en: datetime = Field(default_factory=datetime.utcnow)

    feligres: Optional[Feligres] = Relationship(back_populates="sacramentos")


class Catecumeno(SQLModel, table=True):
    __tablename__ = "catecumenos"
    id: Optional[int] = Field(default=None, primary_key=True)
    feligres_id: int = Field(foreign_key="feligreses.id")
    sacramento_tipo: SacramentoEnum
    grupo_id: Optional[int] = Field(default=None, foreign_key="grupos.id")
    nivel: int = Field(default=1)
    anio: int
    estado: str = Field(default="activo", max_length=20)  # activo, completado, abandono
    notas: Optional[str] = None
    creado_en: datetime = Field(default_factory=datetime.utcnow)


# ─── GRUPOS ───────────────────────────────────────────────────────────────────

class Grupo(SQLModel, table=True):
    __tablename__ = "grupos"
    id: Optional[int] = Field(default=None, primary_key=True)
    nombre: str = Field(max_length=150)
    tipo: TipoGrupoEnum = Field(default=TipoGrupoEnum.parroquial)
    descripcion: Optional[str] = None
    lider_nombre: Optional[str] = Field(default=None, max_length=150)
    dia_reunion: Optional[str] = Field(default=None, max_length=50)
    hora_reunion: Optional[str] = Field(default=None, max_length=20)
    lugar_reunion: Optional[str] = Field(default=None, max_length=200)
    activo: bool = Field(default=True)
    creado_en: datetime = Field(default_factory=datetime.utcnow)

    miembros: List["MiembroGrupo"] = Relationship(back_populates="grupo")
    sesiones: List["SesionGrupo"] = Relationship(back_populates="grupo")


class MiembroGrupo(SQLModel, table=True):
    __tablename__ = "miembros_grupo"
    id: Optional[int] = Field(default=None, primary_key=True)
    grupo_id: int = Field(foreign_key="grupos.id")
    feligres_id: int = Field(foreign_key="feligreses.id")
    rol_en_grupo: Optional[str] = Field(default="miembro", max_length=50)
    fecha_ingreso: date = Field(default_factory=date.today)
    activo: bool = Field(default=True)

    grupo: Optional[Grupo] = Relationship(back_populates="miembros")
    feligres: Optional[Feligres] = Relationship(back_populates="membresias")


class SesionGrupo(SQLModel, table=True):
    __tablename__ = "sesiones_grupo"
    id: Optional[int] = Field(default=None, primary_key=True)
    grupo_id: int = Field(foreign_key="grupos.id")
    fecha: date
    tema: Optional[str] = Field(default=None, max_length=300)
    observaciones: Optional[str] = None
    creado_en: datetime = Field(default_factory=datetime.utcnow)

    grupo: Optional[Grupo] = Relationship(back_populates="sesiones")
    asistencias: List["Asistencia"] = Relationship(back_populates="sesion")


# ─── ASISTENCIA ───────────────────────────────────────────────────────────────

class Asistencia(SQLModel, table=True):
    __tablename__ = "asistencias"
    id: Optional[int] = Field(default=None, primary_key=True)
    sesion_id: int = Field(foreign_key="sesiones_grupo.id")
    feligres_id: int = Field(foreign_key="feligreses.id")
    presente: bool = Field(default=True)
    justificada: bool = Field(default=False)
    nota: Optional[str] = Field(default=None, max_length=200)
    registrado_en: datetime = Field(default_factory=datetime.utcnow)

    sesion: Optional[SesionGrupo] = Relationship(back_populates="asistencias")
    feligres: Optional[Feligres] = Relationship(back_populates="asistencias")


# ─── FINANZAS ─────────────────────────────────────────────────────────────────

class CategoriaFinanciera(SQLModel, table=True):
    __tablename__ = "categorias_financieras"
    id: Optional[int] = Field(default=None, primary_key=True)
    nombre: str = Field(max_length=100)
    tipo: TipoMovimientoEnum
    descripcion: Optional[str] = None

    movimientos: List["MovimientoFinanciero"] = Relationship(back_populates="categoria")


class MovimientoFinanciero(SQLModel, table=True):
    __tablename__ = "movimientos_financieros"
    id: Optional[int] = Field(default=None, primary_key=True)
    categoria_id: Optional[int] = Field(default=None, foreign_key="categorias_financieras.id")
    tipo: TipoMovimientoEnum
    concepto: str = Field(max_length=300)
    monto: float
    fecha: date
    comprobante: Optional[str] = Field(default=None, max_length=200)
    notas: Optional[str] = None
    registrado_por_id: Optional[int] = Field(default=None, foreign_key="usuarios.id")
    creado_en: datetime = Field(default_factory=datetime.utcnow)

    categoria: Optional[CategoriaFinanciera] = Relationship(back_populates="movimientos")


# ─── INVENTARIO ───────────────────────────────────────────────────────────────

class CategoriaInventario(SQLModel, table=True):
    __tablename__ = "categorias_inventario"
    id: Optional[int] = Field(default=None, primary_key=True)
    nombre: str = Field(max_length=100)
    descripcion: Optional[str] = None

    items: List["ItemInventario"] = Relationship(back_populates="categoria")


class ItemInventario(SQLModel, table=True):
    __tablename__ = "inventario"
    id: Optional[int] = Field(default=None, primary_key=True)
    categoria_id: Optional[int] = Field(default=None, foreign_key="categorias_inventario.id")
    nombre: str = Field(max_length=200)
    descripcion: Optional[str] = None
    cantidad: int = Field(default=1)
    unidad: Optional[str] = Field(default=None, max_length=30)
    estado: EstadoInventarioEnum = Field(default=EstadoInventarioEnum.bueno)
    ubicacion: Optional[str] = Field(default=None, max_length=150)
    valor_estimado: Optional[float] = None
    fecha_adquisicion: Optional[date] = None
    notas: Optional[str] = None
    creado_en: datetime = Field(default_factory=datetime.utcnow)
    actualizado_en: datetime = Field(default_factory=datetime.utcnow)

    categoria: Optional[CategoriaInventario] = Relationship(back_populates="items")


# ─── ACTAS ────────────────────────────────────────────────────────────────────

class Acta(SQLModel, table=True):
    __tablename__ = "actas"
    id: Optional[int] = Field(default=None, primary_key=True)
    numero: str = Field(max_length=50, unique=True)
    tipo: str = Field(max_length=100)  # reunion, asamblea, compromiso, etc.
    titulo: str = Field(max_length=300)
    fecha: date
    lugar: Optional[str] = Field(default=None, max_length=200)
    contenido: str  # texto completo del acta
    participantes: Optional[str] = None  # JSON o texto libre
    acuerdos: Optional[str] = None
    firmada: bool = Field(default=False)
    creado_por_id: Optional[int] = Field(default=None, foreign_key="usuarios.id")
    creado_en: datetime = Field(default_factory=datetime.utcnow)
    actualizado_en: datetime = Field(default_factory=datetime.utcnow)


# ─── CONSTANCIAS ──────────────────────────────────────────────────────────────

class Constancia(SQLModel, table=True):
    __tablename__ = "constancias"
    id: Optional[int] = Field(default=None, primary_key=True)
    folio: str = Field(max_length=50, unique=True)
    feligres_id: int = Field(foreign_key="feligreses.id")
    tipo: str = Field(max_length=100)  # bautismo, primera_comunion, etc.
    sacramento_id: Optional[int] = Field(default=None, foreign_key="sacramentos.id")
    qr_code: Optional[str] = None  # base64 del QR
    pdf_path: Optional[str] = None
    emitida_por_id: Optional[int] = Field(default=None, foreign_key="usuarios.id")
    emitida_en: datetime = Field(default_factory=datetime.utcnow)
    vigente: bool = Field(default=True)


# ─── SYNC LOG ─────────────────────────────────────────────────────────────────

class SyncLog(SQLModel, table=True):
    __tablename__ = "sync_logs"
    id: Optional[int] = Field(default=None, primary_key=True)
    tabla: str = Field(max_length=100)
    operacion: str = Field(max_length=20)  # INSERT, UPDATE, DELETE
    registro_id: int
    datos_json: Optional[str] = None
    sincronizado: bool = Field(default=False)
    intentos: int = Field(default=0)
    error_msg: Optional[str] = None
    creado_en: datetime = Field(default_factory=datetime.utcnow)
    sincronizado_en: Optional[datetime] = None
