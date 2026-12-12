from __future__ import annotations

from datetime import datetime
from typing import TYPE_CHECKING

import sqlalchemy as sa
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base
from app.models.enums import RolUsuario, pg_enum

if TYPE_CHECKING:
    from app.models.canje import Canje
    from app.models.movimiento_puntos import MovimientoPuntos
    from app.models.turno import Turno


class Usuario(Base):
    __tablename__ = "usuarios"
    __table_args__ = (
        # Email único sin distinguir mayúsculas (design D3)
        sa.Index("uq_usuarios_email_lower", sa.func.lower(sa.column("email")), unique=True),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    nombre: Mapped[str] = mapped_column(sa.String(120))
    email: Mapped[str] = mapped_column(sa.String(255))
    password_hash: Mapped[str] = mapped_column(sa.String(255))
    rol: Mapped[RolUsuario] = mapped_column(pg_enum(RolUsuario, "rol_usuario"))
    activo: Mapped[bool] = mapped_column(default=True, server_default=sa.true())
    creado_en: Mapped[datetime] = mapped_column(
        sa.DateTime(timezone=True), server_default=sa.func.now()
    )

    turnos_como_cliente: Mapped[list[Turno]] = relationship(
        back_populates="cliente", foreign_keys="Turno.cliente_id"
    )
    turnos_como_estilista: Mapped[list[Turno]] = relationship(
        back_populates="estilista", foreign_keys="Turno.estilista_id"
    )
    movimientos: Mapped[list[MovimientoPuntos]] = relationship(back_populates="cliente")
    canjes: Mapped[list[Canje]] = relationship(back_populates="cliente")
