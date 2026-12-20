# FastAPI Primer

## Why It Matters

`service-intelligence` is a FastAPI app, even though its public HTTP surface is intentionally small. FastAPI owns app startup, middleware, docs routing, and the process that also hosts the gRPC server.

## Learn First

- App factory pattern with `FastAPI(...)`.
- Lifespan hooks for startup and shutdown.
- Middleware layering for CORS, timing, headers, and audit behavior.
- Dependency helpers such as database session providers, even when the route surface is thin.

## Repo Examples

- [`../../../service-intelligence/app/main.py`](../../../service-intelligence/app/main.py) is the app factory and the best FastAPI entrypoint in the repo.
- [`../../../service-intelligence/app/main.py`](../../../service-intelligence/app/main.py) uses a lifespan context to bootstrap state and start or stop the gRPC server.
- [`../../../service-intelligence/app/middleware/timing.py`](../../../service-intelligence/app/middleware/timing.py), [`../../../service-intelligence/app/middleware/security_headers.py`](../../../service-intelligence/app/middleware/security_headers.py), and [`../../../service-intelligence/app/middleware/audit_log.py`](../../../service-intelligence/app/middleware/audit_log.py) show the middleware stack.
- [`../../../service-intelligence/app/database.py`](../../../service-intelligence/app/database.py) provides the `get_db()` dependency helper that future routes can use for async sessions.

## First Pass

- Read `app/main.py` first because it explains the whole service shape.
- Notice that the service is internal-only right now: HTTP is mostly for root and health, while compute traffic goes through gRPC.
- Treat FastAPI here as application runtime infrastructure, not just route decorators.
