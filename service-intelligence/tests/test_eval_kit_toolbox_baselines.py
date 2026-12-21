"""rPPG-Toolbox baseline ports (green_tb, ica_tb, pos_tb, chrom_tb) and their report rows."""

from __future__ import annotations

import json
import math

import numpy as np
import pytest

from learning.benchmarks import report
from learning.benchmarks import toolbox_protocol as tp
from learning.eval_kit import toolbox_baselines as tb
from learning.eval_kit.estimators import (
    BUILTIN_METHODS,
    NON_PROBABILITY_METHODS,
    build_estimators,
)

FS = 30.0


def _face_trace(hr_bpm: float = 84.0, duration_s: float = 40.0, seed: int = 0):
    """Irregular ~30 fps RGB means: a pulse (strongest in green), a slow illumination drift
    common to all channels, and sensor noise."""
    rng = np.random.default_rng(seed)
    n = int(duration_s * FS)
    t = np.cumsum(np.full(n, 1 / FS) + rng.normal(0, 0.002, n))
    t -= t[0]
    pulse = np.sin(2 * math.pi * hr_bpm / 60 * t) + 0.3 * np.sin(4 * math.pi * hr_bpm / 60 * t)
    drift = 1 + 0.02 * np.sin(2 * math.pi * 0.05 * t)
    base = np.array([180.0, 140.0, 120.0])
    amp = np.array([0.0012, 0.003, 0.001])
    rgb = base * drift[:, None] * (1 + amp * pulse[:, None]) + rng.normal(0, 0.05, (n, 3))
    return t, rgb


def test_all_four_recover_a_clean_pulse():
    t, rgb = _face_trace()
    out = build_estimators(list(tb.TOOLBOX_METHODS))[0].estimate(t, rgb)
    assert set(out) == set(tb.TOOLBOX_METHODS)
    for method, est in out.items():
        assert est.hr_bpm == pytest.approx(84.0, abs=1.5), method
        assert est.raw_hr_bpm == est.hr_bpm and not est.abstained
        assert 0.0 < est.confidence <= 1.0


@pytest.mark.parametrize("hr", [58.0, 110.0, 140.0])
def test_pos_tb_tracks_heart_rate_across_the_band(hr):
    t, rgb = _face_trace(hr_bpm=hr, seed=1)
    est = tb.ToolboxBaselineEstimator((tb.POS_TB,)).estimate(t, rgb)[tb.POS_TB]
    assert est.hr_bpm == pytest.approx(hr, abs=1.5)


def test_fft_hr_only_looks_inside_0_75_to_2_5_hz():
    t = np.arange(0, 30, 1 / FS)
    x = np.sin(2 * math.pi * 1.4 * t) + 3 * np.sin(2 * math.pi * 3.2 * t)  # stronger at 3.2 Hz
    hr, share = tb.fft_hr(x, FS)
    assert hr == pytest.approx(84.0, abs=1.0)
    assert 0 < share <= 1


def test_jade_separates_mixed_sources():
    rng = np.random.default_rng(3)
    t = np.arange(0, 20, 1 / FS)
    src = np.vstack(
        [
            np.sin(2 * math.pi * 1.3 * t),
            np.sign(np.sin(2 * math.pi * 0.31 * t)),
            rng.uniform(-1, 1, t.size),
        ]
    )
    mixed = np.array([[1.0, 0.6, 0.3], [0.4, 1.0, 0.5], [0.2, 0.7, 1.0]]) @ src
    mixed = (mixed - mixed.mean(1, keepdims=True)) / mixed.std(1, keepdims=True)
    out = np.real(tb.jade(mixed.astype(complex), 3))
    for s in src:
        assert max(abs(np.corrcoef(s, o)[0, 1]) for o in out) > 0.99


def test_jade_only_supports_square_case():
    with pytest.raises(ValueError):
        tb.jade(np.zeros((3, 100), dtype=complex), 2)


