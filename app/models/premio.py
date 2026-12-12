from __future__ import annotations

from typing import TYPE_CHECKING

import sqlalchemy as sa
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base
from app.models.enums import TipoPremio, pg_enum

if TYPE_CHECKING:
    from app.models.servicio import Servicio


class Premio(Base):
    __tablename__ = "premios"
    __table_args__ = (
        sa.CheckConstraint("puntos_requeridos > 0", name="puntos_positivos"),
        # design D6: servicio gratis exige servicio; descuento exige porcentaje 1..100
        sa.CheckConstraint(
            "(tipo = 'servicio_gratis' AND servicio_id IS NOT NULL)"
            " OR (tipo = 'descuento' AND porcentaje_descuento IS NOT NULL"
            " AND porcentaje_descuento BETWEEN 1 AND 100)",
            name="datos_segun_tipo",
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    nombre: Mapped[str] = mapped_column(sa.String(120))
    puntos_requeridos: Mapped[int]
    tipo: Mapped[TipoPremio] = mapped_column(pg_enum(TipoPremio, "tipo_premio"))
    servicio_id: Mapped[int | None] = mapped_column(
        sa.ForeignKey("servicios.id", ondelete="RESTRICT"), index=True
    )
    porcentaje_descuento: Mapped[int | None]
    activo: Mapped[bool] = mapped_column(default=True, server_default=sa.true())

    servicio: Mapped[Servicio | None] = relationship()
