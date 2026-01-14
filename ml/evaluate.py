"""
Evaluation Module for UFC Fight Prediction Models
Generates comprehensive evaluation reports and metrics
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from sklearn.metrics import (
    roc_curve,
    auc,
    confusion_matrix,
    precision_recall_curve,
    average_precision_score,
)
import joblib
from pathlib import Path
import json


class UFCModelEvaluator:
    """
    Comprehensive evaluation of trained UFC prediction models.
    Generates metrics, visualizations, and reports.
    """

    def __init__(self, models_path: str):
        """
        Initialize evaluator.

        Args:
            models_path: Path to saved models
        """
        self.models_path = models_path
        self.results_df = None
        self.model_results = None

    def load_results(self):
        """Load model results CSV."""
        results_path = f"{self.models_path}/model_results.csv"
        if Path(results_path).exists():
            self.results_df = pd.read_csv(results_path)
            return self.results_df
        return None

    def generate_summary_report(self):
        """Generate summary report of model performance."""
        self.load_results()

        if self.results_df is None:
            print("No results file found")
            return

        print("\n" + "=" * 80)
        print("UFC FIGHT OUTCOME PREDICTION - MODEL EVALUATION REPORT")
        print("=" * 80)

        print("\nMODEL PERFORMANCE SUMMARY (Ranked by ROC-AUC)")
        print("-" * 80)
        print(self.results_df.to_string(index=False))
        print("-" * 80)

        # Best model
        best_model = self.results_df.iloc[0]
        print(f"\n🏆 BEST MODEL: {best_model['Model']}")
        print(f"   ROC-AUC Score: {best_model['ROC-AUC']:.4f}")
        print(f"   Accuracy: {best_model['Accuracy']:.4f}")
        print(f"   Log Loss: {best_model['Log Loss']:.4f}")

        # Average performance
        print(f"\nAVERAGE PERFORMANCE (All Models)")
        print(f"   Mean ROC-AUC: {self.results_df['ROC-AUC'].mean():.4f}")
        print(f"   Mean Accuracy: {self.results_df['Accuracy'].mean():.4f}")
        print(f"   Mean Log Loss: {self.results_df['Log Loss'].mean():.4f}")

        # Cross-validation summary
        print(f"\nCROSS-VALIDATION SUMMARY")
        print(f"   Best CV Score: {self.results_df['CV Mean'].max():.4f}")
        print(f"   Mean CV Score: {self.results_df['CV Mean'].mean():.4f}")

        print("\n" + "=" * 80)

    def feature_importance_analysis(self, X_train, y_train):
        """
        Analyze feature importance from tree-based models.

        Args:
            X_train: Training features
            y_train: Training labels
        """
        print("\n" + "=" * 80)
        print("FEATURE IMPORTANCE ANALYSIS")
        print("=" * 80)

        # Load models
        models = {}
        for model_file in Path(self.models_path).glob("*_model.pkl"):
            model_name = model_file.stem.replace("_model", "")
            models[model_name] = joblib.load(model_file)

        # Extract feature importance from tree-based models
        for model_name in ["LightGBM", "XGBoost", "RandomForest"]:
            if model_name in models:
                model = models[model_name]

                if hasattr(model, "feature_importances_"):
                    importances = model.feature_importances_
                    feature_importance_df = pd.DataFrame(
                        {
                            "feature": X_train.columns,
                            "importance": importances,
                        }
                    ).sort_values("importance", ascending=False)

                    print(f"\n{model_name} - Top 15 Features:")
                    print(
                        feature_importance_df.head(15)[["feature", "importance"]].to_string(
                            index=False
                        )
                    )

    def save_evaluation_report(self):
        """Save evaluation report to file."""
        report_path = f"{self.models_path}/evaluation_report.txt"

        self.load_results()

        with open(report_path, "w") as f:
            f.write("=" * 80 + "\n")
            f.write("UFC FIGHT OUTCOME PREDICTION - MODEL EVALUATION REPORT\n")
            f.write("=" * 80 + "\n\n")

            if self.results_df is not None:
                f.write("MODEL PERFORMANCE SUMMARY (Ranked by ROC-AUC)\n")
                f.write("-" * 80 + "\n")
                f.write(self.results_df.to_string(index=False))
                f.write("\n" + "-" * 80 + "\n")

                # Best model
                best_model = self.results_df.iloc[0]
                f.write(f"\nBEST MODEL: {best_model['Model']}\n")
                f.write(f"   ROC-AUC Score: {best_model['ROC-AUC']:.4f}\n")
                f.write(f"   Accuracy: {best_model['Accuracy']:.4f}\n")
                f.write(f"   Log Loss: {best_model['Log Loss']:.4f}\n")

            f.write("\n" + "=" * 80 + "\n")

        print(f"\n[+] Evaluation report saved to {report_path}")


def evaluate_models(base_path: str):
    """
    Run complete model evaluation.

    Args:
        base_path: Base project path
    """
    models_path = f"{base_path}/saved_models"

    evaluator = UFCModelEvaluator(models_path)
    evaluator.generate_summary_report()
    evaluator.save_evaluation_report()


if __name__ == "__main__":
    base_path = str(Path(__file__).parent.parent)
    evaluate_models(base_path)
