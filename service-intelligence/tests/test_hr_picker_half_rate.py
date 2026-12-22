"""Half-rate guard for the production beat spacing (issue #11).

The sub-harmonic-summation picker (``_dominant_frequency``) can lock onto half the heart rate on
noisy traces; the peak spacing it sets then skips every other beat. ``_beat_spacing_frequency``
switches to the zero-padded periodogram peak only when that peak is about twice the pick and the
pick's 2f component is not phase-locked to it. These tests pin the trade-off:

1. half-rate traps are corrected (and never made worse);
2. a slow pulse with a strong 2nd harmonic in heavy noise is not doubled (<= 1%);
3. high heart rates are not halved;
4. abstention is unchanged (the SNR gate still uses the SHS pick);
5. clean pulses give the same beats as before;
6. an opt-in UBFC benchmark gate (needs local data; skipped otherwise).
"""

from __future__ import annotations

import os
from pathlib import Path

import numpy as np
import pytest
from scipy import signal

from app.services import rppg_processor as rp

FS = 30.0
T = np.arange(0.0, 10.0, 1.0 / FS)


def _bvp(raw: np.ndarray) -> np.ndarray:
    """Normalise and band-pass like ``extract_bvp`` does after the POS projection."""
    out = rp._bandpass_signal(raw / np.std(raw), FS, rp.HR_LOW_HZ, rp.HR_HIGH_HZ)
    assert out is not None
    return out


def _pulse_phase(hr_bpm: float, hrv_depth: float = 0.03, hrv_hz: float = 0.25) -> np.ndarray:
    freq = hr_bpm / 60.0 * (1.0 + hrv_depth * np.sin(2 * np.pi * hrv_hz * T))
    return 2 * np.pi * np.cumsum(freq) / FS


def _hr(trace: np.ndarray, peaks: np.ndarray) -> float:
    if len(peaks) < 3:
        return float("nan")
    return 60.0 * FS / float(np.mean(np.diff(peaks)))


def _hr_guarded(trace: np.ndarray) -> float:
    dominant = rp._dominant_frequency(trace, FS, rp.HR_LOW_HZ, rp.HR_HIGH_HZ)
    return _hr(trace, rp._detect_beats(trace, FS, dominant))


def _hr_current(trace: np.ndarray) -> float:
    """Behaviour before the guard: spacing straight from the SHS pick."""
    dominant = rp._dominant_frequency(trace, FS, rp.HR_LOW_HZ, rp.HR_HIGH_HZ)
    distance = max(1, int(rp.PEAK_DISTANCE_FRACTION * FS / dominant))
    prominence = max(0.01, float(np.std(trace)) * 0.08)
    peaks, _ = signal.find_peaks(trace, distance=distance, prominence=prominence)
    return _hr(trace, peaks)


def _slow_pulse_with_harmonic(rng, hr_bpm: float, a2: float, noise_sd: float) -> np.ndarray:
    ph = _pulse_phase(hr_bpm)
    raw = np.sin(ph) + a2 * np.sin(2 * ph + rng.uniform(0, 2 * np.pi))
    return _bvp(raw + noise_sd * rng.standard_normal(T.size))


def _pulse_with_half_rate_sinusoid(rng, power_fraction: float) -> np.ndarray:
    ph = _pulse_phase(100.0, hrv_depth=0.02, hrv_hz=0.2)
    spurious_hz = 50.0 / 60.0 * (1.0 + 0.05 * rng.standard_normal())
    spurious = np.sin(2 * np.pi * spurious_hz * T + rng.uniform(0, 2 * np.pi))
    raw = np.sin(ph) + np.sqrt(power_fraction) * spurious
    return _bvp(raw + 0.5 * rng.standard_normal(T.size))


def _pulse_with_half_rate_band_noise(rng, power_fraction: float) -> np.ndarray:
    """100 BPM pulse plus band-limited noise (0.15 Hz wide) centred on 50 BPM."""
    pulse = np.sin(_pulse_phase(100.0, hrv_depth=0.02, hrv_hz=0.2))
    center = 100.0 / 120.0
    b, a = signal.butter(2, [(center - 0.075) / (FS / 2), (center + 0.075) / (FS / 2)], "bandpass")
    band = signal.filtfilt(b, a, rng.standard_normal(T.size + 200))[100:-100]
    band = band / np.std(band) * np.std(pulse) * np.sqrt(power_fraction)
    return _bvp(pulse + band + 0.5 * rng.standard_normal(T.size))


# --------------------------------------------------------------------------- #
# Building blocks
# --------------------------------------------------------------------------- #


def test_padded_periodogram_peak_finds_a_clean_tone():
    x = np.sin(2 * np.pi * 1.37 * T)
    assert rp._padded_periodogram_peak(x, FS, 0.7, 4.0) == pytest.approx(1.37, abs=0.03)


