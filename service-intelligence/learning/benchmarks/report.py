"""Results tables for a benchmark run, sized for a PR description.

Reads an ``eval_runner`` output folder (``per_session.csv`` and ``per_window.csv``) and writes
``results.md``: per method, at session and window level, MAE, RMSE, Pearson r and the
abstention rate (share of items with a reference that got no answer), then one row per subject
at session level with the reference HR and each method's error (``abst`` where it abstained).

With ``--toolbox-comparison`` (``toolbox_protocol``'s JSON, so run that first) it adds the
toolbox methods next to Table 7, how ``pos_tb`` compares with ``prod_pos``, and the follow-up on
the production frequency picker.

With ``--extraction-report`` it also lists every session whose ``ground_truth.txt`` had
repeated timestamps that ``build_manifest`` repaired, with the count per subject.

The per-subject table names only dataset subject ids and numbers. It holds no frames, traces or
waveforms, so it can go in a PR description; per-window CSVs stay on the local machine.

Usage::

    python -m learning.benchmarks.report --run-dir $PRANASCAN_DATA_ROOT/runs/ubfc-v1 \
        --extraction-report $PRANASCAN_DATA_ROOT/derived/ubfc/extraction_report.json
"""

from __future__ import annotations

import argparse
import csv
import json
import math
import sys
from collections.abc import Sequence
from pathlib import Path

import numpy as np

from learning.eval_kit import metrics as mx


def _opt(x: str) -> float:
    return float(x) if x not in ("", None) else float("nan")


def _read(path: Path) -> list[dict[str, str]]:
    with path.open(newline="", encoding="utf-8") as handle:
        return list(csv.DictReader(handle))


def summary_rows(rows: Sequence[dict[str, str]]) -> list[dict[str, float | str | int]]:
    out = []
    for method in dict.fromkeys(r["method"] for r in rows):
        sub = [r for r in rows if r["method"] == method]
        pred = np.array([_opt(r["hr_pred"]) for r in sub])
        ref = np.array([_opt(r["hr_ref"]) for r in sub])
        out.append(
            {
                "method": method,
                "n": int(np.isfinite(ref).sum()),
                "subjects": len({r["subject_id"] for r in sub}),
                "mae": mx.mae(pred, ref),
                "rmse": mx.rmse(pred, ref),
                "pearson": mx.pearson_r(pred, ref),
                "within5": mx.within_pct(pred, ref),
                "abstain": mx.abstention_rate(pred, ref),
            }
        )
    return out


def _f(x: float, nd: int = 2) -> str:
    return "–" if x is None or not math.isfinite(x) else f"{x:.{nd}f}"


def _subject_key(s: str) -> tuple[int, str]:
    digits = "".join(c for c in s if c.isdigit())
    return (int(digits) if digits else 10**9, s)


def timestamp_repairs(extraction_report: Path) -> tuple[list[tuple[str, int]], int]:
    """``([(subject_id, repeats), ...] sorted by subject, total sessions)`` from a build report."""
    data = json.loads(Path(extraction_report).read_text(encoding="utf-8"))
    sessions = data.get("sessions", [])
    repaired = [
        (str(r["subject_id"]), int(r.get("gt_repeated_timestamps") or 0))
        for r in sessions
        if int(r.get("gt_repeated_timestamps") or 0) > 0
    ]
    repaired.sort(key=lambda item: _subject_key(item[0]))
    return repaired, len(sessions)


def render_repairs(extraction_report: Path) -> str:
    """Markdown section listing ground-truth timestamp repairs (also used in PR descriptions)."""
    repaired, total = timestamp_repairs(extraction_report)
    lines = ["### Ground-truth timestamp repairs", ""]
    if not repaired:
        lines.append(f"No session needed a repair ({total} sessions).")
        return "\n".join(lines) + "\n"
    lines += [
        f"{len(repaired)} of {total} sessions had repeated timestamps in `ground_truth.txt`. "
        "Each repeat was moved to the midpoint between its neighbours (a run of repeats is "
        "spread evenly; a repeat at the end of a file is placed one median step after the "
        "previous sample), so sample counts still match frame counts.",
        "",
        "| Subject | Repeated timestamps repaired |",
        "|---|---|",
    ]
    lines += [f"| {sid} | {n} |" for sid, n in repaired]
    return "\n".join(lines) + "\n"


