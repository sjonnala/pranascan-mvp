"""Score PranaScan's per-session HR the way rPPG-Toolbox scores UBFC-rPPG, next to its table.

rPPG-Toolbox (Liu et al., "rPPG-Toolbox: Deep Remote PPG Toolbox", NeurIPS 2023 Datasets and
Benchmarks, arXiv:2210.00716v3) reports UBFC-rPPG results at video level in its Table 7. Its
code (github.com/ubicomplab/rPPG-Toolbox, ``evaluation/post_process.py`` and
``unsupervised_methods/unsupervised_predictor.py``, read at commit b7500b8) does this per video:

1. Label HR: take row 1 of ``ground_truth.txt`` (the PPG, one sample per frame at 30 fps),
   detrend it (Tarvainen smoothness priors, lambda 100), band-pass it with a 1st-order
   Butterworth (``filtfilt``), then take the periodogram peak (``nfft`` = next power of two)
   inside the band, times 60. The paper used 0.75-2.5 Hz; the current code defaults to
   0.6-3.3 Hz and its comments recommend 0.75-2.5 to match the paper. We use 0.75-2.5.
2. Predicted HR: the same FFT on the method's BVP over the whole video.
3. Metrics over videos: MAE, RMSE, MAPE, Pearson r, each with the toolbox's own standard-error
   formula (``std(|e|)/sqrt(n)`` for MAE, ``sqrt(std(e^2)/sqrt(n))`` for RMSE, ``std(|e|/y)/
   sqrt(n)*100`` for MAPE, ``sqrt((1-r^2)/(n-2))`` for r).

This module reproduces step 1 and step 3 exactly. Step 2 is replaced by each PranaScan
method's own whole-session HR from the eval kit (``per_session.csv``), because the point is to
score PranaScan's pipeline, not to re-run the toolbox's. The differences are listed in
``PROTOCOL_DIFFERENCES`` and printed with every comparison table.
"""

from __future__ import annotations

import argparse
import csv
import json
import math
import sys
from collections.abc import Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import numpy as np
from scipy import signal, sparse
from scipy.sparse.linalg import spsolve

TOOLBOX_BAND_HZ = (0.75, 2.5)
DETREND_LAMBDA = 100.0

CITATION = (
    "Liu et al., rPPG-Toolbox: Deep Remote PPG Toolbox, NeurIPS 2023 Datasets and Benchmarks "
    "(arXiv:2210.00716v3), Appendix G, Table 7, UBFC-rPPG block"
)

