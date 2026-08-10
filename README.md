# EEG-UI-Agent — runnable reference implementation

This implementation follows the supplied project specification: 1–50 Hz Butterworth filtering, iterative Kalman smoothing, five EEG band powers, a 15-dimensional feature vector, Random Forest cognitive-load classification, Socket.IO streaming, and a React UI that reduces information density as load rises.

## Run locally

```bash
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\\Scripts\\activate
pip install -r backend/requirements.txt
python train_model.py
cd backend && python app.py
```

In a second terminal:

```bash
cd frontend
npm install
npm start
```

Open http://localhost:3000.

## Docker

Train the model once first so `backend/models/cognitive_load_model.joblib` exists, then run:

```bash
docker compose up --build
```

## Notes

The training data generator is synthetic and is for demonstration/testing, not clinical use. Replace it with labelled EEG data and validate the model before making real-world cognitive or medical inferences.
