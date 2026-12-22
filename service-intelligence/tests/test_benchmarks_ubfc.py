"""UBFC-rPPG adapter, manifest builder, lag check, toolbox scorer and report.

Every test here runs on small synthetic files written in UBFC's formats. No UBFC data is read
except by the ``dataset``-marked test at the end, which skips unless ``PRANASCAN_DATA_ROOT``
points at a local copy.
"""

from __future__ import annotations

import csv
import json
import math
import os
from pathlib import Path

import numpy as np
import pytest

from learning.benchmarks import align_check as ac
from learning.benchmarks import assert_outside_repo, report
from learning.benchmarks import toolbox_protocol as tp
from learning.benchmarks.adapters import ubfc
from learning.benchmarks.build_manifest import build_ubfc_manifest, fuse_patch_traces
from learning.eval_kit import eval_runner as er
from learning.eval_kit.estimators import build_estimators
from learning.eval_kit.manifest import load_manifest
from learning.phase1.frame_sources import ArrayFrameSource

FS = 30.0


def _pulse(duration_s: float, hr_start: float, hr_end: float, lag_s: float = 0.0, seed: int = 0):
    """PPG-like wave with a drifting HR; ``lag_s`` delays it (value at t is the wave at t-lag).

    The HR has realistic structure: a linear drift, respiratory sinus arrhythmia (about 3 BPM at
    0.27 Hz) and slower band-limited variability, as real heart rates do. ``align_check``'s
    windowed-HR lag relies on that variability.
    """
    rng = np.random.default_rng(seed)
    t = np.arange(0.0, duration_s, 1.0 / FS)
    slow = np.convolve(rng.normal(0, 1.0, t.size), np.hanning(int(6 * FS)), mode="same")
    slow *= 2.0 / (np.std(slow) or 1.0)
    rsa = 3.0 * np.sin(2 * math.pi * 0.27 * t + rng.uniform(0, 2 * math.pi))
    hr = np.linspace(hr_start, hr_end, t.size) + rsa + slow
    phase = 2 * math.pi * np.cumsum(hr / 60.0) / FS

    def wave(ts: np.ndarray) -> np.ndarray:
        ph = np.interp(ts, t, phase)
        return np.sin(ph) + 0.35 * np.sin(2 * ph + 0.6)

    return t, wave(t - lag_s), hr


def _write_ground_truth(path: Path, t: np.ndarray, ppg: np.ndarray, hr: np.ndarray) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    rows = [ppg, hr, t]
    # UBFC writes scientific notation separated by runs of spaces [U]; mimic that.
    path.write_text(
        "\n".join("   ".join(f"{v:.7e}" for v in row) for row in rows) + "\n", encoding="utf-8"
    )


def _video(t: np.ndarray, pulse: np.ndarray, seed: int = 0, size: int = 48) -> np.ndarray:
    """Frames whose mean RGB carries ``pulse`` with a skin-like signature, plus pixel noise."""
    rng = np.random.default_rng(seed)
    dc = np.array([170.0, 120.0, 95.0])
    sig = np.array([0.33, 0.77, 0.53])
    means = dc[None, :] - 1.2 * pulse[:, None] * sig[None, :]
    frames = means[:, None, None, :] + rng.normal(0, 4.0, (t.size, size, size, 3))
    return np.clip(np.rint(frames), 0, 255).astype(np.uint8)


@pytest.fixture()
def raw_ubfc(tmp_path):
    """Three fake subjects under DATASET_2, plus a folder that must be skipped."""
    root = tmp_path / "raw" / "ubfc"
    videos: dict[str, np.ndarray] = {}
    for i, (sid, hr0, hr1) in enumerate(
        (("subject10", 70, 82), ("subject1", 64, 72), ("subject3", 88, 80))
    ):
        folder = root / "DATASET_2" / sid
        t, ppg, hr = _pulse(40.0, hr0, hr1, seed=i)
        _write_ground_truth(folder / ubfc.GROUND_TRUTH_FILE, t, ppg, hr)
        (folder / "vid.avi").write_bytes(b"")  # placeholder; frames come from source_factory
        # The camera sees the pulse ~0.2 s before the finger clip does.
        _, face_pulse, _ = _pulse(40.0, hr0, hr1, lag_s=-0.2, seed=i)
        videos[sid] = _video(t, face_pulse, seed=i)
    (root / "DATASET_2" / "notes").mkdir()
    (root / "DATASET_2" / "notes" / ubfc.GROUND_TRUTH_FILE).write_text("1 2\n3 4\n5 6\n")
    return root, videos


