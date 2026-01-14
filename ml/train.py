"""
Model Training Module for UFC Fight Prediction
Trains ensemble of models and saves top performers
"""

import pandas as pd
import numpy as np
from sklearn.ensemble import RandomForestClassifier, GradientBoostingClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import cross_val_score
from sklearn.metrics import (
    accuracy_score,
    roc_auc_score,
    log_loss,
    classification_report,
    confusion_matrix,
)
import xgboost as xgb
import lightgbm as lgb
import joblib
from pathlib import Path
import warnings

warnings.filterwarnings("ignore")


class UFCModelEnsemble:
    """
    Trains and manages an ensemble of models for UFC fight outcome prediction.
    Implements multiple algorithms with consistent hyperparameters and evaluation.
    Saves top 5 models for use in inference.
    """

    def __init__(self, models_path: str):
        """
        Initialize model ensemble.

        Args:
            models_path: Directory to save trained models
        """
        self.models_path = models_path
        Path(models_path).mkdir(parents=True, exist_ok=True)

        self.models = {}
        self.results = []
        self.best_models = {}

    def build_models(self, random_state: int = 42):
        """
        Build all candidate models with deterministic parameters.
        Uses fixed random_state everywhere to ensure reproducible predictions.

        Args:
            random_state: Seed for all random components

        Returns:
            Dictionary of model instances
        """
        print("\nBuilding candidate models...")

        models = {
            "LightGBM": lgb.LGBMClassifier(
                n_estimators=200,
                max_depth=7,
                learning_rate=0.05,
                random_state=random_state,
                verbose=-1,
                subsample=0.8,
                colsample_bytree=0.8,
            ),
            "XGBoost": xgb.XGBClassifier(
                n_estimators=200,
                max_depth=6,
                learning_rate=0.05,
                random_state=random_state,
                subsample=0.8,
                colsample_bytree=0.8,
                eval_metric="logloss",
            ),
            "RandomForest": RandomForestClassifier(
                n_estimators=200,
                max_depth=15,
                random_state=random_state,
                n_jobs=-1,
            ),
            "GradientBoosting": GradientBoostingClassifier(
                n_estimators=200,
                max_depth=5,
                learning_rate=0.05,
                random_state=random_state,
            ),
            "LogisticRegression": LogisticRegression(
                max_iter=1000, random_state=random_state, solver="lbfgs"
            ),
        }

        for name, model in models.items():
            print(f"  [+] {name}")

        return models

    def train_models(self, X_train, y_train, X_test, y_test):
        """
        Train all models and evaluate on test set.
        Computes multiple metrics for comprehensive comparison.

        Args:
            X_train: Training features
            y_train: Training targets
            X_test: Test features
            y_test: Test targets

        Returns:
            DataFrame with results for all models
        """
        print("\n" + "=" * 60)
        print("TRAINING ENSEMBLE MODELS")
        print("=" * 60)

        self.models = self.build_models()
        results = []

        for model_name, model in self.models.items():
            print(f"\nTraining {model_name}...")

            # Train model
            model.fit(X_train, y_train)

            # Predictions on test set
            y_pred = model.predict(X_test)
            y_pred_proba = model.predict_proba(X_test)[:, 1]

            # Calculate metrics
            accuracy = accuracy_score(y_test, y_pred)
            roc_auc = roc_auc_score(y_test, y_pred_proba)
            loss = log_loss(y_test, y_pred_proba)

            # Cross-validation
            cv_scores = cross_val_score(
                model, X_train, y_train, cv=5, scoring="roc_auc"
            )

            result = {
                "Model": model_name,
                "Accuracy": accuracy,
                "ROC-AUC": roc_auc,
                "Log Loss": loss,
                "CV Mean": cv_scores.mean(),
                "CV Std": cv_scores.std(),
            }

            results.append(result)

            print(f"  Accuracy:  {accuracy:.4f}")
            print(f"  ROC-AUC:   {roc_auc:.4f}")
            print(f"  Log Loss:  {loss:.4f}")
            print(f"  CV Score:  {cv_scores.mean():.4f} (+/- {cv_scores.std():.4f})")

        # Create results DataFrame
        results_df = pd.DataFrame(results)
        results_df = results_df.sort_values("ROC-AUC", ascending=False)

        self.results = results_df

        print("\n" + "=" * 60)
        print("MODEL COMPARISON TABLE")
        print("=" * 60)
        print(results_df.to_string(index=False))
        print("=" * 60)

        return results_df

    def save_top_models(self, top_n: int = 5):
        """
        Save top N performing models by ROC-AUC score.
        These will be used in the ensemble for inference.

        Args:
            top_n: Number of top models to save
        """
        print(f"\nSaving top {top_n} models...")

        # Sort by ROC-AUC and get top N
        top_models = self.results.sort_values("ROC-AUC", ascending=False).head(
            top_n
        )

        for idx, row in top_models.iterrows():
            model_name = row["Model"]
            model = self.models[model_name]

            model_path = f"{self.models_path}/{model_name}_model.pkl"
            joblib.dump(model, model_path)
            self.best_models[model_name] = model

            print(f"  [+] Saved {model_name} (ROC-AUC: {row['ROC-AUC']:.4f})")

        # Save results table
        results_path = f"{self.models_path}/model_results.csv"
        self.results.to_csv(results_path, index=False)
        print(f"\n[+] Results saved to {results_path}")

    def get_model_predictions(self, X_test, model_name: str):
        """
        Get predictions from a specific model.

        Args:
            X_test: Test features
            model_name: Name of the model

        Returns:
            Probability predictions
        """
        if model_name not in self.models:
            raise ValueError(f"Model {model_name} not found")

        return self.models[model_name].predict_proba(X_test)[:, 1]

    def ensemble_predict(self, X_test, top_n: int = 5):
        """
        Make ensemble predictions by averaging top N models.
        Ensures consistent deterministic predictions.

        Args:
            X_test: Test features
            top_n: Number of top models to use

        Returns:
            Average probabilities from ensemble
        """
        top_models = self.results.sort_values("ROC-AUC", ascending=False).head(top_n)

        ensemble_proba = np.zeros(len(X_test))

        for idx, row in top_models.iterrows():
            model_name = row["Model"]
            proba = self.get_model_predictions(X_test, model_name)
            ensemble_proba += proba

        ensemble_proba /= top_n

        return ensemble_proba

    def evaluate_ensemble(self, X_test, y_test, top_n: int = 5):
        """
        Evaluate ensemble performance on test set.

        Args:
            X_test: Test features
            y_test: Test targets
            top_n: Number of top models to use

        Returns:
            Dictionary with ensemble metrics
        """
        print(f"\n" + "=" * 60)
        print(f"ENSEMBLE EVALUATION (Top {top_n} Models)")
        print("=" * 60)

        ensemble_proba = self.ensemble_predict(X_test, top_n=top_n)
        ensemble_pred = (ensemble_proba > 0.5).astype(int)

        accuracy = accuracy_score(y_test, ensemble_pred)
        roc_auc = roc_auc_score(y_test, ensemble_proba)
        loss = log_loss(y_test, ensemble_proba)

        metrics = {
            "Accuracy": accuracy,
            "ROC-AUC": roc_auc,
            "Log Loss": loss,
        }

        print(f"\nAccuracy:  {accuracy:.4f}")
        print(f"ROC-AUC:   {roc_auc:.4f}")
        print(f"Log Loss:  {loss:.4f}")

        print("\nConfusion Matrix:")
        print(confusion_matrix(y_test, ensemble_pred))

        print("\nClassification Report:")
        print(
            classification_report(
                y_test, ensemble_pred, target_names=["Fighter2 Wins", "Fighter1 Wins"]
            )
        )

        print("=" * 60)

        return metrics

    def train_and_save(self, X_train, y_train, X_test, y_test, top_n: int = 5):
        """
        Complete training pipeline: train all models, evaluate, save top N.

        Args:
            X_train: Training features
            y_train: Training targets
            X_test: Test features
            y_test: Test targets
            top_n: Number of top models to save
        """
        # Train all models
        self.train_models(X_train, y_train, X_test, y_test)

        # Save top models
        self.save_top_models(top_n=top_n)

        # Evaluate ensemble
        self.evaluate_ensemble(X_test, y_test, top_n=top_n)


if __name__ == "__main__":
    from data_preparation import UFCDataPreparation
    from feature_engineering import UFCFeatureEngineer

    base_path = str(Path(__file__).parent.parent)

    # Prepare data
    prep = UFCDataPreparation(base_path)
    data, features = prep.prepare()

    # Engineer features
    prep_path = f"{base_path}/saved_preprocessing"
    engineer = UFCFeatureEngineer(prep_path)
    X_train, X_test, y_train, y_test, feature_names = engineer.process(
        data, features, fit=True
    )

    # Train models
    models_path = f"{base_path}/saved_models"
    ensemble = UFCModelEnsemble(models_path)
    ensemble.train_and_save(X_train, y_train, X_test, y_test, top_n=5)
