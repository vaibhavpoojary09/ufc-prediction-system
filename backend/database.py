"""
Database configuration - Using file-based JSON storage for Python 3.14 compatibility
"""

import json
import os
from pathlib import Path
from datetime import datetime
from typing import Optional, List, Dict, Any

# Database file path
DB_DIR = Path(__file__).parent.parent / "data"
DB_DIR.mkdir(exist_ok=True)
DB_FILE = DB_DIR / "strikesense.json"

class Database:
    """Simple JSON-based database"""
    
    def __init__(self):
        self.db_file = DB_FILE
        self.data = self._load()
    
    def _load(self) -> Dict:
        """Load database from file"""
        if self.db_file.exists():
            try:
                with open(self.db_file, 'r') as f:
                    return json.load(f)
            except:
                return {"predictions": [], "fighters": []}
        return {"predictions": [], "fighters": []}
    
    def _save(self):
        """Save database to file"""
        with open(self.db_file, 'w') as f:
            json.dump(self.data, f, indent=2, default=str)
    
    def add_prediction(self, prediction: Dict) -> Dict:
        """Add prediction to database"""
        prediction["id"] = len(self.data["predictions"]) + 1
        prediction["created_at"] = datetime.now().isoformat()
        self.data["predictions"].append(prediction)
        self._save()
        return prediction
    
    def get_predictions(self, skip: int = 0, limit: int = 50) -> tuple:
        """Get predictions with pagination"""
        total = len(self.data["predictions"])
        predictions = self.data["predictions"][skip:skip + limit]
        return predictions, total
    
    def get_stats(self) -> Dict:
        """Get prediction statistics"""
        predictions = self.data["predictions"]
        if not predictions:
            return {
                "total_predictions": 0,
                "average_confidence": 0,
                "most_predicted_fighter": None,
                "most_predicted_count": 0
            }
        
        # Calculate average confidence
        avg_conf = sum(p.get("confidence", 0) for p in predictions) / len(predictions)
        
        # Find most predicted fighter
        fighters = {}
        for p in predictions:
            for fighter in [p.get("fighter1"), p.get("fighter2")]:
                if fighter:
                    fighters[fighter] = fighters.get(fighter, 0) + 1
        
        most_fighter = max(fighters, key=fighters.get) if fighters else None
        most_count = fighters.get(most_fighter, 0) if most_fighter else 0
        
        return {
            "total_predictions": len(predictions),
            "average_confidence": round(avg_conf, 4),
            "most_predicted_fighter": most_fighter,
            "most_predicted_count": most_count
        }

# Global database instance
db = Database()

def init_db():
    """Initialize database"""
    global db
    db = Database()

def get_db():
    """Get database instance - returns generator for FastAPI dependency"""
    yield db
