# Week 3 — Classical Baselines

Week 3 compares four classical methods on the same trace:

- `green`
- `ICA`
- `CHROM`
- `POS`

The point is not to prove one method wins forever. The point is to understand
why PranaScan currently centers `POS`, what `CHROM` buys you, and why `ICA`
was historically important but is usually not the default production choice
now.

## Run The Comparison

```bash
cd service-intelligence
.venv/bin/python3 -m learning.phase1.baselines \
  --scenario hr_80 \
  --output-dir /tmp/pranascan-phase1/week-03/hr_80
```

You can also point the comparison at a normalized trace CSV:

```bash
cd service-intelligence
.venv/bin/python3 -m learning.phase1.baselines \
  --input-csv /tmp/pranascan-phase1/week-04/session_001/trace.csv \
  --output-dir /tmp/pranascan-phase1/week-03/session_001
```

## Outputs

- `baseline_comparison.csv`
- `baseline_comparison.json`

Each method records:

- `hr_bpm`
- `hrv_ms`
- `quality_score`
- `dominant_frequency_hz`
- `flags`

## What To Compare

- how stable each method stays under `high_noise` and `motion`
- whether `green` fails first when RGB channels diverge
- whether `CHROM` tracks `POS` closely on clean traces
- whether `ICA` finds a useful component or becomes fragile under weaker data

## Recommended Drill

Run these scenario names through both the DSP lab and the baseline comparison:

- `hr_60`
- `hr_80`
- `hr_100`
- `high_noise`
- `motion`
- `low_fps`

Then write one short paragraph answering:

> If PranaScan had to ship one classical baseline today, why should it be POS,
> and where would CHROM or green-only still help as a fallback or sanity check?
