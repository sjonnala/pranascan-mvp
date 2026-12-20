# Reverse-Engineering Paul Mikesell for PranaScan

Date: April 11, 2026

Reference inputs:

- `docs/Paul.Mikesell.pdf`
- `docs/planning/prd.md`
- `docs/status/project-status.md`
- `docs/setup/rppg-reference-validation.md`
- `docs/audits/architectural-audit-2026-04-05.md`
- `docs/research/vitality-validation-buy-guide-2026-04-10.md`

## Executive View

The Carbon Robotics pattern is not "raise a lot of money and build cool hardware."
It is:

1. Learn a painful domain fast.
2. Pair technical unfair advantage with a domain insider.
3. Start with a crude prototype that retires the core technical risk.
4. Build a data engine in real operating conditions.
5. Price the product on customer ROI, not novelty.
6. Turn proprietary data into better models, adjacent products, and defensibility.

For PranaScan, the equivalent moat is not the app shell.
It is a continuously improving, paired, real-world mobile PPG dataset plus a disciplined validation loop across device types, skin tones, lighting conditions, motion levels, and repeated users.

If you want a Paul Mikesell style outcome, the first discipline is scope:

- launch one high-frequency, trustworthy workflow
- treat speculative biomarkers as R&D until validated
- build the dataset and experiment engine before expanding claims

## What Paul Actually Did

From the February 2025 deck:

- Late 2018: entered agriculture as a new domain and started learning where food comes from.
- Combined existing AI/deep learning background with a painful, under-automated market problem.
- Paired with a domain insider: Shay Myers, a third-generation farmer.
- Defined a clear "why now":
  - deep learning advances
  - cheap robotics components
  - labor shortage pressure
  - social pressure against chemicals
- Built in phases:
  - November 2018: company formation / concept stage
  - January 2019: push-cart prototype with CNN + laser + gimbal
  - May 2019: vehicle plus data gathering and labeling
  - January 2020: autonomous vehicle
- Framed the offer in economics:
  - COGS, sales price, payback, acres covered
- Took skepticism as signal, not as a stop sign.
- Won by compounding:
  - more field deployments
  - more data
  - better targeting
  - patents
  - operations software
  - manufacturing capability

## Carbon To PranaScan Translation

| Carbon Robotics | PranaScan equivalent |
| --- | --- |
| Farmer pain | Daily, low-friction wellness signal for proactive professionals; later caregiver visibility |
| Herbicide labor and chemical pain | Friction, anxiety, inconsistency, and low trust in self-tracked wellness signals |
| Laser + targeting prototype | Face-scan + contact-PPG validation prototype with strong quality gating |
| RC vehicle for field data | Instrumented mobile app + reference devices + consented data collection protocol |
| Weed/crop classifier moat | Mobile PPG DSP stack with paired reference truth, challenge sets, and personalization |
| Ops center | Model-quality dashboard: pass rates, drift, skin-tone/device breakdowns, adherence, escalation outcomes |
| Manufacturing | Device support matrix, QA process, mobile release discipline, data pipeline reliability |
| Patents | IP around quality gating, signal fusion, personalization, workflow-specific data capture, and possibly morphology extraction if actually novel |

## The Wedge

Do not start by claiming everything the phone might someday infer.

Launch wedge:

- `Daily Glow`
  - 20 to 30 second facial scan
  - claims limited to:
    - heart rate
    - HRV trend / recovery proxy
    - respiratory-rate proxy
    - capture quality
    - baseline deviation and behavioral nudges
- `Weekly Deep Dive`
  - thumb-on-camera contact PPG
  - positioned as a stronger signal mode for deeper personal trends
  - vascular and morphology outputs stay in R&D until validated

R&D only for now:

- phone-only `SpO2`
- blood pressure
- vascular age as a shipped claim
- anemia screening as a shipped claim

Reason:

- the April 5, 2026 audit identifies blockers and feature gaps in those paths, including scaffolding and heuristic-only implementations
- if you market them too early, you destroy trust before the moat has time to form

## Strategic Thesis