def test_phase_lock_is_high_for_a_real_harmonic_and_low_for_unrelated_noise():
    rng = np.random.default_rng(0)
    harmonic_locks, noise_locks = [], []
    b, a = signal.butter(2, [0.6 / (FS / 2), 1.1 / (FS / 2)], "bandpass")
    for _ in range(50):
        harmonic_locks.append(
            rp._harmonic_phase_lock(_slow_pulse_with_harmonic(rng, 60.0, 0.8, 0.3), FS, 1.0)
        )
        pulse = np.sin(_pulse_phase(100.0, hrv_depth=0.02, hrv_hz=0.2))
        band = signal.filtfilt(b, a, rng.standard_normal(T.size + 200))[100:-100]
        noisy = _bvp(pulse + 0.7 * band / np.std(band))
        noise_locks.append(rp._harmonic_phase_lock(noisy, FS, 100.0 / 120.0))
    assert np.mean(np.asarray(harmonic_locks) > 0.8) >= 0.9
    assert float(np.median(noise_locks)) < rp.HARMONIC_PHASE_LOCK_MAX


def test_spacing_frequency_keeps_the_pick_when_the_fft_peak_is_not_near_double():
    x = _bvp(np.sin(_pulse_phase(72.0)))
    pick = rp._dominant_frequency(x, FS, rp.HR_LOW_HZ, rp.HR_HIGH_HZ)
    assert rp._beat_spacing_frequency(x, FS, pick) == pick


# --------------------------------------------------------------------------- #
# 1. Half-rate trap
# --------------------------------------------------------------------------- #


@pytest.mark.parametrize("power_fraction", [0.3, 0.45, 0.6])
def test_half_rate_sinusoid_trap_is_answered_correctly(power_fraction):
    """The issue's trap: 100 BPM pulse plus a 50 BPM sinusoid at 30-60% of its power."""
    rng = np.random.default_rng(100 + int(power_fraction * 100))
    trials = 200
    correct = sum(
        abs(_hr_guarded(_pulse_with_half_rate_sinusoid(rng, power_fraction)) - 100.0) <= 3.0
        for _ in range(trials)
    )
    assert correct / trials >= 0.95, f"{correct}/{trials} within 3 BPM"


def test_half_rate_band_noise_trap_is_corrected_more_often_than_before():
    """Harder trap, where the SHS spacing really does halve the HR (about a third of trials).

    Band-limited noise looks like a steady sinusoid over 10 s, so no single-window check can
    separate it from a real harmonic every time; the guard must still recover a clear share.
    """
    rng = np.random.default_rng(42)
    trials = 300
    before = after = 0
    for _ in range(trials):
        x = _pulse_with_half_rate_band_noise(rng, 1.0)
        before += abs(_hr_current(x) - 100.0) <= 3.0
        after += abs(_hr_guarded(x) - 100.0) <= 3.0
    assert before / trials < 0.75, "trap no longer reproduces the half-rate lock"
    assert after >= before + 0.10 * trials, f"before {before}, after {after} of {trials}"


def test_guard_never_turns_a_correct_answer_into_a_wrong_one_on_the_trap():
    rng = np.random.default_rng(7)
    broken = 0
    for _ in range(300):
        x = _pulse_with_half_rate_band_noise(rng, 0.8)
        if abs(_hr_current(x) - 100.0) <= 3.0 and abs(_hr_guarded(x) - 100.0) > 3.0:
            broken += 1
    assert broken <= 3


# --------------------------------------------------------------------------- #
# 2. Low HR with a strong 2nd harmonic in heavy noise must not be doubled
# --------------------------------------------------------------------------- #


@pytest.mark.parametrize("hr_bpm", [55.0, 60.0, 65.0])
def test_slow_pulse_with_strong_harmonic_in_heavy_noise_is_not_doubled(hr_bpm):
    rng = np.random.default_rng(int(hr_bpm))
    trials = 400
    doubled_guarded = doubled_current = 0
    for _ in range(trials):
        x = _slow_pulse_with_harmonic(rng, hr_bpm, a2=0.8, noise_sd=1.5)
        doubled_guarded += 1.8 <= _hr_guarded(x) / hr_bpm <= 2.2
        doubled_current += 1.8 <= _hr_current(x) / hr_bpm <= 2.2
    assert doubled_guarded / trials <= 0.01, f"doubled {doubled_guarded}/{trials}"
    assert doubled_guarded <= doubled_current + 2


# --------------------------------------------------------------------------- #
# 3. High HR must not be halved
# --------------------------------------------------------------------------- #


