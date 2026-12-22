"""Check that a dataset's reference and the extracted trace share one clock.

The eval kit compares each window with the mean reference HR whose timestamps fall inside it
(``eval_kit.manifest.series_reference``), so a trace and a reference on different clocks look
like a weak method. For every session in a manifest built by ``build_manifest`` this reports:

- ``best_lag_s``: the shift of the contact PPG that best matches the production POS waveform
  (``app.services.rppg_processor.extract_bvp``) from the trace, searched over
  ``+-max_lag_s``. Positive means the reference is late. POS can come out inverted relative to
  a finger PPG, so the search uses ``|r|`` and reports the sign as ``polarity``.
- ``corr_at_best`` and ``corr_at_zero``: Pearson r at that lag and at zero lag.
- ``hr_lag_s``: a second, independent lag from heart rate rather than waveform shape. HR is
  estimated in ``HR_WINDOW_S`` windows every ``HR_HOP_S`` (periodogram peak) for the BVP and
  for the reference shifted by each lag in ``+-max_lag_s`` (``HR_LAG_STEP_S`` steps);
  ``hr_lag_s`` is the shift with the lowest mean absolute HR difference (``hr_mae_at_lag_bpm``,
  against ``hr_mae_at_zero_bpm`` unshifted). A windowed HR series has no per-beat structure,
  so it cannot lock onto a neighbouring beat; it is coarser than the waveform lag.

Why two lags: a pulse waveform repeats every beat, so the waveform cross-correlation has a
peak every 0.4-1 s. When the face waveform matches the finger PPG poorly those peaks are of
similar height and the global maximum can sit several beats away from the true lag (on
UBFC-rPPG this put sessions 1.5-3 s off while their HR series lined up within 1 s).
- ``reference_hr_bpm`` vs ``device_hr_bpm``: the HR the reference CSV says (from the PPG
  waveform) against the oximeter's own HR, where the dataset has one (UBFC row 2).

A session is flagged ``lag_over_limit`` when both lags agree the offset is large:
``|best_lag_s| > flag_lag_s`` (default 1 s) and ``|hr_lag_s| > flag_lag_s``; if ``hr_lag_s``
cannot be measured (too short, too few windows), the waveform lag alone decides, as before.
``lag_agreement`` records which of the two exceeded the limit (``both``, ``waveform_only``,
``hr_only``, ``neither``, or ``waveform_only_hr_unmeasured``). A session is also flagged when
the best correlation is weak, or when the two reference HRs differ by more than
``flag_hr_delta_bpm``.
Flagged sessions can be dropped into a filtered manifest with ``--write-filtered``; the plan is to
keep them out of the bar until they are understood, not to hide them.

A lag under ~0.5 s barely moves a 10 s window's mean HR; finger PPG normally trails the face
by 0.1-0.3 s (pulse transit time).

Usage::

    python -m learning.benchmarks.align_check --manifest $PRANASCAN_DATA_ROOT/derived/ubfc/manifest.json \
        --output $PRANASCAN_DATA_ROOT/derived/ubfc/align_check.csv --write-filtered
"""

from __future__ import annotations

import argparse
import csv
import json
import sys
from collections.abc import Sequence
from dataclasses import asdict, dataclass
from pathlib import Path

import numpy as np
from scipy import signal

from app.services.rppg_processor import FrameSample, extract_bvp
from learning.phase1.common import load_frame_samples_csv

GRID_FS = 30.0
BAND_HZ = (0.7, 4.0)
DEFAULT_MAX_LAG_S = 3.0
DEFAULT_FLAG_LAG_S = 1.0
DEFAULT_MIN_CORR = 0.3
DEFAULT_FLAG_HR_DELTA_BPM = 5.0
# Windowed-HR lag: window length, hop, lag step, and the fewest windows it needs.
HR_WINDOW_S = 10.0
HR_HOP_S = 0.5
HR_LAG_STEP_S = 0.1
HR_MIN_WINDOWS = 10


@dataclass
class AlignResult:
    session_id: str
    best_lag_s: float | None
    polarity: int
    corr_at_best: float | None
    corr_at_zero: float | None
    reference_hr_bpm: float | None
    device_hr_bpm: float | None
    reference_minus_device_bpm: float | None
    flagged: bool
    reasons: str
    hr_lag_s: float | None = None
    hr_mae_at_lag_bpm: float | None = None
    hr_mae_at_zero_bpm: float | None = None
    lag_agreement: str = ""