PranaScan should copy Paul's sequence, not his product.

The thesis is:

- Consumer wellness is the market entry point.
- Trustworthy repeated use is the data engine.
- Contact PPG is the higher-fidelity learning loop.
- Paired validation data is the moat.
- Personalization and actionability become the product advantage.
- Distribution comes after repeatability, not before it.

## 15-Month Timeline

Start date: April 11, 2026

### Phase 0: Commit To The Real Problem

Window:

- April 11, 2026 to May 2, 2026

Objective:

- narrow the promise to one repeated user behavior and one truth-building program

What must happen:

- Decide the primary buyer and primary use case.
- Recommend: start with `Proactive Professional` as the lead user.
- Keep `Remote Caregiver` as a secondary workflow, not the main launch wedge.
- Freeze launch claims to `HR`, `HRV trend`, `RR proxy`, `quality`, `baseline deviation`.
- Quarantine or remove any production path that can inject synthetic or heuristic vitals as if they were validated.
- Buy the validation kit already recommended in the repo:
  - `Polar H10`
  - `Nonin TruO2 OTC`
  - `KardiaMobile`
- Recruit the first external stakeholders:
  - 1 clinical advisor in cardiology or physiology
  - 1 biomedical signal-processing advisor
  - 1 product design partner from the target user segment
  - 10 design-partner users

Exit criteria:

- one-page launch claim sheet
- one-page "not claimed" sheet
- validation procurement complete
- design-partner list assembled

### Phase 1: Push-Cart Equivalent

Window:

- May 3, 2026 to June 30, 2026

Objective:

- prove the core technical loop under controlled conditions

Paul equivalent:

- push cart prototype

PranaScan equivalent:

- instrumented capture flow
- real export pipeline
- paired-reference validation harness
- operator-assisted sessions

Workstreams:

- Build a rigorous capture protocol for:
  - seated, still, stable light
  - post-walk elevated heart rate
  - low light
  - motion
  - skin-tone diversity
  - device diversity
- Collect 300 to 500 paired sessions.
- Every session should include:
  - phone trace export
  - reference-device timestamps
  - device model
  - lighting condition
  - motion notes
  - skin-tone estimate or self-identified proxy
  - whether the session passed quality gates
- Build an offline experiment table for algorithm variants:
  - POS / CHROM tuning
  - bandpass choices
  - ROI selection
  - motion rejection rules
  - contact-PPG preprocessing
  - quality score weighting

Deliverables:

- benchmark report by cohort
- challenge set of hard sessions
- model-selection rubric
- list of claims that survive evidence review

Exit criteria:

- `HR` MAE consistently inside target bands under good conditions
- a known failure envelope under poor conditions
- evidence that quality gating improves trustworthiness instead of only inflating pass rates

### Phase 2: Data-Cart And Labeling Engine

Window:

- July 1, 2026 to September 30, 2026

Objective:

- create the repeatable data flywheel

Paul equivalent:

- vehicle plus data gathering and labeling

PranaScan equivalent:

- closed beta with repeated users
- weekly contact-PPG routines
- subjective and behavioral labels
- silent algorithm experiments against a stable benchmark

Workstreams:

- Launch a 50 to 100 user closed beta.
- Require a 4-week protocol:
  - 5 face scans per week
  - 1 contact-PPG deep dive per week
  - lightweight labels after selected sessions:
    - sleep quality
    - stress
    - caffeine
    - exercise
    - illness
- Add an annotation and review workflow for suspicious traces.
- Start building user-level baselines and segmentation:
  - by device family
  - by skin-tone cohort
  - by environment quality
  - by repeated user behavior
- Run algorithm variants in shadow mode before promoting them.

Commercial learning:

- test whether users return for reassurance, insight, social accountability, or escalation support
- measure whether `Vitality Circles` improves retention or only adds noise

Exit criteria:

- 4-week retention signal is visible
- enough repeated-user data exists to study personalization
- algorithm iteration cadence is weekly, not ad hoc

### Phase 3: Launch Candidate

Window:

- October 1, 2026 to December 31, 2026

