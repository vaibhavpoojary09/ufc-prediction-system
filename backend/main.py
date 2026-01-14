"""
StrikeSense Backend - Main Application
"""

from fastapi import FastAPI, HTTPException, Depends, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from contextlib import asynccontextmanager
import logging
from datetime import datetime
from pathlib import Path
import sys

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Add ml directory to path
ml_dir = Path(__file__).parent.parent / "ml"
sys.path.insert(0, str(ml_dir))

# Import database
from database import init_db, get_db
from schemas import PredictionRequest, PredictionResponse, FighterResponse, FightersListResponse
from services import PredictionService, FighterService

# Add parent directory for ml modules
parent_dir = Path(__file__).parent.parent
sys.path.insert(0, str(parent_dir))

# Services initialization
prediction_service = None
fighter_service = None

@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Manage app startup and shutdown
    """
    global prediction_service, fighter_service
    
    try:
        logger.info("Initializing database...")
        init_db()
        logger.info("Database initialized")
        
        logger.info("Initializing services...")
        prediction_service = PredictionService(str(parent_dir))
        fighter_service = FighterService(str(parent_dir))
        logger.info("Services initialized")
        
        logger.info("Application started successfully")
    except Exception as e:
        logger.error(f"Startup error: {e}")
        raise
    
    yield
    
    logger.info("Application shutdown")

# Initialize FastAPI app
app = FastAPI(
    title="StrikeSense API",
    description="UFC Fight Outcome Prediction System",
    version="1.0.0",
    lifespan=lifespan
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Update for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ==================== HEALTH CHECKS ====================

@app.get("/health", tags=["Health"])
async def health_check():
    """Check if API is running"""
    return {
        "status": "healthy",
        "timestamp": datetime.utcnow().isoformat(),
        "version": "1.0.0"
    }

@app.get("/status", tags=["Health"])
async def status():
    """Get detailed system status"""
    return {
        "status": "operational",
        "components": {
            "database": "connected",
            "ml_models": "loaded",
            "api": "running"
        },
        "timestamp": datetime.utcnow().isoformat()
    }

# ==================== PREDICTION ENDPOINTS ====================

@app.post("/api/v1/predict", response_model=PredictionResponse, tags=["Predictions"])
async def predict_fight(request: PredictionRequest):
    """
    Predict the outcome of a UFC fight between two fighters
    
    **Parameters:**
    - fighter1: First fighter name
    - fighter2: Second fighter name
    
    **Returns:**
    - winner: Predicted winner
    - confidence: Confidence level (0-1)
    - fighter1_prob: Probability fighter1 wins
    - fighter2_prob: Probability fighter2 wins
    - model_votes: Individual model predictions
    """
    try:
        if not prediction_service:
            raise HTTPException(status_code=503, detail="Service not initialized")
        
        logger.info(f"Prediction request: {request.fighter1} vs {request.fighter2}")
        
        # Get prediction
        result = prediction_service.predict(request.fighter1, request.fighter2)
        
        # Save to database
        db = next(get_db())
        db.add_prediction({
            "fighter1": request.fighter1,
            "fighter2": request.fighter2,
            "predicted_winner": result["winner"],
            "confidence": result["confidence"],
            "fighter1_prob": result["fighter1_prob"],
            "fighter2_prob": result["fighter2_prob"],
            "model_votes": result["model_votes"]
        })
        
        return PredictionResponse(
            fighter1=request.fighter1,
            fighter2=request.fighter2,
            winner=result["winner"],
            confidence=result["confidence"],
            fighter1_prob=result["fighter1_prob"],
            fighter2_prob=result["fighter2_prob"],
            model_votes=result["model_votes"],
            timestamp=result.get("timestamp", datetime.utcnow().isoformat())
        )
        
    except Exception as e:
        logger.error(f"Prediction error: {e}")
        raise HTTPException(status_code=400, detail=str(e))

@app.get("/api/v1/predictions/history", tags=["Predictions"])
async def get_prediction_history(
    skip: int = Query(0, ge=0),
    limit: int = Query(50, le=1000),
    db = Depends(get_db)
):
    """
    Get prediction history with pagination
    
    **Parameters:**
    - skip: Number of records to skip
    - limit: Maximum records to return (max 100)
    """
    predictions, total = db.get_predictions(skip=skip, limit=limit)
    return {
        "total": total,
        "skip": skip,
        "limit": limit,
        "predictions": predictions
    }

@app.get("/api/v1/predictions/stats", tags=["Predictions"])
async def get_prediction_stats(db = Depends(get_db)):
    """
    Get statistics about predictions
    
    **Returns:**
    - total_predictions: Total predictions made
    - average_confidence: Average prediction confidence
    - most_predicted_fighter: Most frequently predicted fighter
    - prediction_distribution: Win distribution
    """
    try:
        stats = db.get_stats()
        return stats
    except Exception as e:
        logger.error(f"Stats error: {e}")
        raise HTTPException(status_code=500, detail="Error calculating stats")

# ==================== FIGHTER ENDPOINTS ====================

@app.get("/api/v1/fighters", tags=["Fighters"])
async def list_fighters(
    skip: int = Query(0, ge=0),
    limit: int = Query(50, le=1000)
):
    """
    List available fighters
    
    **Parameters:**
    - skip: Number of records to skip
    - limit: Maximum records to return
    """
    try:
        if not fighter_service:
            raise HTTPException(status_code=503, detail="Fighter service not initialized")
        
        fighters = fighter_service.list_fighters(skip=skip, limit=limit)
        return {
            "total": len(fighter_service.get_all_fighters()),
            "skip": skip,
            "limit": limit,
            "fighters": fighters
        }
    except Exception as e:
        logger.error(f"Fighter list error: {e}")
        raise HTTPException(status_code=400, detail=str(e))

@app.get("/api/v1/fighters/search", tags=["Fighters"])
async def search_fighters(q: str = Query(..., min_length=1)):
    """
    Search for fighters by name
    
    **Parameters:**
    - q: Search query (minimum 1 character)
    """
    try:
        if not fighter_service:
            raise HTTPException(status_code=503, detail="Fighter service not initialized")
        
        results = fighter_service.search(q)
        return {
            "query": q,
            "count": len(results),
            "fighters": results
        }
    except Exception as e:
        logger.error(f"Fighter search error: {e}")
        raise HTTPException(status_code=400, detail=str(e))

@app.get("/api/v1/fighters/{fighter_name}", tags=["Fighters"])
async def get_fighter(fighter_name: str):
    """
    Get detailed stats for a specific fighter
    
    **Parameters:**
    - fighter_name: Name of the fighter
    """
    try:
        if not fighter_service:
            raise HTTPException(status_code=503, detail="Fighter service not initialized")
        
        fighter = fighter_service.get_fighter_stats(fighter_name)
        if not fighter:
            raise HTTPException(status_code=404, detail=f"Fighter '{fighter_name}' not found")
        
        return fighter
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Fighter detail error: {e}")
        raise HTTPException(status_code=400, detail=str(e))

@app.get("/api/v1/weight-classes", tags=["Fighters"])
async def get_weight_classes():
    """
    Get list of all weight classes available
    """
    try:
        if not fighter_service:
            raise HTTPException(status_code=503, detail="Fighter service not initialized")
        
        weight_classes = fighter_service.get_weight_classes()
        return {
            "weight_classes": weight_classes,
            "count": len(weight_classes)
        }
    except Exception as e:
        logger.error(f"Weight classes error: {e}")
        raise HTTPException(status_code=400, detail=str(e))

@app.get("/api/v1/weight-classes/{weight_class}/fighters", tags=["Fighters"])
async def get_fighters_by_weight_class(
    weight_class: str,
    skip: int = Query(0, ge=0),
    limit: int = Query(50, le=1000)
):
    """
    Get fighters filtered by weight class, sorted by wins (famous fighters first)
    
    **Parameters:**
    - weight_class: The weight class name (e.g., 'Lightweight', 'Middleweight')
    - skip: Number of records to skip (default: 0)
    - limit: Maximum records to return (default: 50, shows famous fighters first)
    """
    try:
        if not fighter_service:
            raise HTTPException(status_code=503, detail="Fighter service not initialized")
        
        result = fighter_service.get_fighters_by_weight_class(weight_class, skip=skip, limit=limit)
        return result
    except Exception as e:
        logger.error(f"Weight class fighters error: {e}")
        raise HTTPException(status_code=400, detail=str(e))

# ==================== MODEL ENDPOINTS ====================

@app.get("/api/v1/models", tags=["Models"])
async def get_models_info():
    """
    Get information about the ensemble models
    
    **Returns:**
    - models: List of trained models with performance metrics
    - ensemble_strategy: How predictions are combined
    - performance: Overall ensemble performance
    """
    try:
        if not prediction_service:
            raise HTTPException(status_code=503, detail="Prediction service not initialized")
        
        return prediction_service.get_model_info()
    except Exception as e:
        logger.error(f"Model info error: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/v1/models/performance", tags=["Models"])
async def get_model_performance():
    """
    Get detailed performance metrics for all models
    """
    try:
        if not prediction_service:
            raise HTTPException(status_code=503, detail="Prediction service not initialized")
        
        return prediction_service.get_performance_metrics()
    except Exception as e:
        logger.error(f"Performance metrics error: {e}")
        raise HTTPException(status_code=500, detail=str(e))

# ==================== ERROR HANDLERS ====================

@app.exception_handler(HTTPException)
async def http_exception_handler(request, exc):
    """Handle HTTP exceptions"""
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "error": exc.detail,
            "timestamp": datetime.utcnow().isoformat()
        }
    )

@app.exception_handler(Exception)
async def general_exception_handler(request, exc):
    """Handle general exceptions"""
    logger.error(f"Unhandled exception: {exc}")
    return JSONResponse(
        status_code=500,
        content={
            "error": "Internal server error",
            "timestamp": datetime.utcnow().isoformat()
        }
    )

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