def _read_xy(path: Path, x_col: str, y_col: str) -> tuple[np.ndarray, np.ndarray]:
    xs, ys = [], []
    with path.open(newline="", encoding="utf-8") as handle:
        for row in csv.DictReader(handle):
            try:
                x, y = float(row[x_col]), float(row[y_col])
            except (KeyError, ValueError):
                continue
            xs.append(x)
            ys.append(y)
    return np.asarray(xs, dtype=np.float64), np.asarray(ys, dtype=np.float64)


def _bandpass(x: np.ndarray, fs: float) -> np.ndarray:
    nyq = fs / 2.0
    sos = signal.butter(
        3, [BAND_HZ[0] / nyq, min(BAND_HZ[1], 0.9 * nyq) / nyq], "band", output="sos"
    )
    return signal.sosfiltfilt(sos, x - np.mean(x))


def _z(x: np.ndarray) -> np.ndarray:
    sd = float(np.std(x))
    return (x - np.mean(x)) / sd if sd > 1e-12 else np.zeros_like(x)


def estimate_lag(
    trace_t_s: np.ndarray,
    trace_bvp: np.ndarray,
    ref_t_s: np.ndarray,
    ref_wave: np.ndarray,
    *,
    max_lag_s: float = DEFAULT_MAX_LAG_S,
    grid_fs: float = GRID_FS,
) -> tuple[float | None, int, float | None, float | None]:
    """``(best_lag_s, polarity, |r| at best, r at zero)`` between a BVP and a reference wave.

    Both are band-passed on a shared uniform grid. ``ref(t + lag)`` is compared with
    ``bvp(t)`` for lags in ``[-max_lag_s, max_lag_s]`` at the grid step.
    """
    t0 = max(float(trace_t_s[0]), float(ref_t_s[0])) + max_lag_s
    t1 = min(float(trace_t_s[-1]), float(ref_t_s[-1])) - max_lag_s
    if t1 - t0 < 5.0:
        return None, 1, None, None
    grid = np.arange(t0, t1, 1.0 / grid_fs)
    # Filter on the full extent first, then sample, so the edges do not ring inside the grid.
    full_trace = np.arange(trace_t_s[0], trace_t_s[-1], 1.0 / grid_fs)
    bvp_f = _bandpass(np.interp(full_trace, trace_t_s, trace_bvp), grid_fs)
    full_ref = np.arange(ref_t_s[0], ref_t_s[-1], 1.0 / grid_fs)
    ref_f = _bandpass(np.interp(full_ref, ref_t_s, ref_wave), grid_fs)
    bvp = _z(np.interp(grid, full_trace, bvp_f))
    if not np.any(bvp):
        return None, 1, None, None
    n_lag = int(round(max_lag_s * grid_fs))
    lags = np.arange(-n_lag, n_lag + 1) / grid_fs
    corrs = np.array(
        [float(np.mean(bvp * _z(np.interp(grid + lag, full_ref, ref_f)))) for lag in lags]
    )
    best = int(np.argmax(np.abs(corrs)))
    zero = corrs[n_lag]
    return (
        round(float(lags[best]), 4),
        1 if corrs[best] >= 0 else -1,
        round(float(abs(corrs[best])), 4),
        round(float(zero), 4),
    )


def _window_hr_bpm(x: np.ndarray, fs: float, starts: np.ndarray, n_win: int) -> np.ndarray:
    """Periodogram-peak HR (BPM, inside ``BAND_HZ``) of ``x[start : start + n_win]`` per start."""
    taper = np.hanning(n_win)
    nfft = max(4096, int(2 ** np.ceil(np.log2(n_win))))
    out = np.empty(starts.size)
    for i, start in enumerate(starts):
        seg = signal.detrend(x[start : start + n_win]) * taper
        f, p = signal.periodogram(seg, fs, nfft=nfft)
        m = (f >= BAND_HZ[0]) & (f <= BAND_HZ[1])
        out[i] = 60.0 * f[m][np.argmax(p[m])]
    return out


