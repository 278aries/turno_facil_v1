# Turno Fácil

API para gestionar turnos de una peluquería, con registro de servicios y programa de puntos canjeables. Proyecto del grupo CodeStyle.

Stack: FastAPI, PostgreSQL, SQLAlchemy, Alembic, JWT, bcrypt, slowapi, Pydantic Settings, Docker Compose.

## Cómo correrlo

Requisitos: Docker con Docker Compose.

```bash
cp .env.example .env      # y cambiar JWT_SECRET y ADMIN_PASSWORD
docker compose up -d --build
```

Un solo comando levanta la base de datos, aplica las migraciones y arranca la API.

- Aplicación web (opcional): http://localhost:8000/app/
- API: http://localhost:8000
- Documentación interactiva: http://localhost:8000/docs
- Estado: `GET /health`

Para apagar: `docker compose down` (agregar `-v` para borrar los datos).

## Variables de entorno

| Variable | Descripción |
| :--- | :--- |
| `DATABASE_URL` | Conexión a PostgreSQL. Compose la sobrescribe para apuntar al contenedor `db`. |
| `JWT_SECRET` | Clave para firmar los tokens. |
| `ADMIN_EMAIL` / `ADMIN_PASSWORD` | Administrador inicial, que se crea al arrancar si no existe. |

## Roles

| Rol | Alta |
| :--- | :--- |
| `cliente` | `POST /registro` |
| `estilista` | lo crea el administrador (`POST /admin/estilistas`) |
| `administrador` | se crea al arrancar con `ADMIN_EMAIL` |

## Endpoints

| Método y ruta | Rol | Descripción |
| :--- | :--- | :--- |
| `POST /registro` | público | Alta de cliente (5 por minuto) |
| `POST /login` | público | Devuelve el JWT; `username` es el email (5 por minuto) |
| `GET /me` | cualquiera | Usuario del token |
| `GET /servicios`, `GET /estilistas`, `GET /premios` | cualquiera | Catálogo de activos |
| `POST /turnos` | cliente | Reservar con estilista, fecha y servicios |
| `GET /turnos` | cualquiera | Cada rol ve lo suyo; el administrador ve todos |
| `POST /turnos/{id}/cancelar` | cliente (propios), administrador | Cancelar |
| `POST /turnos/{id}/realizar` | estilista (propios) | Marcar realizado y acreditar puntos |
| `GET /puntos` | cliente | Saldo e historial de movimientos |
| `POST /canjes` | cliente | Canjear un premio |
| `/admin/estilistas`, `/admin/servicios`, `/admin/premios` | administrador | Alta, listado y edición |

Autenticación: enviar `Authorization: Bearer <token>`.

## Desarrollo local

```bash
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\Activate.ps1
pip install -r requirements.txt
docker compose up -d db            # solo la base de datos
alembic upgrade head
uvicorn app.main:app --reload
```

Migraciones: tras cambiar `app/models.py`, generar una con `alembic revision --autogenerate -m "descripción"` y revisarla antes de aplicarla.

Calidad y pruebas (las pruebas usan la base de datos de `docker compose up -d db`):

```bash
ruff check .
pytest
```

## Estructura

```
app/
  main.py        aplicación y routers (bloque FRONTEND opcional)
  static/        frontend opcional (HTML, CSS y JS, sin build)
  config.py      variables de entorno
  database.py    conexión y sesión
  models.py      tablas
  schemas.py     entrada y salida de la API
  security.py    hash, JWT, roles y límite de peticiones
  routers/       auth, admin, turnos, puntos
alembic/         migraciones
tests/
```

## Reglas de negocio

- No se permiten turnos solapados del mismo estilista ni en el pasado.
- Los puntos de un turno se acreditan una sola vez, al marcarlo realizado.
- El saldo se calcula sumando los movimientos de puntos; nunca se edita a mano.
- El canje se hace en una transacción con bloqueo para evitar gastar dos veces el mismo saldo.


