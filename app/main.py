from contextlib import asynccontextmanager

from fastapi import FastAPI
from slowapi import _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded
from sqlalchemy import select

from app.config import settings
from app.database import SessionLocal
from app.models import Rol, Usuario
from app.routers import admin, auth, puntos, turnos
from app.security import hash_password, limiter


def crear_admin_inicial():
    with SessionLocal() as db:
        existe = db.scalar(select(Usuario).where(Usuario.email == settings.admin_email))
        if existe is None:
            db.add(
                Usuario(
                    nombre="Administrador",
                    email=settings.admin_email.lower(),
                    password_hash=hash_password(settings.admin_password),
                    rol=Rol.administrador,
                )
            )
            db.commit()


@asynccontextmanager
async def lifespan(app: FastAPI):
    crear_admin_inicial()
    yield


app = FastAPI(title="Turno Fácil", lifespan=lifespan)
app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)
app.include_router(auth.router)
app.include_router(admin.router)
app.include_router(turnos.router)
app.include_router(puntos.router)


# ---------------------------------------------------------------------------
# INICIO FRONTEND (opcional): interfaz web servida en /app/ (y / redirige a /app/).
#
# Para DESACTIVARLO:
#   1. Comentar este bloque completo, desde "INICIO FRONTEND" hasta "FIN FRONTEND"
#      (la función montar_frontend y la llamada montar_frontend() del final).
#      Sus imports están dentro de la función: no hay nada más que tocar arriba.
#   2. Opcional: borrar la carpeta app/static/ y tests/test_frontend.py.
# La API (/docs, /login, /turnos, ...) no depende de este bloque y los tests
# siguen pasando: test_frontend.py se omite solo si /app no está montado.
#
# Para REACTIVARLO: descomentar el bloque y verificar que existe app/static/
# (si falta, la API arranca igual, pero /app/ no se sirve).
# ---------------------------------------------------------------------------
def montar_frontend():
    from pathlib import Path

    from fastapi.responses import RedirectResponse
    from fastapi.staticfiles import StaticFiles

    carpeta = Path(__file__).parent / "static"
    if not carpeta.is_dir():
        return
    app.mount("/app", StaticFiles(directory=carpeta, html=True), name="static")

    @app.get("/", include_in_schema=False)
    def raiz():
        return RedirectResponse("/app/")


montar_frontend()
# FIN FRONTEND
# ---------------------------------------------------------------------------


@app.get("/health")
def health():
    return {"status": "ok"}
