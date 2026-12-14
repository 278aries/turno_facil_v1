#  (Paso 3): fixtures base compartidas (client y cabecera admin)
# y desactivación del rate limiter únicamente durante la suite de pytest.
import pytest
from fastapi.testclient import TestClient

from app.config import settings
from app.main import app
from app.security import limiter

# Los tests ejecutan múltiples /login seguidos; el límite 429 se prueba contra la API
limiter.enabled = False


@pytest.fixture(scope="module")
def client():
    with TestClient(app) as c:
        yield c


@pytest.fixture(scope="module")
def admin(client):
    r = client.post(
        "/login",
        data={"username": settings.admin_email, "password": settings.admin_password},
    )
    return {"Authorization": f"Bearer {r.json()['access_token']}"}
