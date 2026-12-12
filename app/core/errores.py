"""Errores de dominio y su traducción a respuestas HTTP ({"detail": ...})."""

from fastapi import FastAPI, Request, status
from fastapi.responses import JSONResponse


class DominioError(Exception):
    """Error de reglas de negocio con un mensaje para el usuario."""

    status_code = status.HTTP_400_BAD_REQUEST

    def __init__(self, detail: str) -> None:
        super().__init__(detail)
        self.detail = detail


class NoEncontradoError(DominioError):
    status_code = status.HTTP_404_NOT_FOUND


class ConflictoError(DominioError):
    status_code = status.HTTP_409_CONFLICT


class DatosInvalidosError(DominioError):
    status_code = status.HTTP_422_UNPROCESSABLE_CONTENT


def _manejar(request: Request, exc: DominioError) -> JSONResponse:
    return JSONResponse(status_code=exc.status_code, content={"detail": exc.detail})


def registrar_manejadores(app: FastAPI) -> None:
    app.add_exception_handler(DominioError, _manejar)
