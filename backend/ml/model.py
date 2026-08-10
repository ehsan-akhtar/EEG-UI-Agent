from __future__ import annotations

import os
from dataclasses import dataclass
from typing import Dict, Optional

import joblib
import numpy as np
from sklearn.ensemble import RandomForestClassifier
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler


LABELS = {0: "low", 1: "medium", 2: "high"}


@dataclass
class CognitiveLoadModel:
    model_path: str
    n_estimators: int = 100
    random_state: int = 42
    pipeline: Optional[Pipeline] = None

    def build(self) -> Pipeline:
        self.pipeline = Pipeline([
            ("scaler", StandardScaler()),
            ("classifier", RandomForestClassifier(
                n_estimators=self.n_estimators,
                criterion="gini",
                random_state=self.random_state,
                n_jobs=-1,
                class_weight="balanced",
            )),
        ])
        return self.pipeline

    def fit(self, x: np.ndarray, y: np.ndarray) -> "CognitiveLoadModel":
        if self.pipeline is None:
            self.build()
        self.pipeline.fit(x, y)
        return self

    def save(self) -> None:
        if self.pipeline is None:
            raise RuntimeError("model has not been trained")
        os.makedirs(os.path.dirname(self.model_path), exist_ok=True)
        joblib.dump(self.pipeline, self.model_path)

    def load(self) -> bool:
        if not os.path.exists(self.model_path):
            return False
        self.pipeline = joblib.load(self.model_path)
        return True

    def predict(self, features: np.ndarray) -> Dict[str, object]:
        if self.pipeline is None:
            raise RuntimeError("model is not loaded; run train_model.py first")
        x = np.asarray(features, dtype=np.float64).reshape(1, -1)
        probabilities = self.pipeline.predict_proba(x)[0]
        classes = self.pipeline.named_steps["classifier"].classes_
        scores = {LABELS[int(c)]: float(p) for c, p in zip(classes, probabilities)}
        for label in LABELS.values():
            scores.setdefault(label, 0.0)
        predicted = int(self.pipeline.predict(x)[0])
        return {
            "load_level": LABELS[predicted],
            "confidence": float(max(probabilities)),
            "scores": scores,
        }
