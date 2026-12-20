"""UBFC-rPPG (Dataset 2, "realistic") adapter.

Layout expected under the raw folder (the Google Drive / OneDrive release) [U]::

    <raw>/DATASET_2/subject1/vid.avi
    <raw>/DATASET_2/subject1/ground_truth.txt
    ...

The ``DATASET_2`` level is optional: any folder below ``<raw>`` that holds a ``ground_truth.txt``
and one ``.avi`` counts as a recording. Subject numbers have gaps in the release (42 subjects).

``ground_truth.txt`` has three whitespace-separated rows [U]: row 1 the contact PPG waveform,
row 2 the pulse oximeter's own HR (BPM), row 3 the time of each sample in seconds. The rows are
sampled once per video frame, so row 3 and the video share a clock that starts at the first
frame. ``build_manifest`` checks both assumptions per session (sample count vs frames read, and
reference HR vs the oximeter's HR) and ``align_check`` measures the lag.

Capture facts below come from Bobbia et al. 2017 (Pattern Recognition Letters 124) as cited on
the dataset page; treat them as [U] until checked against the files. Licence: none published,
shared for research, pinned as ``no_licence`` -> ``bench_only`` by ``dataset_model``.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import numpy as np

DATASET_NAME = "UBFC-rPPG"
GROUND_TRUTH_FILE = "ground_truth.txt"
VIDEO_GLOB = "*.avi"
SESSION_PREFIX = "ubfc2_"

CAPTURE: dict[str, Any] = {
    "device": "webcam_logitech_c920",
    "is_smartphone": False,
    "codec": "uncompressed_rgb",
    "nominal_fps": 30.0,
    "resolution": [640, 480],
    "lighting": "indoor_mixed",
    "motion": "still_math_game",
}
REFERENCE: dict[str, Any] = {
    "kind": "ppg_waveform",
    "sensor": "contec_cms50e_finger_oximeter",
    # Ground truth is stored once per video frame [U]; the true sensor rate is higher.
    "fs_hz": 30.0,
}

_NUMBER = re.compile(r"(\d+)")


@dataclass(frozen=True)
class UbfcRecording:
    """One UBFC-rPPG Dataset 2 recording on disk."""

    subject_id: str
    video_path: Path
    ground_truth_path: Path

    @property
    def session_id(self) -> str:
        return f"{SESSION_PREFIX}{self.subject_id}"


@dataclass(frozen=True)
class UbfcGroundTruth:
    """Parsed ``ground_truth.txt``: time (s), PPG waveform and the oximeter's HR (BPM)."""

    t_s: np.ndarray
    ppg: np.ndarray
    hr_device_bpm: np.ndarray

    @property
    def n_samples(self) -> int:
        return int(self.t_s.size)

    @property
    def duration_s(self) -> float:
        return float(self.t_s[-1] - self.t_s[0]) if self.t_s.size > 1 else 0.0

    @property
    def sample_rate_hz(self) -> float:
        if self.t_s.size < 2:
            return float("nan")
        return float(1.0 / np.median(np.diff(self.t_s)))

    def rebased(self, origin_s: float = 0.0) -> UbfcGroundTruth:
        """Same signals with time shifted so the first sample sits at ``origin_s``."""
        return UbfcGroundTruth(self.t_s - self.t_s[0] + origin_s, self.ppg, self.hr_device_bpm)


def _subject_sort_key(subject_id: str) -> tuple[int, str]:
    digits = _NUMBER.findall(subject_id)
    return (int(digits[-1]) if digits else 10**9, subject_id)


def discover_recordings(raw_dir: str | Path) -> list[UbfcRecording]:
    """Every folder under ``raw_dir`` with a ``ground_truth.txt`` and exactly one video."""
    root = Path(raw_dir)
    if not root.is_dir():
        raise FileNotFoundError(f"UBFC raw folder not found: {root}")
    recordings: list[UbfcRecording] = []
    for gt_path in sorted(root.rglob(GROUND_TRUTH_FILE)):
        folder = gt_path.parent
        videos = sorted(folder.glob(VIDEO_GLOB))
        if len(videos) != 1:
            continue
        recordings.append(UbfcRecording(folder.name, videos[0], gt_path))
    recordings.sort(key=lambda r: _subject_sort_key(r.subject_id))
    seen: set[str] = set()
    for rec in recordings:
        if rec.subject_id in seen:
            raise ValueError(f"Two UBFC recordings share the folder name '{rec.subject_id}'.")
        seen.add(rec.subject_id)
    return recordings


def select_recordings(
    recordings: list[UbfcRecording], subjects: list[str] | None
) -> list[UbfcRecording]:
    """Keep only the named subjects (``subject1`` or ``1``); all of them when ``None``."""
    if not subjects:
        return recordings
    wanted = {s if not s.isdigit() else f"subject{s}" for s in subjects}
    picked = [r for r in recordings if r.subject_id in wanted]
    missing = wanted - {r.subject_id for r in picked}
    if missing:
        raise ValueError(f"UBFC subjects not found: {sorted(missing)}")
    return picked


def load_ground_truth(path: str | Path) -> UbfcGroundTruth:
    """Parse the three rows (PPG, HR, time in seconds) of a Dataset 2 ``ground_truth.txt``."""
    text = Path(path).read_text(encoding="utf-8")
    rows = [line.replace(",", " ").split() for line in text.splitlines() if line.strip()]
    if len(rows) < 3:
        raise ValueError(f"Expected 3 rows (PPG, HR, time) in {path}, found {len(rows)}.")
    try:
        ppg, hr, t_s = (np.array([float(v) for v in row], dtype=np.float64) for row in rows[:3])
    except ValueError as exc:
        raise ValueError(f"Non-numeric value in {path}: {exc}") from exc
    if not (ppg.size == hr.size == t_s.size):
        raise ValueError(
            f"UBFC rows differ in length in {path}: ppg={ppg.size} hr={hr.size} t={t_s.size}."
        )
    if t_s.size < 16:
        raise ValueError(f"UBFC ground truth in {path} is too short ({t_s.size} samples).")
    if np.any(np.diff(t_s) <= 0):
        raise ValueError(f"UBFC time row in {path} is not strictly increasing.")
    return UbfcGroundTruth(t_s=t_s, ppg=ppg, hr_device_bpm=hr)


def manifest_metadata(recording: UbfcRecording) -> dict[str, Any]:
    """The ``metadata`` block ``session_v2_from_manifest`` validates (licence left pinned)."""
    return {
        "dataset": DATASET_NAME,
        "split": "bench_only",
        "capture": dict(CAPTURE),
        "subject": {"subject_id": recording.subject_id, "fitzpatrick": None},
        "reference": dict(REFERENCE),
    }
