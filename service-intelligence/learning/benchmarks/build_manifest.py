"""Build an eval-kit manifest from a raw public dataset (UBFC-rPPG Dataset 2 for now).

For every recording this writes, under ``<out>/<session_id>/``:

- ``trace_<patch>.csv`` for each ROI patch (``t_ms,r_mean,g_mean,b_mean``), plus
  ``trace_fused.csv``, the mean of the patches on frames where all of them were found;
- ``reference.csv`` (``timestamp_ms,hr_bpm,hrv_rmssd_ms``) on the trace's clock, from the
  contact PPG through ``reference_adapters.waveform_to_reference_rows``;
- ``reference_waveform.csv`` (``t_s,ppg``) and ``device_hr.csv`` (``t_s,hr_bpm``) on the same
  clock, for ``align_check``.

and, under ``<out>/``, ``manifest.json`` (one entry per session, ``trace_csv`` set to the
``--primary-patch`` trace) and ``extraction_report.json`` (frames read, frames with no face,
delivered fps, ground-truth length vs frames read, reference HR vs the oximeter's HR).

Face detection (MediaPipe) runs once here, so the eval kit only ever reads small CSVs. The
output folder must be outside the repo (``assert_outside_repo``).

Usage::

    cd service-intelligence
    export PRANASCAN_DATA_ROOT=~/rppg-data
    python -m learning.benchmarks.build_manifest ubfc \
        --raw-dir $PRANASCAN_DATA_ROOT/raw/ubfc --out-dir $PRANASCAN_DATA_ROOT/derived/ubfc \
        --subjects subject1,subject3      # omit to build all 42
"""

from __future__ import annotations

import argparse
import csv
import json
import math
import sys
from collections.abc import Callable, Iterator, Sequence
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Any

import numpy as np

from app.services.rppg_processor import FrameSample
from learning.phase1.common import ensure_output_dir, write_frame_samples_csv, write_json
from learning.phase1.dataset_model import FrameSource
from learning.phase1.reference_adapters import waveform_to_reference_rows, write_reference_csv

from . import assert_outside_repo, data_root
from .adapters import ubfc

PATCHES: tuple[str, ...] = ("forehead", "left_cheek", "right_cheek")
FUSED = "fused"
PRIMARY_CHOICES: tuple[str, ...] = (*PATCHES, FUSED)
# Flag a session whose ground truth and video disagree by more than this many samples.
MAX_GT_FRAME_DELTA = 2
# Flag a session whose waveform-derived HR and the oximeter's own HR differ by more than this.
MAX_REF_DEVICE_HR_DELTA_BPM = 5.0

FaceBoxDetector = Callable[[np.ndarray], "tuple[int, int, int, int] | None"]
SourceFactory = Callable[[ubfc.UbfcRecording, "int | None"], FrameSource]


class CountingSource:
    """Wraps a ``FrameSource`` and records how many frames it yielded and the first timestamp."""

    def __init__(self, inner: FrameSource) -> None:
        self.inner = inner
        self.frames_read = 0
        self.first_t_ms: float | None = None
        self.last_t_ms: float | None = None

    def frames(self) -> Iterator[tuple[float, np.ndarray]]:
        for t_ms, frame in self.inner.frames():
            if self.first_t_ms is None:
                self.first_t_ms = float(t_ms)
            self.last_t_ms = float(t_ms)
            self.frames_read += 1
            yield t_ms, frame


@dataclass
class SessionReport:
    """What extraction saw for one session (written to ``extraction_report.json``)."""

    session_id: str
    subject_id: str
    frames_read: int
    frames_with_face: int
    face_loss_rate: float
    delivered_fps: float
    trace_duration_s: float
    gt_samples: int
    gt_duration_s: float
    gt_sample_rate_hz: float
    gt_minus_frames: int
    reference_rows: int
    reference_hr_mean_bpm: float | None
    device_hr_mean_bpm: float | None
    reference_minus_device_bpm: float | None
    gt_repeated_timestamps: int = 0
    warnings: list[str] = field(default_factory=list)


def _default_source(recording: ubfc.UbfcRecording, max_frames: int | None) -> FrameSource:
    from learning.phase1.frame_sources import VideoFileSource

    return VideoFileSource(recording.video_path, max_frames=max_frames)


