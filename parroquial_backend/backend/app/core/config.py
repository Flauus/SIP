"""
Sistema Parroquial v5.0 — Configuración central
"""
from pydantic_settings import BaseSettings
from pydantic import field_validator
from typing import Optional
import os


class Settings(BaseSettings):
    # App
    APP_NAME: str = "Sistema Parroquial"
    APP_VERSION: str = "5.0.0"
    DEBUG: bool = False
    SECRET_KEY: str = "cambia_esto_en_produccion_usa_openssl_rand_hex_32"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60
    REFRESH_TOKEN_EXPIRE_DAYS: int = 7

    # Base de datos
    DB_TYPE: str = "sqlite"          # "sqlite" | "mysql"
    SQLITE_URL: str = "sqlite:///./parroquial.db"
    MYSQL_HOST: str = "localhost"
    MYSQL_PORT: int = 3306
    MYSQL_USER: str = "parroquial"
    MYSQL_PASSWORD: str = "parroquial_pass"
    MYSQL_DB: str = "parroquial"

    # Archivos
    UPLOAD_DIR: str = "uploads"
    MAX_UPLOAD_MB: int = 10

    # Parroquia
    PARROQUIA_NOMBRE: str = "Parroquia San Juan"
    PARROQUIA_DIRECCION: str = ""
    PARROQUIA_TELEFONO: str = ""
    PARROQUIA_EMAIL: str = ""

    class Config:
        env_file = ".env"
        case_sensitive = True

    @property
    def DATABASE_URL(self) -> str:
        if self.DB_TYPE == "mysql":
            return (
                f"mysql+pymysql://{self.MYSQL_USER}:{self.MYSQL_PASSWORD}"
                f"@{self.MYSQL_HOST}:{self.MYSQL_PORT}/{self.MYSQL_DB}"
            )
        return self.SQLITE_URL


settings = Settings()
