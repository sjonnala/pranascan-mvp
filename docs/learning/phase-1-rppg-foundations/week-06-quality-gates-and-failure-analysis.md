# Week 6 — Quality Gates And Failure Analysis

Week 6 is where you build judgment. A useful rPPG product is not the one that
always returns a number. It is the one that knows when not to trust itself.

## Scenarios To Run

Use the synthetic scenario names that ship with the Phase 1 lab:

- `high_noise`
- `low_light`
- `motion`
- `low_fps`
- `irregular_timestamps`
- `flat_signal`

## Commands

```bash
cd service-intelligence
.venv/bin/python3 -m learning.phase1.dsp_lab \
  --scenario motion \
  --output-dir /tmp/pranascan-phase1/week-06/motion

.venv/bin/python3 -m learning.phase1.dsp_lab \
  --scenario high_noise \
  --output-dir /tmp/pranascan-phase1/week-06/high_noise
```

## What To Capture

For each scenario, write down:

- expected flags
- actual flags
- whether HR should be rejected, corrected, or only warned
- whether the failure came from acquisition, ROI, DSP, or evaluation

## Decision Standard

By the end of this week, you should have a first-pass answer to:

- what should hard-fail a PranaScan selfie scan
- what should be a warning but still allow trend storage
- which quality signals belong on-device vs in the service layer

## Output

Write one short table with three columns:

- `Failure mode`
- `Current processor behavior`
- `Recommended PranaScan gate`
