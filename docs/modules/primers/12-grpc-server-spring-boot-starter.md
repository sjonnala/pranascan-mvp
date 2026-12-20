# grpc-server-spring-boot-starter Primer

## Why It Matters

This library is how `service-core` exposes its own gRPC server. It is separate from the plain grpc-java client channel used to call `service-intelligence`.

## Learn First

- The starter auto-wires a gRPC server into Spring Boot.
- `@GrpcService` is the key annotation for exposing a service implementation.
- The proto contract still defines the API shape; the starter mainly handles server integration with Spring.

## Repo Examples

- [`../../../service-core/pom.xml`](../../../service-core/pom.xml) adds `grpc-server-spring-boot-starter` and the grpc-java dependencies.
- [`../../../service-core/src/main/resources/application.yml`](../../../service-core/src/main/resources/application.yml) sets `grpc.server.port` to `9090`.
- [`../../../service-core/src/main/java/com/pranapulse/core/business/grpc/HealthResultLifecycleGrpcService.java`](../../../service-core/src/main/java/com/pranapulse/core/business/grpc/HealthResultLifecycleGrpcService.java) is the clearest example of a Spring-managed gRPC service implementation using `@GrpcService`.
- [`../../../service-core/src/main/proto/health_result_lifecycle.proto`](../../../service-core/src/main/proto/health_result_lifecycle.proto) is the schema that service implementation fulfills.

## First Pass

- Do not conflate the roles: the starter powers the server surface in `service-core`, while `ManagedChannel` code handles `service-core` as a client.
- Read the proto file first, then the `@GrpcService` implementation.
- When something fails at startup, check dependency wiring and `grpc.server.port` before debugging business logic.
