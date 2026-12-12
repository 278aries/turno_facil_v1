from __future__ import annotations

from datetime import datetime
from typing import TYPE_CHECKING

import sqlalchemy as sa
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base
from app.models.enums import MotivoMovimiento, pg_enum

if TYPE_CHECKING:
    from app.models.canje import Canje
    from app.models.turno import Turno
    from app.models.usuario import Usuario


class MovimientoPuntos(Base):
    """Libro mayor de puntos: el saldo es la suma de los movimientos (design D7)."""

    __tablename__ = "movimientos_puntos"
    __table_args__ = (
        sa.CheckConstraint("puntos <> 0", name="puntos_distinto_de_cero"),
        sa.CheckConstraint("num_nonnulls(turno_id, canje_id) = 1", name="un_solo_origen"),
        sa.CheckConstraint(
            "(motivo = 'turno_realizado' AND turno_id IS NOT NULL AND puntos > 0)"
            " OR (motivo = 'canje' AND canje_id IS NOT NULL AND puntos < 0)",
            name="motivo_coherente",
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    cliente_id: Mapped[int] = mapped_column(
        sa.ForeignKey("usuarios.id", ondelete="RESTRICT"), index=True
    )
    puntos: Mapped[int]
    motivo: Mapped[MotivoMovimiento] = mapped_column(pg_enum(MotivoMovimiento, "motivo_movimiento"))
    fecha: Mapped[datetime] = mapped_column(
        sa.DateTime(timezone=True), server_default=sa.func.now()
    )
    # UNIQUE: un turno/canje origina como máximo un movimiento (RF-06)
    turno_id: Mapped[int | None] = mapped_column(
        sa.ForeignKey("turnos.id", ondelete="RESTRICT"), unique=True
    )
    canje_id: Mapped[int | None] = mapped_column(
        sa.ForeignKey("canjes.id", ondelete="RESTRICT"), unique=True
    )

    cliente: Mapped[Usuario] = relationship(back_populates="movimientos")
    turno: Mapped[Turno | None] = relationship()
    canje: Mapped[Canje | None] = relationship()
