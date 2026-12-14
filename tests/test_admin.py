from uuid import uuid4

import pytest

# FIXTURES: datos auxiliares para las pruebas


@pytest.fixture
def estilista(client, admin):
    respuesta = client.post(
        "/admin/estilistas",
        headers=admin,
        json={
            "nombre": "Estilista de prueba",
            "email": f"{uuid4().hex}@example.com",
            "password": "ClavePrueba123",
        },
    )

    assert respuesta.status_code == 201
    return respuesta.json()


@pytest.fixture
def servicio(client, admin):
    respuesta = client.post(
        "/admin/servicios",
        headers=admin,
        json={
            "nombre": "Corte de prueba",
            "precio": 10000,
            "duracion_min": 30,
            "puntos_otorgados": 50,
        },
    )

    assert respuesta.status_code == 201
    return respuesta.json()


@pytest.fixture
def premio(client, admin):
    respuesta = client.post(
        "/admin/premios",
        headers=admin,
        json={
            "nombre": "Descuento de prueba",
            "puntos_requeridos": 200,
            "tipo": "descuento",
            "descuento_porcentaje": 20,
        },
    )

    assert respuesta.status_code == 201
    return respuesta.json()


# SEGURIDAD Y PERMISOS


@pytest.mark.parametrize(
    "ruta",
    [
        "/admin/estilistas",
        "/admin/servicios",
        "/admin/premios",
    ],
)
def test_sin_autenticacion(client, ruta):
    respuesta = client.get(ruta)

    assert respuesta.status_code == 401


@pytest.mark.parametrize("rol", ["cliente", "estilista"])
def test_usuario_sin_permisos(client, admin, rol):
    datos = {
        "nombre": "Usuario de prueba",
        "email": f"{uuid4().hex}@example.com",
        "password": "ClavePrueba123",
    }

    if rol == "cliente":
        registro = client.post("/registro", json=datos)
    else:
        registro = client.post(
            "/admin/estilistas",
            headers=admin,
            json=datos,
        )

    assert registro.status_code == 201

    login = client.post(
        "/login",
        data={
            "username": datos["email"],
            "password": datos["password"],
        },
    )

    assert login.status_code == 200

    token = login.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    for recurso in ("estilistas", "servicios", "premios"):
        ruta = f"/admin/{recurso}"

        assert client.get(ruta, headers=headers).status_code == 403

        assert client.post(ruta, headers=headers, json={}).status_code == 403

        assert client.patch(f"{ruta}/1", headers=headers, json={}).status_code == 403


# ESTILISTAS


def test_crear_y_listar_estilista(client, admin, estilista):
    assert estilista["rol"] == "estilista"
    assert estilista["activo"] is True
    assert "password" not in estilista
    assert "password_hash" not in estilista

    respuesta = client.get(
        "/admin/estilistas",
        headers=admin,
    )

    assert respuesta.status_code == 200

    assert any(item["id"] == estilista["id"] for item in respuesta.json())


def test_email_duplicado(client, admin, estilista):
    respuesta = client.post(
        "/admin/estilistas",
        headers=admin,
        json={
            "nombre": "Duplicado",
            "email": estilista["email"],
            "password": "ClavePrueba123",
        },
    )

    assert respuesta.status_code == 409


def test_editar_estilista(client, admin, estilista):
    respuesta = client.patch(
        f"/admin/estilistas/{estilista['id']}",
        headers=admin,
        json={
            "nombre": "Nombre actualizado",
            "activo": False,
        },
    )

    assert respuesta.status_code == 200
    assert respuesta.json()["nombre"] == "Nombre actualizado"
    assert respuesta.json()["activo"] is False


# SERVICIOS


def test_crear_y_listar_servicio(client, admin, servicio):
    respuesta = client.get(
        "/admin/servicios",
        headers=admin,
    )

    assert respuesta.status_code == 200

    assert any(item["id"] == servicio["id"] for item in respuesta.json())


