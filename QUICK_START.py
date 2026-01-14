"""
QUICK START - StrikeSense ML System

═══════════════════════════════════════════════════════════════════════
1. INSTALL DEPENDENCIES
═══════════════════════════════════════════════════════════════════════

pip install -r requirements.txt

packages: pandas, numpy, scikit-learn, xgboost, lightgbm, joblib, fastapi

═══════════════════════════════════════════════════════════════════════
2. TRAIN MODELS
═══════════════════════════════════════════════════════════════════════

FULL TRAINING (4,077 fights):
  python train.py
  Time: ~15 minutes
  Best accuracy

QUICK TEST (10% data):
  python train.py --quick
  Time: ~2 minutes
  Good for validation

CUSTOM SAMPLE (e.g., 50%):
  python train.py --sample 0.5
  Time: ~7 minutes
  Adjustable

═══════════════════════════════════════════════════════════════════════
3. MAKE PREDICTIONS
═══════════════════════════════════════════════════════════════════════

PYTHON FUNCTION:
  from ml.inference import predict_ensemble
  
  result = predict_ensemble("Brandon Moreno", "Amir Albazi")
  print(result['winner'])          # → "Brandon Moreno"
  print(result['confidence'])      # → 0.75
  print(result['fighter1_prob'])   # → 0.75
  print(result['model_votes'])     # → {'LightGBM': 0.78, ...}

REST API:
  # Start server
  uvicorn api:app --reload
  
  # Make request
  curl -X POST http://localhost:8000/predict \
    -H "Content-Type: application/json" \
    -d '{"fighter1": "Brandon Moreno", "fighter2": "Amir Albazi"}'

PYTHON CLASS:
  from ml.inference import UFCPredictor
  
  pred = UFCPredictor(
      models_path="./saved_models",
      preprocessing_path="./saved_preprocessing",
      fighters_path="./UFC Fighters' Statistics Dataset/ufc-fighters-statistics.csv"
  )
  
  result = pred.predict_ensemble("Fighter1", "Fighter2")

═══════════════════════════════════════════════════════════════════════
4. VIEW RESULTS
═══════════════════════════════════════════════════════════════════════

PREDICTION HISTORY:
  cat data/predictions.json
  
  API:
  curl http://localhost:8000/history

MODEL PERFORMANCE:
  cat saved_models/model_results.csv
  
  API:
  curl http://localhost:8000/models

AVAILABLE FIGHTERS:
  API:
  curl http://localhost:8000/fighters

═══════════════════════════════════════════════════════════════════════
5. API ENDPOINTS
═══════════════════════════════════════════════════════════════════════

POST   /predict              Make prediction
GET    /history              View prediction history
GET    /fighters             List available fighters (4,111)
GET    /models               Model performance metrics
GET    /health               Health check

═══════════════════════════════════════════════════════════════════════
6. FILE STRUCTURE
═══════════════════════════════════════════════════════════════════════

TRAINING CODE:
  ml/
    ├-- data_preparation.py      ← Load & clean data
    ├-- feature_engineering.py   ← Scale & encode features
    ├-- train.py                 ← Train 5 ensemble models
    ├-- inference.py             ← Make predictions
    ├-- evaluate.py              ← Evaluate performance
    └-- main.py                  ← Orchestrate pipeline

SAVED ARTIFACTS (created after training):
  saved_models/
    ├-- LightGBM_model.pkl
    ├-- XGBoost_model.pkl
    ├-- RandomForest_model.pkl
    ├-- GradientBoosting_model.pkl
    ├-- LogisticRegression_model.pkl
    ├-- model_results.csv
    └-- evaluation_report.txt
  
  saved_preprocessing/
    ├-- scaler.pkl
    ├-- feature_names.pkl
    └-- *_encoder.pkl

PREDICTIONS (created after first prediction):
  data/
    └-- predictions.json         ← Timestamped predictions

═══════════════════════════════════════════════════════════════════════
7. EXAMPLE WORKFLOW
═══════════════════════════════════════════════════════════════════════

# Install dependencies
pip install -r requirements.txt

# Train models (one-time)
python train.py

# Start API server
uvicorn api:app --reload

# Make predictions (in another terminal)
curl -X POST http://localhost:8000/predict \
  -H "Content-Type: application/json" \
  -d '{"fighter1": "Brandon Moreno", "fighter2": "Amir Albazi"}'

# View results
curl http://localhost:8000/history

═══════════════════════════════════════════════════════════════════════
8. KEY FEATURES
═══════════════════════════════════════════════════════════════════════

[OK] Ensemble of 5 Models
   - LightGBM, XGBoost, RandomForest, GradientBoosting, LogisticRegression

[OK] Difference-Based Features (19 total)
   - Fighter1_stat - Fighter2_stat captures relative advantage
   - Examples: reach_diff, accuracy_diff, experience_diff

[OK] Deterministic Predictions
   - Same fighter pair always produces same result
   - Fixed random_state=42 everywhere

[OK] Production-Ready
   - Type hints, error handling, modular design
   - All preprocessing saved for inference
   - No data leakage (pre-fight stats only)

[OK] Well-Documented
   - Comprehensive comments in code
   - Extensive README files
   - Clear explanations of design decisions

═══════════════════════════════════════════════════════════════════════
9. EXPECTED PERFORMANCE
═══════════════════════════════════════════════════════════════════════

Accuracy:  ~72-73%    (Random baseline: 50%)
ROC-AUC:   ~0.78-0.79 (Random baseline: 0.50)
Log Loss:  ~0.55-0.60
Inference: <100ms per prediction

═══════════════════════════════════════════════════════════════════════
10. TROUBLESHOOTING
═══════════════════════════════════════════════════════════════════════

"Fighter not found"
  → Check fighter name spelling
  → Use /fighters endpoint to see available fighters

"No models found"
  → Run: python train.py
  → Models saved to saved_models/

"ImportError: No module named 'ml'"
  → pip install -r requirements.txt
  → Check ml/ directory exists

"API won't start"
  → pip install fastapi uvicorn
  → Check port 8000 is free

═══════════════════════════════════════════════════════════════════════
11. WHAT'S NEXT
═══════════════════════════════════════════════════════════════════════

1. Complete ML System: [OK] DONE
   - Data preparation
   - Feature engineering
   - Ensemble training
   - Inference engine
   - API integration

2. Frontend Integration:
   - Create React components for predictions
   - Display fighter stats and matchup
   - Show model confidence
   - Store prediction history

3. Production Deployment:
   - Dockerize application
   - Set up monitoring/logging
   - Configure environment variables
   - Deploy to cloud (AWS/GCP/Azure)

4. Model Improvements:
   - Add more features (fight style, venue, etc.)
   - Tune hyperparameters with Optuna
   - Stack models (meta-learner)
   - Add neural network option

═══════════════════════════════════════════════════════════════════════
"""

# Print this file for reference
if __name__ == "__main__":
    print(__doc__)
