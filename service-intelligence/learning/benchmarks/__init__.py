"""Public-dataset benchmarks: adapters that turn raw recordings into eval-kit manifests.

Data never lives in the repo. Everything is read from and written under one root, taken from
the ``PRANASCAN_DATA_ROOT`` environment variable (for example ``~/rppg-data`` with ``raw/``,
``derived/`` and ``runs/`` under it). See ``data_root``.

Flow for one dataset::

    raw files --(adapters.<dataset>)--> recordings
              --(build_manifest)------> per-patch ROI-mean traces + reference CSVs + manifest
              --(align_check)---------> lag and reference sanity per session
              --(eval_kit.eval_runner)> scorecard
              --(report)--------------> results tables for a PR description
"""

from __future__ import annotations

import os
from pathlib import Path

DATA_ROOT_ENV = "PRANASCAN_DATA_ROOT"
REPO_ROOT = Path(__file__).resolve().parents[3]


def data_root(required: bool = True) -> Path | None:
    """The benchmark data root from ``PRANASCAN_DATA_ROOT`` (``None`` if unset and optional)."""
    raw = os.environ.get(DATA_ROOT_ENV, "").strip()
    if not raw:
        if required:
            raise RuntimeError(
                f"Set {DATA_ROOT_ENV} to a folder outside the repo (for example ~/rppg-data)."
            )
        return None
    return Path(raw).expanduser().resolve()


def assert_outside_repo(path: str | Path) -> Path:
    """Refuse a data path inside the git checkout, so dataset bytes cannot be committed."""
    resolved = Path(path).expanduser().resolve()
    if resolved == REPO_ROOT or REPO_ROOT in resolved.parents:
        raise ValueError(
            f"{resolved} is inside the repository ({REPO_ROOT}). Keep benchmark data under "
            f"{DATA_ROOT_ENV}, outside the checkout."
        )
    return resolved
