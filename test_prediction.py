#!/usr/bin/env python
"""
Test prediction script
"""

import sys
from pathlib import Path

# Add ml directory to path
ml_dir = Path(__file__).parent / "ml"
sys.path.insert(0, str(ml_dir))

try:
    from inference import predict_ensemble
    print("Import successful")

    result = predict_ensemble('Conor McGregor', 'Dustin Poirier')
    print("Prediction successful!")
    print(f"Winner: {result['winner']}")
    print(f"Confidence: {result['confidence']:.2f}")
    print(f"Fighter1 Prob: {result['fighter1_prob']:.2f}")
    print(f"Fighter2 Prob: {result['fighter2_prob']:.2f}")

except Exception as e:
    print(f"Error: {e}")
    import traceback
    traceback.print_exc()