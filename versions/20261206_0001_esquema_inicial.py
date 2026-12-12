"""esquema inicial

Revision ID: 0001
Revises:
Create Date: 2026-12-06 00:46:49.695906

"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

revision: str = "0001"
down_revision: str | None = None
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    # btree_gist permite combinar `estilista_id WITH =` y rangos en la restricción de exclusión
    op.execute("CREATE EXTENSION IF NOT EXISTS btree_gist")

    op.create_table(
        "servicios",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("nombre", sa.String(length=120), nullable=False),
        sa.Column("precio", sa.Numeric(precision=10, scale=2), nullable=False),
        sa.Column("duracion_min", sa.Integer(), nullable=False),
        sa.Column("puntos_otorgados", sa.Integer(), server_default="0", nullable=False),
        sa.Column("activo", sa.Boolean(), server_default=sa.text("true"), nullable=False),
        sa.CheckConstraint("duracion_min > 0", name=op.f("ck_servicios_duracion_positiva")),
        sa.CheckConstraint("precio > 0", name=op.f("ck_servicios_precio_positivo")),
        sa.CheckConstraint("puntos_otorgados >= 0", name=op.f("ck_servicios_puntos_no_negativos")),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_servicios")),
    )
    op.create_table(
        "usuarios",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("nombre", sa.String(length=120), nullable=False),
        sa.Column("email", sa.String(length=255), nullable=False),
        sa.Column("password_hash", sa.String(length=255), nullable=False),
        sa.Column(
            "rol",
            sa.Enum("administrador", "estilista", "cliente", name="rol_usuario"),
            nullable=False,
        ),
        sa.Column("activo", sa.Boolean(), server_default=sa.text("true"), nullable=False),
        sa.Column(
            "creado_en", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False
        ),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_usuarios")),
    )
    op.create_index(
        "uq_usuarios_email_lower", "usuarios", [sa.literal_column("lower(email)")], unique=True
    )
    op.create_table(
        "premios",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("nombre", sa.String(length=120), nullable=False),
        sa.Column("puntos_requeridos", sa.Integer(), nullable=False),
        sa.Column(
            "tipo", sa.Enum("descuento", "servicio_gratis", name="tipo_premio"), nullable=False
        ),
        sa.Column("servicio_id", sa.Integer(), nullable=True),
        sa.Column("porcentaje_descuento", sa.Integer(), nullable=True),
        sa.Column("activo", sa.Boolean(), server_default=sa.text("true"), nullable=False),
        sa.CheckConstraint(
            "(tipo = 'servicio_gratis' AND servicio_id IS NOT NULL) OR (tipo = 'descuento' AND porcentaje_descuento IS NOT NULL AND porcentaje_descuento BETWEEN 1 AND 100)",
            name=op.f("ck_premios_datos_segun_tipo"),
        ),
        sa.CheckConstraint("puntos_requeridos > 0", name=op.f("ck_premios_puntos_positivos")),
        sa.ForeignKeyConstraint(
            ["servicio_id"],
            ["servicios.id"],
            name=op.f("fk_premios_servicio_id_servicios"),
            ondelete="RESTRICT",
        ),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_premios")),
    )
    op.create_index(op.f("ix_premios_servicio_id"), "premios", ["servicio_id"], unique=False)
    op.create_table(
        "turnos",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("cliente_id", sa.Integer(), nullable=False),
        sa.Column("estilista_id", sa.Integer(), nullable=False),
        sa.Column("fecha_hora", sa.DateTime(timezone=True), nullable=False),
        sa.Column("fecha_hora_fin", sa.DateTime(timezone=True), nullable=False),
        sa.Column(
            "estado",
            sa.Enum("reservado", "cancelado", "realizado", name="estado_turno"),
            server_default="reservado",
            nullable=False,
        ),
        sa.Column(
            "creado_en", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False
        ),
        postgresql.ExcludeConstraint(
            (sa.column("estilista_id"), "="),
            (sa.text("tstzrange(fecha_hora, fecha_hora_fin, '[)')"), "&&"),
            where=sa.text("estado <> 'cancelado'"),
            using="gist",
            name="ex_turnos_sin_superposicion",
        ),
        sa.CheckConstraint(
            "fecha_hora_fin > fecha_hora", name=op.f("ck_turnos_fin_posterior_inicio")
        ),
        sa.ForeignKeyConstraint(
            ["cliente_id"],
            ["usuarios.id"],
            name=op.f("fk_turnos_cliente_id_usuarios"),
            ondelete="RESTRICT",
        ),
        sa.ForeignKeyConstraint(
            ["estilista_id"],
            ["usuarios.id"],
            name=op.f("fk_turnos_estilista_id_usuarios"),
            ondelete="RESTRICT",
        ),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_turnos")),
    )
    op.create_index(op.f("ix_turnos_cliente_id"), "turnos", ["cliente_id"], unique=False)
    op.create_index(op.f("ix_turnos_estilista_id"), "turnos", ["estilista_id"], unique=False)
    op.create_table(
        "canjes",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("cliente_id", sa.Integer(), nullable=False),
        sa.Column("premio_id", sa.Integer(), nullable=False),
        sa.Column(
            "fecha", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False
        ),
        sa.Column("puntos_usados", sa.Integer(), nullable=False),
        sa.CheckConstraint("puntos_usados > 0", name=op.f("ck_canjes_puntos_positivos")),
        sa.ForeignKeyConstraint(
            ["cliente_id"],
            ["usuarios.id"],
            name=op.f("fk_canjes_cliente_id_usuarios"),
            ondelete="RESTRICT",
        ),
        sa.ForeignKeyConstraint(
            ["premio_id"],
            ["premios.id"],
            name=op.f("fk_canjes_premio_id_premios"),
            ondelete="RESTRICT",
        ),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_canjes")),
    )
    op.create_index(op.f("ix_canjes_cliente_id"), "canjes", ["cliente_id"], unique=False)
    op.create_index(op.f("ix_canjes_premio_id"), "canjes", ["premio_id"], unique=False)
    op.create_table(
        "turno_servicios",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("turno_id", sa.Integer(), nullable=False),
        sa.Column("servicio_id", sa.Integer(), nullable=False),
        sa.Column("precio_aplicado", sa.Numeric(precision=10, scale=2), nullable=False),
        sa.Column("puntos", sa.Integer(), nullable=False),
        sa.CheckConstraint(
            "precio_aplicado >= 0", name=op.f("ck_turno_servicios_precio_no_negativo")
        ),
        sa.CheckConstraint("puntos >= 0", name=op.f("ck_turno_servicios_puntos_no_negativos")),
        sa.ForeignKeyConstraint(
            ["servicio_id"],
            ["servicios.id"],
            name=op.f("fk_turno_servicios_servicio_id_servicios"),
            ondelete="RESTRICT",
        ),
        sa.ForeignKeyConstraint(
            ["turno_id"],
            ["turnos.id"],
            name=op.f("fk_turno_servicios_turno_id_turnos"),
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_turno_servicios")),
        sa.UniqueConstraint("turno_id", "servicio_id", name="uq_turno_servicios_turno_servicio"),
    )
    op.create_index(
        op.f("ix_turno_servicios_servicio_id"), "turno_servicios", ["servicio_id"], unique=False
    )
    op.create_table(
        "movimientos_puntos",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("cliente_id", sa.Integer(), nullable=False),
        sa.Column("puntos", sa.Integer(), nullable=False),
        sa.Column(
            "motivo", sa.Enum("turno_realizado", "canje", name="motivo_movimiento"), nullable=False
        ),
        sa.Column(
            "fecha", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False
        ),
        sa.Column("turno_id", sa.Integer(), nullable=True),
        sa.Column("canje_id", sa.Integer(), nullable=True),
        sa.CheckConstraint(
            "(motivo = 'turno_realizado' AND turno_id IS NOT NULL AND puntos > 0) OR (motivo = 'canje' AND canje_id IS NOT NULL AND puntos < 0)",
            name=op.f("ck_movimientos_puntos_motivo_coherente"),
        ),
        sa.CheckConstraint(
            "num_nonnulls(turno_id, canje_id) = 1",
            name=op.f("ck_movimientos_puntos_un_solo_origen"),
        ),
        sa.CheckConstraint(
            "puntos <> 0", name=op.f("ck_movimientos_puntos_puntos_distinto_de_cero")
        ),
        sa.ForeignKeyConstraint(
            ["canje_id"],
            ["canjes.id"],
            name=op.f("fk_movimientos_puntos_canje_id_canjes"),
            ondelete="RESTRICT",
        ),
        sa.ForeignKeyConstraint(
            ["cliente_id"],
            ["usuarios.id"],
            name=op.f("fk_movimientos_puntos_cliente_id_usuarios"),
            ondelete="RESTRICT",
        ),
        sa.ForeignKeyConstraint(
            ["turno_id"],
            ["turnos.id"],
            name=op.f("fk_movimientos_puntos_turno_id_turnos"),
            ondelete="RESTRICT",
        ),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_movimientos_puntos")),
        sa.UniqueConstraint("canje_id", name=op.f("uq_movimientos_puntos_canje_id")),
        sa.UniqueConstraint("turno_id", name=op.f("uq_movimientos_puntos_turno_id")),
    )
    op.create_index(
        op.f("ix_movimientos_puntos_cliente_id"), "movimientos_puntos", ["cliente_id"], unique=False
    )


def downgrade() -> None:
    # Migraciones solo hacia adelante (forward-only): ver migrations/README.md
    raise NotImplementedError(
        "Migraciones solo hacia adelante: crear una nueva migración para corregir"
    )
