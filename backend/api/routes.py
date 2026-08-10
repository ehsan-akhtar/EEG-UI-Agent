from __future__ import annotations

import time
from flask import Blueprint, current_app, jsonify, request

bp = Blueprint("api", __name__, url_prefix="/api")


@bp.get("/health")
def health():
    return jsonify({"status": "healthy"})


@bp.get("/model-info")
def model_info():
    model = current_app.extensions["cognitive_model"]
    return jsonify({
        "loaded": model.pipeline is not None,
        "model_path": model.model_path,
        "classes": ["low", "medium", "high"],
        "features": 15,
        "algorithm": "RandomForestClassifier",
    })


@bp.post("/process-signal")
def process_signal():
    started = time.perf_counter()
    payload = request.get_json(silent=True) or {}
    signal = payload.get("signal")
    if not isinstance(signal, list) or len(signal) < 16:
        return jsonify({"error": "signal must be an array with at least 16 numeric samples"}), 400
    try:
        processor = current_app.extensions["signal_processor"]
        model = current_app.extensions["cognitive_model"]
        result = processor.process_batch(signal, iterations=int(payload.get("iterations", 2)))
        prediction = model.predict(result["features"])
        elapsed = (time.perf_counter() - started) * 1000
        return jsonify({
            "prediction": prediction,
            "band_power": result["band_power"],
            "signal_stats": result["signal_stats"],
            "smoothed_signal": result["smoothed_signal"].tolist(),
            "processing_time_ms": round(elapsed, 3),
        })
    except (ValueError, TypeError) as exc:
        return jsonify({"error": str(exc)}), 400
    except RuntimeError as exc:
        return jsonify({"error": str(exc), "hint": "Run: python train_model.py"}), 503
