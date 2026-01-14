#!/usr/bin/env python
"""
Optimized training script for UFC fight prediction models
Trains smaller dataset initially to verify pipeline works
"""

import sys
import os
from pathlib import Path
import argparse

# Add ml directory to path
ml_dir = Path(__file__).parent / "ml"
sys.path.insert(0, str(ml_dir))

from data_preparation import UFCDataPreparation
from feature_engineering import UFCFeatureEngineer
from train import UFCModelEnsemble
from evaluate import UFCModelEvaluator


def main():
    """Execute training pipeline with optional sample mode."""
    parser = argparse.ArgumentParser(description="Train UFC fight prediction models")
    parser.add_argument("--sample", type=float, default=1.0,
                       help="Fraction of data to use (0.0-1.0, default=1.0 for full dataset)")
    parser.add_argument("--quick", action="store_true",
                       help="Quick test mode with 10 percent data and fewer estimators")
    
    args = parser.parse_args()
    
    base_path = str(Path(__file__).parent)
    
    print("\n" + "=" * 80)
    print("STRIKESENSE: UFC FIGHT OUTCOME PREDICTION - TRAINING")
    print("=" * 80)
    
    # Step 1: Data Preparation
    print("\n[1/4] DATA PREPARATION")
    print("-" * 80)
    
    prep = UFCDataPreparation(base_path)
    data, feature_cols = prep.prepare()
    
    # Sample data if requested
    if args.sample < 1.0 or args.quick:
        sample_fraction = args.sample if args.sample < 1.0 else 0.1
        print(f"\n>> Using {sample_fraction:.0%} of data for testing")
        data = data.sample(frac=sample_fraction, random_state=42)
        print(f"Sampled dataset size: {data.shape}")
    
    # Step 2: Feature Engineering
    print("\n[2/4] FEATURE ENGINEERING")
    print("-" * 80)
    
    preprocessing_path = f"{base_path}/saved_preprocessing"
    engineer = UFCFeatureEngineer(preprocessing_path)
    X_train, X_test, y_train, y_test, feature_names = engineer.process(
        data, feature_cols, fit=True
    )
    
    # Step 3: Model Training
    print("\n[3/4] MODEL TRAINING & ENSEMBLE")
    print("-" * 80)
    
    models_path = f"{base_path}/saved_models"
    ensemble = UFCModelEnsemble(models_path)
    ensemble.train_and_save(X_train, y_train, X_test, y_test, top_n=5)
    
    # Step 4: Evaluation
    print("\n[4/4] MODEL EVALUATION")
    print("-" * 80)
    
    evaluator = UFCModelEvaluator(models_path)
    evaluator.generate_summary_report()
    evaluator.save_evaluation_report()
    
    print("\n" + "=" * 80)
    print("COMPLETE: Training finished successfully!")
    print("=" * 80)
    print(f"\nModels saved to:        {models_path}")
    print(f"Preprocessing saved to: {preprocessing_path}")
    print(f"Results saved to:       {models_path}/model_results.csv")
    
    print("\n" + "-" * 80)
    print("NEXT STEPS:")
    print("-" * 80)
    print("\n1. Make predictions:")
    print("   python -c \"from ml.inference import predict_ensemble\"")
    print("   python -c \"result = predict_ensemble('Fighter1', 'Fighter2')\"")
    print("\n2. Start API server:")
    print("   uvicorn api:app --reload")
    print("\n3. View prediction history:")
    print("   cat data/predictions.json")
    print("\n" + "=" * 80 + "\n")


if __name__ == "__main__":
    main()
