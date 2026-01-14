"""
Feature Engineering Module for UFC Fight Prediction
Handles encoding, scaling, and advanced feature creation
"""

import pandas as pd
import numpy as np
from sklearn.preprocessing import StandardScaler, LabelEncoder
from sklearn.model_selection import train_test_split
import joblib
from pathlib import Path


class UFCFeatureEngineer:
    """
    Handles feature engineering for UFC fight prediction.
    Includes encoding categorical features, scaling, and advanced feature creation.
    All preprocessing objects are saved for consistent inference.
    """

    def __init__(self, preprocessing_path: str):
        """
        Initialize feature engineer with path to save preprocessing objects.

        Args:
            preprocessing_path: Directory to save scalers and encoders
        """
        self.preprocessing_path = preprocessing_path
        Path(preprocessing_path).mkdir(parents=True, exist_ok=True)

        self.scaler = StandardScaler()
        self.encoders = {}
        self.feature_names = None
        self.categorical_features = []
        self.numeric_features = []

    def identify_feature_types(self, df: pd.DataFrame, exclude_cols: set):
        """
        Identify and separate categorical and numeric features.

        Args:
            df: Input DataFrame
            exclude_cols: Columns to exclude from feature processing

        Returns:
            Tuple of (categorical_features, numeric_features)
        """
        categorical = []
        numeric = []

        for col in df.columns:
            if col in exclude_cols:
                continue

            if df[col].dtype in ["object", "category"]:
                categorical.append(col)
            else:
                numeric.append(col)

        self.categorical_features = categorical
        self.numeric_features = numeric

        return categorical, numeric

    def encode_categorical_features(self, df: pd.DataFrame, fit: bool = True):
        """
        Encode categorical features using LabelEncoder.
        Each categorical feature gets its own encoder for flexibility.

        Args:
            df: DataFrame with categorical features
            fit: If True, fit encoders; if False, use existing encoders

        Returns:
            DataFrame with encoded features
        """
        df = df.copy()

        for col in self.categorical_features:
            if col not in df.columns:
                continue

            if fit:
                if col not in self.encoders:
                    self.encoders[col] = LabelEncoder()
                    df[col] = df[col].astype(str).fillna("unknown")
                    self.encoders[col].fit(df[col])
                    joblib.dump(
                        self.encoders[col],
                        f"{self.preprocessing_path}/{col}_encoder.pkl",
                    )

            df[col] = df[col].astype(str).fillna("unknown")
            df[col] = self.encoders[col].transform(df[col])

        return df

    def scale_numeric_features(self, df: pd.DataFrame, fit: bool = True):
        """
        Scale numeric features using StandardScaler.
        Scaler is saved for consistent inference.

        Args:
            df: DataFrame with numeric features
            fit: If True, fit scaler; if False, use existing scaler

        Returns:
            DataFrame with scaled features
        """
        if not self.numeric_features:
            return df

        df = df.copy()
        numeric_cols = [col for col in self.numeric_features if col in df.columns]

        if fit:
            df[numeric_cols] = self.scaler.fit_transform(df[numeric_cols])
            joblib.dump(self.scaler, f"{self.preprocessing_path}/scaler.pkl")
        else:
            df[numeric_cols] = self.scaler.transform(df[numeric_cols])

        return df

    def engineer_features(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Create advanced features from existing ones.
        Captures non-linear relationships and feature interactions.

        Args:
            df: Input DataFrame

        Returns:
            DataFrame with engineered features
        """
        df = df.copy()

        # Create interaction features for key stats
        # These capture how fighters' styles match up

        # Striking interaction: accuracy vs defense
        if "significant_striking_accuracy_diff" in df.columns:
            if "significant_strike_defence_diff" in df.columns:
                df["striking_interaction"] = (
                    df["significant_striking_accuracy_diff"]
                    * df["significant_strike_defence_diff"]
                )

        # Takedown exchange: landing vs defense
        if "takedown_accuracy_diff" in df.columns:
            if "takedown_defense_diff" in df.columns:
                df["takedown_exchange"] = (
                    df["takedown_accuracy_diff"] * df["takedown_defense_diff"]
                )

        # Experience vs skill interaction
        if "total_fights_diff" in df.columns:
            if "win_rate_diff" in df.columns:
                df["experience_skill_interaction"] = (
                    df["total_fights_diff"] * df["win_rate_diff"]
                )

        return df

    def process(
        self,
        data: pd.DataFrame,
        feature_cols: list,
        test_size: float = 0.2,
        random_state: int = 42,
        fit: bool = True,
    ):
        """
        Complete feature engineering pipeline.
        Encodes categoricals, scales numerics, engineers features, and splits data.

        Args:
            data: Input DataFrame with features and target
            feature_cols: List of feature column names
            test_size: Fraction of data for test set
            random_state: Random seed for reproducibility
            fit: Whether to fit scalers and encoders

        Returns:
            Tuple of (X_train, X_test, y_train, y_test, feature_names)
        """
        print("=" * 60)
        print("STARTING FEATURE ENGINEERING")
        print("=" * 60)

        # Identify feature types
        exclude_cols = {"target", "Fighter1", "Fighter2", "Date"}
        categorical, numeric = self.identify_feature_types(data, exclude_cols)

        print(f"\nCategorical features ({len(categorical)}): {categorical}")
        print(f"Numeric features ({len(numeric)}): {numeric}")

        # Extract features and target
        X = data[feature_cols].copy()
        y = data["target"].copy()

        # Encode categorical features
        if categorical:
            print(f"\nEncoding {len(categorical)} categorical features...")
            X = self.encode_categorical_features(X, fit=fit)

        # Engineer advanced features
        print("Engineering advanced features...")
        X = self.engineer_features(X)

        # Update feature list and numeric features after feature engineering
        self.feature_names = X.columns.tolist()
        # Re-identify numeric features after engineering (now includes interactions)
        self.numeric_features = [col for col in self.feature_names if X[col].dtype in ["float64", "int64"]]

        # Scale numeric features
        print("Scaling numeric features...")
        X = self.scale_numeric_features(X, fit=fit)

        # Train-test split
        print(f"\nSplitting data: 80% train, 20% test...")
        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=test_size, random_state=random_state, stratify=y
        )

        print(f"Training set size: {X_train.shape}")
        print(f"Test set size: {X_test.shape}")
        print(f"Total features: {X_train.shape[1]}")

        # Save feature names for inference
        joblib.dump(self.feature_names, f"{self.preprocessing_path}/feature_names.pkl")

        print("\nFeature engineering complete!")
        print("=" * 60)

        return X_train, X_test, y_train, y_test, self.feature_names

    def load_preprocessing(self):
        """Load previously saved preprocessing objects (scaler, encoders)."""
        print("Loading saved preprocessing objects...")

        scaler_path = f"{self.preprocessing_path}/scaler.pkl"
        if Path(scaler_path).exists():
            self.scaler = joblib.load(scaler_path)

        # Load all encoders
        encoder_files = Path(self.preprocessing_path).glob("*_encoder.pkl")
        for encoder_file in encoder_files:
            col_name = encoder_file.stem.replace("_encoder", "")
            self.encoders[col_name] = joblib.load(encoder_file)

        feature_names_path = f"{self.preprocessing_path}/feature_names.pkl"
        if Path(feature_names_path).exists():
            self.feature_names = joblib.load(feature_names_path)

    def transform(self, df: pd.DataFrame, feature_cols: list) -> pd.DataFrame:
        """
        Transform new data using saved preprocessing objects.
        Used for inference on new fighter matchups.

        Args:
            df: Input DataFrame
            feature_cols: Feature columns

        Returns:
            Transformed DataFrame ready for model prediction
        """
        # Load preprocessing if not already loaded
        if self.scaler is None or not self.encoders:
            self.load_preprocessing()

        # Extract and prepare features
        X = df[feature_cols].copy()

        # Encode categorical features (fit=False uses existing encoders)
        if self.categorical_features:
            X = self.encode_categorical_features(X, fit=False)

        # Engineer features
        X = self.engineer_features(X)

        # Scale numeric features
        if self.numeric_features:
            X = self.scale_numeric_features(X, fit=False)

        return X


if __name__ == "__main__":
    from data_preparation import UFCDataPreparation

    # Test feature engineering
    base_path = str(Path(__file__).parent.parent)
    prep = UFCDataPreparation(base_path)
    data, features = prep.prepare()

    prep_path = f"{base_path}/saved_preprocessing"
    engineer = UFCFeatureEngineer(prep_path)
    X_train, X_test, y_train, y_test, feature_names = engineer.process(
        data, features, fit=True
    )

    print(f"\nX_train shape: {X_train.shape}")
    print(f"X_test shape: {X_test.shape}")
    print(f"Feature names: {feature_names}")
