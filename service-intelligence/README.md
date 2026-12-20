# Service Intelligence

`service-intelligence` is the FastAPI module for PranaPulse's intelligence and
signal-processing workflows.

## Scope

- rPPG and voice-processing fallback logic
- internal compute-only gRPC contracts for `service-core`
- HTTP health/root endpoints plus audit middleware for operational visibility
- Alembic migrations for the remaining FastAPI persistence model

## Layout

```text
service-intelligence/
├── app/
├── alembic/
├── tests/
├── alembic.ini
└── requirements.txt
```

## Local Commands

```bash
cd service-intelligence
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt -r requirements-dev.txt
alembic upgrade head
uvicorn app.main:app --reload
```

For repo-local tests from this module:

```bash
cd service-intelligence
python -m pytest -q
```

## Phase 1 Learning Lab

Non-production learning artifacts for the rPPG/DSP Phase 1 track live under
`learning/phase1/`.

Core commands:

```bash
cd service-intelligence
.venv/bin/python3 -m learning.phase1.dsp_lab --scenario hr_80 --output-dir /tmp/pranascan-phase1/week-02/hr_80
.venv/bin/python3 -m learning.phase1.baselines --scenario hr_80 --output-dir /tmp/pranascan-phase1/week-03/hr_80
.venv/bin/python3 -m learning.phase1.datasets --manifest ../docs/learning/phase-1-rppg-foundations/examples/public-dataset-manifest.example.json --output-dir /tmp/pranascan-phase1/week-04
```

Optional ROI and plotting dependencies are listed in `requirements-phase1.txt`.

## Internal Boundary

`service-intelligence` now exposes the private compute boundary used by
`service-core` in the phase-4 migration state:

- `pranapulse.intelligence.scan.v1.ScanIntelligenceService/EvaluateScan` over
  gRPC on `0.0.0.0:50051` by default

This contract is intended for `service-core` only and requires the
`x-internal-service-token` gRPC metadata header.

The default `app.main:app` entrypoint is now internal-only and no longer mounts
the legacy `python-jose` HTTP auth surface or the retired internal HTTP
scan-evaluation route. Mobile/public traffic is expected to terminate at
`service-core`.
