import enum
from datetime import datetime
from decimal import Decimal

from sqlalchemy import DateTime, Enum, ForeignKey, Numeric, String, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class Rol(str, enum.Enum):
    administrador = "administrador"
    estilista = "estilista"
    cliente = "cliente"


class EstadoTurno(str, enum.Enum):
    reservado = "reservado"
    cancelado = "cancelado"
    realizado = "realizado"


class TipoPremio(str, enum.Enum):
    descuento = "descuento"
    servicio_gratis = "servicio_gratis"


class Usuario(Base):
    __tablename__ = "usuarios"

    id: Mapped[int] = mapped_column(primary_key=True)
    nombre: Mapped[str] = mapped_column(String(100))
    email: Mapped[str] = mapped_column(String(255), unique=True, index=True)
    password_hash: Mapped[str] = mapped_column(String(255))
    rol: Mapped[Rol] = mapped_column(Enum(Rol, name="rol"))
    activo: Mapped[bool] = mapped_column(default=True)


class Servicio(Base):
    __tablename__ = "servicios"

    id: Mapped[int] = mapped_column(primary_key=True)
    nombre: Mapped[str] = mapped_column(String(100))
    precio: Mapped[Decimal] = mapped_column(Numeric(10, 2))
    duracion_min: Mapped[int]
    puntos_otorgados: Mapped[int] = mapped_column(default=0)
    activo: Mapped[bool] = mapped_column(default=True)


class Turno(Base):
    __tablename__ = "turnos"

    id: Mapped[int] = mapped_column(primary_key=True)
    fecha_hora: Mapped[datetime] = mapped_column(DateTime(timezone=True), index=True)
    estado: Mapped[EstadoTurno] = mapped_column(
        Enum(EstadoTurno, name="estado_turno"), default=EstadoTurno.reservado
    )
    cliente_id: Mapped[int] = mapped_column(ForeignKey("usuarios.id"), index=True)
    estilista_id: Mapped[int] = mapped_column(ForeignKey("usuarios.id"), index=True)

    cliente: Mapped[Usuario] = relationship(foreign_keys=[cliente_id])
    estilista: Mapped[Usuario] = relationship(foreign_keys=[estilista_id])
    servicios: Mapped[list["TurnoServicio"]] = relationship(
        back_populates="turno", cascade="all, delete-orphan"
    )


class TurnoServicio(Base):
    __tablename__ = "turno_servicios"

    turno_id: Mapped[int] = mapped_column(ForeignKey("turnos.id"), primary_key=True)
    servicio_id: Mapped[int] = mapped_column(
        ForeignKey("servicios.id"), primary_key=True
    )
    precio_aplicado: Mapped[Decimal] = mapped_column(Numeric(10, 2))
    puntos: Mapped[int] = mapped_column(default=0)

    turno: Mapped[Turno] = relationship(back_populates="servicios")
    servicio: Mapped[Servicio] = relationship()


class Premio(Base):
    __tablename__ = "premios"

    id: Mapped[int] = mapped_column(primary_key=True)
    nombre: Mapped[str] = mapped_column(String(100))
    puntos_requeridos: Mapped[int]
    tipo: Mapped[TipoPremio] = mapped_column(Enum(TipoPremio, name="tipo_premio"))
    # porcentaje (0-100) cuando tipo = descuento
    descuento_porcentaje: Mapped[int | None]
    # servicio que se regala cuando tipo = servicio_gratis
    servicio_id: Mapped[int | None] = mapped_column(ForeignKey("servicios.id"))
    activo: Mapped[bool] = mapped_column(default=True)

    servicio: Mapped[Servicio | None] = relationship()


class Canje(Base):
    __tablename__ = "canjes"

    id: Mapped[int] = mapped_column(primary_key=True)
    fecha: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )
    puntos_usados: Mapped[int]
    usuario_id: Mapped[int] = mapped_column(ForeignKey("usuarios.id"), index=True)
    premio_id: Mapped[int] = mapped_column(ForeignKey("premios.id"))

    usuario: Mapped[Usuario] = relationship()
    premio: Mapped[Premio] = relationship()


class MovimientoPuntos(Base):
    __tablename__ = "movimientos_puntos"

    id: Mapped[int] = mapped_column(primary_key=True)
    usuario_id: Mapped[int] = mapped_column(ForeignKey("usuarios.id"), index=True)
    # positivo al acreditar, negativo al canjear
    puntos: Mapped[int]
    motivo: Mapped[str] = mapped_column(String(200))
    fecha: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )
    # origen: turno (acreditación) o canje (descuento); unique evita acreditar dos veces
    turno_id: Mapped[int | None] = mapped_column(ForeignKey("turnos.id"), unique=True)
    canje_id: Mapped[int | None] = mapped_column(ForeignKey("canjes.id"), unique=True)

    usuario: Mapped[Usuario] = relationship()
