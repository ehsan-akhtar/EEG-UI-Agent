from pathlib import Path
import sys
import numpy as np

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "backend"))

from ml.signal_processor import SignalProcessor


def test_signal_processor_returns_15_features():
    fs = 250
    t = np.arange(256) / fs
    signal = np.sin(2 * np.pi * 10 * t) + 0.2 * np.random.default_rng(42).normal(size=t.size)
    result = SignalProcessor(sampling_rate=fs).process_batch(signal)
    assert result["features"].shape == (15,)
    assert set(result["band_power"]) == {"delta", "theta", "alpha", "beta", "gamma"}
    assert np.all(np.isfinite(result["features"]))