FOLLOW_UP = """### Follow-up (separate issue, not fixed here): half-rate lock in the production frequency picker

`app.services.rppg_processor._dominant_frequency` (sub-harmonic summation over 0.7-4 Hz) sets
the peak spacing that `process_frames` and the eval kit's classical baselines (`green`, `ica`,
`chrom`, `pos`) use to count beats. On a noisy signal it can pick half the heart rate; the
minimum peak spacing (0.65 of that period) then skips every other beat and the HR comes out
halved. Measured on UBFC-rPPG (all 42 videos, forehead green trace, against the toolbox label):
the picker chose a frequency below 0.6x the label in **17 of 42** videos (14 of them at
0.4-0.6x), against 10 of 42 for a plain periodogram peak over the same band. This is most of why
`green` and `ica` score about 27 BPM here, while the toolbox's own GREEN and ICA score 15 and 7
on the same traces (`green_tb`, `ica_tb`; 19.7 and 16.0 in Table 7).

On the POS waveform the shipping path uses, no UBFC video fell below 0.6x, so `prod_pos` is not
affected here; the weakness matters for low-SNR captures. It needs its own issue (for example,
only prefer a sub-harmonic when it carries real power of its own) and its own validation on
the production test set.
"""


def render_toolbox(toolbox_comparison: Path) -> str:
    data = json.loads(toolbox_comparison.read_text(encoding="utf-8"))
    return data["paired_markdown"] + "\n" + FOLLOW_UP


def render(
    run_dir: Path,
    title: str = "UBFC-rPPG",
    extraction_report: Path | None = None,
    toolbox_comparison: Path | None = None,
) -> str:
    sessions = _read(run_dir / "per_session.csv")
    windows_path = run_dir / "per_window.csv"
    windows = _read(windows_path) if windows_path.exists() else []
    lines = [f"## {title}: PranaScan methods vs contact PPG", ""]
    for level, rows in (("Session (whole video)", sessions), ("Window (10 s, 2 s hop)", windows)):
        if not rows:
            continue
        lines += [
            f"### {level}",
            "",
            "| Method | Items with ref | Subjects | MAE | RMSE | Pearson r | ≤5 BPM % | Abstain % |",
            "|---|---|---|---|---|---|---|---|",
        ]
        for s in summary_rows(rows):
            lines.append(
                f"| {s['method']} | {s['n']} | {s['subjects']} | {_f(s['mae'])} | "
                f"{_f(s['rmse'])} | {_f(s['pearson'])} | {_f(s['within5'], 1)} | "
                f"{_f(100 * s['abstain'], 1)} |"
            )
        lines.append("")
    methods = list(dict.fromkeys(r["method"] for r in sessions))
    by_subject: dict[str, dict[str, dict[str, str]]] = {}
    for r in sessions:
        by_subject.setdefault(r["subject_id"], {})[r["method"]] = r
    lines += [
        "### Per subject (session level, prediction minus reference, BPM)",
        "",
        "| Subject | Ref HR | " + " | ".join(methods) + " |",
        "|---|---|" + "---|" * len(methods),
    ]

    for subject in sorted(by_subject, key=_subject_key):
        cells = by_subject[subject]
        ref = next((_opt(c["hr_ref"]) for c in cells.values()), float("nan"))
        errs = []
        for m in methods:
            c = cells.get(m)
            if c is None:
                errs.append("–")
                continue
            pred = _opt(c["hr_pred"])
            errs.append("abst" if not math.isfinite(pred) else f"{pred - ref:+.1f}")
        lines.append(f"| {subject} | {_f(ref, 1)} | " + " | ".join(errs) + " |")
    md = "\n".join(lines) + "\n"
    if toolbox_comparison is not None:
        md += "\n" + render_toolbox(toolbox_comparison)
    if extraction_report is not None:
        md += "\n" + render_repairs(extraction_report)
    return md


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--run-dir", type=Path, required=True)
    parser.add_argument("--title", default="UBFC-rPPG")
    parser.add_argument(
        "--extraction-report",
        type=Path,
        default=None,
        help="build_manifest's extraction_report.json; adds the timestamp-repair table",
    )
    parser.add_argument(
        "--toolbox-comparison",
        type=Path,
        default=None,
        help="toolbox_protocol's toolbox_comparison.json; adds the Table 7 pairing and follow-up",
    )
    args = parser.parse_args(argv)
    md = render(args.run_dir, args.title, args.extraction_report, args.toolbox_comparison)
    (args.run_dir / "results.md").write_text(md, encoding="utf-8")
    print(md)
    return 0


if __name__ == "__main__":
    sys.exit(main())
