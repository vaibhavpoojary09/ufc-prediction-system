"""
Pydantic schemas for request/response validation
"""

from pydantic import BaseModel, Field
from typing import Optional, Dict, List
from datetime import datetime

# ==================== PREDICTION SCHEMAS ====================

class PredictionRequest(BaseModel):
    """Request for fight prediction"""
    fighter1: str = Field(..., min_length=2, description="First fighter name")
    fighter2: str = Field(..., min_length=2, description="Second fighter name")
    
    class Config:
        json_schema_extra = {
            "example": {
                "fighter1": "Conor McGregor",
                "fighter2": "Dustin Poirier"
            }
        }

class PredictionResponse(BaseModel):
    """Response with fight prediction"""
    fighter1: str
    fighter2: str
    winner: str
    confidence: float = Field(..., ge=0, le=1, description="Confidence 0-1")
    fighter1_prob: float = Field(..., ge=0, le=1)
    fighter2_prob: float = Field(..., ge=0, le=1)
    model_votes: Dict[str, float]
    timestamp: str
    
    class Config:
        json_schema_extra = {
            "example": {
                "fighter1": "Conor McGregor",
                "fighter2": "Dustin Poirier",
                "winner": "Dustin Poirier",
                "confidence": 0.65,
                "fighter1_prob": 0.35,
                "fighter2_prob": 0.65,
                "model_votes": {
                    "LogisticRegression": 0.71,
                    "GradientBoosting": 0.62,
                    "LightGBM": 0.58
                },
                "timestamp": "2025-12-26T12:34:56.789Z"
            }
        }

class PredictionHistoryItem(BaseModel):
    """Single prediction history item"""
    id: int
    fighter1: str
    fighter2: str
    predicted_winner: str
    confidence: float
    created_at: datetime
    
    class Config:
        from_attributes = True

# ==================== FIGHTER SCHEMAS ====================

class FighterStats(BaseModel):
    """Fighter statistics"""
    wins: int
    losses: int
    draws: int
    height_cm: Optional[float] = None
    weight_kg: Optional[float] = None
    reach_cm: Optional[float] = None
    striking_accuracy: Optional[float] = None
    takedown_accuracy: Optional[float] = None
    
    class Config:
        json_schema_extra = {
            "example": {
                "wins": 22,
                "losses": 6,
                "draws": 0,
                "height_cm": 178.0,
                "weight_kg": 70.3,
                "reach_cm": 188.0,
                "striking_accuracy": 0.42,
                "takedown_accuracy": 0.25
            }
        }

class FighterResponse(BaseModel):
    """Fighter response"""
    name: str
    stats: FighterStats
    win_rate: float
    experience: int
    
    class Config:
        json_schema_extra = {
            "example": {
                "name": "Conor McGregor",
                "stats": {
                    "wins": 22,
                    "losses": 6,
                    "draws": 0,
                    "height_cm": 178.0,
                    "weight_kg": 70.3
                },
                "win_rate": 0.786,
                "experience": 28
            }
        }

# ==================== MODEL SCHEMAS ====================

class ModelPerformance(BaseModel):
    """Model performance metrics"""
    name: str
    accuracy: float
    roc_auc: float
    log_loss: float
    cv_score: float
    cv_std: float

class EnsembleInfo(BaseModel):
    """Ensemble model information"""
    ensemble_name: str
    models: List[ModelPerformance]
    ensemble_accuracy: float
    ensemble_roc_auc: float
    ensemble_log_loss: float
    total_features: int
    feature_names: List[str]
    strategy: str = "averaged_probabilities"

# ==================== ERROR SCHEMAS ====================

class ErrorResponse(BaseModel):
    """Error response"""
    error: str
    timestamp: str
    detail: Optional[str] = None

# ==================== PAGINATION SCHEMAS ====================

class PaginationParams(BaseModel):
    """Pagination parameters"""
    skip: int = Field(0, ge=0)
    limit: int = Field(50, ge=1, le=100)

class PaginatedResponse(BaseModel):
    """Paginated response"""
    total: int
    skip: int
    limit: int
    items: List[dict]

class FightersListResponse(BaseModel):
    """Response for fighters list"""
    total: int
    skip: int
    limit: int
    fighters: List[str]