def windowed_hr_lag(
    trace_t_s: np.ndarray,
    trace_bvp: np.ndarray,
    ref_t_s: np.ndarray,
    ref_wave: np.ndarray,
    *,
    max_lag_s: float = DEFAULT_MAX_LAG_S,
    grid_fs: float = GRID_FS,
    window_s: float = HR_WINDOW_S,
    hop_s: float = HR_HOP_S,
    step_s: float = HR_LAG_STEP_S,
) -> tuple[float | None, float | None, float | None]:
    """``(hr_lag_s, MAE at that lag, MAE at zero)``: the reference shift that best matches the
    windowed HR of the BVP. ``None`` values if there are fewer than ``HR_MIN_WINDOWS`` windows.

    Windows start ``max_lag_s`` inside the overlap at both ends, so every shifted reference
    window lies on real samples.
    """
    t0 = max(float(trace_t_s[0]), float(ref_t_s[0]))
    t1 = min(float(trace_t_s[-1]), float(ref_t_s[-1]))
    grid = np.arange(t0, t1, 1.0 / grid_fs)
    n_win = int(round(window_s * grid_fs))
    margin = int(np.ceil(max_lag_s * grid_fs))
    starts = np.arange(margin, grid.size - margin - n_win, max(1, int(round(hop_s * grid_fs))))
    if starts.size < HR_MIN_WINDOWS:
        return None, None, None
    bvp = _bandpass(np.interp(grid, trace_t_s, trace_bvp), grid_fs)
    if not np.any(bvp):
        return None, None, None
    hr_bvp = _window_hr_bpm(bvp, grid_fs, starts, n_win)
    n_step = int(round(max_lag_s / step_s))
    lags = np.arange(-n_step, n_step + 1) * step_s
    mae = np.empty(lags.size)
    for i, lag in enumerate(lags):
        ref = _bandpass(np.interp(grid + lag, ref_t_s, ref_wave), grid_fs)
        mae[i] = float(np.mean(np.abs(hr_bvp - _window_hr_bpm(ref, grid_fs, starts, n_win))))
    best = int(np.argmin(mae))
    return round(float(lags[best]), 4), round(float(mae[best]), 3), round(float(mae[n_step]), 3)


def _mean_or_none(x: np.ndarray, lo: float = 30.0, hi: float = 220.0) -> float | None:
    x = x[np.isfinite(x) & (x >= lo) & (x <= hi)]
    return round(float(np.mean(x)), 3) if x.size else None


def lag_agreement(waveform_lag_s: float | None, hr_lag_s: float | None, flag_lag_s: float) -> str:
    """Which lag estimates exceed ``flag_lag_s``; ``lag_over_limit`` needs ``both`` (or the
    waveform alone when the HR lag could not be measured)."""
    if waveform_lag_s is None:
        return ""
    wave_over = abs(waveform_lag_s) > flag_lag_s
    if hr_lag_s is None:
        return "waveform_only_hr_unmeasured" if wave_over else "neither"
    hr_over = abs(hr_lag_s) > flag_lag_s
    return {
        (True, True): "both",
        (True, False): "waveform_only",
        (False, True): "hr_only",
        (False, False): "neither",
    }[(wave_over, hr_over)]


def check_session(
    session_id: str,
    frames: Sequence[FrameSample],
    reference_waveform_csv: Path,
    reference_csv: Path | None = None,
    device_hr_csv: Path | None = None,
    *,
    max_lag_s: float = DEFAULT_MAX_LAG_S,
    flag_lag_s: float = DEFAULT_FLAG_LAG_S,
    min_corr: float = DEFAULT_MIN_CORR,
    flag_hr_delta_bpm: float = DEFAULT_FLAG_HR_DELTA_BPM,
) -> AlignResult:
    reasons: list[str] = []
    lag = corr = corr0 = None
    hr_lag = hr_mae = hr_mae0 = None
    polarity = 1
    try:
        bvp = extract_bvp(list(frames))
        ref_t, ref_w = _read_xy(reference_waveform_csv, "t_s", "ppg")
        lag, polarity, corr, corr0 = estimate_lag(
            bvp.timestamps_s, bvp.bvp, ref_t, ref_w, max_lag_s=max_lag_s
        )
        hr_lag, hr_mae, hr_mae0 = windowed_hr_lag(
            bvp.timestamps_s, bvp.bvp, ref_t, ref_w, max_lag_s=max_lag_s
        )
    except ValueError as exc:
        reasons.append(f"no_bvp:{exc}")
    agreement = lag_agreement(lag, hr_lag, flag_lag_s)
    if lag is None:
        reasons.append("lag_not_measured")
    else:
        if agreement in ("both", "waveform_only_hr_unmeasured"):
            reasons.append("lag_over_limit")
        if corr is not None and corr < min_corr:
            reasons.append("weak_correlation")

    ref_hr = device_hr = delta = None
    if reference_csv is not None and reference_csv.exists():
        _, hr = _read_xy(reference_csv, "timestamp_ms", "hr_bpm")
        ref_hr = _mean_or_none(hr)
    if device_hr_csv is not None and device_hr_csv.exists():
        _, hr = _read_xy(device_hr_csv, "t_s", "hr_bpm")
        device_hr = _mean_or_none(hr)
    if ref_hr is not None and device_hr is not None:
        delta = round(ref_hr - device_hr, 3)
        if abs(delta) > flag_hr_delta_bpm:
            reasons.append("reference_vs_device_hr")
    return AlignResult(
        session_id=session_id,
        best_lag_s=lag,
        polarity=polarity,
        corr_at_best=corr,
        corr_at_zero=corr0,
        reference_hr_bpm=ref_hr,
        device_hr_bpm=device_hr,
        reference_minus_device_bpm=delta,
        flagged=bool(reasons),
        reasons=";".join(reasons),
        hr_lag_s=hr_lag,
        hr_mae_at_lag_bpm=hr_mae,
        hr_mae_at_zero_bpm=hr_mae0,
        lag_agreement=agreement,
    )


