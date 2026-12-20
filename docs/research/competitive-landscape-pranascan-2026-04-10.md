# Competitive Landscape Memo

Date: April 10, 2026

## Purpose

This memo summarizes the most visible and promising companies in the smartphone-based vitality and contactless biomarker space, what signals they claim to capture, where they appear differentiated, and what PranaScan should focus on if the goal is to compete credibly.

This is based on public official materials checked on April 10, 2026. Where the marketed signal list is broader than the publicly visible regulatory clearance, that is called out explicitly.

## Executive Summary

The market currently separates into two clear groups:

- broad `camera health platform` vendors that market many vital signs and risk scores through a face scan
- narrower `clinical tools` that solve one problem well, such as arrhythmia detection or blood pressure monitoring

The strongest visible players today are:

1. `FibriCheck` for focused clinical heart-rhythm monitoring
2. `Hilo / Aktiia` for longitudinal blood pressure
3. `Lifelight` for medically certified software-only blood pressure and pulse
4. `Binah.ai` for broad B2B camera-based health SDKs
5. `NuraLogix` for broad contactless "health selfie" products and partner distribution
6. `FaceHeart` as the most promising contactless medical challenger with FDA-cleared face-video vitals

PranaScan should not try to out-market everyone on the number of vitals. That route is crowded and hard to defend.

The strongest strategic opening is:

- multimodal `health history`
- personal baseline and deviation detection
- quality-aware repeated measurements
- symptom-linked physiologic tracking
- clinician-friendly summaries and escalation logic

## Important Reading Of The Market

There is a major difference between:

- signals a company publicly markets
- signals it has clear public regulatory standing for
- signals that are central to the real product workflow

That difference matters. Several vendors market broad lists such as `BP`, `SpO2`, `stress`, `HRV`, and `risk scores`, but the strongest companies are usually differentiated by one of the following:

- a narrow clinical workflow
- a stronger regulatory position
- a larger validation program
- easier integration and distribution
- better longitudinal data framing

## 2x2 Positioning Map

### Map: Clinical Credibility vs Breadth of Claims

```text
High clinical credibility
^
|
|                    FaceHeart
|           Lifelight
|   FibriCheck         Hilo / Aktiia
|
|
|                           Binah.ai
|                              NuraLogix
|
+---------------------------------------------------->
 Narrow / focused                         Broad / platform

Lower clinical credibility or more wellness / investigational positioning
```

Interpretation:

- `FibriCheck` wins by being narrow, medically integrated, and clinically legible.
- `Hilo / Aktiia` wins by owning the longitudinal BP workflow.
- `Lifelight` wins by making cuffless BP the center of the story, not just one metric among many.
- `Binah.ai` and `NuraLogix` are broad platforms with large marketed signal sets and strong SDK positioning, but their public positioning is more wellness / partner-platform oriented.
- `FaceHeart` is notable because it is broad for a contactless product but has stronger visible FDA progress than most broad platforms.

## Competitor Snapshot

### 1. FibriCheck

Category:

- focused clinical digital cardiology

Capture mode:

- `finger on smartphone camera`
- no extra hardware required

What it captures on smartphone:

- heart rhythm measurement
- irregular rhythm / atrial fibrillation monitoring

What stands out:

- publicly positions itself as medically certified with `CE`, `FDA`, and `TGA`
- focuses on `detection and monitoring` of irregular rhythm instead of trying to be a general-purpose vital-sign platform
- offers clinician dashboard, prescriptions, monitoring periods, and expert overreading
- publicly claims `>1 million users`, `43 countries`, `>2000 physicians and hospitals`

Differentiation:

- proprietary clinically validated rhythm algorithm
- workflow fit for cardiology and primary care
- symptom-linked event recorder substitute using the phone a patient already has

Strategic lesson:

- the strongest thing about FibriCheck is not the camera tech
- it is the `clinical workflow + narrow use case + actionability`

Sources:

- https://www.fibricheck.com/what-is-fibricheck/
- https://help.fibricheck.com/hc/en-us/articles/360007218740-Information-about-FibriCheck
- https://www.fibricheck.com/clinicians/

### 2. Hilo / Aktiia

Category:

- longitudinal blood pressure monitoring

Capture mode:

- wearable wrist PPG band
- smartphone fingertip camera on supported iPhones for spot checks

What it captures on smartphone:

- `blood pressure`
- `heart rate`

What stands out:

- strongest story in `frequent blood pressure history`
- public materials emphasize average of roughly `25 to 27 measurements per day` from the band
- phone feature is positioned as on-demand convenience, not full replacement for the longitudinal wearable workflow
- public support materials include contraindications, device limitations, and supported-phone lists

