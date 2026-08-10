from __future__ import annotations

from flask import Flask
from flask_cors import CORS
from flask_socketio import SocketIO

import config
from api.routes import bp
from api.websocket import register_socket_handlers
from ml.model import CognitiveLoadModel
from ml.signal_processor import SignalProcessor


def create_app():
    app = Flask(__name__)
    app.config["SECRET_KEY"] = "dev-change-me"
    CORS(app, resources={r"/*": {"origins": config.CORS_ORIGINS}})

    processor = SignalProcessor(
        sampling_rate=config.EEG_SAMPLING_RATE,
        low_freq=config.LOW_FREQ,
        high_freq=config.HIGH_FREQ,
        butterworth_order=config.BUTTERWORTH_ORDER,
        process_variance=config.PROCESS_VARIANCE,
        measurement_variance=config.MEASUREMENT_VARIANCE,
    )
    model = CognitiveLoadModel(config.MODEL_PATH, config.N_ESTIMATORS, config.RANDOM_STATE)
    model.load()
    app.extensions["signal_processor"] = processor
    app.extensions["cognitive_model"] = model
    app.register_blueprint(bp)

    socketio = SocketIO(app, cors_allowed_origins=config.CORS_ORIGINS, async_mode="threading")
    register_socket_handlers(socketio)
    return app, socketio


app, socketio = create_app()

if __name__ == "__main__":
    socketio.run(app, host="0.0.0.0", port=config.PORT, debug=config.DEBUG, allow_unsafe_werkzeug=True)
