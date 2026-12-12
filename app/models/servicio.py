from __future__ import annotations

from decimal import Decimal

import sqlalchemy as sa
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import Base


class Servicio(Base):
    __tablename__ = "servicios"
    __table_args__ = (
        sa.CheckConstraint("precio > 0", name="precio_positivo"),
        sa.CheckConstraint("duracion_min > 0", name="duracion_positiva"),
        sa.CheckConstraint("puntos_otorgados >= 0", name="puntos_no_negativos"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    nombre: Mapped[str] = mapped_column(sa.String(120))
    precio: Mapped[Decimal] = mapped_column(sa.Numeric(10, 2))
    duracion_min: Mapped[int]
    puntos_otorgados: Mapped[int] = mapped_column(default=0, server_default="0")
    activo: Mapped[bool] = mapped_column(default=True, server_default=sa.true())
