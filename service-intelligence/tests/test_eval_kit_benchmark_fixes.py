"""Eval-kit fixes from the public-dataset benchmark plan (gaps 1-4 and 8)."""

from __future__ import annotations

import json

import numpy as np
import pytest

from learning.eval_kit import eval_runner as er
from learning.eval_kit import metrics as mx
from learning.eval_kit.estimators import (
    PROD_METHOD,
    Estimate,
    ProductionPosEstimator,
    build_estimators,
)
from learning.eval_kit.manifest import EvalSession, constant_reference, load_manifest
from learning.eval_kit.synthetic import clean_trace

# ---- gap 1: the shipping path is scored ---------------------------------------------------- #


def _arrays(frames):
    t = np.array([f.t_ms for f in frames]) / 1000.0
    rgb = np.array([[f.r_mean, f.g_mean, f.b_mean] for f in frames])
    return t, rgb


def test_prod_pos_answers_a_clean_pulse_like_process_frames():
    from app.services.rppg_processor import process_frames

    frames, _, _ = clean_trace(72.0, duration_s=20.0, seed=1, hr_drift_bpm=0.0)
    est = ProductionPosEstimator().estimate(*_arrays(frames))[PROD_METHOD]
    assert est.hr_bpm == process_frames(frames).hr_bpm
    assert est.hr_bpm == pytest.approx(72.0, abs=3.0)
    assert 0.5 < est.confidence <= 1.0 and est.raw_hr_bpm == est.hr_bpm


def test_prod_pos_abstains_on_noise_but_keeps_a_raw_estimate():
    from app.services.rppg_processor import FrameSample, process_frames

    rng = np.random.default_rng(2)
    rgb = np.array([176.0, 126.0, 101.0]) + rng.normal(0, 0.8, (600, 3))
    frames = [FrameSample(i * 1000 / 30, *map(float, c)) for i, c in enumerate(rgb)]
    assert process_frames(frames).abstained
    est = ProductionPosEstimator().estimate(*_arrays(frames))[PROD_METHOD]
    assert est.abstained and "prod_abstained" in est.flags
    assert est.raw_hr_bpm is not None and est.confidence < 0.5


def test_prod_pos_is_a_builtin_and_not_a_probability(tmp_path):
    specs = build_estimators(["pos", "prod_pos"])
    assert [m for s in specs for m in s.methods] == ["pos", "prod_pos"]
    frames, t, _ = clean_trace(70.0, duration_s=14.0, seed=3)
    t_s, rgb = _arrays(frames)
    sessions = [EvalSession("s", "subj", t_s, rgb, constant_reference(70.0))]
    rows = er.evaluate_sessions(sessions, specs, er.RunConfig(n_boot=0))
    card = er.build_scorecard(rows, "prod_pos", er.RunConfig(n_boot=0))
    assert card["methods"]["prod_pos"]["session"]["confidence_is_probability"] is False


# ---- gap 2: groups qualify on subjects, not items ----------------------------------------- #


def test_parity_counts_distinct_subjects():
    pred = np.array([71.0] * 12 + [74.0] * 12)
    ref = np.full(24, 70.0)
    groups = ["I-II"] * 12 + ["V"] * 12
    subjects = [f"a{i}" for i in range(12)] + ["b0"] * 12  # group V is one person
    res = mx.parity(pred, ref, groups, subjects=subjects, min_subjects=3)
    assert res.qualifying_groups == ("I-II",)
    assert np.isnan(res.gap_bpm)
    assert mx.parity(pred, ref, groups).gap_bpm == pytest.approx(3.0)  # old behaviour kept


class _Oracle:
    """True HR plus a per-type bias; abstains on the sessions named in ``abstain``."""

    methods = ("oracle",)

    def __init__(self, bias=None, abstain=()):
        self.bias = bias or {}
        self.abstain = set(abstain)
        self.current = None

    def estimate(self, t_s, rgb):
        s = self.current
        if s.session_id in self.abstain:
            return {"oracle": Estimate("oracle", None, 0.1, 70.0)}
        hr = 70.0 + self.bias.get(s.fitzpatrick, 0.0)
        return {"oracle": Estimate("oracle", hr, 0.9, hr)}


def _sessions(n_subjects=8, fitz=(1, 5)):
    out = []
    frames, _, _ = clean_trace(70.0, duration_s=10.5, seed=0)
    t, rgb = _arrays(frames)
    for f in fitz:
        for i in range(n_subjects):
            out.append(
                EvalSession(
                    f"f{f}_{i}", f"s{f}_{i}", t, rgb, constant_reference(70.0), fitzpatrick=f
                )
            )
    return out


