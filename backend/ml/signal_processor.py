from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, Iterable

import numpy as np
from scipy.signal import butter, filtfilt


@dataclass
class SignalProcessor:
    sampling_rate: int = 250
    low_freq: float = 1.0
    high_freq: float = 50.0
    butterworth_order: int = 4
    process_variance: float = 0.01
    measurement_variance: float = 0.1

    def _as_array(self, signal: Iterable[float]) -> np.ndarray:
        x = np.asarray(list(signal), dtype=np.float64)
        if x.ndim != 1 or x.size < 16:
            raise ValueError("signal must be a one-dimensional array with at least 16 samples")
        if not np.all(np.isfinite(x)):
            raise ValueError("signal contains NaN or infinite values")
        return x

    def butterworth_bandpass(self, signal: Iterable[float]) -> np.ndarray:
        x = self._as_array(signal)
        nyquist = 0.5 * self.sampling_rate
        low = max(self.low_freq / nyquist, 1e-6)
        high = min(self.high_freq / nyquist, 0.999)
        if low >= high:
            raise ValueError("invalid bandpass frequencies for sampling rate")
        b, a = butter(self.butterworth_order, [low, high], btype="band")
        min_len = 3 * max(len(a), len(b))
        if x.size <= min_len:
            return x - np.mean(x)
        return filtfilt(b, a, x)

    def kalman_filter(self, signal: Iterable[float]) -> np.ndarray:
        x = self._as_array(signal)
        estimate = float(x[0])
        error_covariance = 1.0
        out = np.empty_like(x)
        q = self.process_variance
        r = self.measurement_variance
        for i, measurement in enumerate(x):
            error_covariance += q
            gain = error_covariance / (error_covariance + r)
            estimate = estimate + gain * (measurement - estimate)
            error_covariance = (1.0 - gain) * error_covariance
            out[i] = estimate
        return out

    @staticmethod
    def moving_average(signal: np.ndarray, window: int = 5) -> np.ndarray:
        if window <= 1 or signal.size < window:
            return signal.copy()
        kernel = np.ones(window, dtype=np.float64) / window
        padded = np.pad(signal, (window // 2, window - 1 - window // 2), mode="edge")
        return np.convolve(padded, kernel, mode="valid")

    def smooth(self, signal: Iterable[float], iterations: int = 2, refinement: bool = True) -> np.ndarray:
        y = self.butterworth_bandpass(signal)
        for _ in range(max(1, iterations)):
            y = self.kalman_filter(y)
            if refinement:
                y = self.moving_average(y, 5)
        return y

    def band_power(self, signal: Iterable[float]) -> Dict[str, float]:
        x = self._as_array(signal)
        x = x - np.mean(x)
        n = x.size
        freqs = np.fft.rfftfreq(n, d=1.0 / self.sampling_rate)
        spectrum = np.fft.rfft(x)
        psd = (np.abs(spectrum) ** 2) / max(n, 1)
        bands = {
            "delta": (0.5, 4.0),
            "theta": (4.0, 8.0),
            "alpha": (8.0, 12.0),
            "beta": (12.0, 30.0),
            "gamma": (30.0, min(100.0, self.sampling_rate / 2.0)),
        }
        result: Dict[str, float] = {}
        for name, (lo, hi) in bands.items():
            mask = (freqs >= lo) & (freqs < hi)
            result[name] = float(np.trapezoid(psd[mask], freqs[mask])) if np.count_nonzero(mask) > 1 else 0.0
        return result

    def extract_features(self, band_power: Dict[str, float], smoothed_signal: Iterable[float]) -> np.ndarray:
        x = self._as_array(smoothed_signal)
        names = ["delta", "theta", "alpha", "beta", "gamma"]
        raw = np.array([max(0.0, float(band_power.get(name, 0.0))) for name in names], dtype=np.float64)
        total = float(np.sum(raw))
        normalized = raw / total if total > 1e-12 else np.zeros(5, dtype=np.float64)
        stats = np.array([np.mean(x), np.std(x), np.max(x), np.min(x), np.var(x)], dtype=np.float64)
        features = np.concatenate([raw, normalized, stats])
        # Defensive clipping for pathological sensor bursts.
        features = np.nan_to_num(features, nan=0.0, posinf=1e9, neginf=-1e9)
        return np.clip(features, -1e9, 1e9)

    def process_batch(self, signal: Iterable[float], iterations: int = 2) -> Dict[str, object]:
        smoothed = self.smooth(signal, iterations=iterations)
        powers = self.band_power(smoothed)
        features = self.extract_features(powers, smoothed)
        return {
            "smoothed_signal": smoothed,
            "band_power": powers,
            "features": features,
            "signal_stats": {
                "mean": float(np.mean(smoothed)),
                "std": float(np.std(smoothed)),
                "min": float(np.min(smoothed)),
                "max": float(np.max(smoothed)),
            },
        }