@pytest.mark.parametrize(
    "cambios",
    [
        {"precio": -500},
        {"duracion_min": 0},
        {"puntos_otorgados": -10},
        {"nombre": ""},
    ],
)
def test_servicio_invalido(client, admin, cambios):
    datos = {
        "nombre": "Servicio de prueba",
        "precio": 10000,
        "duracion_min": 30,
        "puntos_otorgados": 50,
    }

    datos.update(cambios)

    respuesta = client.post(
        "/admin/servicios",
        headers=admin,
        json=datos,
    )

    assert respuesta.status_code == 422


def test_editar_servicio(client, admin, servicio):
    respuesta = client.patch(
        f"/admin/servicios/{servicio['id']}",
        headers=admin,
        json={
            "duracion_min": 45,
            "puntos_otorgados": 75,
        },
    )

    assert respuesta.status_code == 200
    assert respuesta.json()["duracion_min"] == 45
    assert respuesta.json()["puntos_otorgados"] == 75
    assert respuesta.json()["nombre"] == servicio["nombre"]


def test_servicio_no_admite_nulos(client, admin, servicio):
    respuesta = client.patch(
        f"/admin/servicios/{servicio['id']}",
        headers=admin,
        json={"precio": None},
    )

    assert respuesta.status_code == 422


# PREMIOS


def test_crear_y_listar_premio(client, admin, premio):
    assert premio["tipo"] == "descuento"
    assert premio["descuento_porcentaje"] == 20

    respuesta = client.get(
        "/admin/premios",
        headers=admin,
    )

    assert respuesta.status_code == 200

    assert any(item["id"] == premio["id"] for item in respuesta.json())


def test_premio_servicio_gratis(client, admin, servicio):
    respuesta = client.post(
        "/admin/premios",
        headers=admin,
        json={
            "nombre": "Corte gratuito",
            "puntos_requeridos": 500,
            "tipo": "servicio_gratis",
            "servicio_id": servicio["id"],
        },
    )

    assert respuesta.status_code == 201
    assert respuesta.json()["servicio_id"] == servicio["id"]


@pytest.mark.parametrize(
    "cambios",
    [
        {"descuento_porcentaje": 150},
        {"descuento_porcentaje": 0},
        {"descuento_porcentaje": None},
        {"puntos_requeridos": -100},
        {"tipo": "servicio_gratis"},
        {
            "tipo": "servicio_gratis",
            "descuento_porcentaje": None,
            "servicio_id": 2147483647,
        },
    ],
)
def test_premio_invalido(client, admin, cambios):
    datos = {
        "nombre": "Premio de prueba",
        "puntos_requeridos": 200,
        "tipo": "descuento",
        "descuento_porcentaje": 20,
    }

    datos.update(cambios)

    respuesta = client.post(
        "/admin/premios",
        headers=admin,
        json=datos,
    )

    assert respuesta.status_code == 422


def test_editar_premio(client, admin, premio):
    respuesta = client.patch(
        f"/admin/premios/{premio['id']}",
        headers=admin,
        json={"descuento_porcentaje": 30},
    )

    assert respuesta.status_code == 200
    assert respuesta.json()["descuento_porcentaje"] == 30


def test_editar_premio_invalido(client, admin, premio):
    respuesta = client.patch(
        f"/admin/premios/{premio['id']}",
        headers=admin,
        json={"tipo": "servicio_gratis"},
    )

    assert respuesta.status_code == 422


def test_cambiar_tipo_premio(client, admin, premio, servicio):
    respuesta = client.patch(
        f"/admin/premios/{premio['id']}",
        headers=admin,
        json={
            "tipo": "servicio_gratis",
            "descuento_porcentaje": None,
            "servicio_id": servicio["id"],
        },
    )

    assert respuesta.status_code == 200
    assert respuesta.json()["tipo"] == "servicio_gratis"
    assert respuesta.json()["descuento_porcentaje"] is None
    assert respuesta.json()["servicio_id"] == servicio["id"]


# REGISTROS INEXISTENTES


@pytest.mark.parametrize(
    "recurso",
    ["estilistas", "servicios", "premios"],
)
def test_registro_inexistente(client, admin, recurso):
    respuesta = client.patch(
        f"/admin/{recurso}/2147483647",
        headers=admin,
        json={"activo": False},
    )

    assert respuesta.status_code == 404
