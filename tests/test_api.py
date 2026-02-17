"""Tests for API endpoints"""
import pytest
from fastapi.testclient import TestClient
from src.api.server import app

client = TestClient(app)


class TestHealthEndpoint:
    """Test health check endpoint"""
    
    def test_health_check(self):
        """Test health check returns 200"""
        response = client.get("/health")
        assert response.status_code == 200
        assert "status" in response.json()
        assert response.json()["status"] == "healthy"


class TestDiscoveryEndpoint:
    """Test causal discovery endpoint"""
    
    def test_discovery_without_api_key(self):
        """Test discovery endpoint requires API key"""
        data = {
            "data": [[1, 2], [3, 4]],
            "algorithm": "pc"
        }
        response = client.post("/api/v1/discover", json=data)
        assert response.status_code == 401
    
    def test_discovery_with_invalid_algorithm(self):
        """Test discovery with invalid algorithm"""
        data = {
            "data": [[1, 2], [3, 4]],
            "algorithm": "invalid"
        }
        headers = {"X-API-Key": "sk-test-key"}
        response = client.post("/api/v1/discover", json=data, headers=headers)
        assert response.status_code == 422
    
    def test_list_algorithms(self):
        """Test listing available algorithms"""
        response = client.get("/api/v1/algorithms")
        assert response.status_code == 200
        assert "algorithms" in response.json()
        assert len(response.json()["algorithms"]) > 0


class TestDatasetEndpoint:
    """Test dataset endpoints"""
    
    def test_list_datasets(self):
        """Test listing available datasets"""
        response = client.get("/api/v1/datasets")
        assert response.status_code == 200
        assert "datasets" in response.json()


class TestEvaluationEndpoint:
    """Test evaluation endpoint"""
    
    def test_evaluation_without_api_key(self):
        """Test evaluation requires API key"""
        data = {
            "predicted_graph": [[0, 1], [0, 0]],
            "true_graph": [[0, 1], [0, 0]]
        }
        response = client.post("/api/v1/evaluate", json=data)
        assert response.status_code == 401
