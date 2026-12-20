# Alembic Primer

## Why It Matters

Alembic is the schema migration tool for the Python service. If you change models or tables in `service-intelligence`, this is how schema history stays reproducible.

## Learn First

- `alembic/env.py` wires Alembic to your SQLAlchemy metadata.
- Version scripts under `alembic/versions/` are the real migration history.
- `alembic upgrade head` moves the database to the latest version.

## Repo Examples

- [`../../../service-intelligence/alembic/env.py`](../../../service-intelligence/alembic/env.py) points Alembic at the async database URL and the shared `Base.metadata`.
- [`../../../service-intelligence/alembic/versions/001_initial_schema.py`](../../../service-intelligence/alembic/versions/001_initial_schema.py) through the later `00x_*.py` files show the migration history for the Python service.
- [`../../../service-intelligence/README.md`](../../../service-intelligence/README.md) documents the normal local command sequence, including `alembic upgrade head`.
- [`../../../service-intelligence/app/config.py`](../../../service-intelligence/app/config.py) supplies the database URL Alembic reads through settings.

## First Pass

- Read `env.py` once so you understand how Alembic sees the application's metadata.
- Then scan the version files only by purpose and ordering, not line by line.
- When you change persistence models, think in pairs: model update plus migration script.
