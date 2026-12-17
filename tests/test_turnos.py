import uuid
from datetime import UTC, datetime, timedelta

from sqlalchemy import func, select

from app.database import SessionLocal
from app.models import MovimientoPuntos, Turno

CLAVE = "clave-segura-1"


def _email():
    return f"{uuid.uuid4().hex[:8]}@test.com"


def _login(client, email):
    r = client.post("/login", data={"username": email, "password": CLAVE})
    return {"Authorization": f"Bearer {r.json()['access_token']}"}


def _cliente(client):
    email = _email()
    r = client.post(
        "/registro", json={"nombre": "Cli", "email": email, "password": CLAVE}
    )
    return r.json()["id"], _login(client, email)


def _estilista(client, admin):
    email = _email()
    r = client.post(
        "/admin/estilistas",
        headers=admin,
        json={"nombre": "Est", "email": email, "password": CLAVE},
    )
    return r.json()["id"], _login(client, email)


def _saldo(usuario_id):
    with SessionLocal() as db:
        return db.scalar(
            select(func.coalesce(func.sum(MovimientoPuntos.puntos), 0)).where(
                MovimientoPuntos.usuario_id == usuario_id
            )
        )


def _pasar_al_pasado(turno_id):
    with SessionLocal() as db:
        db.get(Turno, turno_id).fecha_hora = datetime.now(UTC) - timedelta(hours=1)
        db.commit()


def test_flujo_de_turnos(client, admin):
    srv = client.post(
        "/admin/servicios",
        headers=admin,
        json={
            "nombre": "Corte",
            "precio": "1000",
            "duracion_min": 30,
            "puntos_otorgados": 2,
        },
    ).json()
    est_id, est = _estilista(client, admin)
    otro_est_id, otro_est = _estilista(client, admin)
    cli_id, cli = _cliente(client)
    _, otro_cli = _cliente(client)

    inicio = (datetime.now(UTC) + timedelta(days=2)).replace(microsecond=0)

    def reservar(headers, cuando, estilista=est_id):
        return client.post(
            "/turnos",
            headers=headers,
            json={
                "estilista_id": estilista,
                "fecha_hora": cuando.isoformat(),
                "servicio_ids": [srv["id"]],
            },
        )

    ok = reservar(cli, inicio)
    assert ok.status_code == 201
    turno_id = ok.json()["id"]

    # RF-04: solapado, pasado y sin zona horaria
    assert reservar(otro_cli, inicio + timedelta(minutes=10)).status_code == 409
    assert reservar(otro_cli, inicio - timedelta(days=5)).status_code == 422
    assert reservar(otro_cli, inicio + timedelta(days=1)).status_code == 201
    # justo al terminar el anterior, sí se puede; con otro estilista, también
    assert reservar(otro_cli, inicio + timedelta(minutes=30)).status_code == 201
    assert reservar(otro_cli, inicio, otro_est_id).status_code == 201
    sin_tz = client.post(
        "/turnos",
        headers=cli,
        json={
            "estilista_id": est_id,
            "fecha_hora": "2030-01-01T10:00:00",
            "servicio_ids": [srv["id"]],
        },
    )
    assert sin_tz.status_code == 422

    # propiedad: otro cliente no ve ni cancela; otro estilista no realiza
    assert (
        client.post(f"/turnos/{turno_id}/cancelar", headers=otro_cli).status_code == 404
    )
    assert (
        client.post(f"/turnos/{turno_id}/realizar", headers=otro_est).status_code == 404
    )
    assert client.post(f"/turnos/{turno_id}/realizar", headers=cli).status_code == 403
    assert [t["id"] for t in client.get("/turnos", headers=cli).json()] == [turno_id]

    assert reservar(cli, inicio, 10**12).status_code == 422
    assert client.post(f"/turnos/{turno_id}/realizar", headers=est).status_code == 409
    _pasar_al_pasado(turno_id)

    # RF-06: puntos una sola vez
    assert (
        client.post(f"/turnos/{turno_id}/realizar", headers=est).json()["estado"]
        == "realizado"
    )
    assert client.post(f"/turnos/{turno_id}/realizar", headers=est).status_code == 409
    assert client.post(f"/turnos/{turno_id}/cancelar", headers=cli).status_code == 409
    assert _saldo(cli_id) == 2

    # RF-05: el admin cancela cualquier turno reservado
    pendiente = client.get("/turnos", headers=otro_cli).json()[0]["id"]
    cancelado = client.post(f"/turnos/{pendiente}/cancelar", headers=admin)
    assert cancelado.json()["estado"] == "cancelado"
    # un turno cancelado libera el horario
    assert (
        reservar(
            cli, datetime.fromisoformat(cancelado.json()["fecha_hora"])
        ).status_code
        == 201
    )