Differentiation:

- optical blood pressure with pulse wave analysis / OBPM framing
- time-in-target-range and day-night trend framing
- one of the clearest examples of a company selling `history`, not just a spot reading

Strategic lesson:

- if you want to own a disease area, own the `measurement cadence + trend interpretation + sharing workflow`
- Hilo is strongest because it tells a coherent BP story over time

Sources:

- https://healthcare.aktiia.com/solutions/
- https://support.aktiia.com/en/support/solutions/articles/80001163068-what-is-hilo-phone-measurements-functionality-
- https://support.aktiia.com/en/support/solutions/articles/80001163212-how-do-i-take-a-phone-measurement-
- https://support.aktiia.com/en/support/solutions/articles/80001162328-how-does-hilo-phone-measurements-compare-to-hilo-band-

### 3. Lifelight

Category:

- software-only blood pressure and pulse measurement

Capture mode:

- `face video`

What it captures on smartphone:

- `blood pressure`
- `pulse`

What stands out:

- very focused public message: `measure blood pressure with just a phone`
- no cuff, no calibration, software-only, medically certified
- public site emphasizes `EU MDR CE Mark Class IIa`
- publishes validated device lists across iOS and Android
- explicitly designed for integration into provider, insurer, pharma, and NHS workflows

Differentiation:

- disciplined product positioning around BP and pulse
- stronger device-validation posture than many camera-vitals vendors
- strong healthcare-system language rather than generic wellness language

Strategic lesson:

- trust is often built by saying fewer things more credibly
- validated device coverage and explicit workflow fit are competitive advantages

Sources:

- https://lifelight.ai/
- https://lifelight.ai/the-technology
- https://lifelight.ai/validated-devices-english
- https://lifelight.ai/about-the-product

### 4. Binah.ai

Category:

- broad B2B health data platform / SDK

Capture mode:

- `face video` for spot checks
- optional external PPG sensors for continuous checks

What it captures on smartphone:

- `blood pressure`
- `heart rate`
- `breathing rate`
- `oxygen saturation`
- `HRV`
- `stress`
- additional derived cardiovascular and risk indicators

What stands out:

- one of the broadest marketed signal sets
- strong partner and SDK strategy
- public emphasis on `edge architecture`, privacy, offline use, and no Binah cloud access to end-user data
- public claim: trusted by `100+ large companies` and used with `millions of end users`

Differentiation:

- proprietary combinations of models and signal-processing algorithms
- strong B2B integration story
- hybrid spot-plus-continuous narrative

Strategic lesson:

- breadth alone is not enough unless you also own data quality, workflow, or a specific clinical use case
- Binah is strongest as an infrastructure platform

Sources:

- https://www.binah.ai/
- https://www.binah.ai/technology/
- https://www.binah.ai/partners/
- https://www.binah.ai/news/binah-ai-introduces-advanced-cardiac-monitoring-and-enhanced-health-indicators-in-binah-sdk-5-11/

### 5. NuraLogix

Category:

- broad face-scan health insights platform

Capture mode:

- `face video`

What it captures on smartphone:

- public product materials list `100+` health insights
- core vitals shown publicly include:
  - pulse rate
  - breathing rate
  - systolic blood pressure
  - diastolic blood pressure
  - irregular heart beat
  - HRV
  - vascular capacity
- broader products add multiple risk scores and wellness indicators

What stands out:

- perhaps the strongest "health selfie" brand positioning
- patented `TOI` and `DeepAffex` platform
- strong white-label / enterprise strategy
- recent public distribution signal through the `Noom` partnership
- public US positioning remains wellness / investigational on several pages

Differentiation:

- proprietary transdermal optical imaging workflow
- cloud-based analytics platform
- broad risk and wellness-scoring ecosystem

Strategic lesson:

- NuraLogix is a scale and distribution competitor, not just an algorithm competitor
- if PranaScan enters this breadth-first lane, it will need a much stronger story than "we also do a face scan"

Sources:

- https://www.nuralogix.ai/
- https://www.nuralogix.ai/technology/
- https://www.nuralogix.ai/deep-affex/
- https://www.nuralogix.ai/anura/
- https://www.nuralogix.ai/nuralogix-partners-with-noom-to-launch-new-ai-face-scan-to-bring-preventive-health-insights-to-everyone/

### 6. FaceHeart

Category:

- contactless face-video medical vitals challenger

Capture mode:

- `face video`

What it captures on smartphone:

