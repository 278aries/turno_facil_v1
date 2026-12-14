from decimal import Decimal

#  (Paso 3): solo se incluyen los 3 schemas de autenticación.
from pydantic import BaseModel, EmailStr, Field, field_validator, model_validator

from app.models import Rol, TipoPremio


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


# Paso 4: esquemas de administración de estilistas


class EstilistaUpdate(BaseModel):
    nombre: str | None = Field(default=None, min_length=1, max_length=100)
    activo: bool | None = None


class EstilistaOut(UsuarioOut):
    activo: bool


# Esquemas de administración de servicios


class ServicioIn(BaseModel):
    nombre: str = Field(min_length=1, max_length=100)
    precio: Decimal = Field(gt=0, max_digits=10, decimal_places=2)
    duracion_min: int = Field(gt=0)
    puntos_otorgados: int = Field(default=0, ge=0)
    activo: bool = True


class ServicioUpdate(BaseModel):
    nombre: str | None = Field(default=None, min_length=1, max_length=100)
    precio: Decimal | None = Field(default=None, gt=0, max_digits=10, decimal_places=2)
    duracion_min: int | None = Field(default=None, gt=0)
    puntos_otorgados: int | None = Field(default=None, ge=0)
    activo: bool | None = None


class ServicioOut(ServicioIn):
    id: int

    model_config = {"from_attributes": True}


# Esquemas de administración de premios


class PremioIn(BaseModel):
    nombre: str = Field(min_length=1, max_length=100)
    puntos_requeridos: int = Field(gt=0)
    tipo: TipoPremio
    descuento_porcentaje: int | None = Field(default=None, gt=0, le=100)
    servicio_id: int | None = Field(default=None, gt=0)
    activo: bool = True

    @model_validator(mode="after")
    def validar_tipo_premio(self):
        if self.tipo == TipoPremio.descuento:
            if self.descuento_porcentaje is None:
                raise ValueError("El premio debe indicar un porcentaje de descuento")
            if self.servicio_id is not None:
                raise ValueError("Un descuento no debe tener un servicio asociado")

        if self.tipo == TipoPremio.servicio_gratis:
            if self.servicio_id is None:
                raise ValueError("Debe indicar el servicio gratuito")
            if self.descuento_porcentaje is not None:
                raise ValueError("Un servicio gratuito no debe tener porcentaje")

        return self


class PremioUpdate(BaseModel):
    nombre: str | None = Field(default=None, min_length=1, max_length=100)
    puntos_requeridos: int | None = Field(default=None, gt=0)
    tipo: TipoPremio | None = None
    descuento_porcentaje: int | None = Field(default=None, gt=0, le=100)
    servicio_id: int | None = Field(default=None, gt=0)
    activo: bool | None = None


class PremioOut(PremioIn):
    id: int

    model_config = {"from_attributes": True}
