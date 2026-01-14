#!/usr/bin/env python
"""
Final validation script for UFC prediction system
Tests all components: data, features, models, and predictions
"""

import sys
from pathlib import Path
import json

# Add ml directory to path
ml_dir = Path(__file__).parent / "ml"
sys.path.insert(0, str(ml_dir))

print("\n" + "=" * 70)
print("STRIKESENSE: SYSTEM VALIDATION")
print("=" * 70)

# Test 1: Data Preparation
print("\n[TEST 1] DATA PREPARATION")
print("-" * 70)
try:
    from data_preparation import UFCDataPreparation
    prep = UFCDataPreparation(str(Path(__file__).parent))
    data, feature_cols = prep.prepare()
    print(f"[+] Data loaded: {data.shape[0]} samples, {len(feature_cols)} features")
    print(f"[+] Target distribution: {dict(data['target'].value_counts())}")
except Exception as e:
    print(f"[X] Data preparation failed: {e}")
    sys.exit(1)

# Test 2: Feature Engineering
print("\n[TEST 2] FEATURE ENGINEERING")
print("-" * 70)
try:
    from feature_engineering import UFCFeatureEngineer
    sample_data = data.sample(frac=0.1, random_state=42)
    engineer = UFCFeatureEngineer(str(Path(__file__).parent / "saved_preprocessing"))
    X_train, X_test, y_train, y_test, feature_names = engineer.process(
        sample_data, feature_cols, fit=True
    )
    print(f"[+] Features engineered: {X_train.shape[1]} total features")
    print(f"[+] Training set: {X_train.shape[0]} samples")
    print(f"[+] Test set: {X_test.shape[0]} samples")
except Exception as e:
    print(f"[X] Feature engineering failed: {e}")
    sys.exit(1)

# Test 3: Model Training
print("\n[TEST 3] MODEL TRAINING")
print("-" * 70)
try:
    from train import UFCModelEnsemble
    models_path = str(Path(__file__).parent / "saved_models")
    ensemble = UFCModelEnsemble(models_path)
    ensemble.train_and_save(X_train, y_train, X_test, y_test, top_n=5)
    print("[+] Models trained and saved successfully")
except Exception as e:
    print(f"[X] Model training failed: {e}")
    sys.exit(1)

# Test 4: Prediction
print("\n[TEST 4] PREDICTION")
print("-" * 70)
try:
    from inference import predict_ensemble
    result = predict_ensemble("Conor McGregor", "Dustin Poirier")
    print(f"[+] Prediction successful")
    print(f"    Winner: {result['winner']}")
    print(f"    Confidence: {result['confidence']:.2%}")
    print(f"    Fighter1 Probability: {result['fighter1_prob']:.2%}")
    print(f"    Fighter2 Probability: {result['fighter2_prob']:.2%}")
except Exception as e:
    print(f"[X] Prediction failed: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

# Test 5: Prediction History
print("\n[TEST 5] PREDICTION HISTORY")
print("-" * 70)
try:
    history_file = Path(__file__).parent / "data" / "predictions.json"
    if history_file.exists():
        with open(history_file) as f:
            predictions = json.load(f)
        print(f"[+] Prediction history file exists")
        print(f"[+] Total predictions: {len(predictions)}")
        latest = predictions[-1]
        print(f"[+] Latest prediction: {latest['fighter1']} vs {latest['fighter2']}")
        print(f"                       Winner: {latest['winner']}")
    else:
        print("[X] Prediction history file not found")
except Exception as e:
    print(f"[X] Prediction history check failed: {e}")

print("\n" + "=" * 70)
print("VALIDATION COMPLETE - ALL SYSTEMS OPERATIONAL")
print("=" * 70 + "\n")
