"""
Inference Module for UFC Fight Prediction
Creates predictions for new fighter matchups using trained ensemble
"""

import pandas as pd
import numpy as np
import joblib
from pathlib import Path
from datetime import datetime
import json


class UFCPredictor:
    """
    Makes predictions for UFC fight outcomes using trained ensemble.
    Loads saved models, preprocessing objects, and fighter statistics.
    Ensures deterministic predictions for same fighter pair.
    """

    def __init__(
        self,
        models_path: str,
        preprocessing_path: str,
        fighters_path: str,
        top_n: int = 5,
    ):
        """
        Initialize predictor with paths to models and preprocessing.

        Args:
            models_path: Path to saved models directory
            preprocessing_path: Path to saved preprocessing objects
            fighters_path: Path to fighter statistics CSV
            top_n: Number of top models to use in ensemble
        """
        self.models_path = models_path
        self.preprocessing_path = preprocessing_path
        self.fighters_path = fighters_path
        self.top_n = top_n

        # Load components
        self.models = self._load_models()
        self.feature_names = self._load_feature_names()
        self.scaler = self._load_scaler()
        self.encoders = self._load_encoders()
        self.fighters_df = self._load_fighters()
        self.model_results = self._load_model_results()

    def _load_models(self):
        """Load all saved models."""
        print("Loading trained models...")
        models = {}

        model_files = list(Path(self.models_path).glob("*_model.pkl"))

        for model_file in model_files:
            model_name = model_file.stem.replace("_model", "")
            models[model_name] = joblib.load(model_file)
            print(f"  [+] Loaded {model_name}")

        if not models:
            raise FileNotFoundError(f"No models found in {self.models_path}")

        return models

    def _load_feature_names(self):
        """Load feature names used in training."""
        feature_names_path = f"{self.preprocessing_path}/feature_names.pkl"
        if not Path(feature_names_path).exists():
            raise FileNotFoundError(f"Feature names not found at {feature_names_path}")

        return joblib.load(feature_names_path)

    def _load_scaler(self):
        """Load fitted scaler."""
        scaler_path = f"{self.preprocessing_path}/scaler.pkl"
        if Path(scaler_path).exists():
            return joblib.load(scaler_path)
        return None

    def _load_encoders(self):
        """Load all categorical encoders."""
        encoders = {}

        encoder_files = Path(self.preprocessing_path).glob("*_encoder.pkl")
        for encoder_file in encoder_files:
            col_name = encoder_file.stem.replace("_encoder", "")
            encoders[col_name] = joblib.load(encoder_file)

        return encoders

    def _load_fighters(self):
        """Load fighter statistics dataset."""
        fighters_df = pd.read_csv(self.fighters_path)

        # Normalize names
        if "name" in fighters_df.columns:
            fighters_df["fighter_name"] = (
                fighters_df["name"]
                .str.strip()
                .str.title()
                .str.replace(r"\s+", " ", regex=True)
            )
        else:
            # Find name column
            name_cols = [col for col in fighters_df.columns if "name" in col.lower()]
            if name_cols:
                fighters_df["fighter_name"] = (
                    fighters_df[name_cols[0]]
                    .str.strip()
                    .str.title()
                    .str.replace(r"\s+", " ", regex=True)
                )

        return fighters_df

    def _load_model_results(self):
        """Load model performance results."""
        results_path = f"{self.models_path}/model_results.csv"
        if Path(results_path).exists():
            return pd.read_csv(results_path)
        return None

    def _normalize_name(self, name: str) -> str:
        """Normalize fighter name for matching."""
        return name.strip().title().replace(r"\s+", " ")

    def _get_fighter_stats(self, fighter_name: str) -> dict:
        """
        Get career statistics for a fighter.
        Searches fighter database for matching name.

        Args:
            fighter_name: Name of fighter to look up

        Returns:
            Dictionary of fighter statistics
        """
        normalized_name = self._normalize_name(fighter_name)

        # Exact match
        match = self.fighters_df[
            self.fighters_df["fighter_name"] == normalized_name
        ]

        # Partial match if exact fails
        if match.empty:
            match = self.fighters_df[
                self.fighters_df["fighter_name"].str.contains(
                    normalized_name.split()[-1], case=False, na=False
                )
            ]

        if match.empty:
            raise ValueError(f"Fighter '{fighter_name}' not found in database")

        fighter = match.iloc[0].to_dict()
        return fighter

    def _build_feature_vector(self, fighter1_name: str, fighter2_name: str):
        """
        Build feature vector for a matchup using pre-fight statistics.
        Creates difference features between fighters.

        Args:
            fighter1_name: First fighter
            fighter2_name: Second fighter

        Returns:
            DataFrame with feature vector ready for prediction
        """
        # Get fighter stats
        f1_stats = self._get_fighter_stats(fighter1_name)
        f2_stats = self._get_fighter_stats(fighter2_name)

        print(f"\nFighter 1: {fighter1_name}")
        print(f"  Record: {f1_stats.get('wins', 0)}-{f1_stats.get('losses', 0)}")

        print(f"Fighter 2: {fighter2_name}")
        print(f"  Record: {f2_stats.get('wins', 0)}-{f2_stats.get('losses', 0)}")

        # Define feature mapping
        feature_mapping = {
            "wins_diff": ("wins", "wins"),
            "losses_diff": ("losses", "losses"),
            "draws_diff": ("draws", "draws"),
            "height_cm_diff": ("height_cm", "height_cm"),
            "weight_in_kg_diff": ("weight_in_kg", "weight_in_kg"),
            "reach_in_cm_diff": ("reach_in_cm", "reach_in_cm"),
            "significant_strikes_landed_per_minute_diff": (
                "significant_strikes_landed_per_minute",
                "significant_strikes_landed_per_minute",
            ),
            "significant_striking_accuracy_diff": (
                "significant_striking_accuracy",
                "significant_striking_accuracy",
            ),
            "significant_strikes_absorbed_per_minute_diff": (
                "significant_strikes_absorbed_per_minute",
                "significant_strikes_absorbed_per_minute",
            ),
            "significant_strike_defence_diff": (
                "significant_strike_defence",
                "significant_strike_defence",
            ),
            "average_takedowns_landed_per_15_minutes_diff": (
                "average_takedowns_landed_per_15_minutes",
                "average_takedowns_landed_per_15_minutes",
            ),
            "takedown_accuracy_diff": ("takedown_accuracy", "takedown_accuracy"),
            "takedown_defense_diff": ("takedown_defense", "takedown_defense"),
            "average_submissions_attempted_per_15_minutes_diff": (
                "average_submissions_attempted_per_15_minutes",
                "average_submissions_attempted_per_15_minutes",
            ),
        }

        # Build feature vector
        features = {}

        for feature_name, (f1_key, f2_key) in feature_mapping.items():
            f1_val = float(f1_stats.get(f1_key, 0) or 0)
            f2_val = float(f2_stats.get(f2_key, 0) or 0)
            features[feature_name] = f1_val - f2_val

        # Add experience features
        f1_total_fights = float(f1_stats.get("wins", 0) or 0) + float(
            f1_stats.get("losses", 0) or 0
        )
        f2_total_fights = float(f2_stats.get("wins", 0) or 0) + float(
            f2_stats.get("losses", 0) or 0
        )

        features["total_fights_diff"] = f1_total_fights - f2_total_fights

        # Win rates
        f1_win_rate = f1_total_fights / (f1_total_fights + 1e-6)
        f2_win_rate = f2_total_fights / (f2_total_fights + 1e-6)
        features["win_rate_diff"] = f1_win_rate - f2_win_rate

        # Create DataFrame
        features_df = pd.DataFrame([features])

        # Engineer advanced interaction features (MUST match training pipeline)
        # Striking interaction: accuracy vs defense
        if "significant_striking_accuracy_diff" in features_df.columns and "significant_strike_defence_diff" in features_df.columns:
            features_df["striking_interaction"] = (
                features_df["significant_striking_accuracy_diff"]
                * features_df["significant_strike_defence_diff"]
            )

        # Takedown exchange: landing vs defense
        if "takedown_accuracy_diff" in features_df.columns and "takedown_defense_diff" in features_df.columns:
            features_df["takedown_exchange"] = (
                features_df["takedown_accuracy_diff"] * features_df["takedown_defense_diff"]
            )

        # Experience vs skill interaction
        if "total_fights_diff" in features_df.columns and "win_rate_diff" in features_df.columns:
            features_df["experience_skill_interaction"] = (
                features_df["total_fights_diff"] * features_df["win_rate_diff"]
            )

        # Add missing features with 0 if not present
        for fname in self.feature_names:
            if fname not in features_df.columns:
                features_df[fname] = 0

        # Select only features used in training (in correct order)
        features_df = features_df[self.feature_names]

        return features_df

    def predict_ensemble(self, fighter1_name: str, fighter2_name: str) -> dict:
        """
        Predict outcome of fight between two fighters.
        Uses ensemble of top 5 models with deterministic predictions.

        Args:
            fighter1_name: First fighter
            fighter2_name: Second fighter

        Returns:
            Dictionary with prediction results
            {
                'winner': fighter_name,
                'confidence': float (0-1),
                'model_votes': {model_name: probability},
                'fighter1_prob': float,
                'fighter2_prob': float,
                'timestamp': datetime_str
            }
        """
        print("\n" + "=" * 60)
        print(f"PREDICTING: {fighter1_name} vs {fighter2_name}")
        print("=" * 60)

        try:
            # Build feature vector
            features = self._build_feature_vector(fighter1_name, fighter2_name)
            
            # Fill any remaining NaN values with 0 (handle missing fighter data)
            features = features.fillna(0)
            features = features.replace([np.inf, -np.inf], 0)

            # Scale features if scaler exists
            if self.scaler is not None:
                # Get the feature names the scaler was fitted on (in order)
                if hasattr(self.scaler, 'feature_names_in_'):
                    scaler_features = list(self.scaler.feature_names_in_)
                    # Ensure all features are present and in correct order
                    features_to_scale = features[scaler_features]
                    # Transform and put back
                    features[scaler_features] = self.scaler.transform(features_to_scale)
                else:
                    # Fallback for older scalers without feature_names_in_
                    numeric_cols = [
                        col
                        for col in features.columns
                        if features[col].dtype in ["float64", "int64"]
                    ]
                    if numeric_cols:
                        features[numeric_cols] = self.scaler.transform(features[numeric_cols])

            # Get predictions from all available models
            model_votes = {}
            probabilities = []

            # Sort models by performance from results
            if self.model_results is not None:
                sorted_models = self.model_results["Model"].head(self.top_n).tolist()
            else:
                sorted_models = list(self.models.keys())[: self.top_n]

            for model_name in sorted_models:
                if model_name in self.models:
                    model = self.models[model_name]
                    proba = model.predict_proba(features)[0, 1]
                    model_votes[model_name] = float(proba)
                    probabilities.append(proba)

            # Ensemble prediction (average)
            fighter1_prob = np.mean(probabilities)
            fighter2_prob = 1 - fighter1_prob

            # Determine winner
            winner = (
                fighter1_name if fighter1_prob > 0.5 else fighter2_name
            )
            confidence = max(fighter1_prob, fighter2_prob)

            result = {
                "winner": winner,
                "confidence": float(confidence),
                "fighter1_prob": float(fighter1_prob),
                "fighter2_prob": float(fighter2_prob),
                "model_votes": model_votes,
                "timestamp": datetime.now().isoformat(),
            }

            # Print results
            print(f"\n{'-' * 60}")
            print(f"PREDICTION RESULT")
            print(f"{'-' * 60}")
            print(f"Winner: {result['winner']}")
            print(f"Confidence: {result['confidence']:.2%}")
            print(f"\nFighter Probabilities:")
            print(f"  {fighter1_name}: {result['fighter1_prob']:.2%}")
            print(f"  {fighter2_name}: {result['fighter2_prob']:.2%}")
            print(f"\nIndividual Model Votes:")
            for model_name, prob in sorted(
                result["model_votes"].items(), key=lambda x: x[1], reverse=True
            ):
                print(f"  {model_name}: {prob:.2%}")
            print(f"{'-' * 60}\n")

            return result

        except ValueError as e:
            print(f"\n[X] Error: {e}")
            raise

    def save_prediction(
        self, prediction: dict, history_file: str = "data/predictions.json"
    ):
        """
        Save prediction to history file.
        Maintains log of all predictions with timestamp.

        Args:
            prediction: Prediction result dictionary
            history_file: Path to save predictions history
        """
        history_path = Path(history_file)
        history_path.parent.mkdir(parents=True, exist_ok=True)

        # Load existing predictions
        if history_path.exists():
            with open(history_path, "r") as f:
                history = json.load(f)
        else:
            history = []

        # Add new prediction
        history.append(prediction)

        # Save updated history
        with open(history_path, "w") as f:
            json.dump(history, f, indent=2)

        print(f"[+] Prediction saved to {history_file}")


