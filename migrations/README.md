# Migraciones — política *solo hacia adelante* (forward-only)

El esquema de la base se crea y modifica **solo** con migraciones de Alembic (nunca con
`create_all()`), y las migraciones **nunca se revierten**.

## Por qué no hay `downgrade`

- Revertir una migración en una base con datos suele perderlos (columnas o tablas borradas).
- Los downgrades casi nunca se prueban, así que dan una falsa sensación de seguridad.
- Corregir con una migración nueva deja el historial completo y se prueba igual que cualquier otra.

Por eso el template (`script.py.mako`) genera un `downgrade()` que lanza `NotImplementedError`,
y `tests/test_migraciones.py` falla si alguna migración define una reversión real.

## Cómo crear una migración

```bash
docker compose up -d db                       # base local en 127.0.0.1:5433
alembic upgrade head                          # dejar la base al día
# ... modificar los modelos en app/models/ ...
alembic revision --autogenerate -m "descripcion corta"
```

Revisar siempre el archivo generado en `migrations/versions/`: Alembic no detecta todo
(por ejemplo, restricciones de exclusión o extensiones) y hay que completarlo a mano.

## Cómo corregir un error

- **Nunca** editar una migración que ya se aplicó fuera de tu máquina: crear una nueva que corrija.
- Cambios de esquema compatibles con la versión anterior de la API (*expand → contract*):
  1. agregar la columna nueva como nullable,
  2. completar los datos (backfill),
  3. agregar la restricción o borrar lo viejo en una migración posterior.

## Cómo volver atrás

- **Desarrollo:** recrear la base desde cero con `docker compose down -v && docker compose up -d --build`.
- **Otros entornos:** migración correctiva hacia adelante o, si hubo pérdida de datos, restaurar el
  backup (`pg_dump`) tomado antes de migrar.

Un intento de `alembic downgrade` falla con el mensaje
"Migraciones solo hacia adelante: crear una nueva migración para corregir" y no modifica la base.
