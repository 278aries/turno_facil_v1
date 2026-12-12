from __future__ import annotations

from datetime import datetime
from typing import TYPE_CHECKING

import sqlalchemy as sa
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base

if TYPE_CHECKING:
    from app.models.premio import Premio
    from app.models.usuario import Usuario


class Canje(Base):
    __tablename__ = "canjes"
    __table_args__ = (sa.CheckConstraint("puntos_usados > 0", name="puntos_positivos"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    cliente_id: Mapped[int] = mapped_column(
        sa.ForeignKey("usuarios.id", ondelete="RESTRICT"), index=True
    )
    premio_id: Mapped[int] = mapped_column(
        sa.ForeignKey("premios.id", ondelete="RESTRICT"), index=True
    )
    fecha: Mapped[datetime] = mapped_column(
        sa.DateTime(timezone=True), server_default=sa.func.now()
    )
    puntos_usados: Mapped[int]

    cliente: Mapped[Usuario] = relationship(back_populates="canjes")
    premio: Mapped[Premio] = relationship()
