#!/usr/bin/env python
"""
StrikeSense - UFC Fight Prediction System
Quick Demo - Test the trained models
"""

from ml.inference import predict_ensemble
import json

print("=" * 80)
print("STRIKESENSE - UFC FIGHT PREDICTION DEMO")
print("=" * 80)

# Test predictions with different fighter pairs
test_matchups = [
    ("Conor McGregor", "Dustin Poirier"),
    ("Israel Adesanya", "Alex Pereira"),
    ("Kamaru Usman", "Leon Edwards"),
    ("Amanda Nunes", "Julianna Pena"),
]

print("\nTesting predictions with trained models...\n")

for fighter1, fighter2 in test_matchups:
    try:
        result = predict_ensemble(fighter1, fighter2)
        
        if result['winner']:
            print(f"Match: {fighter1} vs {fighter2}")
            print(f"  Predicted Winner: {result['winner']}")
            print(f"  Confidence: {result['confidence']:.2%}")
            print(f"  Fighter1 Win Probability: {result.get('fighter1_prob', 'N/A'):.2%}")
            print(f"  Fighter2 Win Probability: {result.get('fighter2_prob', 'N/A'):.2%}")
            print(f"  Model Votes: {[f'{v:.2f}' for v in result['model_votes']]}")
            print()
    except Exception as e:
        print(f"Could not predict {fighter1} vs {fighter2}: {str(e)}\n")

print("=" * 80)
print("Demo complete! Check data/predictions.json for full history")
print("=" * 80)
print("\nNext steps:")
print("1. Start API: uvicorn api:app --reload")
print("2. View predictions: cat data/predictions.json")
print("3. Build React frontend")
print("=" * 80)
