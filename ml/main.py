"""
Main Training Script for UFC Fight Outcome Prediction
Orchestrates complete ML pipeline: data prep -> feature engineering -> training -> evaluation
"""

import sys
from pathlib import Path

# Add ml directory to path
ml_dir = Path(__file__).parent
sys.path.insert(0, str(ml_dir))

from data_preparation import UFCDataPreparation
from feature_engineering import UFCFeatureEngineer
from train import UFCModelEnsemble
from evaluate import UFCModelEvaluator


def main():
    """Execute complete training pipeline."""
    base_path = str(Path(__file__).parent.parent)

    print("\n" + "=" * 70)
    print("STRIKESENSE: UFC FIGHT OUTCOME PREDICTION")
    print("=" * 70)

    # Step 1: Data Preparation
    print("\n[1/4] DATA PREPARATION")
    print("-" * 70)

    prep = UFCDataPreparation(base_path)
    data, feature_cols = prep.prepare()

    # Step 2: Feature Engineering
    print("\n[2/4] FEATURE ENGINEERING")
    print("-" * 70)

    preprocessing_path = f"{base_path}/saved_preprocessing"
    engineer = UFCFeatureEngineer(preprocessing_path)
    X_train, X_test, y_train, y_test, feature_names = engineer.process(
        data, feature_cols, fit=True
    )

    # Step 3: Model Training
    print("\n[3/4] MODEL TRAINING & ENSEMBLE")
    print("-" * 70)

    models_path = f"{base_path}/saved_models"
    ensemble = UFCModelEnsemble(models_path)
    ensemble.train_and_save(X_train, y_train, X_test, y_test, top_n=5)

    # Step 4: Evaluation
    print("\n[4/4] MODEL EVALUATION")
    print("-" * 70)

    evaluator = UFCModelEvaluator(models_path)
    evaluator.generate_summary_report()
    evaluator.save_evaluation_report()

    print("\n" + "=" * 70)
    print("[+] TRAINING COMPLETE!")
    print("=" * 70)
    print(f"\nModels saved to: {models_path}")
    print(f"Preprocessing saved to: {preprocessing_path}")
    print("\nTo make predictions, use:")
    print("  from ml.inference import predict_ensemble")
    print('  result = predict_ensemble("Fighter1", "Fighter2")')
    print("=" * 70 + "\n")


if __name__ == "__main__":
    main()
