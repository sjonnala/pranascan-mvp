# Protocol Buffers Primer

## Why It Matters

The contract between `service-core` and `service-intelligence` is defined in `.proto` files. If those contracts change, both Java and Python code generation paths matter.

## Learn First

- Messages define typed payloads.
- `service` blocks define RPC methods.
- `optional`, `repeated`, and `oneof` are the three field patterns you will see most in this repo.
- Generated code is not hand-written business logic. The `.proto` file is the source of truth.

## Repo Examples

- [`../../../service-core/src/main/proto/scan_intelligence.proto`](../../../service-core/src/main/proto/scan_intelligence.proto) defines the cross-service scan evaluation contract, including `FrameSample`, `ScanEvaluationRequest`, `ScanEvaluationResponse`, `optional` numeric fields, and a `oneof` media payload.
- [`../../../service-core/src/main/proto/health_result_lifecycle.proto`](../../../service-core/src/main/proto/health_result_lifecycle.proto) defines a second gRPC contract exposed by `service-core`.
- [`../../../service-intelligence/scan_intelligence_pb2.py`](../../../service-intelligence/scan_intelligence_pb2.py) and [`../../../service-intelligence/scan_intelligence_pb2_grpc.py`](../../../service-intelligence/scan_intelligence_pb2_grpc.py) are generated Python artifacts from that schema.
- [`../../../service-core/pom.xml`](../../../service-core/pom.xml) configures Java proto and gRPC stub generation with the protobuf Maven plugin.

## First Pass

- Read `scan_intelligence.proto` slowly and map each field to a real concern in the scan pipeline.
- Pay special attention to `oneof media_payload`, because it explains why the request can carry either image bytes or video bytes but not both.
- Treat generated files as outputs you inspect, not files you edit directly.
