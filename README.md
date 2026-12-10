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
