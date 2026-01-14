#!/usr/bin/env python
"""
Backend startup script
Runs the FastAPI backend using uvicorn
"""

import os
import sys
from pathlib import Path

def main():
    """Run the backend"""
    
    # Add current directory to path
    backend_dir = Path(__file__).parent
    sys.path.insert(0, str(backend_dir))
    sys.path.insert(0, str(backend_dir.parent))
    
    # Configuration
    host = os.getenv("HOST", "0.0.0.0")
    port = int(os.getenv("PORT", "8000"))
    reload = os.getenv("RELOAD", "False").lower() == "true"  # Disabled by default
    
    print(f"\n{'='*70}")
    print("🥊 STRIKESENSE BACKEND")
    print(f"{'='*70}")
    print(f"Starting server on http://{host}:{port}")
    print(f"Reload (Auto-restart on changes): {reload}")
    print(f"API Documentation: http://localhost:{port}/docs")
    print(f"{'='*70}\n")
    
    try:
        import uvicorn
        
        # Run uvicorn server with import string for reload support
        uvicorn.run(
            "main:app",
            host=host,
            port=port,
            reload=reload,
            log_level="debug"  # Changed to debug for more info
        )
    except ImportError as e:
        print(f"\n❌ Error: {e}")
        print("Please install dependencies: pip install -r requirements.txt")
        sys.exit(1)
    except Exception as e:
        print(f"\n❌ Error starting backend: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
