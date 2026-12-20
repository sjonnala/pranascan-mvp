# Week 5 — ROI And Perception

Week 5 moves one step closer to production reality: the signal is only as good
as the patch you measure.

## Why This Week Matters

PranaScan already has a solid DSP path for RGB traces, but it does not yet have
the stronger face/ROI validation path that a phone-first rPPG product needs.
This week fills that gap at experiment level, not production level.

## Optional Dependencies

Install the Week 5 extras before running ROI experiments:

```bash
cd service-intelligence
.venv/bin/python3 -m pip install -r requirements-phase1.txt
```

## Run The Offline ROI Experiment

```bash
cd service-intelligence
.venv/bin/python3 -m learning.phase1.roi \
  --video-path /absolute/path/to/selfie-video.mp4 \
  --output-dir /tmp/pranascan-phase1/week-05
```

The current ROI experiment:

- uses `MediaPipe` face landmarks to localize the face per frame
- derives relative `forehead`, `left_cheek`, and `right_cheek` patches from the
  tracked face box
- uses `OpenCV` to read frames and compute per-patch RGB means
- reuses the current `process_frames()` backend to score stability and quality

## Outputs

- `forehead_trace.csv`
- `left_cheek_trace.csv`
- `right_cheek_trace.csv`
- `roi_summary.json`

## What To Compare

- which patch gives the highest `quality_score`
- which patch survives mild head movement best
- whether one cheek is consistently weaker because of lighting direction
- how many frames are lost when the face detector or landmarks miss

## Practical Rule

Do not optimize the patch geometry yet. In Phase 1, the goal is to prove the
workflow and learn the failure modes, not to hand-tune landmark polygons.