@pytest.mark.parametrize("hr_bpm", [160.0, 190.0])
def test_high_heart_rates_are_not_halved(hr_bpm):
    rng = np.random.default_rng(int(hr_bpm))
    trials = 100
    halved = close_guarded = close_current = 0
    for _ in range(trials):
        x = _slow_pulse_with_harmonic(rng, hr_bpm, a2=0.5, noise_sd=1.5)
        ratio = _hr_guarded(x) / hr_bpm
        halved += 0.4 <= ratio <= 0.6
        close_guarded += abs(ratio - 1.0) <= 0.05
        close_current += abs(_hr_current(x) / hr_bpm - 1.0) <= 0.05
    assert halved == 0
    assert close_guarded >= close_current


# --------------------------------------------------------------------------- #
# 4. Abstention is unchanged
# --------------------------------------------------------------------------- #


def _frames(rgb: np.ndarray, fps: float = 30.0) -> list[rp.FrameSample]:
    return [
        rp.FrameSample(t_ms=i * 1000.0 / fps, r_mean=float(r), g_mean=float(g), b_mean=float(b))
        for i, (r, g, b) in enumerate(rgb)
    ]


def test_snr_and_abstention_are_identical_with_and_without_the_guard(monkeypatch):
    rng = np.random.default_rng(11)
    cases = []
    for k in range(40):
        n = 300
        t = np.arange(n) / 30.0
        pulse = np.sin(2 * np.pi * (0.9 + 0.03 * k) * t)
        amp = 0.0 if k % 4 == 0 else 0.3 + 0.05 * (k % 5)
        noise = rng.standard_normal((n, 3)) * (0.5 + 0.1 * (k % 3))
        rgb = 120.0 + noise + amp * np.column_stack([0.3 * pulse, pulse, 0.6 * pulse])
        cases.append(_frames(rgb))

    guarded = [rp.process_frames(f) for f in cases]
    monkeypatch.setattr(rp, "_beat_spacing_frequency", lambda trace, fs, picked: picked)
    unguarded = [rp.process_frames(f) for f in cases]

    for a, b in zip(guarded, unguarded, strict=True):
        assert a.snr_db == b.snr_db
        assert a.abstained == b.abstained
        assert a.abstention_reason == b.abstention_reason
        assert a.quality_score == b.quality_score


# --------------------------------------------------------------------------- #
# 5. Clean pulses: same beats as before
# --------------------------------------------------------------------------- #


@pytest.mark.parametrize("hr_bpm", [48.0, 60.0, 75.0, 90.0, 110.0, 130.0, 150.0, 180.0])
def test_clean_pulses_give_the_same_beats_as_before(hr_bpm):
    rng = np.random.default_rng(int(hr_bpm))
    for _ in range(20):
        x = _slow_pulse_with_harmonic(rng, hr_bpm, a2=0.3, noise_sd=0.2)
        assert _hr_guarded(x) == pytest.approx(_hr_current(x), abs=1e-9)
        assert _hr_guarded(x) == pytest.approx(hr_bpm, rel=0.05)


# --------------------------------------------------------------------------- #
# 6. UBFC benchmark gate (opt-in: needs local data)
# --------------------------------------------------------------------------- #

_UBFC_MANIFEST = Path(os.environ.get("PRANASCAN_DATA_ROOT", "~/rppg-data")).expanduser() / (
    "derived/ubfc/manifest.json"
)


@pytest.mark.skipif(
    os.environ.get("PRANASCAN_UBFC_GATE") != "1" or not _UBFC_MANIFEST.exists(),
    reason="set PRANASCAN_UBFC_GATE=1 with UBFC data under PRANASCAN_DATA_ROOT to run",
)
def test_ubfc_answered_windows_do_not_get_worse(monkeypatch):
    from learning.eval_kit.estimators import ProductionPosEstimator
    from learning.eval_kit.eval_runner import window_starts
    from learning.eval_kit.manifest import load_manifest

    sessions = load_manifest(_UBFC_MANIFEST)
    estimator = ProductionPosEstimator()

    def answered_errors() -> np.ndarray:
        errs = []
        for s in sessions:
            for start in window_starts(s.t_s, 10.0, 2.0):
                sel = (s.t_s >= start) & (s.t_s < start + 10.0)
                est = estimator.estimate(s.t_s[sel], s.rgb[sel])["prod_pos"]
                ref = s.reference_hr(start, start + 10.0)
                if est.hr_bpm is not None and ref is not None:
                    errs.append(abs(est.hr_bpm - ref))
        return np.asarray(errs)

    after = answered_errors()
    monkeypatch.setattr(rp, "_beat_spacing_frequency", lambda trace, fs, picked: picked)
    before = answered_errors()

    assert after.size == before.size  # abstention unchanged
    assert after.mean() <= before.mean() + 1e-9
    assert int((after > 10).sum()) <= int((before > 10).sum())