# Table 7, UBFC-rPPG test set, copied from arXiv:2210.00716v3 (read 20 Dec 2026).
# Values are (MAE, RMSE, MAPE %, Pearson r, SNR dB), each "value +- standard error".
PUBLISHED_UBFC: tuple[dict[str, Any], ...] = (
    {
        "method": "GREEN",
        "train": "none",
        "mae": (19.73, 3.75),
        "rmse": (31.00, 235.38),
        "mape": (18.72, 3.33),
        "pearson": (0.37, 0.15),
        "snr_db": (-11.18, 1.63),
    },
    {
        "method": "ICA",
        "train": "none",
        "mae": (16.00, 3.09),
        "rmse": (25.65, 163.58),
        "mape": (15.35, 2.77),
        "pearson": (0.44, 0.14),
        "snr_db": (-9.91, 1.78),
    },
    {
        "method": "CHROM",
        "train": "none",
        "mae": (4.06, 1.21),
        "rmse": (8.83, 33.93),
        "mape": (3.84, 1.10),
        "pearson": (0.89, 0.07),
        "snr_db": (-2.96, 1.18),
    },
    {
        "method": "LGI",
        "train": "none",
        "mae": (15.80, 3.67),
        "rmse": (28.55, 236.17),
        "mape": (14.70, 3.20),
        "pearson": (0.36, 0.15),
        "snr_db": (-8.15, 1.41),
    },
    {
        "method": "PBV",
        "train": "none",
        "mae": (15.90, 3.25),
        "rmse": (26.40, 199.71),
        "mape": (15.17, 2.91),
        "pearson": (0.48, 0.14),
        "snr_db": (-9.16, 1.35),
    },
    {
        "method": "POS",
        "train": "none",
        "mae": (4.08, 1.01),
        "rmse": (7.72, 21.87),
        "mape": (3.93, 0.91),
        "pearson": (0.92, 0.06),
        "snr_db": (-2.39, 1.14),
    },
    {
        "method": "TS-CAN",
        "train": "PURE",
        "mae": (1.30, 0.40),
        "rmse": (2.87, 3.05),
        "mape": (1.50, 0.47),
        "pearson": (0.99, 0.02),
        "snr_db": (1.49, 1.13),
    },
    {
        "method": "TS-CAN",
        "train": "SCAMPS",
        "mae": (3.62, 0.91),
        "rmse": (6.92, 18.30),
        "mape": (3.53, 0.84),
        "pearson": (0.93, 0.06),
        "snr_db": (-3.91, 0.98),
    },
    {
        "method": "PhysNet",
        "train": "PURE",
        "mae": (0.98, 0.35),
        "rmse": (2.48, 2.55),
        "mape": (1.12, 0.42),
        "pearson": (0.99, 0.02),
        "snr_db": (1.09, 1.15),
    },
    {
        "method": "PhysNet",
        "train": "SCAMPS",
        "mae": (5.40, 1.46),
        "rmse": (10.89, 48.53),
        "mape": (5.43, 1.38),
        "pearson": (0.82, 0.09),
        "snr_db": (-4.97, 1.03),
    },
    {
        "method": "PhysFormer",
        "train": "PURE",
        "mae": (1.44, 0.54),
        "rmse": (3.77, 7.93),
        "mape": (1.66, 0.62),
        "pearson": (0.98, 0.03),
        "snr_db": (0.18, 1.12),
    },
    {
        "method": "PhysFormer",
        "train": "SCAMPS",
        "mae": (4.56, 1.46),
        "rmse": (10.48, 68.96),
        "mape": (5.18, 1.93),
        "pearson": (0.81, 0.09),
        "snr_db": (-6.34, 0.80),
    },
    {
        "method": "DeepPhys",
        "train": "PURE",
        "mae": (1.21, 0.41),
        "rmse": (2.90, 3.75),
        "mape": (1.42, 0.49),
        "pearson": (0.99, 0.02),
        "snr_db": (1.74, 1.16),
    },
    {
        "method": "DeepPhys",
        "train": "SCAMPS",
        "mae": (3.10, 1.44),
        "rmse": (9.81, 74.70),
        "mape": (3.08, 1.32),
        "pearson": (0.87, 0.08),
        "snr_db": (-0.79, 1.22),
    },
    {
        "method": "EfficientPhys-C",
        "train": "PURE",
        "mae": (2.07, 0.92),
        "rmse": (6.32, 32.01),
        "mape": (2.10, 0.87),
        "pearson": (0.94, 0.05),
        "snr_db": (-0.12, 1.20),
    },
    {
        "method": "EfficientPhys-C",
        "train": "SCAMPS",
        "mae": (12.64, 3.15),
        "rmse": (23.99, 182.44),
        "mape": (11.26, 2.67),
        "pearson": (0.34, 0.15),
        "snr_db": (-9.36, 1.05),
    },
)

PROTOCOL_DIFFERENCES: tuple[str, ...] = (
    "Label HR is the same as the toolbox's (FFT peak of the detrended, 0.75-2.5 Hz band-passed "
    "contact PPG over the whole video).",
    "Predicted HR comes from each PranaScan method's own whole-session estimate: production "
    "process_frames and the classical baselines (green, ica, chrom, pos) use peak intervals, "
    "pbv_i30 its own spectral rule. The *_tb rows are ports of the toolbox's own GREEN, "
    "ICA_POH, CHROME_DEHAAN and POS_WANG with its FFT HR (eval_kit.toolbox_baselines, checked "
    "against the toolbox code), so for them only the ROI and input trace differ.",
    "ROI: PranaScan averages one MediaPipe face-mesh patch (forehead by default; cheeks and a "
    "fused trace are also extracted). The toolbox averages a Haar-cascade face box enlarged "
    "1.5x and resized to 72x72, detected once on the first frame.",
    "Methods that abstain (production process_frames, pbv_i30) are scored twice: on the "
    "videos they answered, and on every video using the HR they would have given before "
    "abstaining. The toolbox's methods never abstain, so the second row is the like-for-like one.",
    "No SNR column for PranaScan: the eval kit keeps HR estimates, not waveforms.",
    "Same 42 subjects as the toolbox (BEGIN 0.0, END 1.0 in its UBFC-rPPG unsupervised config) "
    "unless sessions were dropped by align_check; the table says how many videos it covers.",
)


