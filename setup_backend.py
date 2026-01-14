"""
StrikeSense Backend - Environment Setup
Automatically sets up everything needed to run the backend
"""

import os
import sys
import subprocess
from pathlib import Path

def run_command(command, description):
    """Run a shell command and report status"""
    print(f"\n{'='*60}")
    print(f"▶ {description}")
    print(f"{'='*60}")
    print(f"Command: {command}\n")
    
    try:
        result = subprocess.run(command, shell=True, capture_output=False)
        if result.returncode == 0:
            print(f"\n✓ {description} - SUCCESS")
            return True
        else:
            print(f"\n✗ {description} - FAILED")
            return False
    except Exception as e:
        print(f"\n✗ {description} - ERROR: {e}")
        return False

def check_environment():
    """Check if environment is ready"""
    print("\n" + "="*60)
    print("🔍 CHECKING ENVIRONMENT")
    print("="*60)
    
    checks = {
        "Python 3.8+": sys.version_info >= (3, 8),
        "Backend directory exists": Path("backend").exists(),
        "ML directory exists": Path("ml").exists(),
        "Data directory exists": Path("data").exists(),
    }
    
    all_good = True
    for check, status in checks.items():
        symbol = "✓" if status else "✗"
        print(f"{symbol} {check}")
        if not status:
            all_good = False
    
    return all_good

def setup_backend():
    """Set up backend"""
    print("\n" + "="*60)
    print("🚀 SETTING UP BACKEND")
    print("="*60)
    
    # Install dependencies
    if not run_command(
        "pip install -r backend/requirements.txt",
        "Installing Python dependencies"
    ):
        return False
    
    return True

def verify_setup():
    """Verify the setup is complete"""
    print("\n" + "="*60)
    print("✓ VERIFICATION")
    print("="*60)
    
    checks = {
        "FastAPI installed": "fastapi",
        "SQLAlchemy installed": "sqlalchemy",
        "Pydantic installed": "pydantic",
        "Uvicorn installed": "uvicorn",
    }
    
    all_installed = True
    for check, module in checks.items():
        try:
            __import__(module)
            print(f"✓ {check}")
        except ImportError:
            print(f"✗ {check}")
            all_installed = False
    
    return all_installed

def main():
    """Main setup function"""
    print("\n")
    print("╔" + "="*58 + "╗")
    print("║" + " "*58 + "║")
    print("║" + "     🥊 STRIKESENSE BACKEND - ENVIRONMENT SETUP 🥊    ".center(58) + "║")
    print("║" + " "*58 + "║")
    print("╚" + "="*58 + "╝")
    
    # Check environment
    if not check_environment():
        print("\n✗ Environment check failed!")
        print("Please ensure:")
        print("  - Python 3.8+ is installed")
        print("  - You're in the StrikeSense-app directory")
        print("  - backend/ and ml/ directories exist")
        sys.exit(1)
    
    # Setup backend
    if not setup_backend():
        print("\n✗ Setup failed!")
        sys.exit(1)
    
    # Verify
    if not verify_setup():
        print("\n✗ Verification failed!")
        print("Some dependencies may not have installed correctly.")
        sys.exit(1)
    
    # Success message
    print("\n" + "="*60)
    print("✓ SETUP COMPLETE!")
    print("="*60)
    print("\n📊 Next Steps:")
    print("  1. Start the backend:")
    print("     cd backend && python run.py")
    print("\n  2. Open the API documentation:")
    print("     http://localhost:8000/docs")
    print("\n  3. Test a prediction:")
    print("     curl -X POST 'http://localhost:8000/api/v1/predict' \\")
    print("          -H 'Content-Type: application/json' \\")
    print("          -d '{\"fighter1\": \"Conor McGregor\", \"fighter2\": \"Dustin Poirier\"}'")
    print("\n" + "="*60)
    print("✓ Ready to run! 🚀")
    print("="*60 + "\n")

if __name__ == "__main__":
    main()
