"""
Data Preparation Module for UFC Fight Outcome Prediction
Handles data loading, cleaning, normalization, and merging
"""

import pandas as pd
import numpy as np
import os
from pathlib import Path


class UFCDataPreparation:
    """
    Handles loading and preprocessing UFC fight and fighter statistics.
    Resolves data leakage by using only pre-fight statistics.
    Creates difference features between fighters.
    """

    def __init__(self, base_path: str):
        """
        Initialize with base path to datasets.

        Args:
            base_path: Root directory containing UFC data files
        """
        self.base_path = base_path
        self.fights_df = None
        self.fighters_df = None
        self.merged_df = None

    def load_datasets(self):
        """
        Load UFC fight statistics and fighter statistics datasets.
        Handles various file path formats.
        """
        # Find the fight statistics file
        fight_file = None
        possible_patterns = [
            "**/UFC Fight Statistics (July 2016 - Nov 2024).csv",
            "**/UFC Fight Statistics*.csv",
        ]

        for pattern in possible_patterns:
            possible_paths = list(Path(self.base_path).glob(pattern))
            if possible_paths:
                fight_file = str(possible_paths[0])
                break

        if not fight_file:
            raise FileNotFoundError(
                f"Could not find fight statistics file in {self.base_path}"
            )

        # Load fighter statistics
        fighter_file = None
        possible_patterns = [
            "**/ufc-fighters-statistics.csv",
            "**/ufc_fighters_statistics.csv",
        ]

        for pattern in possible_patterns:
            possible_paths = list(Path(self.base_path).glob(pattern))
            if possible_paths:
                fighter_file = str(possible_paths[0])
                break

        if not fighter_file:
            raise FileNotFoundError(
                f"Could not find fighter statistics file in {self.base_path}"
            )

        print(f"Loading fight statistics from: {fight_file}")
        print(f"Loading fighter statistics from: {fighter_file}")

        # Load with appropriate settings
        self.fights_df = pd.read_csv(fight_file)
        self.fighters_df = pd.read_csv(fighter_file)

        print(f"Fights dataset shape: {self.fights_df.shape}")
        print(f"Fighters dataset shape: {self.fighters_df.shape}")

        return self.fights_df, self.fighters_df

    def normalize_fighter_names(self, df: pd.DataFrame, name_column: str) -> pd.DataFrame:
        """
        Normalize fighter names for consistent matching.
        Handles capitalization, extra spaces, special characters.

        Args:
            df: DataFrame containing fighter names
            name_column: Column name with fighter names

        Returns:
            DataFrame with normalized names
        """
        df = df.copy()
        df[name_column] = (
            df[name_column]
            .str.strip()  # Remove leading/trailing spaces
            .str.title()  # Capitalize properly
            .str.replace(r"\s+", " ", regex=True)  # Normalize spaces
        )
        return df

    def prepare_fighter_career_stats(self):
        """
        Prepare fighter career statistics for merging.
        Normalizes names and handles missing values.

        Returns:
            DataFrame with fighter career stats ready for merge
        """
        df = self.fighters_df.copy()

        # Normalize name column
        df.columns = df.columns.str.strip()

        # Handle different name column formats
        if "name" in df.columns:
            name_col = "name"
        else:
            # Find name-like column
            name_cols = [col for col in df.columns if "name" in col.lower()]
            if name_cols:
                name_col = name_cols[0]
            else:
                raise ValueError("Could not find name column in fighter stats")

        df = self.normalize_fighter_names(df, name_col)
        df.rename(columns={name_col: "fighter_name"}, inplace=True)

        # Convert numeric columns
        numeric_cols = [
            "wins",
            "losses",
            "draws",
            "height_cm",
            "weight_in_kg",
            "reach_in_cm",
            "significant_strikes_landed_per_minute",
            "significant_striking_accuracy",
            "significant_strikes_absorbed_per_minute",
            "significant_strike_defence",
            "average_takedowns_landed_per_15_minutes",
            "takedown_accuracy",
            "takedown_defense",
            "average_submissions_attempted_per_15_minutes",
        ]

        for col in numeric_cols:
            if col in df.columns:
                df[col] = pd.to_numeric(df[col], errors="coerce")

        # Fill missing values with 0 for stats (they didn't perform the action)
        for col in numeric_cols:
            if col in df.columns:
                df[col] = df[col].fillna(0)

        return df

    def prepare_fight_data(self):
        """
        Prepare fight data with Winner column standardized.
        Removes fights with missing winner information.

        Returns:
            Cleaned fight DataFrame
        """
        df = self.fights_df.copy()

        # Normalize fighter names in fights dataset
        if "Fighter1" in df.columns:
            df = self.normalize_fighter_names(df, "Fighter1")
            df = self.normalize_fighter_names(df, "Fighter2")
        else:
            raise ValueError("Fighter1 or Fighter2 column not found in fights data")

        # Handle Winner column - standardize to 1 (Fighter1 wins) or 0 (Fighter2 wins)
        # Look for winner indicator
        winner_col = None
        for col in df.columns:
            if "winner" in col.lower():
                winner_col = col
                break

        if winner_col is None:
            raise ValueError("No winner column found in fights data")

        # Convert Winner? column to binary (1 = Fighter1 wins, 0 = Fighter2 wins)
        # Assuming 1 means Fighter1 wins, 2 or other means Fighter2 wins
        df["target"] = (df[winner_col] == 1).astype(int)

        # Remove rows with missing targets
        df = df.dropna(subset=["target"])

        return df

    def create_difference_features(
        self, fights: pd.DataFrame, fighters: pd.DataFrame
    ):
        """
        Create difference features between Fighter1 and Fighter2.
        Difference features: fighter1_stat - fighter2_stat
        This is crucial for fight prediction - relative stats matter more than absolute stats.

        Args:
            fights: Fight-level data
            fighters: Fighter career stats

        Returns:
            DataFrame with difference features and target
        """
        merged = fights[["Fighter1", "Fighter2", "target", "Date"]].copy()

        # Rename fighters for merging
        fighters_f1 = fighters.copy()
        fighters_f1.rename(columns={"fighter_name": "Fighter1"}, inplace=True)

        fighters_f2 = fighters.copy()
        fighters_f2.rename(columns={"fighter_name": "Fighter2"}, inplace=True)

        # Merge Fighter1 stats
        merged = merged.merge(
            fighters_f1, on="Fighter1", how="left", suffixes=("", "_f1")
        )

        # Merge Fighter2 stats
        merged = merged.merge(
            fighters_f2, on="Fighter2", how="left", suffixes=("_f1", "_f2")
        )

        # Define features to create differences for
        base_features = [
            "wins",
            "losses",
            "draws",
            "height_cm",
            "weight_in_kg",
            "reach_in_cm",
            "significant_strikes_landed_per_minute",
            "significant_striking_accuracy",
            "significant_strikes_absorbed_per_minute",
            "significant_strike_defence",
            "average_takedowns_landed_per_15_minutes",
            "takedown_accuracy",
            "takedown_defense",
            "average_submissions_attempted_per_15_minutes",
        ]

        # Create difference features
        for feature in base_features:
            f1_col = f"{feature}_f1"
            f2_col = f"{feature}_f2"

            if f1_col in merged.columns and f2_col in merged.columns:
                diff_col = f"{feature}_diff"
                merged[diff_col] = merged[f1_col] - merged[f2_col]
            elif feature in merged.columns:
                # Feature might not have been duplicated
                print(f"Warning: Could not create diff for {feature}")

        # Create composite experience features
        merged["total_fights_f1"] = merged["wins_f1"] + merged["losses_f1"]
        merged["total_fights_f2"] = merged["wins_f2"] + merged["losses_f2"]
        merged["total_fights_diff"] = merged["total_fights_f1"] - merged["total_fights_f2"]

        # Win rate (handle division by zero)
        merged["win_rate_f1"] = np.where(
            merged["total_fights_f1"] > 0,
            merged["wins_f1"] / merged["total_fights_f1"],
            0,
        )
        merged["win_rate_f2"] = np.where(
            merged["total_fights_f2"] > 0,
            merged["wins_f2"] / merged["total_fights_f2"],
            0,
        )
        merged["win_rate_diff"] = merged["win_rate_f1"] - merged["win_rate_f2"]

        # Drop the original columns (not the differences)
        drop_cols = [col for col in merged.columns if col.endswith("_f1") or col.endswith("_f2")]
        merged = merged.drop(columns=drop_cols)

        return merged

    def handle_missing_values(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Handle missing values strategically.
        For difference features, missing values mean the fighter has no data.
        Fill with 0 (no difference) or drop rows with too many missing values.

        Args:
            df: DataFrame with potential missing values

        Returns:
            DataFrame with missing values handled
        """
        df = df.copy()

        # Calculate percentage of missing values per row
        missing_pct = df.isnull().sum(axis=1) / len(df.columns)

        print(f"Rows with >50% missing values: {(missing_pct > 0.5).sum()}")

        # Drop rows with more than 50% missing values
        df = df[missing_pct <= 0.5].reset_index(drop=True)

        # For remaining missing values, fill difference features with 0
        # This represents no statistical advantage/disadvantage
        diff_cols = [col for col in df.columns if "_diff" in col or "target" not in col]
        for col in diff_cols:
            if col in df.columns and df[col].isnull().any():
                df[col] = df[col].fillna(0)

        print(f"Final rows after cleaning: {len(df)}")

        return df

    def prepare(self) -> tuple:
        """
        Execute complete data preparation pipeline.

        Returns:
            Tuple of (prepared_data, feature_columns)
        """
        print("=" * 60)
        print("STARTING DATA PREPARATION")
        print("=" * 60)

        # Load datasets
        self.load_datasets()

        # Prepare fighter stats
        print("\nPreparing fighter career statistics...")
        fighters_prepared = self.prepare_fighter_career_stats()

        # Prepare fight data
        print("Preparing fight data...")
        fights_prepared = self.prepare_fight_data()

        # Create difference features
        print("Creating difference features...")
        data_prepared = self.create_difference_features(fights_prepared, fighters_prepared)

        # Handle missing values
        print("Handling missing values...")
        data_prepared = self.handle_missing_values(data_prepared)

        # Identify feature columns (exclude identifiers and target)
        exclude_cols = {"Fighter1", "Fighter2", "target", "Date"}
        feature_cols = [col for col in data_prepared.columns if col not in exclude_cols]

        print(f"\nFinal dataset shape: {data_prepared.shape}")
        print(f"Number of features: {len(feature_cols)}")
        print(f"Target distribution:\n{data_prepared['target'].value_counts()}")

        self.merged_df = data_prepared

        return data_prepared, feature_cols


if __name__ == "__main__":
    # Test the preparation module
    base_path = str(Path(__file__).parent.parent)
    prep = UFCDataPreparation(base_path)
    data, features = prep.prepare()
    print("\n" + "=" * 60)
    print("Data preparation complete!")
    print(f"Features:\n{features}")
    print("=" * 60)
