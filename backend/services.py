"""
Business logic services
"""

import sys
from pathlib import Path
import logging
import json
from typing import List, Dict, Optional
import pandas as pd

logger = logging.getLogger(__name__)

class PredictionService:
    """Handles prediction logic"""
    
    def __init__(self, base_path: str):
        """Initialize prediction service with ML models"""
        self.base_path = base_path
        
        # Add ml to path
        ml_dir = Path(base_path) / "ml"
        sys.path.insert(0, str(ml_dir))
        
        try:
            from inference import predict_ensemble, UFCPredictor
            
            models_path = str(Path(base_path) / "saved_models")
            preprocessing_path = str(Path(base_path) / "saved_preprocessing")
            
            # Find fighters CSV
            fighters_files = list(Path(base_path).glob("**/ufc-fighters-statistics.csv"))
            if not fighters_files:
                raise FileNotFoundError("Fighter statistics file not found")
            
            fighters_path = str(fighters_files[0])
            
            self.predictor = UFCPredictor(
                models_path=models_path,
                preprocessing_path=preprocessing_path,
                fighters_path=fighters_path,
                top_n=5
            )
            
            self.predict_ensemble = predict_ensemble
            logger.info("Prediction service initialized")
        except Exception as e:
            logger.error(f"Failed to initialize prediction service: {e}")
            raise
    
    def predict(self, fighter1: str, fighter2: str) -> Dict:
        """
        Make a prediction for a fight
        
        Args:
            fighter1: First fighter name
            fighter2: Second fighter name
            
        Returns:
            Dictionary with prediction results
        """
        try:
            result = self.predictor.predict_ensemble(fighter1, fighter2)
            return {
                "winner": result.get("winner"),
                "confidence": result.get("confidence", 0),
                "fighter1_prob": result.get("fighter1_prob", 0),
                "fighter2_prob": result.get("fighter2_prob", 0),
                "model_votes": result.get("model_votes", {}),
                "timestamp": result.get("timestamp")
            }
        except Exception as e:
            logger.error(f"Prediction failed: {e}")
            raise
    
    def get_model_info(self) -> Dict:
        """Get information about the models"""
        try:
            models_path = Path(self.base_path) / "saved_models"
            results_file = models_path / "model_results.csv"
            
            import pandas as pd
            if results_file.exists():
                df = pd.read_csv(results_file)
                models = df.to_dict('records')
            else:
                models = []
            
            return {
                "ensemble_type": "5-model ensemble",
                "models": models,
                "strategy": "averaged_probabilities",
                "models_count": len(models)
            }
        except Exception as e:
            logger.error(f"Error getting model info: {e}")
            return {"error": str(e)}
    
    def get_performance_metrics(self) -> Dict:
        """Get performance metrics for all models"""
        try:
            models_path = Path(self.base_path) / "saved_models"
            results_file = models_path / "model_results.csv"
            
            if results_file.exists():
                df = pd.read_csv(results_file)
                
                return {
                    "models": df.to_dict('records'),
                    "best_model": df.loc[df["ROC-AUC"].idxmax()].to_dict(),
                    "ensemble_stats": {
                        "mean_accuracy": float(df["Accuracy"].mean()),
                        "mean_roc_auc": float(df["ROC-AUC"].mean()),
                        "mean_log_loss": float(df["Log Loss"].mean()),
                        "std_accuracy": float(df["Accuracy"].std()),
                        "std_roc_auc": float(df["ROC-AUC"].std())
                    }
                }
            else:
                return {"error": "No model results found"}
        except Exception as e:
            logger.error(f"Error getting performance metrics: {e}")
            return {"error": str(e)}

