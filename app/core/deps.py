"""Dependencias de autenticación y autorización para las rutas (spec access-control, design D4).

Uso en un router:

    @router.get("/admin/algo")
    def algo(usuario: Usuario = Depends(solo_admin)): ...

    @router.get("/turnos/{id}")
    def ver(id: int, usuario: Usuario = Depends(get_current_user), db=Depends(get_db)):
        turno = ...
        ensure_owner(usuario, turno.cliente_id, admin_exento=True)
"""

from collections.abc import Callable

from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session

from app.core.db import get_db
from app.core.security import decode_access_token
from app.models import RolUsuario, Usuario

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/login", auto_error=False)

NO_AUTENTICADO = "No autenticado o token inválido"
PERMISOS_INSUFICIENTES = "Permisos insuficientes"
RECURSO_AJENO = "No tenés permiso sobre este recurso"


def _no_autenticado() -> HTTPException:
    return HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail=NO_AUTENTICADO,
        headers={"WWW-Authenticate": "Bearer"},
    )


def get_current_user(
    token: str | None = Depends(oauth2_scheme), db: Session = Depends(get_db)
) -> Usuario:
    """Usuario activo dueño del token. El rol se lee de la base en cada pedido."""
    if not token:
        raise _no_autenticado()
    user_id = decode_access_token(token)
    if user_id is None:
        raise _no_autenticado()
    usuario = db.get(Usuario, user_id)
    if usuario is None or not usuario.activo:
        raise _no_autenticado()
    return usuario


def require_roles(*roles: RolUsuario) -> Callable[..., Usuario]:
    """Dependencia que exige uno de `roles`. Primero autentica (401), después autoriza (403)."""
    permitidos = frozenset(roles)

    def dependencia(usuario: Usuario = Depends(get_current_user)) -> Usuario:
        if usuario.rol not in permitidos:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN, detail=PERMISOS_INSUFICIENTES
            )
        return usuario

    return dependencia


solo_admin = require_roles(RolUsuario.ADMINISTRADOR)
solo_estilista = require_roles(RolUsuario.ESTILISTA)
solo_cliente = require_roles(RolUsuario.CLIENTE)


def ensure_owner(usuario: Usuario, owner_id: int, *, admin_exento: bool) -> None:
    """Lanza 403 si el recurso (de `owner_id`) no pertenece a `usuario`.

    Con `admin_exento=True` el administrador puede operar sobre recursos ajenos.
    """
    if usuario.id == owner_id:
        return
    if admin_exento and usuario.rol == RolUsuario.ADMINISTRADOR:
        return
    raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=RECURSO_AJENO)


def ensure_participante(usuario: Usuario, *owner_ids: int, admin_exento: bool) -> None:
    """Como `ensure_owner`, para recursos con varios dueños (p. ej. cliente y estilista)."""
    if usuario.id in owner_ids:
        return
    if admin_exento and usuario.rol == RolUsuario.ADMINISTRADOR:
        return
    raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=RECURSO_AJENO)