def _factory(videos):
    def make(rec, max_frames):
        video = videos[rec.subject_id]
        if max_frames is not None:
            video = video[:max_frames]
        return ArrayFrameSource(video=video, fps=FS)

    return make


# ---- adapter ------------------------------------------------------------------------------ #


def test_discover_orders_subjects_numerically_and_skips_folders_without_one_video(raw_ubfc):
    root, _ = raw_ubfc
    recs = ubfc.discover_recordings(root)
    assert [r.subject_id for r in recs] == ["subject1", "subject3", "subject10"]
    assert recs[0].session_id == "ubfc2_subject1"
    assert [r.subject_id for r in ubfc.select_recordings(recs, ["3", "subject10"])] == [
        "subject3",
        "subject10",
    ]
    with pytest.raises(ValueError, match="not found"):
        ubfc.select_recordings(recs, ["subject99"])


def test_ground_truth_rows_are_ppg_hr_time(tmp_path):
    t, ppg, hr = _pulse(20.0, 70, 70)
    path = tmp_path / "ground_truth.txt"
    _write_ground_truth(path, t, ppg, hr)
    gt = ubfc.load_ground_truth(path)
    assert gt.n_samples == t.size
    np.testing.assert_allclose(gt.t_s, t, atol=1e-6)
    np.testing.assert_allclose(gt.ppg, ppg, atol=1e-6)
    assert gt.sample_rate_hz == pytest.approx(FS, rel=1e-3)
    assert gt.rebased(2.0).t_s[0] == pytest.approx(2.0)


def test_ground_truth_rejects_bad_files(tmp_path):
    bad = tmp_path / "gt.txt"
    bad.write_text("1 2 3\n4 5\n0 1 2\n")
    with pytest.raises(ValueError, match="differ in length"):
        ubfc.load_ground_truth(bad)
    t = np.arange(20) / FS
    t[6] = t[4] - 0.001
    _write_ground_truth(bad, t, np.zeros(20), np.zeros(20))
    with pytest.raises(ValueError, match="goes backwards at sample 6"):
        ubfc.load_ground_truth(bad)
    bad.write_text("1 2\n")
    with pytest.raises(ValueError, match="3 rows"):
        ubfc.load_ground_truth(bad)


def test_a_repeated_timestamp_moves_to_the_midpoint_of_its_neighbours(tmp_path):
    # Mirrors subject5 (samples 19 and 20 share 0.670 s): one repeat inside the row.
    t = np.arange(40) / FS
    t[20] = t[19]
    ppg, hr = np.sin(t), np.full(40, 70.0)
    path = tmp_path / "ground_truth.txt"
    _write_ground_truth(path, t, ppg, hr)
    gt = ubfc.load_ground_truth(path)
    assert gt.repeated_timestamps == 1
    assert gt.n_samples == 40  # one sample per frame is preserved
    assert gt.t_s[20] == pytest.approx((t[19] + t[21]) / 2, abs=1e-6)
    assert np.all(np.diff(gt.t_s) > 0)
    np.testing.assert_allclose(gt.ppg, ppg, atol=1e-6)  # only the time row changes
    np.testing.assert_allclose(np.delete(gt.t_s, 20), np.delete(t, 20), atol=1e-6)
    assert gt.rebased(1.0).repeated_timestamps == 1
    assert gt.head(10).repeated_timestamps == 1


def test_a_run_of_repeats_is_spread_evenly_and_a_trailing_repeat_uses_the_median_step():
    t = np.array([0.0, 0.1, 0.2, 0.2, 0.2, 0.5, 0.6, 0.7, 0.7])
    fixed, n = ubfc.repair_repeated_timestamps(t)
    assert n == 3
    np.testing.assert_allclose(fixed, [0.0, 0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8])
    np.testing.assert_allclose(t, [0.0, 0.1, 0.2, 0.2, 0.2, 0.5, 0.6, 0.7, 0.7])  # input untouched


