from __future__ import annotations

import time
from collections import defaultdict, deque

from flask import current_app, request
from flask_socketio import emit


def register_socket_handlers(socketio):
    buffers = defaultdict(lambda: deque(maxlen=1000))

    @socketio.on("connect")
    def on_connect():
        emit("status", {"connected": True, "buffer_size": 0})

    @socketio.on("disconnect")
    def on_disconnect():
        buffers.pop(request.sid, None)

    @socketio.on("eeg_data")
    def on_eeg_data(payload):
        try:
            value = float(payload["value"])
            buf = buffers[request.sid]
            buf.append(value)
            window = int(payload.get("window_size", 256))
            if len(buf) >= window:
                _predict(list(buf)[-window:])
            else:
                emit("status", {"connected": True, "buffer_size": len(buf), "needed": window})
        except Exception as exc:
            emit("error", {"message": str(exc)})

    @socketio.on("batch_data")
    def on_batch_data(payload):
        try:
            batch = [float(v) for v in payload.get("batch", [])]
            if len(batch) < 16:
                raise ValueError("batch requires at least 16 samples")
            buf = buffers[request.sid]
            buf.extend(batch)
            _predict(batch)
        except Exception as exc:
            emit("error", {"message": str(exc)})

    @socketio.on("get_status")
    def on_get_status(_payload=None):
        emit("status", {"connected": True, "buffer_size": len(buffers[request.sid])})

    def _predict(signal):
        started = time.perf_counter()
        processor = current_app.extensions["signal_processor"]
        model = current_app.extensions["cognitive_model"]
        result = processor.process_batch(signal)
        prediction = model.predict(result["features"])
        emit("prediction", {
            **prediction,
            "band_power": result["band_power"],
            "smoothed_signal": result["smoothed_signal"].tolist(),
            "processing_time_ms": round((time.perf_counter() - started) * 1000, 3),
        })
