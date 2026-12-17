from concurrent.futures import ThreadPoolExecutor
from datetime import UTC, datetime, timedelta

from fastapi.testclient import TestClient

from app.main import app
from tests.test_turnos import _cliente, _estilista, _pasar_al_pasado, _saldo


def test_canje_con_saldo_y_sin_doble_gasto(client, admin):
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
    premio = client.post(
        "/admin/premios",
        headers=admin,
        json={
            "nombre": "5%",
            "puntos_requeridos": 2,
            "tipo": "descuento",
            "descuento_porcentaje": 5,
        },
    ).json()
    est_id, est = _estilista(client, admin)
    cli_id, cli = _cliente(client)
    _, otro_cli = _cliente(client)

    # sin puntos no se puede canjear
    assert (
        client.post(
            "/canjes", headers=cli, json={"premio_id": premio["id"]}
        ).status_code
        == 409
    )
    assert (
        client.post("/canjes", headers=cli, json={"premio_id": 999999}).status_code
        == 404
    )

    # el turno realizado acredita 2 puntos
    turno = client.post(
        "/turnos",
        headers=cli,
        json={
            "estilista_id": est_id,
            "fecha_hora": (datetime.now(UTC) + timedelta(days=3)).isoformat(),
            "servicio_ids": [srv["id"]],
        },
    ).json()
    _pasar_al_pasado(turno["id"])
    client.post(f"/turnos/{turno['id']}/realizar", headers=est)
    assert client.get("/puntos", headers=cli).json()["saldo"] == 2

    # dos canjes a la vez con saldo para uno solo: gana exactamente uno
    def canjear(_):
        with TestClient(app) as c:
            return c.post(
                "/canjes", headers=cli, json={"premio_id": premio["id"]}
            ).status_code

    with ThreadPoolExecutor(2) as pool:
        resultados = sorted(pool.map(canjear, range(2)))
    assert resultados == [201, 409]
    assert _saldo(cli_id) == 0

    historial = client.get("/puntos", headers=cli).json()
    assert [m["puntos"] for m in historial["movimientos"]] == [-2, 2]
    # el historial es propio
    assert client.get("/puntos", headers=otro_cli).json()["movimientos"] == []
    # premios inactivos no se ofrecen ni se canjean
    client.patch(
        f"/admin/premios/{premio['id']}", headers=admin, json={"activo": False}
    )
    assert premio["id"] not in [
        p["id"] for p in client.get("/premios", headers=cli).json()
    ]
