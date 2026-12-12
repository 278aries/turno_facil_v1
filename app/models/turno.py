from __future__ import annotations

from datetime import datetime
from decimal import Decimal
from typing import TYPE_CHECKING

import sqlalchemy as sa
from sqlalchemy.dialects.postgresql import ExcludeConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base
from app.models.enums import EstadoTurno, pg_enum

if TYPE_CHECKING:
    from app.models.servicio import Servicio
    from app.models.usuario import Usuario


class Turno(Base):
    __tablename__ = "turnos"
    __table_args__ = (
        sa.CheckConstraint("fecha_hora_fin > fecha_hora", name="fin_posterior_inicio"),
        # Dos turnos no cancelados del mismo estilista no pueden superponerse (design D4).
        # Rango semiabierto [inicio, fin): los turnos consecutivos están permitidos.
        ExcludeConstraint(
            (sa.column("estilista_id"), "="),
            (sa.func.tstzrange(sa.column("fecha_hora"), sa.column("fecha_hora_fin"), "[)"), "&&"),
            name="ex_turnos_sin_superposicion",
            using="gist",
            where=sa.text("estado <> 'cancelado'"),
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    cliente_id: Mapped[int] = mapped_column(
        sa.ForeignKey("usuarios.id", ondelete="RESTRICT"), index=True
    )
    estilista_id: Mapped[int] = mapped_column(
        sa.ForeignKey("usuarios.id", ondelete="RESTRICT"), index=True
    )
    fecha_hora: Mapped[datetime] = mapped_column(sa.DateTime(timezone=True))
    fecha_hora_fin: Mapped[datetime] = mapped_column(sa.DateTime(timezone=True))
    estado: Mapped[EstadoTurno] = mapped_column(
        pg_enum(EstadoTurno, "estado_turno"),
        default=EstadoTurno.RESERVADO,
        server_default=EstadoTurno.RESERVADO.value,
    )
    creado_en: Mapped[datetime] = mapped_column(
        sa.DateTime(timezone=True), server_default=sa.func.now()
    )

    cliente: Mapped[Usuario] = relationship(
        back_populates="turnos_como_cliente", foreign_keys=[cliente_id]
    )
    estilista: Mapped[Usuario] = relationship(
        back_populates="turnos_como_estilista", foreign_keys=[estilista_id]
    )
    servicios: Mapped[list[TurnoServicio]] = relationship(
        back_populates="turno", cascade="all, delete-orphan"
    )


class TurnoServicio(Base):
    """Entidad asociativa Turno N:M Servicio, con precio y puntos congelados (design D5)."""

    __tablename__ = "turno_servicios"
    __table_args__ = (
        sa.UniqueConstraint("turno_id", "servicio_id", name="uq_turno_servicios_turno_servicio"),
        sa.CheckConstraint("precio_aplicado >= 0", name="precio_no_negativo"),
        sa.CheckConstraint("puntos >= 0", name="puntos_no_negativos"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    turno_id: Mapped[int] = mapped_column(sa.ForeignKey("turnos.id", ondelete="CASCADE"))
    servicio_id: Mapped[int] = mapped_column(
        sa.ForeignKey("servicios.id", ondelete="RESTRICT"), index=True
    )
    precio_aplicado: Mapped[Decimal] = mapped_column(sa.Numeric(10, 2))
    puntos: Mapped[int]

    turno: Mapped[Turno] = relationship(back_populates="servicios")
    servicio: Mapped[Servicio] = relationship()