def test_clean_time_rows_are_returned_unchanged():
    t = np.arange(20) / FS
    fixed, n = ubfc.repair_repeated_timestamps(t)
    assert n == 0
    np.testing.assert_array_equal(fixed, t)


def test_repeat_limit_is_five_per_file(tmp_path):
    def with_repeats(k: int) -> np.ndarray:
        t = np.arange(60) / FS
        for j in range(k):
            t[10 * j + 5] = t[10 * j + 4]
        return t

    _, n = ubfc.repair_repeated_timestamps(with_repeats(ubfc.MAX_REPEATED_TIMESTAMPS))
    assert n == ubfc.MAX_REPEATED_TIMESTAMPS == 5
    path = tmp_path / "ground_truth.txt"
    _write_ground_truth(path, with_repeats(6), np.zeros(60), np.zeros(60))
    with pytest.raises(ValueError, match="6 repeated timestamps .limit 5"):
        ubfc.load_ground_truth(path)


def test_repaired_session_is_reported_and_listed_in_results(raw_ubfc, tmp_path):
    root, videos = raw_ubfc
    gt_path = root / "DATASET_2" / "subject1" / ubfc.GROUND_TRUTH_FILE
    rows = [np.array(line.split(), dtype=float) for line in gt_path.read_text().splitlines()]
    rows[2][300] = rows[2][299]
    _write_ground_truth(gt_path, rows[2], rows[0], rows[1])
    out = tmp_path / "out"
    build_ubfc_manifest(
        root,
        out,
        subjects=["subject1", "subject3"],
        roi_mode="full_frame",
        source_factory=_factory(videos),
        delete_videos=True,
    )
    rep = json.loads((out / "extraction_report.json").read_text())
    by_id = {r["subject_id"]: r for r in rep["sessions"]}
    assert by_id["subject1"]["gt_repeated_timestamps"] == 1
    assert by_id["subject1"]["warnings"] == ["gt_repeated_timestamps_repaired:1"]
    assert by_id["subject1"]["gt_minus_frames"] == 0
    assert by_id["subject3"]["gt_repeated_timestamps"] == 0
    assert by_id["subject3"]["warnings"] == []
    assert not (root / "DATASET_2" / "subject1" / "vid.avi").exists()  # repair is not a failure
    manifest = json.loads((out / "manifest.json").read_text())
    meta = {e["session_id"]: e["metadata"] for e in manifest["sessions"]}
    assert meta["ubfc2_subject1"]["gt_repeated_timestamps"] == 1

    md = report.render_repairs(out / "extraction_report.json")
    assert "1 of 2 sessions" in md and "| subject1 | 1 |" in md and "subject3" not in md


def test_render_repairs_says_so_when_nothing_was_repaired(tmp_path):
    path = tmp_path / "extraction_report.json"
    path.write_text(json.dumps({"sessions": [{"subject_id": "subject3"}]}))
    assert "No session needed a repair (1 sessions)." in report.render_repairs(path)


def test_manifest_metadata_passes_the_licence_guard(raw_ubfc):
    from learning.phase1.dataset_model import session_v2_from_manifest

    rec = ubfc.discover_recordings(raw_ubfc[0])[0]
    entry = {"session_id": rec.session_id, "metadata": ubfc.manifest_metadata(rec)}
    v2 = session_v2_from_manifest(entry, ubfc.DATASET_NAME)
    assert v2.split == "bench_only" and not v2.commercial_training_allowed
    assert v2.subject.fitzpatrick is None


# ---- manifest builder --------------------------------------------------------------------- #