def check_manifest(manifest_path: str | Path, **kwargs) -> list[AlignResult]:
    path = Path(manifest_path)
    manifest = json.loads(path.read_text(encoding="utf-8"))
    base = path.parent
    results = []
    for entry in manifest["sessions"]:
        meta = entry.get("metadata") or {}
        wave = meta.get("reference_waveform_csv")
        if not wave or not entry.get("trace_csv"):
            results.append(
                AlignResult(
                    entry["session_id"],
                    None,
                    1,
                    None,
                    None,
                    None,
                    None,
                    None,
                    True,
                    "no_reference_waveform",
                )
            )
            continue
        frames = load_frame_samples_csv(base / entry["trace_csv"])
        results.append(
            check_session(
                entry["session_id"],
                frames,
                base / wave,
                base / entry["reference_csv"] if entry.get("reference_csv") else None,
                base / meta["device_hr_csv"] if meta.get("device_hr_csv") else None,
                **kwargs,
            )
        )
    return results


def write_results(path: Path, results: Sequence[AlignResult]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fields = list(AlignResult.__dataclass_fields__)
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        for r in results:
            writer.writerow({k: ("" if v is None else v) for k, v in asdict(r).items()})


def write_filtered_manifest(manifest_path: Path, results: Sequence[AlignResult], out: Path) -> int:
    """Copy the manifest without flagged sessions (paths stay relative to the same folder)."""
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    flagged = {r.session_id for r in results if r.flagged}
    manifest["sessions"] = [s for s in manifest["sessions"] if s["session_id"] not in flagged]
    manifest["excluded_by_align_check"] = sorted(flagged)
    out.write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return len(manifest["sessions"])


def summarize(results: Sequence[AlignResult]) -> dict[str, float | int | None]:
    lags = np.array([r.best_lag_s for r in results if r.best_lag_s is not None], dtype=float)
    return {
        "n_sessions": len(results),
        "n_flagged": sum(r.flagged for r in results),
        "median_lag_s": round(float(np.median(lags)), 3) if lags.size else None,
        "max_abs_lag_s": round(float(np.max(np.abs(lags))), 3) if lags.size else None,
    }


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--manifest", type=Path, required=True)
    parser.add_argument("--output", type=Path, default=None)
    parser.add_argument("--max-lag-s", type=float, default=DEFAULT_MAX_LAG_S)
    parser.add_argument("--flag-lag-s", type=float, default=DEFAULT_FLAG_LAG_S)
    parser.add_argument("--min-corr", type=float, default=DEFAULT_MIN_CORR)
    parser.add_argument("--flag-hr-delta", type=float, default=DEFAULT_FLAG_HR_DELTA_BPM)
    parser.add_argument(
        "--write-filtered",
        action="store_true",
        help="also write manifest_aligned.json without flagged sessions",
    )
    args = parser.parse_args(argv)
    results = check_manifest(
        args.manifest,
        max_lag_s=args.max_lag_s,
        flag_lag_s=args.flag_lag_s,
        min_corr=args.min_corr,
        flag_hr_delta_bpm=args.flag_hr_delta,
    )
    out = args.output or args.manifest.parent / "align_check.csv"
    write_results(out, results)
    summary = summarize(results)
    print(json.dumps(summary))
    for r in results:
        if r.flagged:
            print(f"  flagged {r.session_id}: {r.reasons} (lag {r.best_lag_s}, r {r.corr_at_best})")
    if args.write_filtered:
        kept = write_filtered_manifest(
            args.manifest, results, args.manifest.parent / "manifest_aligned.json"
        )
        print(f"manifest_aligned.json keeps {kept} sessions")
    return 0


if __name__ == "__main__":
    sys.exit(main())
