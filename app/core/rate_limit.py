"""Límite de pedidos por IP para registro y login (RNF-05, design D6).

Almacenamiento en memoria: válido para un único proceso de Uvicorn.
"""

from fastapi import Request, status
from fastapi.responses import JSONResponse
from slowapi import Limiter
from slowapi.errors import RateLimitExceeded
from slowapi.util import get_remote_address

from app.core.config import get_settings

limiter = Limiter(key_func=get_remote_address, default_limits=[])


def limite_auth() -> str:
    """Límite configurable por entorno (RATE_LIMIT_AUTH), p. ej. '5/minute'."""
    return get_settings().rate_limit_auth


def limite_excedido(request: Request, exc: RateLimitExceeded) -> JSONResponse:
    """429 con el mismo formato de error que el resto de la API ({"detail": ...})."""
    return JSONResponse(
        status_code=status.HTTP_429_TOO_MANY_REQUESTS,
        content={"detail": f"Demasiados intentos ({exc.detail}). Probá de nuevo más tarde."},
    )
