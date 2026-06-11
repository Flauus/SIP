from pydantic import BaseModel, EmailStr, field_validator
from typing import Optional, List
from datetime import datetime, date
from app.models.models import (
    RolEnum, SacramentoEnum, EstadoCivilEnum,
    TipoGrupoEnum, TipoMovimientoEnum, EstadoInventarioEnum
)


# ─── AUTH ─────────────────────────────────────────────────────────────────────

class TokenResponse(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    rol: str
    nombre: str


class RefreshRequest(BaseModel):
    refresh_token: str


class ChangePasswordRequest(BaseModel):
    password_actual: str
    password_nuevo: str


# ─── USUARIO ─────────────────────────────────────────────────────────────────

class UsuarioCreate(BaseModel):
    nombre: str
    apellidos: str
    email: EmailStr
    password: str
    rol: RolEnum = RolEnum.feligres


class UsuarioUpdate(BaseModel):
    nombre: Optional[str] = None
    apellidos: Optional[str] = None
    email: Optional[EmailStr] = None
    rol: Optional[RolEnum] = None
    activo: Optional[bool] = None


class UsuarioRead(BaseModel):
    id: int
    nombre: str
    apellidos: str
    email: str
    rol: RolEnum
    activo: bool
    creado_en: datetime
    ultimo_acceso: Optional[datetime] = None

    class Config:
        from_attributes = True


# ─── FELIGRÉS ─────────────────────────────────────────────────────────────────

class FeligresCreate(BaseModel):
    nombre: str
    apellidos: str
    fecha_nacimiento: Optional[date] = None
    lugar_nacimiento: Optional[str] = None
    estado_civil: Optional[EstadoCivilEnum] = None
    telefono: Optional[str] = None
    email: Optional[str] = None
    direccion: Optional[str] = None
    colonia: Optional[str] = None
    notas: Optional[str] = None


class FeligresUpdate(BaseModel):
    nombre: Optional[str] = None
    apellidos: Optional[str] = None
    fecha_nacimiento: Optional[date] = None
    lugar_nacimiento: Optional[str] = None
    estado_civil: Optional[EstadoCivilEnum] = None
    telefono: Optional[str] = None
    email: Optional[str] = None
    direccion: Optional[str] = None
    colonia: Optional[str] = None
    notas: Optional[str] = None
    activo: Optional[bool] = None


class FeligresRead(BaseModel):
    id: int
    nombre: str
    apellidos: str
    fecha_nacimiento: Optional[date] = None
    lugar_nacimiento: Optional[str] = None
    estado_civil: Optional[EstadoCivilEnum] = None
    telefono: Optional[str] = None
    email: Optional[str] = None
    direccion: Optional[str] = None
    colonia: Optional[str] = None
    activo: bool
    creado_en: datetime

    class Config:
        from_attributes = True


# ─── SACRAMENTO ───────────────────────────────────────────────────────────────

class SacramentoCreate(BaseModel):
    feligres_id: int
    tipo: SacramentoEnum
    fecha: date
    lugar: Optional[str] = None
    ministro: Optional[str] = None
    padrino: Optional[str] = None
    madrina: Optional[str] = None
    libro: Optional[str] = None
    folio: Optional[str] = None
    acta_numero: Optional[str] = None
    notas: Optional[str] = None


class SacramentoRead(BaseModel):
    id: int
    feligres_id: int
    tipo: SacramentoEnum
    fecha: date
    lugar: Optional[str] = None
    ministro: Optional[str] = None
    padrino: Optional[str] = None
    madrina: Optional[str] = None
    libro: Optional[str] = None
    folio: Optional[str] = None
    acta_numero: Optional[str] = None
    notas: Optional[str] = None
    creado_en: datetime

    class Config:
        from_attributes = True


class CatecumenoCreate(BaseModel):
    feligres_id: int
    sacramento_tipo: SacramentoEnum
    grupo_id: Optional[int] = None
    nivel: int = 1
    anio: int
    estado: str = "activo"
    notas: Optional[str] = None


class CatecumenoRead(BaseModel):
    id: int
    feligres_id: int
    sacramento_tipo: SacramentoEnum
    grupo_id: Optional[int] = None
    nivel: int
    anio: int
    estado: str
    notas: Optional[str] = None
    creado_en: datetime

    class Config:
        from_attributes = True


# ─── GRUPOS ───────────────────────────────────────────────────────────────────

class GrupoCreate(BaseModel):
    nombre: str
    tipo: TipoGrupoEnum = TipoGrupoEnum.parroquial
    descripcion: Optional[str] = None
    lider_nombre: Optional[str] = None
    dia_reunion: Optional[str] = None
    hora_reunion: Optional[str] = None
    lugar_reunion: Optional[str] = None


class GrupoUpdate(BaseModel):
    nombre: Optional[str] = None
    tipo: Optional[TipoGrupoEnum] = None
    descripcion: Optional[str] = None
    lider_nombre: Optional[str] = None
    dia_reunion: Optional[str] = None
    hora_reunion: Optional[str] = None
    lugar_reunion: Optional[str] = None
    activo: Optional[bool] = None


class GrupoRead(BaseModel):
    id: int
    nombre: str
    tipo: TipoGrupoEnum
    descripcion: Optional[str] = None
    lider_nombre: Optional[str] = None
    dia_reunion: Optional[str] = None
    hora_reunion: Optional[str] = None
    lugar_reunion: Optional[str] = None
    activo: bool
    creado_en: datetime

    class Config:
        from_attributes = True


class MiembroGrupoCreate(BaseModel):
    grupo_id: int
    feligres_id: int
    rol_en_grupo: str = "miembro"


class SesionGrupoCreate(BaseModel):
    grupo_id: int
    fecha: date
    tema: Optional[str] = None
    observaciones: Optional[str] = None


class SesionGrupoRead(BaseModel):
    id: int
    grupo_id: int
    fecha: date
    tema: Optional[str] = None
    observaciones: Optional[str] = None
    creado_en: datetime

    class Config:
        from_attributes = True


# ─── ASISTENCIA ───────────────────────────────────────────────────────────────

class AsistenciaCreate(BaseModel):
    sesion_id: int
    feligres_id: int
    presente: bool = True
    justificada: bool = False
    nota: Optional[str] = None


class AsistenciaBulkCreate(BaseModel):
    sesion_id: int
    registros: List[AsistenciaCreate]


class AsistenciaRead(BaseModel):
    id: int
    sesion_id: int
    feligres_id: int
    presente: bool
    justificada: bool
    nota: Optional[str] = None
    registrado_en: datetime

    class Config:
        from_attributes = True


# ─── FINANZAS ─────────────────────────────────────────────────────────────────

class CategoriaFinancieraCreate(BaseModel):
    nombre: str
    tipo: TipoMovimientoEnum
    descripcion: Optional[str] = None


class MovimientoCreate(BaseModel):
    categoria_id: Optional[int] = None
    tipo: TipoMovimientoEnum
    concepto: str
    monto: float
    fecha: date
    comprobante: Optional[str] = None
    notas: Optional[str] = None

    @field_validator("monto")
    @classmethod
    def monto_positivo(cls, v):
        if v <= 0:
            raise ValueError("El monto debe ser mayor a 0")
        return v


class MovimientoRead(BaseModel):
    id: int
    categoria_id: Optional[int] = None
    tipo: TipoMovimientoEnum
    concepto: str
    monto: float
    fecha: date
    comprobante: Optional[str] = None
    notas: Optional[str] = None
    creado_en: datetime

    class Config:
        from_attributes = True


class ResumenFinanciero(BaseModel):
    total_ingresos: float
    total_egresos: float
    saldo: float
    periodo: str


# ─── INVENTARIO ───────────────────────────────────────────────────────────────

class CategoriaInventarioCreate(BaseModel):
    nombre: str
    descripcion: Optional[str] = None


class ItemInventarioCreate(BaseModel):
    categoria_id: Optional[int] = None
    nombre: str
    descripcion: Optional[str] = None
    cantidad: int = 1
    unidad: Optional[str] = None
    estado: EstadoInventarioEnum = EstadoInventarioEnum.bueno
    ubicacion: Optional[str] = None
    valor_estimado: Optional[float] = None
    fecha_adquisicion: Optional[date] = None
    notas: Optional[str] = None


class ItemInventarioUpdate(BaseModel):
    nombre: Optional[str] = None
    descripcion: Optional[str] = None
    cantidad: Optional[int] = None
    unidad: Optional[str] = None
    estado: Optional[EstadoInventarioEnum] = None
    ubicacion: Optional[str] = None
    valor_estimado: Optional[float] = None
    notas: Optional[str] = None


class ItemInventarioRead(BaseModel):
    id: int
    categoria_id: Optional[int] = None
    nombre: str
    descripcion: Optional[str] = None
    cantidad: int
    unidad: Optional[str] = None
    estado: EstadoInventarioEnum
    ubicacion: Optional[str] = None
    valor_estimado: Optional[float] = None
    fecha_adquisicion: Optional[date] = None
    creado_en: datetime

    class Config:
        from_attributes = True


# ─── ACTAS ────────────────────────────────────────────────────────────────────

class ActaCreate(BaseModel):
    numero: str
    tipo: str
    titulo: str
    fecha: date
    lugar: Optional[str] = None
    contenido: str
    participantes: Optional[str] = None
    acuerdos: Optional[str] = None


class ActaUpdate(BaseModel):
    titulo: Optional[str] = None
    fecha: Optional[date] = None
    lugar: Optional[str] = None
    contenido: Optional[str] = None
    participantes: Optional[str] = None
    acuerdos: Optional[str] = None
    firmada: Optional[bool] = None


class ActaRead(BaseModel):
    id: int
    numero: str
    tipo: str
    titulo: str
    fecha: date
    lugar: Optional[str] = None
    contenido: str
    participantes: Optional[str] = None
    acuerdos: Optional[str] = None
    firmada: bool
    creado_en: datetime

    class Config:
        from_attributes = True


# ─── CONSTANCIAS ──────────────────────────────────────────────────────────────

class ConstanciaRequest(BaseModel):
    feligres_id: int
    tipo: str
    sacramento_id: Optional[int] = None


class ConstanciaRead(BaseModel):
    id: int
    folio: str
    feligres_id: int
    tipo: str
    sacramento_id: Optional[int] = None
    qr_code: Optional[str] = None
    emitida_en: datetime
    vigente: bool

    class Config:
        from_attributes = True


# ─── REPORTES ────────────────────────────────────────────────────────────────

class KPIDashboard(BaseModel):
    total_feligreses: int
    feligreses_activos: int
    total_sacramentos: int
    total_grupos: int
    miembros_grupos: int
    total_ingresos_mes: float
    total_egresos_mes: float
    saldo_mes: float
    catecumenos_activos: int
    items_inventario: int


class ReporteSacramentos(BaseModel):
    tipo: str
    cantidad: int
    porcentaje: float


class ReporteFinanciero(BaseModel):
    mes: str
    ingresos: float
    egresos: float
    saldo: float


# ─── SYNC ────────────────────────────────────────────────────────────────────

class SyncStatus(BaseModel):
    pendientes: int
    sincronizados: int
    errores: int
    ultimo_sync: Optional[datetime] = None


class PaginatedResponse(BaseModel):
    items: list
    total: int
    page: int
    size: int
    pages: int