class FighterService:
    """Handles fighter data"""
    
    def __init__(self, base_path: str):
        """Initialize fighter service"""
        self.base_path = base_path
        self.fighters_df = None
        self._load_fighters()
        logger.info("Fighter service initialized")
    
    def _load_fighters(self):
        """Load fighter data"""
        try:
            # Find fighters CSV
            fighters_files = list(Path(self.base_path).glob("**/ufc-fighters-statistics.csv"))
            if not fighters_files:
                raise FileNotFoundError("Fighter statistics file not found")
            
            self.fighters_df = pd.read_csv(fighters_files[0])
            logger.info(f"Loaded {len(self.fighters_df)} fighters")
        except Exception as e:
            logger.error(f"Failed to load fighters: {e}")
            raise
    
    def get_all_fighters(self) -> List[str]:
        """Get list of all fighters"""
        if self.fighters_df is not None:
            return self.fighters_df.get("name", []).tolist()
        return []
    
    def get_weight_classes(self) -> List[str]:
        """Get list of all unique weight classes"""
        if self.fighters_df is not None:
            weight_classes = sorted(self.fighters_df.get("weight_class", []).unique().tolist())
            return weight_classes
        return []
    
    def get_fighters_by_weight_class(self, weight_class: str, skip: int = 0, limit: int = 50) -> Dict:
        """Get fighters filtered by weight class, sorted by wins (most famous first)"""
        if self.fighters_df is None:
            return {"weight_class": weight_class, "fighters": [], "total": 0}
        
        try:
            # Filter by weight class
            filtered = self.fighters_df[self.fighters_df["weight_class"] == weight_class].copy()
            
            # Ensure wins column exists and is numeric
            if "wins" in filtered.columns:
                filtered['wins'] = pd.to_numeric(filtered['wins'], errors='coerce').fillna(0)
                filtered = filtered.sort_values('wins', ascending=False, na_position='last')
            
            total = len(filtered)
            
            # Get paginated results
            fighters = filtered["name"].iloc[skip:skip+limit].tolist()
            
            return {
                "weight_class": weight_class,
                "total": total,
                "skip": skip,
                "limit": limit,
                "fighters": fighters
            }
        except Exception as e:
            logger.error(f"Error in get_fighters_by_weight_class: {e}")
            # Return basic data without sorting if there's an error
            filtered = self.fighters_df[self.fighters_df["weight_class"] == weight_class]
            fighters = filtered["name"].iloc[skip:skip+limit].tolist()
            return {
                "weight_class": weight_class,
                "total": len(filtered),
                "skip": skip,
                "limit": limit,
                "fighters": fighters
            }
    
    def list_fighters(self, skip: int = 0, limit: int = 50) -> List[str]:
        """Get paginated fighter list"""
        if self.fighters_df is None:
            return []
        
        fighters = self.fighters_df["name"].iloc[skip:skip+limit].tolist()
        return fighters
    
    def search(self, query: str) -> List[Dict]:
        """Search for fighters by name"""
        if self.fighters_df is None:
            return []
        
        query_lower = query.lower()
        mask = self.fighters_df["name"].str.lower().str.contains(query_lower, na=False)
        results = self.fighters_df[mask].to_dict('records')
        
        return results[:10]  # Return top 10 results
    
    def get_fighter_stats(self, fighter_name: str) -> Optional[Dict]:
        """Get detailed stats for a fighter"""
        if self.fighters_df is None:
            return None
        
        # Try exact match first
        fighter = self.fighters_df[self.fighters_df["Fighter"] == fighter_name]
        
        # If not found, try case-insensitive match
        if fighter.empty:
            fighter = self.fighters_df[
                self.fighters_df["Fighter"].str.lower() == fighter_name.lower()
            ]
        
        if fighter.empty:
            return None
        
        stats = fighter.iloc[0].to_dict()
        
        # Calculate derived stats
        wins = stats.get("Wins", 0)
        losses = stats.get("Losses", 0)
        total = wins + losses
        
        return {
            "name": stats.get("Fighter", fighter_name),
            "stats": stats,
            "win_rate": wins / total if total > 0 else 0,
            "total_fights": total,
            "record": f"{wins}-{losses}"
        }

class AnalyticsService:
    """Handles analytics and reporting"""
    
    @staticmethod
    def calculate_prediction_stats(predictions: List[Dict]) -> Dict:
        """Calculate statistics from predictions"""
        if not predictions:
            return {"total": 0}
        
        total = len(predictions)
        avg_confidence = sum(p.get("confidence", 0) for p in predictions) / total
        
        # Count predictions per fighter
        fighter_counts = {}
        for p in predictions:
            fighter1 = p.get("fighter1")
            fighter2 = p.get("fighter2")
            
            if fighter1:
                fighter_counts[fighter1] = fighter_counts.get(fighter1, 0) + 1
            if fighter2:
                fighter_counts[fighter2] = fighter_counts.get(fighter2, 0) + 1
        
        return {
            "total_predictions": total,
            "average_confidence": round(avg_confidence, 4),
            "most_predicted_fighters": sorted(
                fighter_counts.items(),
                key=lambda x: x[1],
                reverse=True
            )[:5]
        }
    
    @staticmethod
    def get_model_comparison(model_results: List[Dict]) -> Dict:
        """Compare model performance"""
        if not model_results:
            return {}
        
        df = pd.DataFrame(model_results)
        
        return {
            "best_by_accuracy": df.loc[df["Accuracy"].idxmax()].to_dict(),
            "best_by_roc_auc": df.loc[df["ROC-AUC"].idxmax()].to_dict(),
            "best_by_log_loss": df.loc[df["Log Loss"].idxmin()].to_dict(),
            "average_metrics": {
                "accuracy": float(df["Accuracy"].mean()),
                "roc_auc": float(df["ROC-AUC"].mean()),
                "log_loss": float(df["Log Loss"].mean())
            }
        }
