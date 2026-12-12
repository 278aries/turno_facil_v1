"""Enumeraciones del dominio. Se guardan como tipos ENUM nativos de PostgreSQL."""

from enum import StrEnum

import sqlalchemy as sa


class RolUsuario(StrEnum):
    ADMINISTRADOR = "administrador"
    ESTILISTA = "estilista"
    CLIENTE = "cliente"


class EstadoTurno(StrEnum):
    RESERVADO = "reservado"
    CANCELADO = "cancelado"
    REALIZADO = "realizado"


class TipoPremio(StrEnum):
    DESCUENTO = "descuento"
    SERVICIO_GRATIS = "servicio_gratis"


class MotivoMovimiento(StrEnum):
    TURNO_REALIZADO = "turno_realizado"
    CANJE = "canje"


def pg_enum(enum_cls: type[StrEnum], name: str) -> sa.Enum:
    """Tipo ENUM de PostgreSQL que guarda los valores (minúsculas), no los nombres."""
    return sa.Enum(
        enum_cls,
        name=name,
        values_callable=lambda cls: [member.value for member in cls],
        validate_strings=True,
    )