def fuse_patch_traces(traces: dict[str, list[FrameSample]]) -> list[FrameSample]:
    """Per-frame mean of the patch RGB means, on timestamps every patch has."""
    if not traces:
        return []
    by_patch = [{round(f.t_ms, 4): f for f in frames} for frames in traces.values()]
    common = sorted(set.intersection(*(set(d) for d in by_patch)))
    fused = []
    for t in common:
        samples = [d[t] for d in by_patch]
        fused.append(
            FrameSample(
                t_ms=samples[0].t_ms,
                r_mean=float(np.mean([s.r_mean for s in samples])),
                g_mean=float(np.mean([s.g_mean for s in samples])),
                b_mean=float(np.mean([s.b_mean for s in samples])),
            )
        )
    return fused


def _write_two_column_csv(path: Path, header: tuple[str, str], a: np.ndarray, b: np.ndarray):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle)
        writer.writerow(header)
        for x, y in zip(a, b, strict=True):
            writer.writerow([round(float(x), 6), round(float(y), 6)])


def _finite_mean(values: Sequence[float | None]) -> float | None:
    arr = np.array([np.nan if v is None else float(v) for v in values], dtype=np.float64)
    arr = arr[np.isfinite(arr)]
    return round(float(arr.mean()), 3) if arr.size else None


def build_ubfc_session(
    recording: ubfc.UbfcRecording,
    session_dir: Path,
    *,
    primary_patch: str = "forehead",
    roi_mode: str = "mediapipe",
    max_frames: int | None = None,
    face_box_detector: FaceBoxDetector | None = None,
    source_factory: SourceFactory | None = None,
) -> tuple[dict[str, Any], SessionReport]:
    """Extract traces and references for one recording; return its manifest entry and report."""
    from learning.phase1.roi import extract_multi_patch_traces_from_source

    if primary_patch not in PRIMARY_CHOICES:
        raise ValueError(f"primary_patch must be one of {PRIMARY_CHOICES}, got {primary_patch!r}")
    session_dir.mkdir(parents=True, exist_ok=True)
    source = CountingSource((source_factory or _default_source)(recording, max_frames))
    traces = extract_multi_patch_traces_from_source(
        source,
        patch_names=PATCHES,
        roi_mode=roi_mode,
        max_frames=max_frames,
        face_box_detector=face_box_detector,
    )
    traces[FUSED] = fuse_patch_traces({p: traces[p] for p in PATCHES})
    for name, frames in traces.items():
        write_frame_samples_csv(session_dir / f"trace_{name}.csv", frames)

    warnings: list[str] = []
    primary = traces[primary_patch]
    frames_with_face = max((len(traces[p]) for p in PATCHES), default=0)
    if source.frames_read == 0 or len(primary) < 2:
        warnings.append("no_usable_frames")

    gt = ubfc.load_ground_truth(recording.ground_truth_path)
    if max_frames is not None and gt.n_samples > max_frames:
        gt = gt.head(max_frames)
    # Ground truth sample 0 and video frame 0 are the same instant [U]: put the reference on
    # the video's clock, which is the trace's clock.
    if gt.repeated_timestamps:
        warnings.append(f"gt_repeated_timestamps_repaired:{gt.repeated_timestamps}")
    origin_s = (source.first_t_ms or 0.0) / 1000.0
    gt_clock = gt.rebased(origin_s)
    delta = gt.n_samples - source.frames_read
    if abs(delta) > MAX_GT_FRAME_DELTA:
        warnings.append(f"gt_frames_mismatch:{delta:+d}")

    try:
        ref_rows = waveform_to_reference_rows(
            gt_clock.t_s, gt_clock.ppg, "ppg_waveform", origin_s=origin_s, end_s=gt_clock.t_s[-1]
        )
    except ValueError as exc:
        ref_rows = []
        warnings.append(f"reference_failed:{exc}")
    if not ref_rows:
        warnings.append("no_reference_rows")
    write_reference_csv(session_dir / "reference.csv", ref_rows)
    _write_two_column_csv(
        session_dir / "reference_waveform.csv", ("t_s", "ppg"), gt_clock.t_s, gt_clock.ppg
    )
    _write_two_column_csv(
        session_dir / "device_hr.csv", ("t_s", "hr_bpm"), gt_clock.t_s, gt_clock.hr_device_bpm
    )

    ref_mean = _finite_mean([r["hr_bpm"] for r in ref_rows])
    plausible = gt.hr_device_bpm[(gt.hr_device_bpm >= 30) & (gt.hr_device_bpm <= 220)]
    device_mean = round(float(plausible.mean()), 3) if plausible.size else None
    ref_minus_device = (
        round(ref_mean - device_mean, 3)
        if ref_mean is not None and device_mean is not None
        else None
    )
    if ref_minus_device is not None and abs(ref_minus_device) > MAX_REF_DEVICE_HR_DELTA_BPM:
        warnings.append("reference_vs_device_hr")

    t_primary = np.array([f.t_ms for f in primary], dtype=np.float64) / 1000.0
    span = float(t_primary[-1] - t_primary[0]) if t_primary.size > 1 else 0.0
    fps = (t_primary.size - 1) / span if span > 0 else float("nan")
    report = SessionReport(
        session_id=recording.session_id,
        subject_id=recording.subject_id,
        frames_read=source.frames_read,
        frames_with_face=frames_with_face,
        face_loss_rate=(
            round(1.0 - frames_with_face / source.frames_read, 4) if source.frames_read else 1.0
        ),
        delivered_fps=round(fps, 3) if math.isfinite(fps) else float("nan"),
        trace_duration_s=round(span, 3),
        gt_samples=gt.n_samples,
        gt_duration_s=round(gt.duration_s, 3),
        gt_sample_rate_hz=round(gt.sample_rate_hz, 3),
        gt_minus_frames=delta,
        reference_rows=len(ref_rows),
        reference_hr_mean_bpm=ref_mean,
        device_hr_mean_bpm=device_mean,
        reference_minus_device_bpm=ref_minus_device,
        gt_repeated_timestamps=gt.repeated_timestamps,
        warnings=warnings,
    )

    metadata = ubfc.manifest_metadata(recording)
    metadata.update(
        {
            "reference_waveform_csv": f"{recording.session_id}/reference_waveform.csv",
            "device_hr_csv": f"{recording.session_id}/device_hr.csv",
            "face_loss_rate": report.face_loss_rate,
            "gt_repeated_timestamps": report.gt_repeated_timestamps,
            "extraction_warnings": warnings,
        }
    )
    entry = {
        "session_id": recording.session_id,
        "trace_csv": f"{recording.session_id}/trace_{primary_patch}.csv",
        "reference_csv": f"{recording.session_id}/reference.csv",
        "patch_name": primary_patch,
        "metadata": metadata,
    }
    return entry, report