def toolbox_detrend(x: np.ndarray, lam: float = DETREND_LAMBDA) -> np.ndarray:
    """Tarvainen et al. smoothness-priors detrend, as ``post_process._detrend`` (sparse solve)."""
    x = np.asarray(x, dtype=np.float64)
    n = x.size
    if n < 3:
        return x - np.mean(x) if n else x
    ones = np.ones(n)
    d = sparse.spdiags([ones, -2 * ones, ones], [0, 1, 2], n - 2, n)
    a = sparse.identity(n, format="csc") + (lam**2) * (d.T @ d)
    return x - spsolve(a.tocsc(), x)


def toolbox_fft_hr(
    x: np.ndarray,
    fs: float,
    low_hz: float = TOOLBOX_BAND_HZ[0],
    high_hz: float = TOOLBOX_BAND_HZ[1],
) -> float:
    """``post_process._calculate_fft_hr``: periodogram peak in the band (nfft = next pow2)."""
    x = np.asarray(x, dtype=np.float64)
    n = 1 if x.size == 0 else 2 ** int(math.ceil(math.log2(x.size)))
    f, pxx = signal.periodogram(x, fs=fs, nfft=n, detrend=False)
    mask = (f >= low_hz) & (f <= high_hz)
    if not mask.any():
        return float("nan")
    return float(f[mask][int(np.argmax(pxx[mask]))] * 60.0)


def toolbox_label_hr(t_s: np.ndarray, ppg: np.ndarray, fs: float | None = None) -> float:
    """Video-level label HR from a contact PPG, as the toolbox computes ``hr_label``."""
    t = np.asarray(t_s, dtype=np.float64)
    y = np.asarray(ppg, dtype=np.float64)
    if fs is None:
        fs = 1.0 / float(np.median(np.diff(t)))
    grid = t[0] + np.arange(int(math.floor((t[-1] - t[0]) * fs)) + 1) / fs
    y = np.interp(grid, t, y)
    y = toolbox_detrend(y)
    b, a = signal.butter(1, [TOOLBOX_BAND_HZ[0] / fs * 2, TOOLBOX_BAND_HZ[1] / fs * 2], "bandpass")
    y = signal.filtfilt(b, a, y)
    return toolbox_fft_hr(y, fs)


@dataclass(frozen=True)
class ToolboxScore:
    n: int
    mae: float
    mae_se: float
    rmse: float
    rmse_se: float
    mape: float
    mape_se: float
    pearson: float
    pearson_se: float


def toolbox_metrics(pred: Sequence[float], label: Sequence[float]) -> ToolboxScore:
    """MAE, RMSE, MAPE and Pearson with the toolbox's standard-error formulas."""
    p = np.asarray(pred, dtype=np.float64)
    g = np.asarray(label, dtype=np.float64)
    keep = np.isfinite(p) & np.isfinite(g)
    p, g = p[keep], g[keep]
    n = int(p.size)
    nan = float("nan")
    if n == 0:
        return ToolboxScore(0, nan, nan, nan, nan, nan, nan, nan, nan)
    err = p - g
    abs_err = np.abs(err)
    sq = err**2
    rel = abs_err / g
    sqrt_n = math.sqrt(n)
    if n >= 3 and np.std(p) > 1e-12 and np.std(g) > 1e-12:
        r = float(np.corrcoef(p, g)[0, 1])
        r_se = math.sqrt((1 - r**2) / (n - 2))
    else:
        r = r_se = nan
    return ToolboxScore(
        n=n,
        mae=float(np.mean(abs_err)),
        mae_se=float(np.std(abs_err) / sqrt_n),
        rmse=float(np.sqrt(np.mean(sq))),
        rmse_se=float(math.sqrt(np.std(sq) / sqrt_n)),
        mape=float(np.mean(rel) * 100.0),
        mape_se=float(np.std(rel) / sqrt_n * 100.0),
        pearson=r,
        pearson_se=r_se,
    )


