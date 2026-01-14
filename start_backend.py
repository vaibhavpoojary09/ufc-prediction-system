#!/usr/bin/env python
"""
Backend startup and verification script
"""

import subprocess
import sys
import time
import requests
from pathlib import Path

def install_dependencies():
    """Install backend dependencies"""
    print("\n" + "="*70)
    print("INSTALLING BACKEND DEPENDENCIES")
    print("="*70)
    
    backend_dir = Path(__file__).parent / "backend"
    requirements = backend_dir / "requirements.txt"
    
    if not requirements.exists():
        print("[X] requirements.txt not found")
        return False
    
    try:
        subprocess.run(
            [sys.executable, "-m", "pip", "install", "-r", str(requirements)],
            check=True,
            cwd=str(backend_dir)
        )
        print("[+] Dependencies installed successfully")
        return True
    except subprocess.CalledProcessError as e:
        print(f"[X] Failed to install dependencies: {e}")
        return False

def start_backend():
    """Start the backend server"""
    print("\n" + "="*70)
    print("STARTING BACKEND SERVER")
    print("="*70)
    
    backend_dir = Path(__file__).parent / "backend"
    
    try:
        # Start server in background
        process = subprocess.Popen(
            [sys.executable, "-m", "uvicorn", "main:app", 
             "--host", "0.0.0.0", "--port", "8000", "--reload"],
            cwd=str(backend_dir),
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE
        )
        
        print("[+] Backend server started (PID: {})".format(process.pid))
        
        # Wait for server to be ready
        print("[...] Waiting for server to be ready...")
        max_retries = 30
        for i in range(max_retries):
            try:
                response = requests.get("http://localhost:8000/health", timeout=1)
                if response.status_code == 200:
                    print("[+] Backend server is ready!")
                    return True
            except requests.exceptions.ConnectionError:
                time.sleep(1)
                sys.stdout.write(".")
                sys.stdout.flush()
        
        print("\n[X] Backend server did not start in time")
        return False
        
    except Exception as e:
        print(f"[X] Failed to start backend: {e}")
        return False

def test_endpoints():
    """Test backend endpoints"""
    print("\n" + "="*70)
    print("TESTING BACKEND ENDPOINTS")
    print("="*70)
    
    base_url = "http://localhost:8000"
    
    tests = [
        ("GET", "/health", None, "Health Check"),
        ("GET", "/status", None, "Status"),
        ("GET", "/api/v1/models", None, "Models Info"),
        ("GET", "/api/v1/fighters?skip=0&limit=5", None, "List Fighters"),
        ("POST", "/api/v1/predict", {
            "fighter1": "Conor McGregor",
            "fighter2": "Dustin Poirier"
        }, "Make Prediction"),
    ]
    
    passed = 0
    failed = 0
    
    for method, endpoint, data, description in tests:
        try:
            url = base_url + endpoint
            
            if method == "GET":
                response = requests.get(url, timeout=10)
            else:
                response = requests.post(url, json=data, timeout=10)
            
            if response.status_code < 400:
                print(f"[+] {description}: OK ({response.status_code})")
                passed += 1
            else:
                print(f"[!] {description}: {response.status_code}")
                failed += 1
        except Exception as e:
            print(f"[X] {description}: {e}")
            failed += 1
    
    print(f"\nTests: {passed} passed, {failed} failed")
    return failed == 0

def main():
    """Main startup routine"""
    print("\n" + "="*70)
    print("STRIKESENSE BACKEND SETUP")
    print("="*70)
    
    # Install dependencies
    if not install_dependencies():
        print("[X] Failed to install dependencies")
        return False
    
    # Start backend
    if not start_backend():
        print("[X] Failed to start backend")
        return False
    
    # Test endpoints
    if not test_endpoints():
        print("[!] Some tests failed, but backend is running")
    
    print("\n" + "="*70)
    print("BACKEND READY!")
    print("="*70)
    print("\nAccess the API at:")
    print("  - API Docs: http://localhost:8000/docs")
    print("  - ReDoc: http://localhost:8000/redoc")
    print("  - Health: http://localhost:8000/health")
    print("\n" + "="*70 + "\n")
    
    return True

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
