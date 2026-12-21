"""rPPG-Toolbox's unsupervised baselines, run on PranaScan traces: ``green_tb``, ``ica_tb``,
``pos_tb`` and ``chrom_tb``.

The eval kit's own classical baselines (``green``, ``ica``, ``pos``, ``chrom``) mirror the
production HR path: band-pass 0.7-4 Hz, sub-harmonic-summation frequency pick, then mean
peak-to-peak interval. On noisy UBFC-rPPG traces that path locks onto half the heart rate, so
those rows cannot be read next to rPPG-Toolbox's Table 7. These four methods reproduce the
toolbox instead, so the only differences left are the ROI and the input trace.

Ported from github.com/ubicomplab/rPPG-Toolbox at commit b7500b8 (the commit
``learning.benchmarks.toolbox_protocol`` cites), ``unsupervised_methods/methods/``:

- ``GREEN``: the mean green channel, unfiltered.
- ``ICA_POH`` (Poh et al. 2010): each channel detrended (smoothness priors, lambda 100) and
  z-scored; JADE ICA into 3 sources; the source with the largest normalised spectral peak
  (power over the whole spectrum without DC); 3rd-order Butterworth 0.7-2.5 Hz (``filtfilt``).
- ``CHROME_DEHAAN`` (de Haan & Jeanne 2013): 1.6 s Hann windows with 50 % overlap; per window
  RGB over its mean, ``X = 3R - 2G``, ``Y = 1.5R + G - 1.5B``, both band-passed (3rd order,
  0.7-2.5 Hz), ``X - (sd X / sd Y) Y``. Like the toolbox, the output is shorter than the input
  by up to one window.
- ``POS_WANG`` (Wang et al. 2017): sliding 1.6 s windows, RGB over the window mean,
  projected on ``[[0, 1, -1], [-2, 1, 1]]``, ``S1 + (sd S1 / sd S2) S2``, mean removed and
  overlap-added; then detrend (lambda 100) and a 1st-order 0.75-3 Hz band-pass.

HR is the toolbox's ``calculate_metric_per_video`` with ``hr_method='FFT'``, as Table 7
reports it: detrend (lambda 100), 1st-order Butterworth band-pass 0.75-2.5 Hz (the paper's
band, as in ``toolbox_protocol``), periodogram peak in that band with ``nfft`` the next power of
two. These methods never abstain. ``confidence`` is the share of in-band power at the peak bin,
a ranking score and not a probability.

Input: the trace's RGB means, linearly resampled onto a uniform grid at the trace's own median
frame rate (the toolbox takes one sample per video frame at the configured FS).
Differences from the toolbox that remain: the ROI (PranaScan's MediaPipe patch, not a 1.5x
Haar-cascade face box), and the toolbox's float details (it inverts a dense matrix to detrend;
this uses a sparse solve of the same system).
"""

from __future__ import annotations

import math
from dataclasses import dataclass

import numpy as np
from scipy import linalg, signal, sparse
from scipy.sparse.linalg import spsolve

GREEN_TB = "green_tb"
ICA_TB = "ica_tb"
POS_TB = "pos_tb"
CHROM_TB = "chrom_tb"
TOOLBOX_METHODS: tuple[str, ...] = (GREEN_TB, ICA_TB, POS_TB, CHROM_TB)

DETREND_LAMBDA = 100.0
EVAL_BAND_HZ = (0.75, 2.5)
WIN_SEC = 1.6
#: Fewest uniform samples to run on: two POS/CHROM windows at 30 fps plus filter padding.
MIN_SAMPLES = 128


def detrend(x: np.ndarray, lam: float = DETREND_LAMBDA) -> np.ndarray:
    """Tarvainen et al. smoothness-priors detrend (``unsupervised_methods.utils.detrend``)."""
    x = np.asarray(x, dtype=np.float64)
    n = x.size
    if n < 3:
        return x - np.mean(x) if n else x
    ones = np.ones(n)
    d = sparse.spdiags([ones, -2 * ones, ones], [0, 1, 2], n - 2, n)
    a = sparse.identity(n, format="csc") + (lam**2) * (d.T @ d)
    return x - spsolve(a.tocsc(), x)


