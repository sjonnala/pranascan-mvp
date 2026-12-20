# Pydantic v2 Primer

## Why It Matters

Pydantic defines both the Python service configuration model and the scan payload schemas that compute logic consumes.

## Learn First

- `BaseModel` for request and domain-adjacent validation.
- `Field(...)` for type constraints and descriptions.
- `field_validator` and `model_validator` for cross-field or post-parse checks.
- `BaseSettings` from `pydantic-settings` for environment-driven configuration.

## Repo Examples

- [`../../../service-intelligence/app/schemas/scan.py`](../../../service-intelligence/app/schemas/scan.py) shows `BaseModel`, `Field`, constrained numeric ranges, enums, and a `field_validator` for allowed flags.
- [`../../../service-intelligence/app/config.py`](../../../service-intelligence/app/config.py) uses `BaseSettings` and a `model_validator` to block insecure production configuration.
- [`../../../service-intelligence/app/grpc_runtime.py`](../../../service-intelligence/app/grpc_runtime.py) converts proto requests into the `ScanResultSubmit` schema before evaluation.
- [`../../../service-intelligence/tests/conftest.py`](../../../service-intelligence/tests/conftest.py) mutates runtime settings during tests, which is useful context for how `settings` is actually consumed.

## First Pass

- Read `scan.py` first because it is the easiest Pydantic v2 file in the repo to reason about.
- Then read `config.py` to see the settings side of the library.
- When debugging validation failures, separate schema constraints from business-rule checks in service code.
