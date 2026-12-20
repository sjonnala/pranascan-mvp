# grpcio For Python Primer

## Why It Matters

`service-intelligence` runs its compute boundary with Python's async gRPC runtime, so this is the server implementation you need to understand when backend scan evaluation changes.

## Learn First

- `grpc.aio` is the async runtime.
- A servicer class implements the generated base contract.
- `ServicerContext` carries metadata and lets the server abort with a status code.
- Server start, bind, and shutdown are explicit runtime concerns.

## Repo Examples

- [`../../../service-intelligence/requirements.txt`](../../../service-intelligence/requirements.txt) pulls in `grpcio` and the rest of the Python runtime stack.
- [`../../../service-intelligence/app/grpc_runtime.py`](../../../service-intelligence/app/grpc_runtime.py) defines `ScanIntelligenceService`, validates internal metadata, converts proto requests into domain models, and starts the `grpc.aio.server`.
- [`../../../service-intelligence/tests/test_internal_intelligence.py`](../../../service-intelligence/tests/test_internal_intelligence.py) is a strong learning file because it exercises token validation, normal scan evaluation, and deep-dive contact-PPG behavior without needing a running server.
- [`../../../service-intelligence/app/main.py`](../../../service-intelligence/app/main.py) starts and stops the gRPC server from the FastAPI lifespan hook.

## First Pass

- Read `grpc_runtime.py` in three chunks: auth guard, request mapping, server bootstrap.
- Then read `test_internal_intelligence.py` to see what a valid request actually looks like.
- Focus on the runtime shape first. You do not need to memorize every gRPC status code to be productive here.
