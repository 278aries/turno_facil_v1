import pytest

from app.main import app


def test_frontend_se_sirve(client):
    # si el bloque FRONTEND de main.py está desactivado, no hay nada que probar
    if not any(getattr(r, "path", "") == "/app" for r in app.routes):
        pytest.skip("frontend desactivado")
    r = client.get("/app/")
    assert r.status_code == 200
    assert "Turno Fácil" in r.text
    assert client.get("/app/app.js").status_code == 200
    raiz = client.get("/", follow_redirects=False)
    assert raiz.status_code == 307
    assert raiz.headers["location"] == "/app/"