Objective:

- ship the narrow product that the evidence supports

Product scope:

- `Daily Glow`
- optional `Weekly Deep Dive`
- baseline and drift summaries
- conservative action engine
- social support only if it helps retention and does not reduce trust

Required product behavior:

- confidence-aware results
- transparent quality feedback
- strong consent and sharing controls
- clear escalation language:
  - "this is a wellness trend"
  - "this is not a diagnosis"
  - "consider follow-up"

Go-to-market tests:

- paid acquisition for proactive professionals
- community-led onboarding
- one caregiver-sharing workflow
- one lab or telehealth referral partnership

Internal operating layer:

- model-quality dashboard
- per-device performance monitoring
- per-skin-tone fairness dashboard
- alert-to-follow-up tracking

Exit criteria:

- launchable evidence package
- clear retention and activation baseline
- one repeatable distribution channel

### Phase 4: Moat Expansion

Window:

- January 1, 2027 to June 30, 2027

Objective:

- convert repeat usage and paired data into durable advantage

Workstreams:

- improve personalization using repeated individual baselines
- use contact-PPG to advance morphology research
- replace placeholder skin-tone calibration with real data-derived correction
- expand hard-session dataset for low-light, darker skin tones, older devices, and motion-heavy usage
- build quality-aware adaptive UX:
  - shorter scans when signal is strong
  - guided retries when signal is weak
  - per-user best-condition recommendations
- file IP only for methods that survive repeated empirical advantage

Expansion options after evidence exists:

- caregiver monitoring workflow
- employer or wellness-program pilot
- clinician-facing summary or lab-referral workflow
- regulatory planning if you later want to cross from wellness into clinical claims

## User Journey That Builds The Venture

This needs to be designed as both a customer journey and a data journey.

### User Journey: First 90 Days

#### Day 0: Acquisition

The user does not buy "PPG."
The user buys one believable promise:

- "I can check how recovered or stressed I am in under 30 seconds."

What they need:

- warm, non-clinical framing
- privacy clarity
- one immediate reason to try it today

#### Day 1: First Scan

The first scan must feel:

- fast
- guided
- trustworthy
- non-judgmental when quality is poor

The UX should do:

- teach lighting and stillness
- show confidence / capture quality
- avoid fake precision
- explain what the number means in plain language

#### Days 2 to 7: Baseline Formation

This is the most important week in the product.

The app should:

- encourage same-time-of-day scans
- explain why consistency improves usefulness
- identify the user's best capture conditions
- avoid over-alerting before a baseline exists

#### Weeks 2 to 4: Habit And Trust

The product now needs to earn repetition.

Loops:

- daily face scan
- weekly thumb deep dive
- weekly summary
- gentle social accountability if the user opted in

Trust builders:

- quality-aware messaging
- occasional reference-device comparison sessions for advanced users
- clear "no result" or "retry" behavior when the signal is weak

#### Month 2+: Action Loop

This is where the venture becomes useful instead of interesting.

The user should be able to:

- see whether their baseline is changing
- connect changes to behavior
- share a summary with a trusted person
- take one next step:
  - breathe
  - sleep earlier
  - reduce caffeine
  - repeat tomorrow
  - book a follow-up

## DSP Moat: What Has To Be True

The moat is not "we use AI."
The moat is a disciplined signal business.

### 1. Paired Truth Data

You need a dataset where each session can be tied to:

- phone trace
- quality metrics
- device metadata
- environment metadata
- reference-device measurements
- repeated user context

Without this, "fine-tuning the algorithm" is mostly guesswork.

### 2. Challenge Sets

You need permanent holdout sets for:

- darker skin tones
- low-end Android devices
- motion-heavy users
- poor lighting
- glasses / facial hair / makeup
- high and low perfusion states

This prevents false confidence from average-case improvements.

### 3. Versioned Experimentation

Every algorithm variant should be tracked against:

- MAE / RMSE for heart rate
- retention of usable sessions
- false-pass / false-reject rate
- cohort performance gaps
- robustness under degraded conditions

