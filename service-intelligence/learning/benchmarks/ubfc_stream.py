"""Process UBFC-rPPG straight from its Google Drive folder, one video at a time.

The 42 uncompressed Dataset 2 videos are large (tens of GB together, size not published), but
the eval kit only needs the per-frame ROI means, a few hundred KB per video. This script lists
the Drive folder, then for each subject downloads ``ground_truth.txt`` and the video into
``$PRANASCAN_DATA_ROOT/raw/ubfc``, extracts traces with ``build_manifest`` (``append``), and
deletes the video. Peak disk use is about one video. Finished subjects are skipped on a rerun,
so it can resume after an interruption.

Needs ``gdown`` (not in the repo's requirements; ``pip install "gdown>=5.2"`` in the extraction
environment, with the user's ok) and the MediaPipe environment from ``requirements-extract.txt``.

Usage::

    python -m learning.benchmarks.ubfc_stream --drive-folder-id <id from the UBFC page's link> \
        --subjects subject1,subject3      # omit to do all subjects
"""

from __future__ import annotations

import argparse
import json
import shutil
import sys
from collections.abc import Callable, Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from . import assert_outside_repo, data_root
from .adapters import ubfc
from .build_manifest import PRIMARY_CHOICES, build_ubfc_manifest

#: Stop before a download when less than this much disk is free.
MIN_FREE_BYTES = 5 * 1024**3


@dataclass(frozen=True)
class RemoteFile:
    file_id: str
    path: str  # relative path inside the Drive folder, "/"-separated


@dataclass(frozen=True)
class RemoteRecording:
    subject_id: str
    folder: str
    ground_truth: RemoteFile
    video: RemoteFile


def group_recordings(files: Sequence[RemoteFile]) -> list[RemoteRecording]:
    """Pair each folder's ``ground_truth.txt`` with its single ``.avi``."""
    by_folder: dict[str, dict[str, list[RemoteFile]]] = {}
    for f in files:
        parts = f.path.replace("\\", "/").split("/")
        if len(parts) < 2:
            continue
        folder, name = "/".join(parts[:-1]), parts[-1]
        slot = by_folder.setdefault(folder, {"gt": [], "avi": []})
        if name == ubfc.GROUND_TRUTH_FILE:
            slot["gt"].append(f)
        elif name.lower().endswith(".avi"):
            slot["avi"].append(f)
    recordings = [
        RemoteRecording(folder.split("/")[-1], folder, slot["gt"][0], slot["avi"][0])
        for folder, slot in by_folder.items()
        if len(slot["gt"]) == 1 and len(slot["avi"]) == 1
    ]
    recordings.sort(key=lambda r: ubfc._subject_sort_key(r.subject_id))
    return recordings


def gdown_list(folder_id: str) -> list[RemoteFile]:  # pragma: no cover - network
    import gdown

    listed = gdown.download_folder(id=folder_id, skip_download=True, quiet=True, output="ubfc")
    # ``path`` is the file's path inside the Drive folder tree.
    return [RemoteFile(str(item.id), str(item.path).replace("\\", "/")) for item in listed or []]


def gdown_fetch(file_id: str, destination: Path) -> None:  # pragma: no cover - network
    import gdown

    destination.parent.mkdir(parents=True, exist_ok=True)
    result = gdown.download(id=file_id, output=str(destination), quiet=False)
    if not result or not destination.exists():
        raise RuntimeError(f"Download of {destination.name} ({file_id}) failed.")


def _done_sessions(out_dir: Path) -> set[str]:
    path = out_dir / "extraction_report.json"
    if not path.exists():
        return set()
    report = json.loads(path.read_text(encoding="utf-8"))
    return {r["session_id"] for r in report["sessions"] if "no_usable_frames" not in r["warnings"]}


def stream_ubfc(
    folder_id: str,
    raw_dir: Path,
    out_dir: Path,
    *,
    subjects: list[str] | None = None,
    primary_patch: str = "forehead",
    list_files: Callable[[str], Sequence[RemoteFile]] = gdown_list,
    fetch: Callable[[str, Path], None] = gdown_fetch,
    min_free_bytes: int = MIN_FREE_BYTES,
    build_kwargs: dict[str, Any] | None = None,
    log: Callable[[str], None] = lambda _msg: None,
) -> Path | None:
    """Download, extract and delete one recording at a time; return the manifest path."""
    raw_dir = assert_outside_repo(raw_dir)
    out_dir = assert_outside_repo(out_dir)
    recordings = group_recordings(list_files(folder_id))
    if not recordings:
        raise ValueError("No subject folders with ground_truth.txt and one .avi in that folder.")
    if subjects:
        wanted = {s if not s.isdigit() else f"subject{s}" for s in subjects}
        recordings = [r for r in recordings if r.subject_id in wanted]
    done = _done_sessions(out_dir)
    manifest: Path | None = (
        (out_dir / "manifest.json") if (out_dir / "manifest.json").exists() else None
    )
    for i, rec in enumerate(recordings, start=1):
        session_id = f"{ubfc.SESSION_PREFIX}{rec.subject_id}"
        if session_id in done:
            log(f"[{i}/{len(recordings)}] {rec.subject_id}: already extracted, skipping")
            continue
        raw_dir.mkdir(parents=True, exist_ok=True)
        free = shutil.disk_usage(raw_dir).free
        if free < min_free_bytes:
            raise RuntimeError(
                f"Only {free / 1024**3:.1f} GB free under {raw_dir}; stopping before "
                f"{rec.subject_id}. Finished subjects are kept; rerun to resume."
            )
        folder = raw_dir / rec.folder
        log(f"[{i}/{len(recordings)}] {rec.subject_id}: downloading")
        fetch(rec.ground_truth.file_id, folder / ubfc.GROUND_TRUTH_FILE)
        video = folder / Path(rec.video.path).name
        fetch(rec.video.file_id, video)
        try:
            manifest = build_ubfc_manifest(
                raw_dir,
                out_dir,
                subjects=[rec.subject_id],
                primary_patch=primary_patch,
                append=True,
                delete_videos=True,
                log=log,
                **(build_kwargs or {}),
            )
        finally:
            if video.exists():
                log(f"    kept {video} (extraction failed or found no usable frames)")
    return manifest


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--drive-folder-id", required=True)
    parser.add_argument("--raw-dir", type=Path, default=None)
    parser.add_argument("--out-dir", type=Path, default=None)
    parser.add_argument("--subjects", default="")
    parser.add_argument("--primary-patch", choices=PRIMARY_CHOICES, default="forehead")
    parser.add_argument("--min-free-gb", type=float, default=MIN_FREE_BYTES / 1024**3)
    args = parser.parse_args(argv)
    root = data_root(required=args.raw_dir is None or args.out_dir is None)
    raw = args.raw_dir or root / "raw" / "ubfc"  # type: ignore[operator]
    out = args.out_dir or root / "derived" / "ubfc"  # type: ignore[operator]
    subjects = [s.strip() for s in args.subjects.split(",") if s.strip()] or None
    manifest = stream_ubfc(
        args.drive_folder_id,
        raw,
        out,
        subjects=subjects,
        primary_patch=args.primary_patch,
        min_free_bytes=int(args.min_free_gb * 1024**3),
        log=lambda msg: print(msg, flush=True),
    )
    print(f"Manifest: {manifest}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