def test_build_manifest_end_to_end_and_eval_kit_scores_it(raw_ubfc, tmp_path):
    root, videos = raw_ubfc
    out = tmp_path / "derived" / "ubfc"
    manifest = build_ubfc_manifest(
        root, out, roi_mode="full_frame", source_factory=_factory(videos)
    )
    data = json.loads(manifest.read_text())
    assert [s["session_id"] for s in data["sessions"]] == [
        "ubfc2_subject1",
        "ubfc2_subject3",
        "ubfc2_subject10",
    ]
    session_dir = out / "ubfc2_subject1"
    for name in (
        "trace_forehead.csv",
        "trace_left_cheek.csv",
        "trace_right_cheek.csv",
        "trace_fused.csv",
        "reference.csv",
        "reference_waveform.csv",
        "device_hr.csv",
    ):
        assert (session_dir / name).exists(), name

    report_json = json.loads((out / "extraction_report.json").read_text())
    first = report_json["sessions"][0]
    assert first["frames_read"] == 1200 and first["face_loss_rate"] == 0.0
    assert first["gt_minus_frames"] == 0
    assert first["warnings"] == []
    assert abs(first["reference_minus_device_bpm"]) < 2.0

    sessions = load_manifest(manifest)
    assert {s.dataset for s in sessions} == {"UBFC-rPPG"}
    assert sessions[0].fitzpatrick is None and sessions[0].lighting == "indoor_mixed"
    specs = build_estimators(["pos", "prod_pos"])
    cfg = er.RunConfig(n_boot=10)
    code, card = er.run(sessions, specs, "prod_pos", tmp_path / "run", cfg)
    assert code == 1  # no skin-type labels: the fairness gates must fail closed
    reasons = {c["gate"]: c["reason"] for c in card["release_gate"]["checks"]}
    assert reasons["fitzpatrick_parity_gap_bpm"].startswith("insufficient_evidence")
    mae = card["methods"]["prod_pos"]["session"]["metrics"]["mae"]["value"]
    assert mae is not None and mae < 3.0

    md = report.render(tmp_path / "run")
    assert "| subject1 |" in md and "prod_pos" in md
    assert "timestamp repairs" not in md
    md = report.render(tmp_path / "run", extraction_report=out / "extraction_report.json")
    assert "No session needed a repair (3 sessions)." in md


def test_face_loss_is_counted_and_reference_stays_on_the_video_clock(raw_ubfc, tmp_path):
    root, videos = raw_ubfc
    calls = {"n": 0}

    def detector(frame):
        calls["n"] += 1
        if calls["n"] <= 60:  # no face in the first two seconds
            return None
        return (0, 0, frame.shape[1], frame.shape[0])

    manifest = build_ubfc_manifest(
        root,
        tmp_path / "out",
        subjects=["subject1"],
        face_box_detector=detector,
        source_factory=_factory(videos),
    )
    rep = json.loads((manifest.parent / "extraction_report.json").read_text())["sessions"][0]
    assert rep["frames_read"] == 1200 and rep["frames_with_face"] == 1140
    assert rep["face_loss_rate"] == pytest.approx(0.05)
    with (manifest.parent / "ubfc2_subject1" / "reference.csv").open() as handle:
        first = next(csv.DictReader(handle))
    assert float(first["timestamp_ms"]) == pytest.approx(0.0)  # frame 0, not first face frame


def test_max_frames_trims_video_and_ground_truth_together(raw_ubfc, tmp_path):
    root, videos = raw_ubfc
    manifest = build_ubfc_manifest(
        root,
        tmp_path / "out",
        subjects=["1"],
        roi_mode="full_frame",
        max_frames=600,
        source_factory=_factory(videos),
    )
    rep = json.loads((manifest.parent / "extraction_report.json").read_text())["sessions"][0]
    assert rep["frames_read"] == 600 and rep["gt_samples"] == 600 and rep["warnings"] == []


def test_build_refuses_an_output_folder_inside_the_repo(raw_ubfc):
    inside = Path(__file__).resolve().parents[1] / "learning" / "benchmarks" / "data"
    with pytest.raises(ValueError, match="inside the repository"):
        assert_outside_repo(inside)
    with pytest.raises(ValueError, match="inside the repository"):
        build_ubfc_manifest(raw_ubfc[0], inside, roi_mode="full_frame")