def _read_waveform(path: Path) -> tuple[np.ndarray, np.ndarray]:
    t, y = [], []
    with path.open(newline="", encoding="utf-8") as handle:
        for row in csv.DictReader(handle):
            t.append(float(row["t_s"]))
            y.append(float(row["ppg"]))
    return np.asarray(t), np.asarray(y)


def label_hr_by_session(manifest_path: str | Path) -> dict[str, float]:
    """Toolbox label HR for every manifest session that has ``reference_waveform_csv``."""
    path = Path(manifest_path)
    manifest = json.loads(path.read_text(encoding="utf-8"))
    out: dict[str, float] = {}
    for entry in manifest["sessions"]:
        wave = (entry.get("metadata") or {}).get("reference_waveform_csv")
        if wave:
            t, y = _read_waveform(path.parent / wave)
            out[entry["session_id"]] = toolbox_label_hr(t, y)
    return out


def _opt(x: str) -> float:
    return float(x) if x not in ("", None) else float("nan")


def compare(per_session_csv: str | Path, labels: dict[str, float]) -> list[dict[str, Any]]:
    """One row per PranaScan method (two for abstaining methods) under the toolbox's metrics."""
    by_method: dict[str, list[dict[str, str]]] = {}
    with Path(per_session_csv).open(newline="", encoding="utf-8") as handle:
        for row in csv.DictReader(handle):
            if row["session_id"] in labels and row.get("level", "session") == "session":
                by_method.setdefault(row["method"], []).append(row)
    rows: list[dict[str, Any]] = []
    for method, items in by_method.items():
        gt = [labels[r["session_id"]] for r in items]
        answered = [_opt(r["hr_pred"]) for r in items]
        raw = [_opt(r["hr_raw"]) if r["hr_raw"] != "" else _opt(r["hr_pred"]) for r in items]
        n_abstain = sum(not math.isfinite(x) for x in answered)
        rows.append(
            {
                "method": method,
                "scope": "answered videos" if n_abstain else "all videos",
                "n_videos": len(items),
                "n_abstained": n_abstain,
                "score": toolbox_metrics(answered, gt),
            }
        )
        if n_abstain:
            rows.append(
                {
                    "method": method,
                    "scope": "all videos, HR before abstaining",
                    "n_videos": len(items),
                    "n_abstained": 0,
                    "score": toolbox_metrics(raw, gt),
                }
            )
    return rows


#: Table 7 method -> (toolbox port, PranaScan production-path baseline).
PAIRED: tuple[tuple[str, str, str], ...] = (
    ("GREEN", "green_tb", "green"),
    ("ICA", "ica_tb", "ica"),
    ("CHROM", "chrom_tb", "chrom"),
    ("POS", "pos_tb", "pos"),
)


def _find(rows: Sequence[dict[str, Any]], method: str, *scopes: str) -> dict[str, Any] | None:
    for scope in scopes:
        for r in rows:
            if r["method"] == method and r["scope"] == scope:
                return r
    return None


def _cell(r: dict[str, Any] | None) -> str:
    if r is None or r.get("mae") is None:
        return "–"
    se = r.get("mae_se")
    return _pm(r["mae"], se if se is not None else float("nan"))


def render_paired(rows: Sequence[dict[str, Any]]) -> str:
    """Table 7's unsupervised methods next to their ports (``*_tb``) and PranaScan's own
    baselines, plus how ``pos_tb`` compares with ``prod_pos``. ``rows`` as in the JSON."""
    published = {p["method"]: p for p in PUBLISHED_UBFC if p["train"] == "none"}
    lines = [
        "### Toolbox methods on PranaScan traces, next to Table 7 (MAE ± SE, BPM)",
        "",
        "| Method | Table 7 (toolbox ROI) | Toolbox port on PranaScan trace (`*_tb`) | "
        "PranaScan production-path baseline |",
        "|---|---|---|---|",
    ]
    for name, tb, own in PAIRED:
        tb_row = _find(rows, tb, "all videos")
        lines.append(
            f"| {name} | {_pm(*published[name]['mae'])} | "
            f"{_cell(tb_row)} (`{tb}`) | {_cell(_find(rows, own, 'all videos'))} (`{own}`) |"
        )
    prod = _find(rows, "prod_pos", "all videos, HR before abstaining", "all videos")
    lines.append(f"| prod_pos (shipping path) | – | – | {_cell(prod)} (`prod_pos`, all videos) |")
    pos_tb = _find(rows, "pos_tb", "all videos")
    if prod is not None and pos_tb is not None and None not in (prod["mae"], pos_tb["mae"]):
        diff = prod["mae"] - pos_tb["mae"]
        ses = [x for x in (pos_tb.get("mae_se"), prod.get("mae_se")) if x is not None]
        within = bool(ses) and abs(diff) < max(ses)
        a, b = f"pos_tb ({pos_tb['mae']:.2f} BPM)", f"prod_pos ({prod['mae']:.2f} BPM)"
        if within:
            head = f"**{a} and {b} are level (gap inside the standard errors)**"
            tail = (
                f"The gap is {abs(diff):.2f} BPM; the standard errors are "
                f"± {pos_tb['mae_se']:.2f} and ± {prod['mae_se']:.2f}."
            )
        else:
            head = f"**{a} {'beats' if diff > 0 else 'does not beat'} {b}**"
            tail = f"The gap is {abs(diff):.2f} BPM, outside the standard errors."
        lines += [
            "",
            f"{head} on the toolbox protocol over the same {pos_tb['n']} videos (prod_pos scored "
            f"on the HR it gives before abstaining). {tail}",
        ]
    return "\n".join(lines) + "\n"


