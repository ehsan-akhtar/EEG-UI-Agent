from pathlib import Path
import sys

import numpy as np
from sklearn.metrics import classification_report, accuracy_score
from sklearn.model_selection import train_test_split

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "backend"))

import config
from ml.model import CognitiveLoadModel
from ml.signal_processor import SignalProcessor


def synthesize(load: int, rng: np.random.Generator, n: int = 256, fs: int = 250):
    t = np.arange(n) / fs
    noise = rng.normal(0, 0.7, n)
    if load == 0:
        x = 2.0*np.sin(2*np.pi*10*t) + 1.1*np.sin(2*np.pi*6*t) + noise
    elif load == 1:
        x = 1.1*np.sin(2*np.pi*10*t) + 1.4*np.sin(2*np.pi*18*t) + 0.8*np.sin(2*np.pi*6*t) + noise
    else:
        x = 0.5*np.sin(2*np.pi*10*t) + 2.0*np.sin(2*np.pi*22*t) + 1.3*np.sin(2*np.pi*38*t) + noise
    # randomized amplitude and offset increase training variety
    return x * rng.uniform(0.8, 1.3) + rng.normal(0, 0.15)


def main():
    rng = np.random.default_rng(config.RANDOM_STATE)
    processor = SignalProcessor(sampling_rate=config.EEG_SAMPLING_RATE)
    x, y = [], []
    for label in range(3):
        for _ in range(180):
            signal = synthesize(label, rng, config.FEATURE_WINDOW_SIZE, config.EEG_SAMPLING_RATE)
            processed = processor.process_batch(signal, iterations=1)
            x.append(processed["features"])
            y.append(label)
    x = np.asarray(x); y = np.asarray(y)
    x_train, x_test, y_train, y_test = train_test_split(x, y, test_size=0.2, random_state=42, stratify=y)
    model = CognitiveLoadModel(config.MODEL_PATH, config.N_ESTIMATORS, config.RANDOM_STATE).fit(x_train, y_train)
    preds = model.pipeline.predict(x_test)
    print(f"accuracy={accuracy_score(y_test, preds):.4f}")
    print(classification_report(y_test, preds, target_names=["low", "medium", "high"]))
    model.save()
    print(f"saved model to {config.MODEL_PATH}")

if __name__ == "__main__":
    main()
