#!/usr/bin/env python
"""
Test the ML pipeline with a small sample
Run this to verify everything works before full training
"""

import sys
import os
from pathlib import Path

def main():
    """Run a quick test of the ML pipeline."""
    
    base_path = str(Path(__file__).parent)
    ml_dir = Path(base_path) / "ml"
    sys.path.insert(0, str(ml_dir))
    
    print("\n" + "="*80)
    print("STRIKESENSE ML - QUICK TEST WITH 5% SAMPLE")
    print("="*80)
    
    try:
        # Step 1: Data Preparation
        print("\n[1/4] Loading and preparing data...")
        from data_preparation import UFCDataPreparation
        
        prep = UFCDataPreparation(base_path)
        data, features = prep.prepare()
        
        # Use small sample for quick test
        import pandas as pd
        data_sample = data.sample(frac=0.05, random_state=42)
        print(f"[+] Data prepared: {data_sample.shape[0]} samples")
        
        # Step 2: Feature Engineering
        print("\n[2/4] Engineering features...")
        from feature_engineering import UFCFeatureEngineer
        
        prep_path = f"{base_path}/saved_preprocessing"
        engineer = UFCFeatureEngineer(prep_path)
        X_train, X_test, y_train, y_test, feature_names = engineer.process(
            data_sample, features, fit=True
        )
        print(f"[+] Features engineered: {X_train.shape[1]} total features")
        
        # Step 3: Quick Model Test
        print("\n[3/4] Training quick models...")
        from sklearn.ensemble import RandomForestClassifier
        from sklearn.linear_model import LogisticRegression
        
        # Train just 2 quick models
        models = {
            "RandomForest": RandomForestClassifier(n_estimators=50, max_depth=8, random_state=42),
            "LogisticRegression": LogisticRegression(max_iter=1000, random_state=42)
        }
        
        results = []
        for name, model in models.items():
            print(f"  Training {name}...", end=" ")
            model.fit(X_train, y_train)
            accuracy = model.score(X_test, y_test)
            print(f"Accuracy: {accuracy:.4f}")
            results.append((name, accuracy))
        
        # Step 4: Display Results
        print("\n[4/4] Results:")
        print("-" * 80)
        for name, accuracy in results:
            print(f"  {name}: {accuracy:.1%} accuracy")
        
        print("\n" + "="*80)
        print("[OK] QUICK TEST SUCCESSFUL!")
        print("="*80)
        print("\nThe ML pipeline is working correctly.")
        print("\nNow you can:")
        print("  1. Run full training: python train.py")
        print("  2. Or quick test:    python train.py --quick")
        print("  3. Then make predictions:")
        print("     from ml.inference import predict_ensemble")
        print("     result = predict_ensemble('Fighter1', 'Fighter2')")
        print("\n" + "="*80 + "\n")
        
        return 0
        
    except Exception as e:
        print(f"\n[X] Error during test: {e}")
        import traceback
        traceback.print_exc()
        print("\n" + "="*80)
        print("[X] QUICK TEST FAILED")
        print("="*80)
        print(f"\nError: {e}")
        print("\nTroubleshooting:")
        print("1. Install dependencies: pip install -r requirements.txt")
        print("2. Check data files exist in UFC data folders")
        print("3. Verify ml/ directory has all .py files")
        print("\n" + "="*80 + "\n")
        return 1


if __name__ == "__main__":
    sys.exit(main())
