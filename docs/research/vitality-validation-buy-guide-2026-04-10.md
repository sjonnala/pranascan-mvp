# Vitality Validation Buy Guide

Date: April 10, 2026

## Purpose

This note compiles the current recommendation for validating the PranaScan mobile vitality pipeline with real reference devices before investing in a larger hardware stack.

It covers:

- what the phone can estimate today from face video, thumb-on-camera capture, and audio
- what needs a real external reference device
- budget-based purchase recommendations
- a practical validation protocol for side-by-side sessions

## What The Phone Can Estimate Today

Based on the current app pipeline and debug surfaces:

- `mobile/src/utils/rppgProcessor.ts`
- `mobile/src/components/CameraCapture.tsx`
- `mobile/src/utils/frameAnalyzer.ts`
- `mobile/src/components/ScanDebugPanel.tsx`

The strongest current outputs are:

- `HR`: reasonable candidate for validation
- `HRV`: useful as a trend/proxy, but not a gold-standard physiological measurement
- `Respiratory rate`: useful as a proxy when capture quality is high
- `Signal quality / capture quality`: important for rejecting bad sessions

By input type:

- Face video:
  - heart rate
  - HRV proxy
  - respiratory-rate proxy
  - capture and signal quality metrics
- Thumb over camera/flash:
  - pulse waveform quality
  - heart rate
  - HRV proxy
  - respiratory modulation
  - future morphology features for vascular work
- Audio:
  - voice features such as jitter/shimmer and stability proxies
  - not a primary source for standard vitals like SpO2 or blood pressure

Do not treat the current phone-only pipeline as clinically validated for:

- `SpO2`
- blood pressure
- vascular age
- arterial stiffness

## Recommended Devices By Budget

Prices below were checked on April 10, 2026 and may change.

### Around $100

Best first buy:

- `Polar H10` for `HR` and beat timing validation
  - price observed: `$104.95`
  - official source: https://www.polar.com/us-en/products/heart-rate-sensors/

Fallback if staying below $100:

- `Polar H9`
  - price observed: `$69.90`
  - official source: https://www.polar.com/us-en/products/heart-rate-sensors/

Why this tier matters:

- this is the most useful first purchase for validating the app's `HR`
- chest-strap timing is much more useful than another consumer optical wearable if the goal is algorithm validation

### Around $250

Recommended kit:

- `Polar H10`
  - `$104.95`
- `KardiaMobile`
  - `$79.00`
  - official source: https://store.alivecor.com/

Approximate total:

- about `$184` before tax and shipping

Why this tier matters:

- `Polar H10` gives better continuous `HR` and beat timing
- `KardiaMobile` gives spot `ECG` and rhythm sanity checks
- this is the best low-cost kit for validating `HR`, beat timing, and rhythm snapshots

Limitation:

- this tier still does not give a strong `SpO2` reference

### Around $500

Recommended kit:

- `Nonin TruO2 OTC Model 3250`
  - current listing observed: `$299.95`
  - official product page: https://www.nonin.com/products/truo2-otc/
  - current retail listing observed: https://www.bestbuy.com/product/nonin-medical-nonin-truo2-otc-pulse-oximeter-model-3250-black/J3R3G4G8J2
- `Polar H10`
  - `$104.95`
  - official source: https://www.polar.com/us-en/products/heart-rate-sensors/
- `KardiaMobile`
  - `$79.00`
  - official source: https://store.alivecor.com/

Approximate total:

- about `$484` before tax and shipping

Why this tier matters:

- `Nonin TruO2 OTC` gives a stronger `SpO2` and pulse spot-check reference
- `Polar H10` gives continuous `HR` reference
- `KardiaMobile` gives `ECG` snapshots
- this is the first kit that is broad enough to validate most of the app's current claims responsibly

### Stretch Option

If you want more ECG context, replace `KardiaMobile` with:

- `KardiaMobile 6L`
  - price observed: `$129.00`
  - official source: https://store.alivecor.com/products/kardiamobile6l