def test_fuse_patch_traces_uses_only_common_timestamps():
    from app.services.rppg_processor import FrameSample

    a = [FrameSample(0.0, 1, 2, 3), FrameSample(33.3, 3, 4, 5)]
    b = [FrameSample(33.3, 5, 6, 7)]
    fused = fuse_patch_traces({"a": a, "b": b})
    assert len(fused) == 1 and fused[0].r_mean == pytest.approx(4.0)


# ---- align check -------------------------------------------------------------------------- #


@pytest.mark.parametrize("lag", [0.2, -0.4, 1.5])
def test_estimate_lag_recovers_a_known_shift(lag):
    t, face, _ = _pulse(40.0, 62, 90, seed=3)
    _, ref, _ = _pulse(40.0, 62, 90, lag_s=lag, seed=3)
    best, polarity, corr, _ = ac.estimate_lag(t, -face, t, ref, max_lag_s=3.0)
    assert best == pytest.approx(lag, abs=1.5 / FS)
    assert polarity == -1 and corr > 0.9


def _periodic_pulse(lag_s: float, seed: int, noise_amp: float = 1.6, duration_s: float = 60.0):
    """A strongly periodic pulse (72 BPM mean) whose HR breathes (3 BPM at 0.25 Hz) and drifts
    (4 BPM at 0.04 Hz). Returns ``t``, a face-like signal (inverted, plus in-band coloured noise
    so its shape matches the finger PPG poorly) and the finger reference delayed by ``lag_s``."""
    from scipy import signal as sps

    rng = np.random.default_rng(seed)
    t = np.arange(0.0, duration_s, 1.0 / FS)
    bpm = 72.0 + 3.0 * np.sin(2 * math.pi * 0.25 * t) + 4.0 * np.sin(2 * math.pi * 0.04 * t + 1.0)
    phase = 2 * math.pi * np.cumsum(bpm / 60.0) / FS

    def wave(ts):
        ph = np.interp(ts, t, phase)
        return np.sin(ph) + 0.35 * np.sin(2 * ph + 0.6)

    sos = sps.butter(2, [0.8 / (FS / 2), 3.0 / (FS / 2)], "band", output="sos")
    noise = sps.sosfiltfilt(sos, rng.normal(0, 1, t.size))
    return t, -wave(t) + noise_amp * noise / noise.std(), wave(t - lag_s)


def test_waveform_lag_aliases_on_a_periodic_pulse_but_the_flag_needs_hr_agreement(
    monkeypatch, tmp_path
):
    # True lag 0.2 s; beat ~0.83 s. The waveform cross-correlation peaks a beat away (past 1 s),
    # which alone would flag the session; the windowed HR lag finds 0.2 s, so it is not flagged.
    t, face, ref = _periodic_pulse(0.2, seed=97)
    wave_lag = ac.estimate_lag(t, face, t, ref, max_lag_s=3.0)[0]
    assert wave_lag == pytest.approx(1.033, abs=0.04)  # aliased: 0.2 + one beat
    hr_lag, mae, mae0 = ac.windowed_hr_lag(t, face, t, ref, max_lag_s=3.0)
    assert hr_lag == pytest.approx(0.2, abs=0.15)
    assert mae <= mae0
    assert ac.lag_agreement(wave_lag, hr_lag, 1.0) == "waveform_only"

    r = _check_on_signals(monkeypatch, tmp_path, t, face, ref)
    assert "lag_over_limit" not in r.reasons
    assert r.lag_agreement == "waveform_only" and r.best_lag_s > 1.0


def test_a_real_offset_is_still_flagged(monkeypatch, tmp_path):
    t, face, _ = _pulse(60.0, 70, 80, seed=3)
    _, ref, _ = _pulse(60.0, 70, 80, lag_s=2.0, seed=3)
    r = _check_on_signals(monkeypatch, tmp_path, t, -face, ref)
    assert r.best_lag_s == pytest.approx(2.0, abs=0.05)
    assert r.hr_lag_s == pytest.approx(2.0, abs=0.15)
    assert r.lag_agreement == "both" and "lag_over_limit" in r.reasons


