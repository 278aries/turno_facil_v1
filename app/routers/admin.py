from fastapi import APIRouter, Depends, HTTPException
from pydantic import ValidationError
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError

from app.database import DbSesion
from app.models import Premio, Rol, Servicio, Usuario
from app.schemas import (
    EstilistaOut,
    EstilistaUpdate,
    PremioIn,
    PremioOut,
    PremioUpdate,
    RegistroIn,
    ServicioIn,
    ServicioOut,
    ServicioUpdate,
)
from app.security import hash_password, requiere_rol

router = APIRouter(
    prefix="/admin",
    tags=["admin"],
    dependencies=[Depends(requiere_rol(Rol.administrador))],
)


# Funciones auxiliares


def guardar(db, objeto):
    db.add(objeto)
    db.commit()
    db.refresh(objeto)
    return objeto


def validar_no_nulos(cambios, campos_opcionales=()):
    for campo, valor in cambios.items():
        if valor is None and campo not in campos_opcionales:
            raise HTTPException(
                status_code=422,
                detail=f"El campo {campo} no admite valores nulos",
            )


def aplicar_cambios(objeto, cambios):
    for campo, valor in cambios.items():
        setattr(objeto, campo, valor)


def validar_servicio_premio(db, servicio_id):
    if servicio_id is not None:
        servicio = db.get(Servicio, servicio_id)

        if servicio is None:
            raise HTTPException(
                status_code=422,
                detail="El servicio asociado no existe",
            )


# ESTILISTAS


@router.post(
    "/estilistas",
    response_model=EstilistaOut,
    status_code=201,
)
def crear_estilista(datos: RegistroIn, db: DbSesion):
    estilista = Usuario(
        nombre=datos.nombre,
        email=datos.email.lower(),
        password_hash=hash_password(datos.password),
        rol=Rol.estilista,
    )

    try:
        return guardar(db, estilista)
    except IntegrityError as exc:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail="El email ya está registrado",
        ) from exc


@router.get(
    "/estilistas",
    response_model=list[EstilistaOut],
)
def listar_estilistas(db: DbSesion):
    consulta = select(Usuario).where(Usuario.rol == Rol.estilista)

    return db.scalars(consulta).all()


@router.patch(
    "/estilistas/{id}",
    response_model=EstilistaOut,
)
def editar_estilista(
    id: int,
    datos: EstilistaUpdate,
    db: DbSesion,
):
    estilista = db.get(Usuario, id)

    if estilista is None or estilista.rol != Rol.estilista:
        raise HTTPException(
            status_code=404,
            detail="Estilista no encontrado",
        )

    cambios = datos.model_dump(exclude_unset=True)

    validar_no_nulos(cambios)
    aplicar_cambios(estilista, cambios)

    return guardar(db, estilista)


# SERVICIOS


@router.post(
    "/servicios",
    response_model=ServicioOut,
    status_code=201,
)
def crear_servicio(datos: ServicioIn, db: DbSesion):
    servicio = Servicio(**datos.model_dump())

    return guardar(db, servicio)


@router.get(
    "/servicios",
    response_model=list[ServicioOut],
)
def listar_servicios(db: DbSesion):
    return db.scalars(select(Servicio)).all()


@router.patch(
    "/servicios/{id}",
    response_model=ServicioOut,
)
def editar_servicio(
    id: int,
    datos: ServicioUpdate,
    db: DbSesion,
):
    servicio = db.get(Servicio, id)

    if servicio is None:
        raise HTTPException(
            status_code=404,
            detail="Servicio no encontrado",
        )

    cambios = datos.model_dump(exclude_unset=True)

    validar_no_nulos(cambios)
    aplicar_cambios(servicio, cambios)

    return guardar(db, servicio)


# PREMIOS


@router.post(
    "/premios",
    response_model=PremioOut,
    status_code=201,
)
def crear_premio(datos: PremioIn, db: DbSesion):
    validar_servicio_premio(db, datos.servicio_id)

    premio = Premio(**datos.model_dump())

    return guardar(db, premio)


@router.get(
    "/premios",
    response_model=list[PremioOut],
)
def listar_premios(db: DbSesion):
    return db.scalars(select(Premio)).all()


@router.patch(
    "/premios/{id}",
    response_model=PremioOut,
)
def editar_premio(
    id: int,
    datos: PremioUpdate,
    db: DbSesion,
):
    premio = db.get(Premio, id)

    if premio is None:
        raise HTTPException(
            status_code=404,
            detail="Premio no encontrado",
        )

    cambios = datos.model_dump(exclude_unset=True)

    validar_no_nulos(
        cambios,
        campos_opcionales=(
            "descuento_porcentaje",
            "servicio_id",
        ),
    )

    datos_actuales = PremioOut.model_validate(premio).model_dump(exclude={"id"})

    datos_actuales.update(cambios)

    try:
        premio_validado = PremioIn.model_validate(datos_actuales)
    except ValidationError as exc:
        raise HTTPException(
            status_code=422,
            detail=exc.errors(
                include_context=False,
                include_url=False,
                include_input=False,
            ),
        ) from exc

    validar_servicio_premio(db, premio_validado.servicio_id)

    aplicar_cambios(premio, premio_validado.model_dump())

    return guardar(db, premio)