def _pm(v: float, se: float, nd: int = 2) -> str:
    if not math.isfinite(v):
        return "–"
    return f"{v:.{nd}f} ± {se:.{nd}f}" if math.isfinite(se) else f"{v:.{nd}f}"


def render_markdown(rows: Sequence[dict[str, Any]], dataset_note: str = "") -> str:
    lines = [
        "## PranaScan vs rPPG-Toolbox on UBFC-rPPG (video level, toolbox label HR)",
        "",
        "| Method | Source | Videos scored | MAE ↓ | RMSE ↓ | MAPE % ↓ | Pearson r ↑ |",
        "|---|---|---|---|---|---|---|",
    ]
    for r in rows:
        s: ToolboxScore = r["score"]
        lines.append(
            f"| PranaScan {r['method']} ({r['scope']}) | this run | {s.n} of {r['n_videos']} | "
            f"{_pm(s.mae, s.mae_se)} | {_pm(s.rmse, s.rmse_se)} | {_pm(s.mape, s.mape_se)} | "
            f"{_pm(s.pearson, s.pearson_se)} |"
        )
    for p in PUBLISHED_UBFC:
        train = "unsupervised" if p["train"] == "none" else f"trained on {p['train']}"
        lines.append(
            f"| {p['method']} ({train}) | toolbox Table 7 | 42 (paper) | {_pm(*p['mae'])} | "
            f"{_pm(*p['rmse'])} | {_pm(*p['mape'])} | {_pm(*p['pearson'])} |"
        )
    lines += ["", f"Published rows: {CITATION}. ± is the toolbox's standard error.", ""]
    lines += [render_paired(_score_json(rows))]
    if dataset_note:
        lines += [dataset_note, ""]
    lines += ["Protocol differences:", ""]
    lines += [f"- {d}" for d in PROTOCOL_DIFFERENCES]
    return "\n".join(lines) + "\n"


def _score_json(rows: Sequence[dict[str, Any]]) -> list[dict[str, Any]]:
    out = []
    for r in rows:
        d = {k: v for k, v in r.items() if k != "score"}
        d.update(
            {
                k: (None if not math.isfinite(v) else round(v, 4)) if isinstance(v, float) else v
                for k, v in r["score"].__dict__.items()
            }
        )
        out.append(d)
    return out


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--manifest", type=Path, required=True)
    parser.add_argument("--run-dir", type=Path, required=True, help="eval_runner output folder")
    args = parser.parse_args(argv)
    labels = label_hr_by_session(args.manifest)
    rows = compare(args.run_dir / "per_session.csv", labels)
    md = render_markdown(rows)
    (args.run_dir / "toolbox_comparison.md").write_text(md, encoding="utf-8")
    (args.run_dir / "toolbox_comparison.json").write_text(
        json.dumps(
            {
                "citation": CITATION,
                "rows": _score_json(rows),
                "paired_markdown": render_paired(_score_json(rows)),
            },
            indent=2,
        )
        + "\n",
        encoding="utf-8",
    )
    print(md)
    return 0


if __name__ == "__main__":
    sys.exit(main())
