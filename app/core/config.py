"""Configuración de la aplicación leída desde variables de entorno (RNF-06)."""

from functools import lru_cache

from pydantic import SecretStr, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    # .env.example da valores de desarrollo; .env (si existe) los reemplaza; las variables
    # de entorno reales tienen prioridad sobre ambos archivos.
    model_config = SettingsConfigDict(
        env_file=(".env.example", ".env"), env_file_encoding="utf-8", extra="ignore"
    )

    # Base de datos
    postgres_user: str
    postgres_password: SecretStr
    postgres_db: str
    postgres_host: str = "localhost"
    postgres_port: int = 5432

    # Seguridad
    jwt_secret_key: SecretStr
    jwt_algorithm: str = "HS256"
    access_token_expire_minutes: int = 60

    # Rate limiting (formato slowapi, p. ej. "5/minute")
    rate_limit_auth: str = "5/minute"

    # Administrador inicial (lo crea la migración de seed)
    admin_nombre: str = "Administrador"
    admin_email: str
    admin_password: SecretStr

    @field_validator("jwt_secret_key")
    @classmethod
    def _clave_jwt_larga(cls, value: SecretStr) -> SecretStr:
        if len(value.get_secret_value()) < 32:
            raise ValueError("debe tener al menos 32 caracteres")
        return value

    @field_validator("admin_email", "admin_password")
    @classmethod
    def _no_vacio(cls, value: str | SecretStr) -> str | SecretStr:
        texto = value.get_secret_value() if isinstance(value, SecretStr) else value
        if not texto.strip():
            raise ValueError("no puede estar vacío")
        return value

    @property
    def database_url(self) -> str:
        return (
            f"postgresql+psycopg://{self.postgres_user}:"
            f"{self.postgres_password.get_secret_value()}@"
            f"{self.postgres_host}:{self.postgres_port}/{self.postgres_db}"
        )


@lru_cache
def get_settings() -> Settings:
    return Settings()