@pytest.mark.parametrize("lag", [-1.5, 0.3, 2.0])
def test_windowed_hr_lag_recovers_a_known_shift(lag):
    t, face, _ = _pulse(60.0, 70, 80, seed=3)
    _, ref, _ = _pulse(60.0, 70, 80, lag_s=lag, seed=3)
    hr_lag, mae, mae0 = ac.windowed_hr_lag(t, -face, t, ref, max_lag_s=3.0)
    assert hr_lag == pytest.approx(lag, abs=0.15)
    assert mae < mae0 or lag == pytest.approx(0.0)


def test_windowed_hr_lag_needs_enough_windows():
    t, face, _ = _pulse(60.0, 70, 80, seed=3)
    assert ac.windowed_hr_lag(t[:400], face[:400], t[:400], face[:400]) == (None, None, None)


@pytest.mark.parametrize(
    "wave_lag, hr_lag, expected",
    [
        (1.5, 1.4, "both"),
        (1.5, 0.2, "waveform_only"),
        (0.2, 1.5, "hr_only"),
        (0.2, 0.1, "neither"),
        (1.5, None, "waveform_only_hr_unmeasured"),
        (0.2, None, "neither"),
        (None, 0.2, ""),
    ],
)
def test_lag_agreement(wave_lag, hr_lag, expected):
    assert ac.lag_agreement(wave_lag, hr_lag, 1.0) == expected


@pytest.mark.parametrize(
    "wave_lag, hr_lag, ref_hr, expected",
    [
        (1.2, 1.3, 80.0, "lag_over_limit"),  # 1 s limit unchanged when both agree
        (1.2, 0.2, 80.0, ""),
        (1.2, None, 80.0, "lag_over_limit"),  # HR lag unmeasurable: waveform alone, as before
        (0.9, 1.5, 80.0, ""),
        (0.2, 0.2, 86.0, "reference_vs_device_hr"),  # > 5 BPM, unchanged
    ],
)
def test_check_session_flag_rule(monkeypatch, tmp_path, wave_lag, hr_lag, ref_hr, expected):
    monkeypatch.setattr(ac, "estimate_lag", lambda *a, **k: (wave_lag, -1, 0.7, 0.5))
    monkeypatch.setattr(ac, "windowed_hr_lag", lambda *a, **k: (hr_lag, 1.0, 1.2))
    monkeypatch.setattr(ac, "extract_bvp", lambda frames: _FakeBvp([], []))
    wave = tmp_path / "reference_waveform.csv"
    wave.write_text("t_s,ppg\n0,0\n")
    ref = tmp_path / "reference.csv"
    ref.write_text(f"timestamp_ms,hr_bpm\n0,{ref_hr}\n")
    dev = tmp_path / "device_hr.csv"
    dev.write_text("t_s,hr_bpm\n0,80\n")
    r = ac.check_session("s", [], wave, ref, dev)
    assert r.reasons == expected and r.flagged == bool(expected)
    assert r.hr_lag_s == hr_lag


def test_align_check_csv_has_the_hr_lag_columns(tmp_path):
    r = ac.AlignResult(
        "s", 1.2, -1, 0.7, 0.5, 80.0, 80.0, 0.0, False, "", 0.2, 1.0, 1.1, "waveform_only"
    )
    out = tmp_path / "align_check.csv"
    ac.write_results(out, [r])
    row = next(csv.DictReader(out.open()))
    assert (row["hr_lag_s"], row["hr_mae_at_lag_bpm"], row["lag_agreement"]) == (
        "0.2",
        "1.0",
        "waveform_only",
    )


class _FakeBvp:
    def __init__(self, t, bvp):
        self.timestamps_s, self.bvp = np.asarray(t), np.asarray(bvp)


def _check_on_signals(monkeypatch, folder, t, face, ref):
    """Run ``check_session`` with ``face`` standing in for the production BVP."""
    monkeypatch.setattr(ac, "extract_bvp", lambda frames: _FakeBvp(t, face))
    wave = folder / "reference_waveform.csv"
    with wave.open("w", newline="") as handle:
        w = csv.writer(handle)
        w.writerow(["t_s", "ppg"])
        w.writerows(zip(t.tolist(), ref.tolist(), strict=True))
    return ac.check_session("s", [], wave)


