# Week 4 — Public Dataset Ingestion

Week 4 normalizes one public dataset session into the exact RGB-trace contract
already used by PranaScan:

- `t_ms`
- `r_mean`
- `g_mean`
- `b_mean`

The learning goal is reproducibility. Do not start by chasing many datasets.
Get one session working end to end first.

## Manifest-Driven Flow

Use the example manifest in
[`examples/public-dataset-manifest.example.json`](./examples/public-dataset-manifest.example.json).

The Phase 1 loader supports two modes:

- `trace_csv`
  - use this when the dataset already has per-frame RGB traces
- `video_path`
  - use this when you need ROI extraction from saved video before validation

## Normalize A Session

```bash
cd service-intelligence
.venv/bin/python3 -m learning.phase1.datasets \
  --manifest ../docs/learning/phase-1-rppg-foundations/examples/public-dataset-manifest.example.json \
  --output-dir /tmp/pranascan-phase1/week-04
```

## What You Get

- one `trace.csv` per session in canonical format
- one `summary.json` per session
- one `normalized_sessions.json` rollup
- one `validation_commands.txt` file with ready-to-run `scripts/validate_accuracy.py`
  commands

## Evaluate Against Reference Data

After normalization, run the generated command from `validation_commands.txt`.
If your reference CSV uses the default column names, it will look roughly like
this:

```bash
python scripts/validate_accuracy.py \
  --trace-csv /tmp/pranascan-phase1/week-04/session_001/trace.csv \
  --ecg-csv /absolute/path/to/reference.csv
```

## End-Of-Week Check

You are done with Week 4 only when you can answer:

- where did the RGB trace come from
- what ROI generated it
- what the ground-truth reference signal is
- how the validation windowing maps onto the output metrics
