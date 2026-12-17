from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.responses import JSONResponse
from slowapi import _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded
from sqlalchemy import select
from sqlalchemy.exc import DataError

from app.config import settings
from app.database import SessionLocal
from app.models import Rol, Usuario
from app.routers import admin, auth, puntos, turnos
from app.security import hash_password, limiter


def crear_admin_inicial():
    with SessionLocal() as db:
        email_admin = settings.admin_email.lower()
        existe = db.scalar(select(Usuario).where(Usuario.email == email_admin))
        if existe is None:
            db.add(
                Usuario(
                    nombre="Administrador",
                    email=email_admin,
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


@app.exception_handler(DataError)
def dato_fuera_de_rango(request, exc):
    return JSONResponse({"detail": "Valor fuera de rango"}, status_code=422)


app.include_router(auth.router)
app.include_router(admin.router)
app.include_router(turnos.router)
app.include_router(puntos.router)



@app.get("/health")
def health():
    return {"status": "ok"}
