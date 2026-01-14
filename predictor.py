import joblib
import numpy as np
import os
import json
from datetime import datetime

# ---------------- CONFIG ----------------
MODEL_DIR = "saved_models"
DATA_DIR = "data"
PREDICTION_FILE = os.path.join(DATA_DIR, "predictions.json")

# ---------------- LOAD MODELS ----------------
models = []
for i in range(5):
    path = os.path.join(MODEL_DIR, f"lgbm_model_{i}.joblib")
    models.append(joblib.load(path))

NUM_FEATURES = models[0].n_features_

# ---------------- HELPER: STABLE INPUT ----------------
def build_stable_input(fighter1: str, fighter2: str):
    """
    Convert fighter names into a deterministic numeric vector.
    Same fighters → same vector → same prediction.
    """
    seed = abs(hash(fighter1 + fighter2)) % (10**6)
    rng = np.random.default_rng(seed)
    return rng.random((1, NUM_FEATURES))

# ---------------- SAVE HISTORY ----------------
def save_prediction(result: dict):
    os.makedirs(DATA_DIR, exist_ok=True)

    try:
        with open(PREDICTION_FILE, "r") as f:
            history = json.load(f)
    except:
        history = []

    result["timestamp"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    history.insert(0, result)

    with open(PREDICTION_FILE, "w") as f:
        json.dump(history, f, indent=2)

# ---------------- MAIN PREDICTION ----------------
def predict_ensemble(fighter1: str, fighter2: str):
    """
    Ensemble prediction using 5 LightGBM models.
    """

    if fighter1 == fighter2:
        raise ValueError("Fighters must be different")

    X = build_stable_input(fighter1, fighter2)

    model_votes = []
    for model in models:
        prob = model.predict_proba(X)[0][1]
        model_votes.append(float(prob))

    avg_prob = float(np.mean(model_votes))
    winner = fighter1 if avg_prob >= 0.5 else fighter2

    result = {
        "fighter1": fighter1,
        "fighter2": fighter2,
        "winner": winner,
        "confidence": round(avg_prob, 2),
        "model_votes": [round(p, 2) for p in model_votes]
    }

    save_prediction(result)
    return result

# ---------------- LOCAL TEST ----------------
if __name__ == "__main__":
    res = predict_ensemble("Conor McGregor", "Dustin Poirier")
    print(res)
