# Week 2 — Synthetic DSP Lab

Week 2 is about making the pipeline visible. You should stop treating the
processor as a black box and start reading its intermediate signals directly.

## What To Run

```bash
cd service-intelligence
.venv/bin/python3 -m learning.phase1.dsp_lab \
  --scenario hr_60 \
  --output-dir /tmp/pranascan-phase1/week-02/hr_60

.venv/bin/python3 -m learning.phase1.dsp_lab \
  --scenario hr_80 \
  --output-dir /tmp/pranascan-phase1/week-02/hr_80

.venv/bin/python3 -m learning.phase1.dsp_lab \
  --scenario hr_100 \
  --output-dir /tmp/pranascan-phase1/week-02/hr_100
```

If `matplotlib` is installed:

```bash
cd service-intelligence
.venv/bin/python3 -m learning.phase1.dsp_lab \
  --scenario hr_80 \
  --output-dir /tmp/pranascan-phase1/week-02/hr_80 \
  --plot
```

## What The Lab Writes

- `frames.csv`
  - the raw synthetic RGB trace in the repo's canonical contract
- `stages.csv`
  - regularized RGB channels, detrended channels, POS waveform, filtered BVP,
    respiratory band, and detected peak markers
- `summary.json`
  - HR, HRV, respiratory proxy, quality score, and flags
- `scenario.json`
  - the exact synthetic configuration used for the run

## What To Look For

- illumination drift should be obvious in raw RGB and reduced after detrending
- the POS waveform should look cleaner than any single channel
- peaks should line up with the filtered cardiac band, not with the raw trace
- quality should stay high for clean traces and drop when noise or motion is
  pushed higher

## Success Criteria

- recover known `60/80/100 bpm` traces within the tolerance used by tests
- explain where each intermediate signal comes from
- know which stage you would inspect first if HR starts drifting
