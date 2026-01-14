"""
Configuration settings for backend
"""

import os
from pathlib import Path

# ==================== API CONFIG ====================
API_TITLE = "StrikeSense API"
API_VERSION = "1.0.0"
API_DESCRIPTION = "UFC Fight Outcome Prediction System"

# ==================== DATABASE ====================
DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "sqlite:///./strikesense.db"
)

# ==================== SECURITY ====================
SECRET_KEY = os.getenv(
    "SECRET_KEY",
    "strikesense-dev-key-change-in-production"
)

ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30

# ==================== CORS ====================
ALLOWED_ORIGINS = os.getenv(
    "ALLOWED_ORIGINS",
    "*"
).split(",")

# ==================== ML MODELS ====================
MODELS_PATH = str(Path(__file__).parent.parent / "saved_models")
PREPROCESSING_PATH = str(Path(__file__).parent.parent / "saved_preprocessing")

# ==================== LOGGING ====================
LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")
LOG_FILE = "logs/strikesense.log"

# ==================== BATCH SIZE ====================
BATCH_SIZE = 32
MAX_PREDICTIONS_PER_REQUEST = 100

# ==================== TIMEOUTS ====================
PREDICTION_TIMEOUT = 30  # seconds
DATABASE_TIMEOUT = 10  # seconds

# ==================== CACHE ====================
CACHE_ENABLED = True
CACHE_TTL = 3600  # seconds

# ==================== ENVIRONMENT ====================
ENVIRONMENT = os.getenv("ENVIRONMENT", "development")
DEBUG = ENVIRONMENT == "development"