def predict_ensemble(
    fighter1_name: str,
    fighter2_name: str,
    base_path: str = None,
) -> dict:
    """
    Convenience function to make predictions.
    Can be called from API or frontend.

    Args:
        fighter1_name: First fighter
        fighter2_name: Second fighter
        base_path: Base project path (auto-detected if None)

    Returns:
        Prediction result dictionary
    """
    if base_path is None:
        base_path = str(Path(__file__).parent.parent)

    models_path = f"{base_path}/saved_models"
    preprocessing_path = f"{base_path}/saved_preprocessing"

    # Find fighters CSV
    fighters_files = list(Path(base_path).glob("**/ufc-fighters-statistics.csv"))
    if not fighters_files:
        raise FileNotFoundError("Could not find fighter statistics CSV")

    fighters_path = str(fighters_files[0])

    # Create predictor and make prediction
    predictor = UFCPredictor(
        models_path, preprocessing_path, fighters_path, top_n=5
    )

    prediction = predictor.predict_ensemble(fighter1_name, fighter2_name)

    # Save to history
    history_file = f"{base_path}/data/predictions.json"
    predictor.save_prediction(prediction, history_file)

    return prediction


if __name__ == "__main__":
    # Test predictions
    base_path = str(Path(__file__).parent.parent)

    # Example predictions (use actual fighters from dataset)
    test_pairs = [
        ("Brandon Moreno", "Amir Albazi"),
        ("Erin Blanchfield", "Rose Namajunas"),
    ]

    predictor = UFCPredictor(
        f"{base_path}/saved_models",
        f"{base_path}/saved_preprocessing",
        f"{base_path}/UFC Fighters' Statistics Dataset/ufc-fighters-statistics.csv",
    )

    for f1, f2 in test_pairs:
        try:
            result = predictor.predict_ensemble(f1, f2)
            predictor.save_prediction(result)
        except Exception as e:
            print(f"Error predicting {f1} vs {f2}: {e}")
