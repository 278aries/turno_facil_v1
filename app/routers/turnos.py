from datetime import UTC, datetime, timedelta
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select

from app.database import DbSesion
from app.models import (
    EstadoTurno,
    MovimientoPuntos,
    Rol,
    Servicio,
    Turno,
    TurnoServicio,
    Usuario,
)
from app.schemas import EstilistaPublico, ServicioOut, TurnoIn, TurnoOut
from app.security import UsuarioActual, requiere_rol

router = APIRouter(tags=["turnos"])

ClienteActual = Annotated[Usuario, Depends(requiere_rol(Rol.cliente))]
EstilistaActual = Annotated[Usuario, Depends(requiere_rol(Rol.estilista))]
ClienteOAdmin = Annotated[
    Usuario, Depends(requiere_rol(Rol.cliente, Rol.administrador))
]


def _fin(turno: Turno) -> datetime:
    # usa la duración actual del servicio; si se edita después, el fin del turno cambia
    minutos = sum(ts.servicio.duracion_min for ts in turno.servicios)
    return turno.fecha_hora + timedelta(minutes=minutos)


@router.get("/servicios", response_model=list[ServicioOut])
def catalogo_servicios(_: UsuarioActual, db: DbSesion):
    return db.scalars(
        select(Servicio).where(Servicio.activo).order_by(Servicio.nombre)
    ).all()


@router.get("/estilistas", response_model=list[EstilistaPublico])
def catalogo_estilistas(_: UsuarioActual, db: DbSesion):
    return db.scalars(
        select(Usuario)
        .where(Usuario.rol == Rol.estilista, Usuario.activo)
        .order_by(Usuario.nombre)
    ).all()


@router.post("/turnos", response_model=TurnoOut, status_code=201)
def reservar(datos: TurnoIn, cliente: ClienteActual, db: DbSesion):
    if datos.fecha_hora <= datetime.now(UTC):
        raise HTTPException(
            status.HTTP_422_UNPROCESSABLE_CONTENT, "No se puede reservar en el pasado"
        )

    # el bloqueo serializa las reservas del mismo estilista (evita solapamientos por carrera)
    estilista = db.get(Usuario, datos.estilista_id, with_for_update=True)
    if estilista is None or estilista.rol != Rol.estilista or not estilista.activo:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Estilista no encontrado")

    servicios = db.scalars(
        select(Servicio).where(Servicio.id.in_(datos.servicio_ids), Servicio.activo)
    ).all()
    if len(servicios) != len(datos.servicio_ids):
        raise HTTPException(
            status.HTTP_422_UNPROCESSABLE_CONTENT,
            "Algún servicio no existe o está inactivo",
        )

    inicio = datos.fecha_hora
    fin = inicio + timedelta(minutes=sum(s.duracion_min for s in servicios))
    existentes = db.scalars(
        select(Turno).where(
            Turno.estilista_id == estilista.id,
            Turno.estado == EstadoTurno.reservado,
            Turno.fecha_hora < fin,
        )
    ).all()
    if any(_fin(t) > inicio for t in existentes):
        raise HTTPException(
            status.HTTP_409_CONFLICT, "El estilista ya tiene un turno en ese horario"
        )

    turno = Turno(
        fecha_hora=inicio,
        cliente_id=cliente.id,
        estilista_id=estilista.id,
        servicios=[
            TurnoServicio(
                servicio_id=s.id, precio_aplicado=s.precio, puntos=s.puntos_otorgados
            )
            for s in servicios
        ],
    )
    db.add(turno)
    db.commit()
    return turno


@router.get("/turnos", response_model=list[TurnoOut])
def listar_turnos(usuario: UsuarioActual, db: DbSesion):
    consulta = select(Turno).order_by(Turno.fecha_hora.desc())
    if usuario.rol == Rol.cliente:
        consulta = consulta.where(Turno.cliente_id == usuario.id)
    elif usuario.rol == Rol.estilista:
        consulta = consulta.where(Turno.estilista_id == usuario.id)
    return db.scalars(consulta).all()


@router.post("/turnos/{turno_id}/cancelar", response_model=TurnoOut)
def cancelar(turno_id: int, usuario: ClienteOAdmin, db: DbSesion):
    turno = db.get(Turno, turno_id, with_for_update=True)
    if turno is None or (usuario.rol == Rol.cliente and turno.cliente_id != usuario.id):
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Turno no encontrado")
    if turno.estado != EstadoTurno.reservado:
        raise HTTPException(
            status.HTTP_409_CONFLICT, f"El turno ya está {turno.estado.value}"
        )
    turno.estado = EstadoTurno.cancelado
    db.commit()
    return turno


@router.post("/turnos/{turno_id}/realizar", response_model=TurnoOut)
def realizar(turno_id: int, estilista: EstilistaActual, db: DbSesion):
    turno = db.get(Turno, turno_id, with_for_update=True)
    if turno is None or turno.estilista_id != estilista.id:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Turno no encontrado")
    if turno.estado != EstadoTurno.reservado:
        raise HTTPException(
            status.HTTP_409_CONFLICT, f"El turno ya está {turno.estado.value}"
        )
    if turno.fecha_hora > datetime.now(UTC):
        raise HTTPException(status.HTTP_409_CONFLICT, "El turno todavía no empezó")
    turno.estado = EstadoTurno.realizado
    puntos = sum(ts.puntos for ts in turno.servicios)
    if puntos > 0:
        db.add(
            MovimientoPuntos(
                usuario_id=turno.cliente_id,
                puntos=puntos,
                motivo=f"Turno #{turno.id} realizado",
                turno_id=turno.id,
            )
        )
    db.commit()
    return turno
