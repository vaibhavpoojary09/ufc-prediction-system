import joblib

scaler = joblib.load('saved_preprocessing/scaler.pkl')
saved_features = joblib.load('saved_preprocessing/feature_names.pkl')

print("SCALER FEATURES:")
print(list(scaler.feature_names_in_))
print(f"Total: {len(scaler.feature_names_in_)}")

print("\nSAVED FEATURES:")
print(saved_features)
print(f"Total: {len(saved_features)}")

print("\nMissing in scaler:")
for feat in saved_features:
    if feat not in scaler.feature_names_in_:
        print(f"  - {feat}")