### 4. Contact-PPG As The Higher-Fidelity Lab

The contact mode is not just another feature.
It is your experimental bridge between:

- consumer-grade face scans
- stronger pulse waveform capture
- future morphology work

This is the closest analogue to Carbon's field-data machine.

### 5. Quality Gating As Product, Not Just Filtering

Quality gating should become a differentiator:

- better retries
- personalized capture coaching
- better confidence scores
- lower user frustration
- cleaner datasets

### 6. Outcome Loop

Long-term moat comes from linking signal changes to actions and follow-up:

- did the user repeat a scan
- did they change behavior
- did they escalate
- did the summary help a caregiver or clinician conversation

That is where workflow advantage appears.

## What You Need To Learn

### Founder Learning Agenda

- PPG and rPPG biophysics
- contact PPG morphology basics
- experimental design and measurement error
- Bland-Altman, correlation, MAE, RMSE, bias, drift
- consumer health claim boundaries
- privacy and consent architecture
- behavioral product design
- channel economics and retention math

### Team Learning Agenda

- mobile camera pipeline behavior across devices
- ROI tracking and exposure control
- motion compensation and signal quality estimation
- signal-processing benchmarking
- annotation and data governance
- clinical review of language and claims
- experiment operations

## Stakeholders You Need Early

| Stakeholder | Why they matter | When |
| --- | --- | --- |
| Founder / product lead | owns problem selection, scope discipline, and narrative | now |
| Signal processing / ML lead | owns truth-building and algorithm iteration | now |
| Senior mobile engineer | owns camera pipeline reliability and capture UX | now |
| Data / backend engineer | owns exports, datasets, experiment tracking, dashboards | now |
| Clinical advisor | keeps claims and escalation language safe and credible | now |
| Regulatory / privacy counsel | keeps wellness vs clinical boundary explicit | before launch |
| Design partner users | create real behavior and trust feedback | now |
| Growth lead | finds the first repeatable acquisition channel | phase 3 |
| Referral partners: lab / telehealth / coach | closes the action loop | phase 3 |
| Investors | fund the data flywheel once evidence exists | after phase 1 or 2 evidence |

## Skills To Hire Versus Learn Yourself

Learn yourself:

- customer discovery
- product scope discipline
- basic signal-processing literacy
- validation literacy
- narrative and fundraising

Hire or contract early:

- biomedical signal-processing expertise
- mobile camera / native performance expertise
- data engineering for experiment ops
- clinical claim review
- privacy / regulatory review

## Non-Negotiable Gates

These are the equivalents of Paul's field viability checks.

### Gate 1: Evidence Gate

Before broad launch:

- no scaffolded vitals in production pathways
- no marketed claims without real paired validation
- quality thresholds and failure modes documented by cohort

### Gate 2: Trust Gate

Before social or growth scaling:

- users understand what the app can and cannot say
- low-confidence sessions do not produce fake certainty
- retry UX is better than misleading output

### Gate 3: Retention Gate

Before major fundraising on consumer scale:

- repeated use exists without bribing the user
- at least one user segment finds the loop intrinsically valuable

### Gate 4: Moat Gate

Before claiming defensibility:

- you have a dataset others do not
- you have a workflow that improves the dataset every week
- you have experiment infrastructure that turns data into better models

## Recommended Founder Mantra

For PranaScan, the equivalent of Carbon's laser is not a flashy biometric claim.
It is the disciplined ability to turn messy consumer camera traces into a trusted repeated behavior and a proprietary dataset.

That means:

- narrower launch
- stronger validation
- faster learning loops
- more repeated users
- fewer speculative claims

## Immediate Next Moves

1. Freeze the launch claim set this week.
2. Buy the three-device validation kit this week.
3. Remove or quarantine scaffolded signal paths this week.
4. Start a 10-user design-partner protocol by May 1, 2026.
5. Start collecting paired sessions in May 2026.
6. Treat `Daily Glow` as the product and `Weekly Deep Dive` as the moat-building lab.
7. Review expansion claims only after the first real benchmark report.