def build_ubfc_manifest(
    raw_dir: str | Path,
    out_dir: str | Path,
    *,
    subjects: list[str] | None = None,
    primary_patch: str = "forehead",
    roi_mode: str = "mediapipe",
    max_frames: int | None = None,
    face_box_detector: FaceBoxDetector | None = None,
    source_factory: SourceFactory | None = None,
    allow_in_repo: bool = False,
    append: bool = False,
    delete_videos: bool = False,
    log: Callable[[str], None] = lambda _msg: None,
) -> Path:
    """Build ``manifest.json`` and ``extraction_report.json`` for UBFC-rPPG Dataset 2.

    ``append`` keeps sessions already in an existing manifest and replaces only the ones built
    now, so a dataset can be processed one recording at a time. ``delete_videos`` removes each
    ``.avi`` once its traces are written (``ground_truth.txt`` stays), so peak disk use is one
    video rather than the whole dataset.
    """
    out = Path(out_dir) if allow_in_repo else assert_outside_repo(out_dir)
    out = ensure_output_dir(out)
    recordings = ubfc.select_recordings(ubfc.discover_recordings(raw_dir), subjects)
    if not recordings:
        raise ValueError(f"No UBFC recordings (ground_truth.txt + one .avi) under {raw_dir}.")
    entries, reports = [], []
    for i, rec in enumerate(recordings, start=1):
        log(f"[{i}/{len(recordings)}] {rec.subject_id}")
        entry, report = build_ubfc_session(
            rec,
            out / rec.session_id,
            primary_patch=primary_patch,
            roi_mode=roi_mode,
            max_frames=max_frames,
            face_box_detector=face_box_detector,
            source_factory=source_factory,
        )
        entries.append(entry)
        reports.append(_json_safe(asdict(report)))
        if report.warnings:
            log(f"    warnings: {', '.join(report.warnings)}")
        if delete_videos and "no_usable_frames" not in report.warnings:
            rec.video_path.unlink(missing_ok=True)
    return write_manifest(out, entries, reports, primary_patch, roi_mode, append=append)


