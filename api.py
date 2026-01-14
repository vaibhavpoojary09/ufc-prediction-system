from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import json
import pandas as pd
import os
import sys
from pathlib import Path

# Add ml directory to path
ml_dir = Path(__file__).parent / "ml"
sys.path.insert(0, str(ml_dir))

# Import new ML prediction logic
from ml.inference import UFCPredictor

app = FastAPI(title="StrikeSense API - UFC Fight Prediction")

# ---------------- CORS CONFIG ----------------
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],   # OK for college/demo
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ---------------- REQUEST MODEL ----------------
class FightRequest(BaseModel):
    fighter1: str
    fighter2: str

# ---------------- INITIALIZE PREDICTOR ----------------
predictor = None
base_path = str(Path(__file__).parent)

def get_predictor():
    """Get or initialize predictor instance."""
    global predictor
    
    if predictor is None:
        models_path = f"{base_path}/saved_models"
        preprocessing_path = f"{base_path}/saved_preprocessing"
        
        # Find fighters CSV
        fighters_files = list(Path(base_path).glob("**/ufc-fighters-statistics.csv"))
        if not fighters_files:
            raise FileNotFoundError("Could not find fighter statistics CSV")
        
        fighters_path = str(fighters_files[0])
        
        predictor = UFCPredictor(
            models_path, preprocessing_path, fighters_path, top_n=5
        )
    
    return predictor

# Load fighters list
fighters_cache = []
fighters_file = f"{base_path}/UFC Fighters' Statistics Dataset/ufc-fighters-statistics.csv"

try:
    df = pd.read_csv(fighters_file)
    if "name" in df.columns:
        fighters_cache = sorted(df["name"].dropna().unique().tolist())
except Exception as e:
    print(f"Warning: Could not load fighters list: {e}")

# ---------------- HEALTH CHECK ----------------
@app.get("/health")
def health_check():
    """Health check endpoint"""
    try:
        pred = get_predictor()
        return {
            "status": "healthy",
            "models_available": len(pred.models),
            "fighters_loaded": len(fighters_cache)
        }
    except Exception as e:
        return {"status": "unhealthy", "error": str(e)}

# ---------------- PREDICTION ENDPOINT ----------------
@app.post("/predict")
def predict_fight(req: FightRequest):
    """
    Predict UFC fight outcome using ensemble of trained models
    
    Args:
        fighter1: First fighter name
        fighter2: Second fighter name
    
    Returns:
        Prediction result with winner, confidence, and model votes
    """
    try:
        pred = get_predictor()
        result = pred.predict_ensemble(req.fighter1, req.fighter2)
        
        # Save prediction to history
        pred.save_prediction(result)
        
        return {"success": True, **result}
    
    except ValueError as e:
        return {"success": False, "error": str(e)}
    except Exception as e:
        return {"success": False, "error": str(e)}

# ---------------- PREDICTION HISTORY ----------------
@app.get("/history")
def get_prediction_history():
    """
    Return stored prediction history
    """
    try:
        history_file = f"{base_path}/data/predictions.json"
        if Path(history_file).exists():
            with open(history_file, "r") as f:
                return {"success": True, "predictions": json.load(f)}
        return {"success": True, "predictions": []}
    except Exception as e:
        return {"success": False, "error": str(e)}

# ---------------- FIGHTERS LIST ----------------
@app.get("/fighters")
def get_fighters():
    """
    Return list of available fighters
    """
    return {"success": True, "fighters": fighters_cache}

# ---------------- MODEL INFORMATION ----------------
@app.get("/models")
def get_models_info():
    """
    Return information about trained models
    """
    try:
        pred = get_predictor()
        results_path = f"{base_path}/saved_models/model_results.csv"
        
        if Path(results_path).exists():
            results = pd.read_csv(results_path)
            return {
                "success": True, 
                "models": results.to_dict(orient="records")
            }
        return {"success": False, "error": "Model results not found"}
    except Exception as e:
        return {"success": False, "error": str(e)}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
