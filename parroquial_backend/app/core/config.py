from pydantic_settings import BaseSettings
from typing import Optional


class Settings(BaseSettings):
    APP_NAME: str = "Sistema Parroquial v5.0"
    APP_VERSION: str = "5.0.0"
    DEBUG: bool = False

    # JWT
    SECRET_KEY: str = "parroquial-super-secret-key-change-in-production-2024"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60
    REFRESH_TOKEN_EXPIRE_DAYS: int = 7

    # Database
    DATABASE_TYPE: str = "sqlite"  # "sqlite" o "mysql"
    SQLITE_URL: str = "sqlite:///./parroquial.db"
    MYSQL_HOST: str = "localhost"
    MYSQL_PORT: int = 3306
    MYSQL_USER: str = "parroquial"
    MYSQL_PASSWORD: str = "parroquial123"
    MYSQL_DB: str = "parroquial_db"

    # PDF / QR
    PARISH_NAME: str = "Parroquia San Juan Bautista"
    PARISH_ADDRESS: str = "Oaxaca, México"
    PARISH_PHONE: str = "(951) 000-0000"

    class Config:
        env_file = ".env"
        extra = "ignore"


settings = Settings()


def get_database_url() -> str:
    if settings.DATABASE_TYPE == "mysql":
        return (
            f"mysql+pymysql://{settings.MYSQL_USER}:{settings.MYSQL_PASSWORD}"
            f"@{settings.MYSQL_HOST}:{settings.MYSQL_PORT}/{settings.MYSQL_DB}"
        )
    return settings.SQLITE_URL
