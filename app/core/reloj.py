"""Hora actual en UTC. Los servicios llaman `reloj.ahora()` para que los tests puedan fijarla."""

from datetime import UTC, datetime


def ahora() -> datetime:
    return datetime.now(UTC)