def test_align_check_on_built_manifest_flags_nothing_and_filters(raw_ubfc, tmp_path):
    root, videos = raw_ubfc
    manifest = build_ubfc_manifest(
        root, tmp_path / "out", roi_mode="full_frame", source_factory=_factory(videos)
    )
    results = ac.check_manifest(manifest)
    assert [r.flagged for r in results] == [False, False, False], [r.reasons for r in results]
    assert all(abs(r.best_lag_s - 0.2) < 0.15 for r in results)
    # A session whose reference is 2 s late gets flagged and dropped from the filtered copy.
    late = results[0].session_id
    wave = manifest.parent / late / "reference_waveform.csv"
    rows = list(csv.DictReader(wave.open()))
    with wave.open("w", newline="") as handle:
        w = csv.writer(handle)
        w.writerow(["t_s", "ppg"])
        for r in rows:
            w.writerow([float(r["t_s"]) + 2.0, r["ppg"]])
    results = ac.check_manifest(manifest)
    assert results[0].flagged and "lag_over_limit" in results[0].reasons
    kept = ac.write_filtered_manifest(manifest, results, tmp_path / "aligned.json")
    assert kept == 2


# ---- toolbox protocol --------------------------------------------------------------------- #


def test_toolbox_detrend_matches_the_dense_formula():
    rng = np.random.default_rng(0)
    x = rng.normal(size=80).cumsum()
    n = x.size
    eye = np.identity(n)
    d = np.zeros((n - 2, n))
    for i in range(n - 2):
        d[i, i : i + 3] = [1, -2, 1]
    dense = (eye - np.linalg.inv(eye + 100.0**2 * d.T @ d)) @ x
    np.testing.assert_allclose(tp.toolbox_detrend(x), dense, atol=1e-8)


def test_toolbox_label_hr_finds_the_pulse_rate():
    t, ppg, _ = _pulse(60.0, 75, 75)
    assert tp.toolbox_label_hr(t, ppg) == pytest.approx(75.0, abs=1.0)


def test_toolbox_metrics_use_the_toolbox_standard_errors():
    pred, gt = [70.0, 82.0, 95.0, 60.0], [72.0, 80.0, 90.0, 61.0]
    s = tp.toolbox_metrics(pred, gt)
    e = np.array(pred) - np.array(gt)
    assert s.mae == pytest.approx(np.mean(np.abs(e)))
    assert s.mae_se == pytest.approx(np.std(np.abs(e)) / 2.0)
    assert s.rmse_se == pytest.approx(math.sqrt(np.std(e**2) / 2.0))
    r = np.corrcoef(pred, gt)[0, 1]
    assert s.pearson_se == pytest.approx(math.sqrt((1 - r**2) / 2))


def test_toolbox_compare_scores_abstaining_methods_twice(tmp_path):
    path = tmp_path / "per_session.csv"
    fields = ["session_id", "method", "hr_pred", "hr_raw", "level"]
    with path.open("w", newline="") as handle:
        w = csv.DictWriter(handle, fieldnames=fields)
        w.writeheader()
        for sid, p, raw in (("a", 70, 70), ("b", "", 99), ("c", 81, 81)):
            w.writerow(
                {
                    "session_id": sid,
                    "method": "prod_pos",
                    "hr_pred": p,
                    "hr_raw": raw,
                    "level": "session",
                }
            )
    rows = tp.compare(path, {"a": 72.0, "b": 90.0, "c": 80.0})
    assert [r["scope"] for r in rows] == ["answered videos", "all videos, HR before abstaining"]
    assert rows[0]["score"].n == 2 and rows[1]["score"].n == 3
    md = tp.render_markdown(rows)
    assert "toolbox Table 7" in md and "POS (unsupervised)" in md and "2 of 3" in md