That pushes the three-device kit to about `$534` before tax and shipping.

## Optional Fourth Device

Only after the tiers above are covered:

- `OMRON Complete BP7900`
  - price observed: `$163.99`
  - official source: https://omronhealthcare.com/products/complete-wireless-upper-arm-blood-pressure-monitor-ekg-bp7900

Use this only if you later want:

- blood-pressure context
- simultaneous home BP + single-lead ECG
- a cleaner path for any future vascular or hemodynamic claims

It should not be the first purchase if the current goal is validating the app's rPPG outputs.

## Recommended Order Of Purchase

If buying one device:

1. `Polar H10`

If buying two devices:

1. `Polar H10`
2. `Nonin TruO2 OTC` if oxygen saturation matters most, otherwise `KardiaMobile`

If buying three devices:

1. `Polar H10`
2. `Nonin TruO2 OTC`
3. `KardiaMobile` or `KardiaMobile 6L`

## Why Masimo Is Not The Best Buy Right Now

Masimo was a strong candidate earlier, but its current consumer support page states that all Masimo consumer products have been discontinued, including `MightySat`.

Source:

- https://www.masimo.com/contact-support/support/consumer-product-support-warranty/

That makes it a weaker purchase in April 2026 unless there is a specific procurement reason to buy old stock.

## Validation Matrix

| Signal | Phone input | Best reference | Notes |
| --- | --- | --- | --- |
| HR | Face video or thumb capture | Polar H10 | Best first validation target |
| HRV trend | Face video or thumb capture | Polar H10, optionally ECG spot checks from Kardia | Trend comparison is more meaningful than exact equality |
| SpO2 | Thumb capture only if explored experimentally | Nonin TruO2 OTC | Do not treat phone-only SpO2 as validated without a real oximeter reference |
| Respiratory rate | Face video or thumb respiratory modulation | Reference oximeter respiration features if available, otherwise manual protocol | Validate cautiously and only with aligned timestamps |
| Rhythm sanity check | Not primary phone output today | KardiaMobile or KardiaMobile 6L | Useful for exclusions and spot checks |
| BP / vascular claims | Not validated today | OMRON Complete for BP context | Not enough to validate vascular claims alone |

## Practical Validation Protocol

Use the app plus side-by-side reference sessions, not one-off spot checks.

For each session:

1. Sit quietly for 3 to 5 minutes.
2. Start the phone capture under stable lighting.
3. Record the exact start and end times.
4. Capture simultaneous or closely aligned readings from the reference device.
5. Save the app's debug output.
6. Record quality notes:
   - motion
   - face drift
   - finger pressure
   - lighting changes
   - any flags such as `flat_signal` or `insufficient_peaks`

Run at least:

- 10 to 20 seated sessions
- a mix of good and deliberately imperfect conditions
- repeated sessions at different times of day

## Current Repo Validation Harness

For offline comparison, the repo already has:

- `docs/setup/rppg-reference-validation.md`
- `service-intelligence/scripts/validate_rppg_reference.py`

That harness compares RGB trace data against a real reference CSV and currently targets:

- `MAE < 5 BPM`

The harness is only meaningful with real captured traces and real reference-device exports from the same session.

## Regulatory Caution

FDA consumer guidance remains relevant here:

- pulse oximeters estimate oxygen saturation rather than directly measuring arterial oxygen
- accuracy can be affected by motion, poor circulation, skin pigmentation, skin temperature, smoking status, and nail polish

Source:

- https://www.fda.gov/consumers/consumer-updates/pulse-oximeter-basics

## Bottom Line

If the immediate goal is validation instead of general wellness tracking:

- buy `Polar H10` first
- add `Nonin TruO2 OTC` when you want a serious `SpO2` reference
- add `KardiaMobile` when you want rhythm and ECG spot checks

That sequence matches the app's current strongest outputs and avoids spending early on devices that do not improve validation quality enough.
