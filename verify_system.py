#!/usr/bin/env python3
"""
StrikeSense Backend - Verification Script
Confirms all files and components are in place and ready to use
"""

import os
import sys
from pathlib import Path

def check_file_exists(path, description):
    """Check if a file exists and report status"""
    exists = Path(path).exists()
    status = "✅" if exists else "❌"
    print(f"{status} {description}: {path}")
    return exists

def check_directory_exists(path, description):
    """Check if a directory exists and report status"""
    exists = Path(path).is_dir()
    status = "✅" if exists else "❌"
    print(f"{status} {description}: {path}")
    return exists

def verify_backend_files():
    """Verify all backend files exist"""
    print("\n" + "="*60)
    print("🔍 CHECKING BACKEND FILES")
    print("="*60)
    
    backend_files = [
        ("backend/main.py", "FastAPI Application"),
        ("backend/models.py", "SQLAlchemy Models"),
        ("backend/schemas.py", "Pydantic Schemas"),
        ("backend/services.py", "Service Layer"),
        ("backend/database.py", "Database Configuration"),
        ("backend/config.py", "Configuration"),
        ("backend/middleware.py", "Custom Middleware"),
        ("backend/utils.py", "Utility Functions"),
        ("backend/requirements.txt", "Dependencies"),
        ("backend/run.py", "Startup Script"),
        ("backend/test_api.py", "Test Suite"),
        ("backend/__init__.py", "Package Init"),
        ("backend/README.md", "Backend Documentation"),
    ]
    
    all_exist = True
    for filepath, description in backend_files:
        if not check_file_exists(filepath, description):
            all_exist = False
    
    return all_exist

def verify_documentation():
    """Verify all documentation files exist"""
    print("\n" + "="*60)
    print("📚 CHECKING DOCUMENTATION FILES")
    print("="*60)
    
    docs = [
        ("README.md", "Main README"),
        ("START_HERE.md", "Getting Started"),
        ("WELCOME.md", "Welcome Guide"),
        ("START_BACKEND.md", "Backend Start Guide"),
        ("BACKEND_QUICK_START.md", "Quick Start Guide"),
        ("BACKEND_DOCUMENTATION.md", "Full API Reference"),
        ("INTEGRATION_GUIDE.md", "Integration Guide"),
        ("DOCUMENTATION_INDEX.md", "Documentation Index"),
        ("PROJECT_CHECKLIST.md", "Project Checklist"),
        ("BACKEND_DELIVERY_SUMMARY.md", "Delivery Summary"),
        ("ML_README.md", "ML Documentation"),
        ("FIXES_APPLIED.md", "Bug Fixes"),
    ]
    
    all_exist = True
    for filepath, description in docs:
        if not check_file_exists(filepath, description):
            all_exist = False
    
    return all_exist

def verify_ml_system():
    """Verify ML system files exist"""
    print("\n" + "="*60)
    print("🤖 CHECKING ML SYSTEM FILES")
    print("="*60)
    
    ml_files = [
        ("ml/inference.py", "Inference Engine"),
        ("ml/train.py", "Training Script"),
        ("train.py", "Training CLI"),
    ]
    
    all_exist = True
    for filepath, description in ml_files:
        if not check_file_exists(filepath, description):
            all_exist = False
    
    return all_exist

def verify_setup_files():
    """Verify setup files exist"""
    print("\n" + "="*60)
    print("🛠️  CHECKING SETUP FILES")
    print("="*60)
    
    setup_files = [
        ("setup_backend.py", "Backend Setup Script"),
        ("requirements.txt", "Python Requirements"),
    ]
    
    all_exist = True
    for filepath, description in setup_files:
        if not check_file_exists(filepath, description):
            all_exist = False
    
    return all_exist

def verify_directories():
    """Verify directory structure"""
    print("\n" + "="*60)
    print("📁 CHECKING DIRECTORIES")
    print("="*60)
    
    directories = [
        ("backend", "Backend Directory"),
        ("ml", "ML System Directory"),
        ("data", "Data Directory"),
        ("saved_models", "Saved Models Directory"),
        ("saved_preprocessing", "Preprocessing Directory"),
        ("frontend", "Frontend Directory"),
    ]
    
    all_exist = True
    for dirpath, description in directories:
        if not check_directory_exists(dirpath, description):
            all_exist = False
    
    return all_exist

def main():
    """Main verification function"""
    print("\n")
    print("╔" + "="*58 + "╗")
    print("║" + " "*58 + "║")
    print("║" + "  🥊 STRIKESENSE BACKEND - VERIFICATION REPORT 🥊  ".center(58) + "║")
    print("║" + " "*58 + "║")
    print("╚" + "="*58 + "╝")
    
    # Run all checks
    dirs_ok = verify_directories()
    backend_ok = verify_backend_files()
    docs_ok = verify_documentation()
    ml_ok = verify_ml_system()
    setup_ok = verify_setup_files()
    
    # Summary
    print("\n" + "="*60)
    print("📊 VERIFICATION SUMMARY")
    print("="*60)
    
    summary = {
        "Backend Files": "✅" if backend_ok else "❌",
        "Documentation": "✅" if docs_ok else "❌",
        "ML System": "✅" if ml_ok else "❌",
        "Setup Files": "✅" if setup_ok else "❌",
        "Directories": "✅" if dirs_ok else "❌",
    }
    
    for item, status in summary.items():
        print(f"{status} {item}")
    
    # Overall status
    all_ok = backend_ok and docs_ok and ml_ok and setup_ok and dirs_ok
    
    print("\n" + "="*60)
    if all_ok:
        print("✅ ALL CHECKS PASSED! SYSTEM IS READY!")
    else:
        print("⚠️  SOME CHECKS FAILED! PLEASE REVIEW ABOVE!")
    print("="*60)
    
    # Next steps
    print("\n" + "="*60)
    print("🚀 NEXT STEPS")
    print("="*60)
    print("\n1. Install Dependencies:")
    print("   python setup_backend.py\n")
    print("2. Start Backend:")
    print("   cd backend && python run.py\n")
    print("3. Access API:")
    print("   http://localhost:8000/docs\n")
    print("4. Make a Prediction:")
    print("   See BACKEND_QUICK_START.md\n")
    print("="*60)
    
    # Status
    print("\n" + "="*60)
    print("📈 SYSTEM STATUS: " + ("✅ READY" if all_ok else "⚠️  INCOMPLETE"))
    print("="*60 + "\n")
    
    return 0 if all_ok else 1

if __name__ == "__main__":
    sys.exit(main())