@pytest.mark.dataset
def test_real_ubfc_two_subjects_build_and_align():
    root = os.environ.get("PRANASCAN_DATA_ROOT")
    raw = Path(root or "/nonexistent") / "raw" / "ubfc"
    if not raw.is_dir():
        pytest.skip("Set PRANASCAN_DATA_ROOT with raw/ubfc to run the UBFC data test.")
    mp = pytest.importorskip("mediapipe")
    if not hasattr(mp, "solutions"):
        pytest.skip(
            "Needs mediapipe with mp.solutions (see learning/benchmarks/requirements-extract.txt)."
        )
    out = Path(root) / "derived" / "ubfc_test"
    recs = ubfc.discover_recordings(raw)[:2]
    manifest = build_ubfc_manifest(raw, out, subjects=[r.subject_id for r in recs], max_frames=900)
    results = ac.check_manifest(manifest)
    assert all(abs(r.best_lag_s or 9) < 1.0 for r in results), [r.reasons for r in results]


# ---- one video at a time ------------------------------------------------------------------- #


def test_append_merges_sessions_and_delete_videos_removes_each_avi(raw_ubfc, tmp_path):
    root, videos = raw_ubfc
    out = tmp_path / "out"
    for sid in ("subject3", "subject1"):
        manifest = build_ubfc_manifest(
            root,
            out,
            subjects=[sid],
            roi_mode="full_frame",
            source_factory=_factory(videos),
            append=True,
            delete_videos=True,
        )
    data = json.loads(manifest.read_text())
    assert [s["session_id"] for s in data["sessions"]] == ["ubfc2_subject1", "ubfc2_subject3"]
    rep = json.loads((out / "extraction_report.json").read_text())
    assert rep["n_sessions"] == 2
    assert not (root / "DATASET_2" / "subject1" / "vid.avi").exists()
    assert (root / "DATASET_2" / "subject1" / "ground_truth.txt").exists()
    assert (root / "DATASET_2" / "subject10" / "vid.avi").exists()  # not processed, kept


def test_stream_downloads_extracts_and_deletes_one_video_at_a_time(raw_ubfc, tmp_path):
    from learning.benchmarks import ubfc_stream as us

    src_root, videos = raw_ubfc
    remote = []
    for sid in ("subject1", "subject3"):
        for name in ("ground_truth.txt", "vid.avi"):
            remote.append(us.RemoteFile(f"{sid}/{name}", f"DATASET_2/{sid}/{name}"))
    remote.append(us.RemoteFile("readme", "DATASET_2/readme.txt"))
    raw = tmp_path / "download" / "ubfc"  # the fixture's own files sit under tmp_path/raw
    present: list[int] = []

    def fetch(file_id, destination):
        destination.parent.mkdir(parents=True, exist_ok=True)
        destination.write_bytes((src_root / "DATASET_2" / file_id).read_bytes())
        present.append(len(list(raw.rglob("*.avi"))))

    kwargs = {"roi_mode": "full_frame", "source_factory": _factory(videos)}
    manifest = us.stream_ubfc(
        "folder",
        raw,
        tmp_path / "derived",
        list_files=lambda _id: remote,
        fetch=fetch,
        min_free_bytes=0,
        build_kwargs=kwargs,
    )
    assert [s["session_id"] for s in json.loads(manifest.read_text())["sessions"]] == [
        "ubfc2_subject1",
        "ubfc2_subject3",
    ]
    assert max(present) <= 1  # never more than one video on disk
    assert not list(raw.rglob("*.avi"))

    calls: list[str] = []
    us.stream_ubfc(
        "folder",
        raw,
        tmp_path / "derived",
        list_files=lambda _id: remote,
        fetch=lambda fid, dest: calls.append(fid),
        min_free_bytes=0,
        build_kwargs=kwargs,
    )
    assert calls == []  # finished subjects are skipped on a rerun


def test_stream_stops_when_the_disk_is_nearly_full(tmp_path):
    from learning.benchmarks import ubfc_stream as us

    remote = [
        us.RemoteFile("g", "DATASET_2/subject1/ground_truth.txt"),
        us.RemoteFile("v", "DATASET_2/subject1/vid.avi"),
    ]
    with pytest.raises(RuntimeError, match="free"):
        us.stream_ubfc(
            "folder",
            tmp_path / "raw",
            tmp_path / "out",
            list_files=lambda _id: remote,
            fetch=lambda *_: None,
            min_free_bytes=10**18,
        )
