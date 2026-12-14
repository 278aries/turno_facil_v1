# (Paso 3): pruebas de integración de /registro, /login, /me y admin inicial
import uuid

from fastapi.testclient import TestClient

from app.config import settings
from app.main import app


def test_registro_login_y_me():
    with TestClient(app) as client:
        email = f"{uuid.uuid4().hex[:8]}@test.com"
        alta = {"nombre": "Ana", "email": email, "password": "clave-segura-1"}

        r = client.post("/registro", json=alta)
        assert r.status_code == 201
        assert r.json()["rol"] == "cliente"
        assert client.post("/registro", json=alta).status_code == 409

        mal = client.post(
            "/login", data={"username": email, "password": "otra-clave-1"}
        )
        assert mal.status_code == 401

        ok = client.post(
            "/login", data={"username": email, "password": alta["password"]}
        )
        assert ok.status_code == 200
        cabecera = {"Authorization": f"Bearer {ok.json()['access_token']}"}
        assert client.get("/me", headers=cabecera).json()["email"] == email
        assert client.get("/me").status_code == 401

        admin = client.post(
            "/login",
            data={
                "username": settings.admin_email,
                "password": settings.admin_password,
            },
        )
        assert admin.status_code == 200


# cubre el edge case de contraseñas > 72 bytes UTF-8 (422 en /registro,
# 401 y nunca 500 en /login) y el rechazo 401 ante tokens Bearer inválidos en /me
def test_password_larga_y_token_invalido(client):
    email = f"{uuid.uuid4().hex[:8]}@test.com"
    larga = {"nombre": "Ana", "email": email, "password": "á" * 40}
    assert client.post("/registro", json=larga).status_code == 422

    login_largo = client.post("/login", data={"username": email, "password": "á" * 40})
    assert login_largo.status_code == 401

    assert (
        client.get("/me", headers={"Authorization": "Bearer token-falso"}).status_code
        == 401
    )
