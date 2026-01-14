
import sys
from pathlib import Path

def test_imports():
    """Test that all required packages can be imported."""
    print("\n" + "="*70)
    print("TESTING IMPORTS")
    print("="*70)
    
    packages = {
        'pandas': 'pd',
        'numpy': 'np',
        'sklearn': 'scikit-learn',
        'xgboost': 'xgb',
        'lightgbm': 'lgb',
        'joblib': 'joblib',
        'fastapi': 'FastAPI',
    }
    
    failed = []
    for package, import_name in packages.items():
        try:
            __import__(package)
            print(f"[+] {package}")
        except ImportError:
            print(f"✗ {package} - NOT INSTALLED")
            failed.append(package)
    
    if failed:
        print(f"\n[X] Missing packages: {', '.join(failed)}")
        print("Install with: pip install -r requirements.txt")
        return False
    
    print("\n[OK] All packages installed!")
    return True


def test_ml_modules():
    """Test that ML modules can be imported."""
    print("\n" + "="*70)
    print("TESTING ML MODULES")
    print("="*70)
    
    base_path = str(Path(__file__).parent)
    ml_dir = Path(base_path) / "ml"
    sys.path.insert(0, str(ml_dir))
    
    modules = [
        'data_preparation',
        'feature_engineering',
        'train',
        'inference',
        'evaluate',
    ]
    
    failed = []
    for module in modules:
        try:
            exec(f"from {module} import *")
            print(f"[+] {module}.py")
        except Exception as e:
            print(f"✗ {module}.py - {str(e)[:50]}")
            failed.append(module)
    
    if failed:
        print(f"\n[X] Failed modules: {', '.join(failed)}")
        return False
    
    print("\n[OK] All ML modules loaded!")
    return True


def test_data_files():

    print("\n" + "="*70)
    print("TESTING DATA FILES")
    print("="*70)
    
    base_path = str(Path(__file__).parent)
    
    files_to_check = [
        ("UFC Fight Statistics", "UFC Fight Statistics Data/UFC Fight Statistics (July 2016 - Nov 2024).csv"),
        ("Fighter Statistics", "UFC Fighters' Statistics Dataset/ufc-fighters-statistics.csv"),
    ]
    
    failed = []
    for name, path in files_to_check:
        full_path = Path(base_path) / path
        if full_path.exists():
            size_mb = full_path.stat().st_size / (1024 * 1024)
            print(f"[+] {name} ({size_mb:.1f} MB)")
        else:
            print(f"✗ {name} - NOT FOUND at {path}")
            failed.append(name)
    
    if failed:
        print(f"\n[X] Missing files: {', '.join(failed)}")
        return False
    
    print("\n[OK] All data files found!")
    return True


def test_directories():
    """Test that required directories exist or can be created."""
    print("\n" + "="*70)
    print("TESTING DIRECTORIES")
    print("="*70)
    
    base_path = str(Path(__file__).parent)
    
    dirs_to_check = [
        ("ML code", "ml"),
        ("Data directory", "data"),
        ("Saved models", "saved_models"),
        ("Saved preprocessing", "saved_preprocessing"),
    ]
    
    failed = []
    for name, path in dirs_to_check:
        full_path = Path(base_path) / path
        if full_path.exists():
            print(f"[+] {name} ({full_path})")
        else:
            print(f"⚠ {name} - will be created during training")
    
    print("\n[OK] Directory structure ready!")
    return True


def test_quick_data_load():
    """Quick test of data loading."""
    print("\n" + "="*70)
    print("TESTING DATA LOADING")
    print("="*70)
    
    try:
        import sys
        from pathlib import Path
        
        base_path = str(Path(__file__).parent)
        ml_dir = Path(base_path) / "ml"
        sys.path.insert(0, str(ml_dir))
        
        from data_preparation import UFCDataPreparation
        
        print("Loading datasets...")
        prep = UFCDataPreparation(base_path)
        
        # Just load, don't process
        fights_df, fighters_df = prep.load_datasets()
        
        print(f"[+] Loaded {len(fights_df)} fights")
        print(f"[+] Loaded {len(fighters_df)} fighters")
        print(f"[+] Fight features: {len(fights_df.columns)}")
        print(f"[+] Fighter features: {len(fighters_df.columns)}")
        
        print("\n[OK] Data loading works!")
        return True
        
    except Exception as e:
        print(f"\n[X] Data loading failed: {e}")
        return False


def main():
    """Run all tests."""
    print("\n" + "█"*70)
    print("█" + " "*68 + "█")
    print("█" + "  STRIKESENSE ML SYSTEM - VERIFICATION TEST".center(68) + "█")
    print("█" + " "*68 + "█")
    print("█"*70)
    
    results = {
        "Imports": test_imports(),
        "ML Modules": test_ml_modules(),
        "Data Files": test_data_files(),
        "Directories": test_directories(),
        "Data Loading": test_quick_data_load(),
    }
    
    print("\n" + "="*70)
    print("VERIFICATION SUMMARY")
    print("="*70)
    
    for test_name, passed in results.items():
        status = "[OK] PASS" if passed else "[X] FAIL"
        print(f"{test_name:.<40} {status}")
    
    all_passed = all(results.values())
    
    print("\n" + "="*70)
    if all_passed:
        print("[OK] ALL TESTS PASSED!")
        print("="*70)
        print("\nYou're ready to train models:")
        print("  python train.py              # Full training (~15 min)")
        print("  python train.py --quick      # Quick test (~2 min)")
        print("\nOr make predictions:")
        print("  from ml.inference import predict_ensemble")
        print("  result = predict_ensemble('Fighter1', 'Fighter2')")
    else:
        print("[X] SOME TESTS FAILED")
        print("="*70)
        print("\nFix errors above, then try again.")
        print("\nCommon issues:")
        print("1. Missing packages: pip install -r requirements.txt")
        print("2. Missing data files: Check UFC data folders exist")
        print("3. Data loading: Verify CSV files are readable")
    
    print("\n" + "="*70 + "\n")
    
    return 0 if all_passed else 1


if __name__ == "__main__":
    sys.exit(main())