def fft_hr(bvp: np.ndarray, fs: float) -> tuple[float, float]:
    """``(hr_bpm, peak share)``: the toolbox's FFT HR of a BVP (detrend, band-pass, peak)."""
    x = detrend(bvp)
    b, a = signal.butter(1, [EVAL_BAND_HZ[0] / fs * 2, EVAL_BAND_HZ[1] / fs * 2], "bandpass")
    x = signal.filtfilt(b, a, x)
    nfft = 2 ** int(math.ceil(math.log2(max(x.size, 1))))
    f, pxx = signal.periodogram(x, fs=fs, nfft=nfft, detrend=False)
    mask = (f >= EVAL_BAND_HZ[0]) & (f <= EVAL_BAND_HZ[1])
    band = pxx[mask]
    peak = int(np.argmax(band))
    total = float(np.sum(band))
    return float(f[mask][peak] * 60.0), (float(band[peak]) / total if total > 0 else 0.0)


def green(rgb: np.ndarray) -> np.ndarray:
    return np.asarray(rgb[:, 1], dtype=np.float64)


def jade(x: np.ndarray, m: int) -> np.ndarray:
    """JADE (Cardoso), as ``ICA_POH.jade`` with ``Wprev=0``; ``x`` is ``(channels, T)``.

    Returns the sources ``(m, T)`` (complex dtype, real up to rounding). Only the square case
    (``m`` equal to the number of channels) is ported, which is the one ICA_POH uses.
    """
    n, t = x.shape
    if m != n:
        raise ValueError("jade: only m == number of channels is supported")
    seuil = 1 / math.sqrt(t) / 100
    iw = linalg.sqrtm(x @ x.conj().T / t)
    w = np.linalg.inv(iw)
    y = w @ x
    r = y @ y.conj().T / t
    c = y @ y.T / t
    q = np.zeros(m**4, dtype=complex)
    index = 0
    for lx in range(m):
        y1 = y[lx]
        for kx in range(m):
            yk1 = y1 * np.conj(y[kx])
            for jx in range(m):
                yjk1 = yk1 * np.conj(y[jx])
                for ix in range(m):
                    q[index] = (
                        np.sum(yjk1 * y[ix]) / t
                        - r[ix, jx] * r[lx, kx]
                        - r[ix, kx] * r[lx, jx]
                        - c[ix, lx] * np.conj(c[jx, kx])
                    )
                    index += 1
    # The toolbox stores Q in a real array, which drops any imaginary part.
    d, u = np.linalg.eig(np.real(q).reshape(m * m, m * m))
    order = np.argsort(np.abs(d))
    la = np.abs(d)[order]
    mm = np.zeros((m, m * m), dtype=complex)
    h = m * m - 1
    for col in range(0, m * m, m):
        mm[:, col : col + m] = la[h] * u[:, order[h]].reshape((m, m))
        h -= 1
    b = np.array([[1, 0, 0], [0, 1, 1], [0, -1j, 1j]])
    bt = b.conj().T
    v = np.eye(m, dtype=complex)
    encore = True
    while encore:
        encore = False
        for p in range(m - 1):
            for qq in range(p + 1, m):
                ip = np.arange(p, m * m, m)
                iq = np.arange(qq, m * m, m)
                g = np.array([mm[p, ip] - mm[qq, iq], mm[p, iq], mm[qq, ip]])
                dd, vcp = np.linalg.eig(np.real(b @ (g @ g.conj().T) @ bt))
                angles = vcp[:, np.argsort(dd)[2]]
                if angles[0] < 0:
                    angles = -angles
                cc = np.sqrt(0.5 + angles[0] / 2)
                s = 0.5 * (angles[1] - 1j * angles[2]) / cc
                if abs(s) > seuil:
                    encore = True
                    pair = [p, qq]
                    rot = np.array([[cc, -np.conj(s)], [s, cc]])
                    v[:, pair] = v[:, pair] @ rot
                    mm[pair, :] = rot.conj().T @ mm[pair, :]
                    t1 = cc * mm[:, ip] + s * mm[:, iq]
                    t2 = -np.conj(s) * mm[:, ip] + cc * mm[:, iq]
                    mm[:, ip] = t1
                    mm[:, iq] = t2
    return v.conj().T @ y


