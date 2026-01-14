import sys
from pathlib import Path

ml_dir = Path(__file__).parent / "ml"
sys.path.insert(0, str(ml_dir))

from inference import UFCPredictor

base_path = str(Path(__file__).parent)

models_path = f"{base_path}/saved_models"
preprocessing_path = f"{base_path}/saved_preprocessing"

# Find fighters CSV
fighters_files = list(Path(base_path).glob("**/ufc-fighters-statistics.csv"))
fighters_path = str(fighters_files[0])

predictor = UFCPredictor(models_path, preprocessing_path, fighters_path, top_n=5)

print("Feature names from saved file:")
print(predictor.feature_names)
print(f"Total: {len(predictor.feature_names)}")

# Try building feature vector
features = predictor._build_feature_vector("Conor McGregor", "Dustin Poirier")
print(f"\nFeatures in built vector: {list(features.columns)}")
print(f"Total: {len(features.columns)}")

print(f"\nDataFrame shape: {features.shape}")
print(f"\nDataFrame:\n{features}")
