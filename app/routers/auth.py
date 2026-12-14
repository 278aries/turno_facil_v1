# (Paso 3): endpoints /registro, /login y /me con rate limit 5/minute
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Request, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError

from app.database import DbSesion
from app.models import Rol, Usuario
from app.schemas import RegistroIn, TokenOut, UsuarioOut
from app.security import (
    UsuarioActual,
    crear_token,
    hash_password,
    limiter,
    verify_password,
)

router = APIRouter(tags=["auth"])

_HASH_FALSO = hash_password("relleno-timing")


@router.post("/registro", response_model=UsuarioOut, status_code=201)
@limiter.limit("5/minute")
def registro(request: Request, datos: RegistroIn, db: DbSesion):
    usuario = Usuario(
        nombre=datos.nombre,
        email=datos.email.lower(),
        password_hash=hash_password(datos.password),
        rol=Rol.cliente,
    )
    db.add(usuario)
    try:
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        raise HTTPException(
            status.HTTP_409_CONFLICT, "El email ya está registrado"
        ) from exc
    db.refresh(usuario)
    return usuario


@router.post("/login", response_model=TokenOut)
@limiter.limit("5/minute")
def login(
    request: Request,
    form: Annotated[OAuth2PasswordRequestForm, Depends()],
    db: DbSesion,
):
    usuario = db.scalar(select(Usuario).where(Usuario.email == form.username.lower()))
    hash_a_comprobar = usuario.password_hash if usuario else _HASH_FALSO
    clave_ok = verify_password(form.password, hash_a_comprobar)
    if not usuario or not clave_ok or not usuario.activo:
        raise HTTPException(
            status.HTTP_401_UNAUTHORIZED,
            "Email o contraseña incorrectos",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return TokenOut(access_token=crear_token(usuario))


@router.get("/me", response_model=UsuarioOut)
def me(usuario: UsuarioActual):
    return usuario
