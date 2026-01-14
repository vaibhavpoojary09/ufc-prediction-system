#!/usr/bin/env python
"""
Simple test script for weight classes endpoint
"""

import requests
import json
import time

print("Waiting for backend to be ready...")
time.sleep(4)

try:
    print("\n1. Testing weight-classes endpoint...")
    response = requests.get("http://localhost:8000/api/v1/weight-classes", timeout=5)
    print(f"Status Code: {response.status_code}")
    print(f"Response: {json.dumps(response.json(), indent=2)}")
    
    if response.status_code == 200:
        weight_classes = response.json().get("weight_classes", [])
        print(f"\nFound {len(weight_classes)} weight classes")
        
        if weight_classes:
            first_class = weight_classes[0]
            print(f"\n2. Testing fighters by weight class: {first_class}")
            resp2 = requests.get(
                f"http://localhost:8000/api/v1/weight-classes/{first_class}/fighters",
                params={"skip": 0, "limit": 10},
                timeout=5
            )
            print(f"Status Code: {resp2.status_code}")
            print(f"Response: {json.dumps(resp2.json(), indent=2)}")
    
except requests.exceptions.RequestException as e:
    print(f"Error: {e}")
except Exception as e:
    print(f"Unexpected error: {e}")