def test_chrom_output_is_shorter_by_up_to_a_window_like_the_toolbox():
    t, rgb = _face_trace(duration_s=20.0)
    uni, fs = tb.uniform_rgb(t, rgb)
    win = math.ceil(tb.WIN_SEC * fs)
    win += win % 2
    n_win = math.floor((uni.shape[0] - win // 2) / (win // 2))
    assert tb.chrom_dehaan(uni, fs).size == (win // 2) * (n_win + 1) <= uni.shape[0]


def test_uniform_rgb_resamples_at_the_median_frame_rate():
    t, rgb = _face_trace(duration_s=10.0)
    uni, fs = tb.uniform_rgb(t, rgb)
    assert fs == pytest.approx(FS, rel=0.01)
    assert uni.shape[1] == 3 and abs(uni.shape[0] - t.size) <= 2
    with pytest.raises(ValueError):
        tb.uniform_rgb(np.zeros(5), np.ones((5, 3)))


def test_short_or_flat_traces_abstain_for_every_method():
    t, rgb = _face_trace(duration_s=3.0)
    out = tb.ToolboxBaselineEstimator().estimate(t, rgb)
    assert all(e.abstained and "insufficient_frames" in e.flags for e in out.values())
    t, _ = _face_trace(duration_s=20.0)
    flat = tb.ToolboxBaselineEstimator().estimate(t, np.full((t.size, 3), 100.0))
    assert all(e.abstained and "flat_signal" in e.flags for e in flat.values())


def test_registry_keeps_the_existing_baselines_and_adds_the_ports():
    for m in ("green", "ica", "pos", "chrom", "prod_pos", *tb.TOOLBOX_METHODS):
        assert m in BUILTIN_METHODS
    assert set(tb.TOOLBOX_METHODS) <= NON_PROBABILITY_METHODS
    specs = build_estimators(["pos", "pos_tb", "green_tb"])
    assert [s.methods for s in specs] == [("pos",), ("pos_tb", "green_tb")]
    with pytest.raises(ValueError):
        tb.ToolboxBaselineEstimator(("pos",))


def _row(method, scope, mae, n=42):
    return {"method": method, "scope": scope, "mae": mae, "mae_se": 0.5, "n": n}


@pytest.mark.parametrize("pos_tb_mae, verdict", [(2.74, "beats"), (3.50, "does not beat")])
def test_paired_table_and_pos_tb_verdict(pos_tb_mae, verdict):
    rows = [
        _row("green_tb", "all videos", 16.7),
        _row("green", "all videos", 27.7),
        _row("pos_tb", "all videos", pos_tb_mae),
        _row("pos", "all videos", 3.26),
        _row("prod_pos", "answered videos", 2.55, n=37),
        _row("prod_pos", "all videos, HR before abstaining", 3.26),
    ]
    md = tp.render_paired(rows)
    assert "| GREEN | 19.73 ± 3.75 | 16.70 ± 0.50 (`green_tb`) | 27.70 ± 0.50 (`green`) |" in md
    assert "| ICA | 16.00 ± 3.09 | – (`ica_tb`) | – (`ica`) |" in md
    assert f"**pos_tb ({pos_tb_mae:.2f} BPM) {verdict} prod_pos (3.26 BPM)**" in md
    assert ("the two are level" in md) == (abs(pos_tb_mae - 3.26) < 0.5)


def test_verdict_says_level_when_the_gap_is_inside_the_standard_errors():
    rows = [_row("pos_tb", "all videos", 3.21), _row("prod_pos", "all videos", 3.26)]
    md = tp.render_paired(rows)
    assert "beats prod_pos (3.26 BPM)" in md and "The gap (0.05 BPM)" in md
    assert "the two are level" in md


def test_results_md_gets_the_pairing_and_the_follow_up(tmp_path):
    comparison = tmp_path / "toolbox_comparison.json"
    paired = tp.render_paired(
        [_row("pos_tb", "all videos", 2.74), _row("prod_pos", "all videos", 3.26)]
    )
    comparison.write_text(json.dumps({"rows": [], "paired_markdown": paired}))
    md = report.render_toolbox(comparison)
    assert "pos_tb (2.74 BPM) beats prod_pos (3.26 BPM)" in md
    assert "### Follow-up" in md and "17 of 42" in md
