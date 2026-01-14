"""
Backend tests
"""

import pytest
from fastapi.testclient import TestClient
import sys
from pathlib import Path

# Add backend to path
sys.path.insert(0, str(Path(__file__).parent))

from main import app

client = TestClient(app)

class TestHealth:
    """Test health endpoints"""
    
    def test_health_check(self):
        """Test health check endpoint"""
        response = client.get("/health")
        assert response.status_code == 200
        assert response.json()["status"] == "healthy"
    
    def test_status(self):
        """Test status endpoint"""
        response = client.get("/status")
        assert response.status_code == 200
        assert response.json()["status"] == "operational"

class TestPredictions:
    """Test prediction endpoints"""
    
    def test_predict_valid_fighters(self):
        """Test prediction with valid fighters"""
        response = client.post(
            "/api/v1/predict",
            json={
                "fighter1": "Conor McGregor",
                "fighter2": "Dustin Poirier"
            }
        )
        assert response.status_code == 200
        data = response.json()
        assert "winner" in data
        assert "confidence" in data
        assert 0 <= data["confidence"] <= 1
    
    def test_predict_missing_fighter(self):
        """Test prediction with missing fighter"""
        response = client.post(
            "/api/v1/predict",
            json={
                "fighter1": "Unknown Fighter",
                "fighter2": "Dustin Poirier"
            }
        )
        assert response.status_code in [400, 404]
    
    def test_prediction_history(self):
        """Test prediction history"""
        response = client.get("/api/v1/predictions/history")
        assert response.status_code == 200
        data = response.json()
        assert "predictions" in data
        assert "total" in data
    
    def test_prediction_stats(self):
        """Test prediction stats"""
        response = client.get("/api/v1/predictions/stats")
        assert response.status_code == 200
        data = response.json()
        assert "total_predictions" in data

class TestFighters:
    """Test fighter endpoints"""
    
    def test_list_fighters(self):
        """Test listing fighters"""
        response = client.get("/api/v1/fighters?skip=0&limit=10")
        assert response.status_code == 200
        data = response.json()
        assert "fighters" in data
        assert "total" in data
    
    def test_search_fighters(self):
        """Test searching fighters"""
        response = client.get("/api/v1/fighters/search?q=McGregor")
        assert response.status_code == 200
        data = response.json()
        assert "fighters" in data
        assert "count" in data
    
    def test_get_fighter(self):
        """Test getting fighter details"""
        response = client.get("/api/v1/fighters/Conor%20McGregor")
        assert response.status_code in [200, 404]

class TestModels:
    """Test model endpoints"""
    
    def test_get_models_info(self):
        """Test getting models info"""
        response = client.get("/api/v1/models")
        assert response.status_code == 200
        data = response.json()
        assert "models" in data or "ensemble_type" in data
    
    def test_get_performance(self):
        """Test getting model performance"""
        response = client.get("/api/v1/models/performance")
        assert response.status_code == 200
        data = response.json()
        assert "models" in data or "ensemble_stats" in data

if __name__ == "__main__":
    pytest.main([__file__, "-v"])
