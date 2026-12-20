# Week 8 — PranaScan Integration Memo

This memo starts as a baseline recommendation and should be updated with your
actual results from Weeks 2–6.

## Keep

- the current `POS`-centered backend processor as the classical baseline
- the existing validation shape from `scripts/validate_accuracy.py`
- the non-diagnostic framing and fail-closed behavior for weak traces

## Add Next

- real ROI extraction from saved and then live selfie video
- canonical trace logging for internal experiments only
- one repeatable public-dataset benchmark path
- patch-level quality scoring so the app can prefer the cleanest facial region
- clearer acquisition-quality feedback before the user wastes a 30-second scan

## Defer

- end-to-end deep learning rPPG training
- hardware-specific GPU optimization work
- `Jetson + TensorRT` unless PranaScan becomes a dedicated device product

## Phase 2 Recommendation

Phase 2 should focus on productionizing the weakest link identified by Phase 1:

1. ROI extraction and tracking if Week 5 shows unstable patch quality.
2. Dataset validation and confidence calibration if Week 4 shows generalization
   gaps.
3. Learned models only after the classical path, ROI quality, and dataset
   hygiene are understood well enough to make model results interpretable.

## Replace This Section With Evidence

Before Phase 1 ends, update this memo with:

- the best-performing ROI patch and why
- the cleanest classical baseline comparison result
- the public-dataset error summary
- the quality gates you would ship first in PranaScan
