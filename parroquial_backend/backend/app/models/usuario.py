"""
Modelo: Usuario · Rol · Auth
"""
from sqlmodel import SQLModel, Field, Relationship
from typing import Optional, List, TYPE_CHECKING
from datetime import datetime, timezone
from enum import Enum

if TYPE_CHECKING:
    from app.models.acta import Acta


class RolEnum(str, Enum):
    ADMIN = "admin"
    SECRETARIA = "secretaria"
    PARROCO = "parroco"
    CATEQUISTA = "catequista"
    LECTOR = "lector"


class UsuarioBase(SQLModel):
    nombre: str = Field(min_length=2, max_length=100)
    email: str = Field(unique=True, index=True)
    rol: RolEnum = Field(default=RolEnum.LECTOR)
    activo: bool = Field(default=True)


class Usuario(UsuarioBase, table=True):
    __tablename__ = "usuarios"

    id: Optional[int] = Field(default=None, primary_key=True)
    hashed_password: str
    creado_en: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    ultimo_login: Optional[datetime] = None

    actas: List["Acta"] = Relationship(back_populates="autor")


class UsuarioCreate(UsuarioBase):
    password: str = Field(min_length=8)


class UsuarioRead(UsuarioBase):
    id: int
    creado_en: datetime
    ultimo_login: Optional[datetime]


class UsuarioUpdate(SQLModel):
    nombre: Optional[str] = None
    email: Optional[str] = None
    rol: Optional[RolEnum] = None
    activo: Optional[bool] = None
    password: Optional[str] = None


class TokenResponse(SQLModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    user: UsuarioRead
