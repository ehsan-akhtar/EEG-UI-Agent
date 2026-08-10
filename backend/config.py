import os

EEG_SAMPLING_RATE = int(os.getenv("EEG_SAMPLING_RATE", "250"))
EEG_BUFFER_SIZE = int(os.getenv("EEG_BUFFER_SIZE", "1000"))
FEATURE_WINDOW_SIZE = int(os.getenv("FEATURE_WINDOW_SIZE", "256"))
FEATURE_WINDOW_OVERLAP = float(os.getenv("FEATURE_WINDOW_OVERLAP", "0.5"))
BUTTERWORTH_ORDER = int(os.getenv("BUTTERWORTH_ORDER", "4"))
LOW_FREQ = float(os.getenv("LOW_FREQ", "1"))
HIGH_FREQ = float(os.getenv("HIGH_FREQ", "50"))
PROCESS_VARIANCE = float(os.getenv("PROCESS_VARIANCE", "0.01"))
MEASUREMENT_VARIANCE = float(os.getenv("MEASUREMENT_VARIANCE", "0.1"))
N_ESTIMATORS = int(os.getenv("N_ESTIMATORS", "100"))
RANDOM_STATE = int(os.getenv("RANDOM_STATE", "42"))
MODEL_PATH = os.getenv("MODEL_PATH", os.path.join(os.path.dirname(__file__), "models", "cognitive_load_model.joblib"))
PORT = int(os.getenv("PORT", "5000"))
DEBUG = os.getenv("DEBUG", "false").lower() == "true"
CORS_ORIGINS = os.getenv("CORS_ORIGINS", "*")