def _session_key(entry: dict[str, Any]) -> tuple[int, str]:
    sid = str(entry["session_id"])
    digits = "".join(ch for ch in sid if ch.isdigit())
    return (int(digits) if digits else 10**9, sid)


def write_manifest(
    out: Path,
    entries: list[dict[str, Any]],
    reports: list[dict[str, Any]],
    primary_patch: str,
    roi_mode: str,
    *,
    append: bool = False,
) -> Path:
    """Write ``manifest.json`` and ``extraction_report.json``, merging by session id if asked."""
    manifest_path = out / "manifest.json"
    report_path = out / "extraction_report.json"
    if append and manifest_path.exists():
        old = json.loads(manifest_path.read_text(encoding="utf-8"))
        if old.get("primary_patch", primary_patch) != primary_patch:
            raise ValueError(
                f"Existing manifest uses primary patch {old.get('primary_patch')!r}; "
                f"rebuild it or pass --primary-patch {old.get('primary_patch')}."
            )
        new_ids = {e["session_id"] for e in entries}
        entries = [e for e in old["sessions"] if e["session_id"] not in new_ids] + entries
        if report_path.exists():
            old_reports = json.loads(report_path.read_text(encoding="utf-8"))["sessions"]
            reports = [r for r in old_reports if r["session_id"] not in new_ids] + reports
    entries = sorted(entries, key=_session_key)
    reports = sorted(reports, key=_session_key)
    write_json(
        manifest_path,
        {
            "dataset_name": ubfc.DATASET_NAME,
            "primary_patch": primary_patch,
            "roi_mode": roi_mode,
            "sessions": entries,
        },
    )
    write_json(
        report_path,
        {
            "dataset_name": ubfc.DATASET_NAME,
            "n_sessions": len(reports),
            "n_with_warnings": sum(bool(r["warnings"]) for r in reports),
            "sessions": reports,
        },
    )
    return manifest_path


def _json_safe(d: dict[str, Any]) -> dict[str, Any]:
    return {k: (None if isinstance(v, float) and not math.isfinite(v) else v) for k, v in d.items()}


def parse_args(argv: Sequence[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("dataset", choices=("ubfc",))
    parser.add_argument("--raw-dir", type=Path, default=None)
    parser.add_argument("--out-dir", type=Path, default=None)
    parser.add_argument("--subjects", default="", help="comma list, e.g. subject1,subject3")
    parser.add_argument("--primary-patch", choices=PRIMARY_CHOICES, default="forehead")
    parser.add_argument("--roi-mode", choices=("mediapipe", "full_frame"), default="mediapipe")
    parser.add_argument("--max-frames", type=int, default=None)
    parser.add_argument("--append", action="store_true", help="merge into an existing manifest")
    parser.add_argument(
        "--delete-videos", action="store_true", help="delete each .avi after its traces are written"
    )
    return parser.parse_args(argv)


def main(argv: Sequence[str] | None = None) -> int:
    args = parse_args(argv)
    root = data_root(required=args.raw_dir is None or args.out_dir is None)
    raw = args.raw_dir or root / "raw" / "ubfc"  # type: ignore[operator]
    out = args.out_dir or root / "derived" / "ubfc"  # type: ignore[operator]
    subjects = [s.strip() for s in args.subjects.split(",") if s.strip()] or None
    manifest = build_ubfc_manifest(
        raw,
        out,
        subjects=subjects,
        primary_patch=args.primary_patch,
        roi_mode=args.roi_mode,
        max_frames=args.max_frames,
        append=args.append,
        delete_videos=args.delete_videos,
        log=lambda msg: print(msg, flush=True),
    )
    print(f"Manifest: {manifest}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
