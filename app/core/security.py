"""Contraseñas con bcrypt y tokens de acceso JWT (RNF-04)."""

from datetime import UTC, datetime, timedelta

import bcrypt
import jwt

from app.core.config import get_settings


def hash_password(password: str) -> str:
    return bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt()).decode("ascii")


def verify_password(password: str, password_hash: str) -> bool:
    try:
        return bcrypt.checkpw(password.encode("utf-8"), password_hash.encode("ascii"))
    except ValueError:
        # Hash con formato inválido o contraseña fuera de los límites de bcrypt
        return False


def create_access_token(user_id: int, expires_delta: timedelta | None = None) -> str:
    """Token firmado con `sub` = id del usuario. El rol NO viaja en el token (design D3)."""
    settings = get_settings()
    ahora = datetime.now(UTC)
    vence = ahora + (expires_delta or timedelta(minutes=settings.access_token_expire_minutes))
    payload = {"sub": str(user_id), "iat": ahora, "exp": vence}
    return jwt.encode(
        payload, settings.jwt_secret_key.get_secret_value(), algorithm=settings.jwt_algorithm
    )


def decode_access_token(token: str) -> int | None:
    """Devuelve el id de usuario del token, o None si es inválido, vencido o mal formado."""
    settings = get_settings()
    try:
        payload = jwt.decode(
            token,
            settings.jwt_secret_key.get_secret_value(),
            algorithms=[settings.jwt_algorithm],
            options={"require": ["sub", "exp", "iat"]},
        )
        return int(payload["sub"])
    except (jwt.PyJWTError, ValueError, TypeError):
        return None
