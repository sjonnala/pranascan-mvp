# Week 1 — Signal Mental Model

The goal of Week 1 is to stop thinking about rPPG as "camera + AI" and start
thinking about it as "a noisy time series extracted from subtle skin-color
changes."

## Read In This Order

1. `docs/modules/primers/19-rppg-algorithm-concepts.md`
2. `mobile/src/utils/rppgProcessor.ts`
3. `service-intelligence/app/services/rppg_processor.py`
4. `service-intelligence/tests/test_rppg.py`
5. `service-intelligence/tests/test_pos_processor.py`

## Current PranaScan Pipeline

1. **Timestamp validation**
   The backend rejects empty traces, too-few frames, short temporal windows,
   and irregular timestamps before any DSP starts.
2. **Regularization / resampling**
   Sparse traces are projected onto a regular time grid. Low-frame-rate traces
   are upsampled to `30 Hz` so filtering and peak spacing stay stable.
3. **Linear detrending**
   Slow drift from illumination changes is removed with a stable linear
   detrend. This is the practical answer to "why does the baseline move even
   when the user is still?"
4. **POS projection**
   The processor converts 3-channel RGB into one blood-volume-pulse waveform
   using the Plane-Orthogonal-to-Skin projection. This is why the backend is
   not just "green channel plus FFT".
5. **Bandpass filtering**
   The pulse waveform is filtered to the cardiac band `0.7–4.0 Hz`.
6. **Dominant-frequency estimation**
   The backend uses a sub-harmonic summation strategy to avoid locking onto a
   harmonic instead of the true cardiac fundamental.
7. **Peak detection**
   Once the dominant frequency is known, peak spacing is constrained so HR and
   HRV do not swing wildly.
8. **Metric extraction**
   `HR` comes from mean inter-beat interval. `HRV` comes from `RMSSD`.
   Respiratory rate is a low-frequency proxy, not a primary guarantee.
9. **Quality scoring**
   The processor scores how much of the waveform power lives in the cardiac
   band and flags weak traces early.

## Why The Synthetic Tests Matter

The synthetic tests are not fake busywork. They encode the expected behavior of
the pipeline when the pulse is known:

- `60/80/100 bpm` checks confirm the estimator is directionally right
- `20 fps` checks confirm the upsampling path is live
- `flat_signal`, `irregular_timestamps`, and short windows confirm that the
  processor fails closed rather than pretending confidence
- noise tests confirm quality degrades before the processor falls over

## Week 1 Commands

```bash
cd service-intelligence
.venv/bin/python3 -m pytest -q tests/test_rppg.py tests/test_pos_processor.py
.venv/bin/python3 -m pytest -q tests/test_phase1_dsp_lab.py tests/test_phase1_baselines.py
```

## End-Of-Week Check

You should be able to explain:

- why POS is stronger than green-only on the same RGB trace
- why the processor regularizes timestamps before filtering
- why a cardiac-band filter alone is not enough without quality scoring
- which failures should hard-stop the scan vs which ones should only warn