def _card(oracle, sessions, **gates):
    cfg = er.RunConfig(n_boot=0, gates=er.GateConfig(**gates))
    rows = []
    for s in sessions:
        oracle.current = s
        rows += er.evaluate_sessions([s], [oracle], cfg)
    card = er.build_scorecard(rows, "oracle", cfg)
    return card, {c["gate"]: c for c in card["release_gate"]["checks"]}


def test_default_subject_floor_reports_insufficient_evidence():
    card, checks = _card(_Oracle(), _sessions(n_subjects=8))
    assert not card["release_gate"]["passed"]
    assert checks["fitzpatrick_parity_gap_bpm"]["reason"].startswith("insufficient_evidence")
    card, checks = _card(_Oracle(), _sessions(n_subjects=8), min_group_subjects=8)
    assert card["release_gate"]["passed"]


# ---- gap 3: per-group ceiling and CI upper bound ------------------------------------------ #


def test_group_mae_ceiling_fails_when_every_group_is_equally_bad():
    _, checks = _card(
        _Oracle({1: 6.0, 5: 6.0}), _sessions(), min_group_subjects=8, group_mae_max_bpm=5.0
    )
    assert checks["fitzpatrick_parity_gap_bpm"]["passed"]  # equal groups: no gap...
    assert not checks["group_mae_bpm_worst"]["passed"]  # ...but both are too far off
    assert checks["group_mae_bpm_worst"]["value"] == pytest.approx(6.0)


def test_gate_on_ci_upper_is_stricter_than_the_point_value():
    sessions = _sessions(n_subjects=10)
    oracle = _Oracle({1: 1.0, 5: 1.0})
    # Give a few type-V subjects a large error so the CI is wide but the mean is moderate.
    bias = {s.session_id: (8.0 if s.session_id in ("f5_0", "f5_1") else 0.0) for s in sessions}

    class _Noisy(_Oracle):
        def estimate(self, t_s, rgb):
            hr = 70.0 + 1.0 + bias[self.current.session_id]
            return {"oracle": Estimate("oracle", hr, 0.9, hr)}

    cfg = {"min_group_subjects": 10, "mae_max_bpm": 2.5}
    rows = []
    run_cfg = er.RunConfig(n_boot=200, gates=er.GateConfig(**cfg))
    noisy = _Noisy()
    for s in sessions:
        noisy.current = s
        rows += er.evaluate_sessions([s], [noisy], run_cfg)
    point = er.build_scorecard(rows, "oracle", run_cfg)
    upper = er.build_scorecard(
        rows, "oracle", er.RunConfig(n_boot=200, gates=er.GateConfig(gate_on_ci_upper=True, **cfg))
    )
    p = {c["gate"]: c for c in point["release_gate"]["checks"]}["mae_bpm"]
    u = {c["gate"]: c for c in upper["release_gate"]["checks"]}["mae_bpm"]
    assert p["value"] == pytest.approx(1.8) and p["passed"]
    assert u["value"] > p["value"] and not u["passed"]
    del oracle


# ---- gap 4: abstention ratio near zero ---------------------------------------------------- #


def test_small_abstention_difference_passes_even_when_the_ratio_is_infinite():
    sessions = _sessions(n_subjects=40)
    # Type V abstains on 1 of 40 sessions (2.5%), type I-II never: ratio inf, diff 0.025.
    card, checks = _card(_Oracle(abstain={"f5_0"}), sessions, min_group_subjects=30)
    ratio = checks["abstention_rate_ratio"]
    assert ratio["value"] == float("inf") and ratio["passed"]
    assert "abstention difference" in ratio["note"]
    # Abstaining on every 4th type-V session (25%) still fails.
    refused = {f"f5_{i}" for i in range(0, 40, 4)}
    card, checks = _card(_Oracle(abstain=refused), sessions, min_group_subjects=30)
    assert not checks["abstention_rate_ratio"]["passed"]


# ---- gap 8: lighting falls back to the metadata value ------------------------------------- #


def test_lighting_falls_back_to_top_level_metadata(tmp_path):
    frames, t, hr = clean_trace(70.0, duration_s=12.0, seed=0)
    trace = tmp_path / "trace.csv"
    from learning.phase1.common import write_frame_samples_csv

    write_frame_samples_csv(trace, frames)
    manifest = {
        "dataset_name": "PranaScan-Synthetic",
        "sessions": [
            {
                "session_id": "a",
                "trace_csv": "trace.csv",
                "metadata": {
                    "licence": "synthetic_owned",
                    "lighting": "dim",
                    "motion": "walking",
                    "capture": {"device": "budget_phone", "nominal_fps": 30},
                    "subject": {"subject_id": "s1", "fitzpatrick": 5},
                    "hr_ref_bpm": 70.0,
                },
            }
        ],
    }
    path = tmp_path / "m.json"
    path.write_text(json.dumps(manifest))
    session = load_manifest(path)[0]
    assert session.lighting == "dim" and session.motion == "walking"
    assert session.device == "budget_phone"
