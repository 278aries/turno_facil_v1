from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import func, select

from app.database import DbSesion
from app.models import Canje, MovimientoPuntos, Premio, Rol, Usuario
from app.schemas import CanjeIn, CanjeOut, PremioOut, PuntosOut
from app.security import UsuarioActual, requiere_rol

router = APIRouter(tags=["puntos"])

ClienteActual = Annotated[Usuario, Depends(requiere_rol(Rol.cliente))]


def _saldo(db: DbSesion, usuario_id: int) -> int:
    return db.scalar(
        select(func.coalesce(func.sum(MovimientoPuntos.puntos), 0)).where(
            MovimientoPuntos.usuario_id == usuario_id
        )
    )


@router.get("/premios", response_model=list[PremioOut])
def catalogo_premios(_: UsuarioActual, db: DbSesion):
    return db.scalars(
        select(Premio).where(Premio.activo).order_by(Premio.puntos_requeridos)
    ).all()


@router.get("/puntos", response_model=PuntosOut)
def mis_puntos(cliente: ClienteActual, db: DbSesion):
    movimientos = db.scalars(
        select(MovimientoPuntos)
        .where(MovimientoPuntos.usuario_id == cliente.id)
        .order_by(MovimientoPuntos.id.desc())
    ).all()
    return PuntosOut(saldo=_saldo(db, cliente.id), movimientos=movimientos)


@router.post("/canjes", response_model=CanjeOut, status_code=201)
def canjear(datos: CanjeIn, cliente: ClienteActual, db: DbSesion):
    premio = db.get(Premio, datos.premio_id)
    if premio is None or not premio.activo:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Premio no encontrado")

    # bloquea al cliente: dos canjes simultáneos no pueden gastar el mismo saldo
    db.execute(select(Usuario.id).where(Usuario.id == cliente.id).with_for_update())
    saldo = _saldo(db, cliente.id)
    if saldo < premio.puntos_requeridos:
        raise HTTPException(
            status.HTTP_409_CONFLICT,
            f"Saldo insuficiente: tienes {saldo} y el premio cuesta {premio.puntos_requeridos}",
        )

    canje = Canje(
        usuario_id=cliente.id,
        premio_id=premio.id,
        puntos_usados=premio.puntos_requeridos,
    )
    db.add(canje)
    db.flush()
    db.add(
        MovimientoPuntos(
            usuario_id=cliente.id,
            puntos=-premio.puntos_requeridos,
            motivo=f"Canje: {premio.nombre}",
            canje_id=canje.id,
        )
    )
    db.commit()
    return canje
