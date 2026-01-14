"""
StrikeSense ML Module
UFC Fight Outcome Prediction Ensemble
"""

from pathlib import Path

__version__ = "1.0.0"
__author__ = "StrikeSense Team"

# Module exports
from .data_preparation import UFCDataPreparation
from .feature_engineering import UFCFeatureEngineer
from .train import UFCModelEnsemble
from .inference import UFCPredictor, predict_ensemble
from .evaluate import UFCModelEvaluator

__all__ = [
    "UFCDataPreparation",
    "UFCFeatureEngineer",
    "UFCModelEnsemble",
    "UFCPredictor",
    "predict_ensemble",
    "UFCModelEvaluator",
]
