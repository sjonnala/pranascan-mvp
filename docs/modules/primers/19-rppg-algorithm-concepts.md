# rPPG Algorithm Concepts Primer

## Why It Matters

This project is not just a CRUD app with a camera. The product depends on remote photoplethysmography and related pulse-wave analysis concepts.

## Learn First

- The input is a time series of small color changes, not a raw image classification problem.
- Common steps are resampling, detrending, bandpass filtering, peak detection, and quality scoring.
- Standard selfie scans and deep-dive contact scans use related but different signal assumptions.

## Repo Examples

- [`../../../mobile/src/utils/rppgProcessor.ts`](../../../mobile/src/utils/rppgProcessor.ts) explains the on-device pipeline in unusually clear comments: upsampling, detrending, filtering, HR and HRV extraction, and respiratory proxy estimation.
- [`../../../service-intelligence/app/services/rppg_processor.py`](../../../service-intelligence/app/services/rppg_processor.py) is the backend POS-based implementation for RGB trace processing.
- [`../../../service-intelligence/app/services/pos_processor.py`](../../../service-intelligence/app/services/pos_processor.py) is the compatibility wrapper around the canonical POS processor.
- [`../../../service-intelligence/app/services/morphology_processor.py`](../../../service-intelligence/app/services/morphology_processor.py) handles the contact-PPG deep-dive path and computes stiffness index from pulse morphology.
- [`../../../service-intelligence/tests/test_rppg.py`](../../../service-intelligence/tests/test_rppg.py) gives you synthetic fixtures and tolerance expectations that make the algorithms easier to reason about.

## First Pass

- Start with the comments in `mobile/src/utils/rppgProcessor.ts`, then compare them to the Python implementation.
- Separate signal-processing stages from product decisions like quality gates and warning flags.
- Treat these outputs as wellness indicators in this codebase, not clinical diagnostics.