- public SDK pages market:
  - `heart rate`
  - `HRV`
  - `blood pressure`
  - `SpO2`
  - `respiration rate`
- public FDA pages clearly show clearance for:
  - `heart rate`
  - `respiration rate`

What stands out:

- publicly claims to be the first FDA-cleared Class II SaMD for contactless video-based heart-rate measurement
- now also publicly has FDA clearance for respiratory rate
- supports edge deployment across mobile, PC, and embedded systems
- public materials cite `300 million` datasets, `6000+ testers`, and `20+ clinical trials`

Differentiation:

- best visible blend of contactless breadth plus regulatory progress
- strong edge-computing and OEM integration story

Strategic lesson:

- this is the company to watch if you care about medical-grade face-video competition
- FaceHeart demonstrates that contactless measurement only becomes strategically serious when tied to trials and clearance

Sources:

- https://faceheart.com/
- https://www.faceheart.com/sdk.php
- https://www.faceheart.com/news_detail.php?id=60
- https://www.faceheart.com/news_detail.php?id=373

### 7. Sonde Health

Category:

- adjacent voice-biomarker platform

Capture mode:

- `smartphone audio / voice`

What it captures on smartphone:

- respiratory fitness / symptom risk
- mental fitness
- cognitive fitness
- stress-related voice biomarkers

What stands out:

- not a classic vital-sign company
- useful because it shows where `audio` can become clinically and commercially meaningful
- public site emphasizes millions of labeled voice samples and API/SDK deployment

Differentiation:

- proprietary voice biomarker dataset and models
- different lane from PPG vendors, but relevant for multimodal differentiation

Strategic lesson:

- audio is potentially a complementary moat for PranaScan, especially if the app becomes a broader health-history platform rather than only a vital-sign scanner

Sources:

- https://www.sondehealth.com/
- https://www.sondehealth.com/respiratory-health
- https://www.sondehealth.com/mental-health
- https://www.sondehealth.com/dev-documentation

## Vitals Matrix

| Company | Smartphone mode | Publicly marketed smartphone signals | Strongest product center |
| --- | --- | --- | --- |
| FibriCheck | Finger-on-camera | Heart rhythm / AF monitoring | Arrhythmia workflow |
| Hilo / Aktiia | Finger-on-camera on supported iPhones | BP, HR | Longitudinal BP history |
| Lifelight | Face video | BP, pulse | Medically certified cuffless BP |
| Binah.ai | Face video | BP, HR, RR, SpO2, HRV, stress, derived metrics | B2B health SDK breadth |
| NuraLogix | Face video | 100+ health insights, including BP, HR, RR, HRV, irregular heartbeat, risk scores | White-label health selfie platform |
| FaceHeart | Face video | HR, RR, BP, SpO2, HRV | Contactless medical vitals |
| Sonde | Audio | Respiratory, mental, cognitive, stress signals | Voice biomarker layer |

## What The Best Competitors Actually Teach

### 1. Quality beats quantity

The market leaders are not winning just by outputting more numbers.

They win by:

- making one core workflow believable
- building trust around measurement conditions
- explaining when to repeat, escalate, or ignore

### 2. Longitudinal framing is powerful

`Hilo / Aktiia` is the clearest example that the value is not only the number itself.

The value is:

- time in range
- day-night pattern
- frequent repeated sampling
- a usable report for clinicians

This aligns directly with your instinct that the product should become a `health history`, not an oximeter substitute.

### 3. Regulatory positioning changes everything

There is a huge gap between:

- `wellness awareness`
- `medical monitoring`

The competitors with the strongest defensibility have:

- narrow claims
- validated devices
- contraindications
- clinician pathways

### 4. The whitespace is multimodal history

Very few competitors visibly combine:

- face video
- thumb capture
- audio
- symptom journaling
- repeated baseline-aware tracking
- external-device reconciliation

That combination is where PranaScan can build a distinctive product.

## Where PranaScan Should Focus

### Focus Area 1: Become the best product for repeated physiology history

Do not center the app on one reading.

Center it on:

- `my baseline`
- `what changed`
- `when it changed`
- `what symptoms were present`
- `whether the signal quality was trustworthy`

### Focus Area 2: Build quality and uncertainty into the product

Most apps show a number. The better product shows:

- confidence / quality score
- capture conditions
- re-measure recommendations
- trend stability over time
- disagreement versus watch / cuff / oximeter references

This is especially important if you want clinician trust.

### Focus Area 3: Use multimodal fusion as a product moat

PranaScan can plausibly combine:

- face video
- thumb camera capture
- voice sample
- Apple Watch / wearable context
- symptom prompts

