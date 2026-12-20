# SQLAlchemy 2.0 Async Primer

## Why It Matters

The Python service uses SQLAlchemy's async engine and async sessions for persistence. The patterns are close to normal SQLAlchemy, but the session lifecycle and transaction boundaries are different.

## Learn First

- `create_async_engine` and `async_sessionmaker`.
- `AsyncSession` lifecycle with `async with`.
- Explicit transaction ownership and commit/rollback boundaries.
- ORM models with `Mapped[...]` and `mapped_column(...)`.

## Repo Examples

- [`../../../service-intelligence/app/database.py`](../../../service-intelligence/app/database.py) creates the async engine, async session factory, and the shared transaction helpers.
- [`../../../service-intelligence/app/models/audit.py`](../../../service-intelligence/app/models/audit.py) shows the SQLAlchemy 2.0 declarative style with `Mapped` and `mapped_column`.
- [`../../../service-intelligence/app/services/audit_service.py`](../../../service-intelligence/app/services/audit_service.py) shows a simple async insert path with `db.add(...)` and `await db.flush()`.
- [`../../../service-intelligence/app/middleware/audit_log.py`](../../../service-intelligence/app/middleware/audit_log.py) demonstrates opening an async transaction scope from middleware and ensuring audit writes do not break the main request flow.

## First Pass

- Read `database.py` before reading any model or service file.
- Notice that the current repo mostly demonstrates session lifecycle and writes, not large query composition yet.
- If you add new DB-backed FastAPI behavior, reuse the shared transaction helpers instead of inventing another session pattern.