def ica_poh(rgb: np.ndarray, fs: float) -> np.ndarray:
    nyq = fs / 2
    norm = np.zeros_like(rgb, dtype=np.float64)
    for ch in range(3):
        d = detrend(rgb[:, ch])
        norm[:, ch] = (d - np.mean(d)) / np.std(d)
    sources = jade(norm.T.astype(complex), 3)
    max_px = []
    for ch in range(3):
        ff = np.fft.fft(sources[ch])[1:]
        px = np.abs(ff[: ff.size // 2]) ** 2
        max_px.append(float(np.max(px / np.sum(px))))
    b, a = signal.butter(3, [0.7 / nyq, 2.5 / nyq], "bandpass")
    return signal.filtfilt(b, a, np.real(sources[int(np.argmax(max_px))]))


def chrom_dehaan(rgb: np.ndarray, fs: float) -> np.ndarray:
    nyq = fs / 2
    b, a = signal.butter(3, [0.7 / nyq, 2.5 / nyq], "bandpass")
    win = math.ceil(WIN_SEC * fs)
    win += win % 2
    half = win // 2
    n_win = math.floor((rgb.shape[0] - half) / half)
    out = np.zeros(half * (n_win + 1))
    hann = signal.windows.hann(win)
    for i in range(n_win):
        s0 = i * half
        seg = rgb[s0 : s0 + win] / np.mean(rgb[s0 : s0 + win], axis=0)
        xf = signal.filtfilt(b, a, 3 * seg[:, 0] - 2 * seg[:, 1])
        yf = signal.filtfilt(b, a, 1.5 * seg[:, 0] + seg[:, 1] - 1.5 * seg[:, 2])
        sw = (xf - (np.std(xf) / np.std(yf)) * yf) * hann
        out[s0 : s0 + half] += sw[:half]
        out[s0 + half : s0 + win] = sw[half:]
    return out


def pos_wang(rgb: np.ndarray, fs: float) -> np.ndarray:
    n = rgb.shape[0]
    h_sum = np.zeros(n)
    win = math.ceil(WIN_SEC * fs)
    proj = np.array([[0.0, 1.0, -1.0], [-2.0, 1.0, 1.0]])
    for end in range(win, n):
        seg = rgb[end - win : end]
        s = proj @ (seg / np.mean(seg, axis=0)).T
        h = s[0] + (np.std(s[0]) / np.std(s[1])) * s[1]
        h_sum[end - win : end] += h - np.mean(h)
    bvp = detrend(h_sum)
    b, a = signal.butter(1, [0.75 / fs * 2, 3 / fs * 2], "bandpass")
    return signal.filtfilt(b, a, bvp)


def uniform_rgb(t_s: np.ndarray, rgb: np.ndarray) -> tuple[np.ndarray, float]:
    """RGB on a uniform grid at the trace's median frame rate."""
    t = np.asarray(t_s, dtype=np.float64)
    dt = np.diff(t)
    step = float(np.median(dt[dt > 0])) if np.any(dt > 0) else 0.0
    if step <= 0:
        raise ValueError("irregular_timestamps")
    grid = t[0] + np.arange(int(math.floor((t[-1] - t[0]) / step)) + 1) * step
    out = np.column_stack([np.interp(grid, t, np.asarray(rgb)[:, c]) for c in range(3)])
    return out, 1.0 / step


_WAVEFORMS = {
    GREEN_TB: lambda rgb, fs: green(rgb),
    ICA_TB: ica_poh,
    POS_TB: pos_wang,
    CHROM_TB: chrom_dehaan,
}


@dataclass(frozen=True)
class ToolboxBaselineEstimator:
    """``green_tb``/``ica_tb``/``pos_tb``/``chrom_tb``: rPPG-Toolbox methods and FFT HR."""

    methods: tuple[str, ...] = TOOLBOX_METHODS

    def __post_init__(self) -> None:
        unknown = set(self.methods) - set(TOOLBOX_METHODS)
        if unknown:
            raise ValueError(f"Unknown toolbox methods: {sorted(unknown)}")

    def estimate(self, t_s: np.ndarray, rgb: np.ndarray):  # -> dict[str, Estimate]
        from .estimators import Estimate, _abstain_all

        try:
            uni, fs = uniform_rgb(t_s, rgb)
        except ValueError as exc:
            return _abstain_all(self.methods, str(exc))
        if uni.shape[0] < MIN_SAMPLES:
            return _abstain_all(self.methods, "insufficient_frames")
        if float(np.max(np.std(uni, axis=0))) < 1e-6 or np.any(np.mean(uni, axis=0) == 0):
            return _abstain_all(self.methods, "flat_signal")
        out = {}
        for method in self.methods:
            try:
                bvp = _WAVEFORMS[method](uni, fs)
                hr, share = fft_hr(bvp, fs)
            except (ValueError, np.linalg.LinAlgError) as exc:
                out.update(_abstain_all((method,), f"toolbox_error:{type(exc).__name__}"))
                continue
            out[method] = Estimate(method, hr, share, hr)
        return out
