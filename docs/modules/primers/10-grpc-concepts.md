# gRPC Concepts Primer

## Why It Matters

The backend is split into a public REST boundary and a private compute boundary. `service-core` talks to `service-intelligence` over gRPC for scan evaluation.

## Learn First

- Unary RPC is the only pattern you need first in this repo.
- A client uses a channel and stub to call a remote method.
- Metadata is the gRPC equivalent of transport headers.
- Proto contracts and runtime wiring are separate concerns.

## Repo Examples

- [`../../../service-core/src/main/java/com/pranapulse/core/infrastructure/intelligence/IntelligenceServiceConfig.java`](../../../service-core/src/main/java/com/pranapulse/core/infrastructure/intelligence/IntelligenceServiceConfig.java) builds the client channel and attaches the `x-internal-service-token` metadata header.
- [`../../../service-core/src/main/java/com/pranapulse/core/infrastructure/intelligence/GrpcIntelligenceServiceGateway.java`](../../../service-core/src/main/java/com/pranapulse/core/infrastructure/intelligence/GrpcIntelligenceServiceGateway.java) makes a unary `EvaluateScan` call and maps the response back into domain objects.
- [`../../../service-intelligence/app/grpc_runtime.py`](../../../service-intelligence/app/grpc_runtime.py) hosts the async gRPC server and implements the same `EvaluateScan` RPC on the Python side.
- [`../../../docker-compose.yml`](../../../docker-compose.yml) and [`../../../service-core/src/main/resources/application.yml`](../../../service-core/src/main/resources/application.yml) show the expected ports and host wiring for local development.

## First Pass

- Start with the flow, not the framework details: mobile calls REST, `service-core` calls gRPC, `service-intelligence` returns compute results.
- Read the Java gateway and Python server side by side so the request and response mapping becomes obvious.
- Keep the metadata token in mind. It is a private service-to-service guard, not the user JWT.
