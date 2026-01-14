#!/usr/bin/env python
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent / "ml"))

from inference import predict_ensemble

print("Testing prediction system...")
try:
    result = predict_ensemble('Conor McGregor', 'Dustin Poirier')
    print("\n[SUCCESS] Prediction completed!")
    print(f"Winner: {result['winner']}")
    print(f"Confidence: {result['confidence']:.2%}")
    print(f"Model votes: {result.get('model_votes', {})}")
except Exception as e:
    print(f"\n[ERROR] {e}")
    import traceback
    traceback.print_exc()