That is a better route than trying to beat single-modality players at their own specialty on day one.

### Focus Area 4: Pick one beachhead workflow

The strongest initial product wedges would be:

- post-illness recovery tracking
- cardiometabolic wellness trend tracking
- fatigue / dyspnea / palpitations journaling before cardiology or PCP visits
- postpartum or pregnancy wellness history with conservative claims
- therapy response tracking for anxiety vs cardiopulmonary symptoms

Do not launch against every condition category at once.

### Focus Area 5: Win on validation discipline

If you want to compete with these products on quality, invest in:

- repeatability studies
- stratified validation across skin tone, lighting, motion, device model, age, perfusion proxies
- failure-rate reporting
- signal acceptance thresholds
- side-by-side reference-device protocols
- standardized UX for capture posture and lighting

### Focus Area 6: Build clinician-ready output

The app should generate summaries such as:

- 30-day trend overview
- symptom-linked events
- baseline drift
- number of high-quality versus low-quality sessions
- when external reference devices disagreed
- exportable PDF / FHIR / dashboard-ready summary

This is more useful clinically than another isolated reading.

## What Not To Do

- do not compete on `largest number of health indicators`
- do not make broad `SpO2` or `blood pressure` claims before you have the validation and product discipline to support them
- do not position the app as a hardware-free replacement for every existing home monitor
- do not ignore unsupported conditions, contraindications, or poor-signal cases

## Strategic Recommendation

PranaScan should position itself as:

`a multimodal non-invasive physiology history platform for baseline, change detection, and symptom-linked tracking`

That means:

- less focus on replacing a pulse oximeter
- more focus on repeated, low-friction, quality-aware check-ins
- stronger value for clinicians and patients between visits

In practical terms, the best near-term roadmap is:

1. nail `HR`, rhythm suspicion, respiratory trend, recovery trend, and quality scoring
2. build baseline and longitudinal summaries
3. integrate external truth sources such as Apple Watch, chest strap, BP cuff, and pulse oximeter
4. validate narrow use cases before broadening claims

## Sources

- Binah.ai home: https://www.binah.ai/
- Binah.ai technology: https://www.binah.ai/technology/
- Binah.ai partners: https://www.binah.ai/partners/
- Binah.ai SDK release: https://www.binah.ai/news/binah-ai-introduces-advanced-cardiac-monitoring-and-enhanced-health-indicators-in-binah-sdk-5-11/
- NuraLogix home: https://www.nuralogix.ai/
- NuraLogix technology: https://www.nuralogix.ai/technology/
- NuraLogix DeepAffex: https://www.nuralogix.ai/deep-affex/
- NuraLogix Anura: https://www.nuralogix.ai/anura/
- NuraLogix Noom partnership: https://www.nuralogix.ai/nuralogix-partners-with-noom-to-launch-new-ai-face-scan-to-bring-preventive-health-insights-to-everyone/
- FaceHeart home: https://faceheart.com/
- FaceHeart SDK: https://www.faceheart.com/sdk.php
- FaceHeart FDA HR clearance page: https://www.faceheart.com/news_detail.php?id=60
- FaceHeart FDA RR clearance page: https://www.faceheart.com/news_detail.php?id=373
- Lifelight home: https://lifelight.ai/
- Lifelight technology: https://lifelight.ai/the-technology
- Lifelight validated devices: https://lifelight.ai/validated-devices-english
- Lifelight about product: https://lifelight.ai/about-the-product
- FibriCheck overview: https://www.fibricheck.com/what-is-fibricheck/
- FibriCheck clinician page: https://www.fibricheck.com/clinicians/
- FibriCheck support overview: https://help.fibricheck.com/hc/en-us/articles/360007218740-Information-about-FibriCheck
- Hilo phone measurements: https://support.aktiia.com/en/support/solutions/articles/80001163068-what-is-hilo-phone-measurements-functionality-
- Hilo phone measurement workflow: https://support.aktiia.com/en/support/solutions/articles/80001163212-how-do-i-take-a-phone-measurement-
- Hilo band vs phone: https://support.aktiia.com/en/support/solutions/articles/80001162328-how-does-hilo-phone-measurements-compare-to-hilo-band-
- Aktiia healthcare solutions: https://healthcare.aktiia.com/solutions/
- Sonde home: https://www.sondehealth.com/
- Sonde respiratory health: https://www.sondehealth.com/respiratory-health
- Sonde mental health: https://www.sondehealth.com/mental-health
- Sonde developer documentation: https://www.sondehealth.com/dev-documentation
