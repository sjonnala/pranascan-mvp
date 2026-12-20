# Phase 1 — rPPG DSP And CV Foundations

This track is the repo implementation of the Phase 1 plan: 8 weeks, 6–8 hours
per week, code-first, with a working DSP lab at the end.

## Outcome

At the end of this phase, you should be able to:

- explain the current PranaScan rPPG pipeline from RGB trace to HR/HRV output
- reproduce known pulse traces and inspect each DSP stage
- compare `green`, `ICA`, `CHROM`, and `POS` baselines on the same inputs
- normalize one public dataset into the repo's `t_ms`, `r_mean`, `g_mean`,
  `b_mean` contract
- run one offline ROI experiment on saved video and compare forehead vs cheek
  stability
- describe where `MediaPipe`, `OpenCV`, `PyTorch`, `Core ML`, `LiteRT`,
  `ExecuTorch`, `ONNX Runtime Mobile`, and `TensorRT` fit in the PranaScan
  roadmap

## Repo Anchors

- `mobile/src/utils/rppgProcessor.ts`
- `service-intelligence/app/services/rppg_processor.py`
- `service-intelligence/app/services/pos_processor.py`
- `scripts/validate_accuracy.py`
- `service-intelligence/learning/phase1/`

## Setup

Core DSP work runs in the existing `service-intelligence` Python environment.
Week 5 plotting and ROI experiments need optional packages.

```bash
cd service-intelligence
.venv/bin/python3 -m pytest -q tests/test_rppg.py tests/test_pos_processor.py
.venv/bin/python3 -m pytest -q tests/test_phase1_dsp_lab.py tests/test_phase1_baselines.py tests/test_phase1_datasets.py
```

Optional Week 5 extras:

```bash
cd service-intelligence
.venv/bin/python3 -m pip install -r requirements-phase1.txt
```

## Weekly Path

- [week-01-signal-mental-model.md](./week-01-signal-mental-model.md)
- [week-02-synthetic-dsp-lab.md](./week-02-synthetic-dsp-lab.md)
- [week-03-classical-baselines.md](./week-03-classical-baselines.md)
- [week-04-public-dataset-ingestion.md](./week-04-public-dataset-ingestion.md)
- [week-05-roi-and-perception.md](./week-05-roi-and-perception.md)
- [week-06-quality-gates-and-failure-analysis.md](./week-06-quality-gates-and-failure-analysis.md)
- [week-07-ml-and-edge-orientation.md](./week-07-ml-and-edge-orientation.md)
- [week-08-pranascan-integration-memo.md](./week-08-pranascan-integration-memo.md)

## Commands

Week 2 synthetic lab:

```bash
cd service-intelligence
.venv/bin/python3 -m learning.phase1.dsp_lab \
  --scenario hr_80 \
  --output-dir /tmp/pranascan-phase1/week-02/hr_80
```

Week 3 baseline comparison:

```bash
cd service-intelligence
.venv/bin/python3 -m learning.phase1.baselines \
  --scenario hr_80 \
  --output-dir /tmp/pranascan-phase1/week-03/hr_80
```

Week 4 dataset normalization:

```bash
cd service-intelligence
.venv/bin/python3 -m learning.phase1.datasets \
  --manifest ../docs/learning/phase-1-rppg-foundations/examples/public-dataset-manifest.example.json \
  --output-dir /tmp/pranascan-phase1/week-04
```

Week 5 ROI extraction:

```bash
cd service-intelligence
.venv/bin/python3 -m learning.phase1.roi \
  --video-path /absolute/path/to/selfie-video.mp4 \
  --output-dir /tmp/pranascan-phase1/week-05
```

## Deliverables

- weekly note with findings and open questions
- generated CSV/JSON artifacts in `/tmp/pranascan-phase1/...`
- one public-dataset manifest and normalized trace output
- one ROI comparison summary
- final Phase 2 recommendation memo for PranaScan
