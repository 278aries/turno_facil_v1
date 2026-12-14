#  (Paso 3): solo se incluyen los 3 schemas de autenticación.
from pydantic import BaseModel, EmailStr, Field, field_validator

from app.models import Rol


class RegistroIn(BaseModel):
    nombre: str = Field(min_length=1, max_length=100)
    email: EmailStr
    password: str = Field(min_length=8)

    @field_validator("password")
    @classmethod
    def password_cabe_en_bcrypt(cls, v: str) -> str:
        if len(v.encode()) > 72:
            raise ValueError("La contraseña no puede superar 72 bytes")
        return v


class UsuarioOut(BaseModel):
    id: int
    nombre: str
    email: EmailStr
    rol: Rol

    model_config = {"from_attributes": True}


class TokenOut(BaseModel):
    access_token: str
    token_type: str = "bearer"
