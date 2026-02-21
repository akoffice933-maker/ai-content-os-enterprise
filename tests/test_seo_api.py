"""
Pytest tests for SEO API
"""
import pytest
import requests
import os

BASE_URL = os.getenv("API_BASE_URL", "http://localhost:5002")
AUTH_BASE_URL = os.getenv("AUTH_API_URL", "http://localhost:5003")
ADMIN_USERNAME = os.getenv("ADMIN_USERNAME", "admin")
ADMIN_PASSWORD = os.getenv("ADMIN_PASSWORD", "admin123")


def get_auth_token():
    """Helper to get authentication token"""
    response = requests.post(
        f"{AUTH_BASE_URL}/api/auth/login",
        json={
            "username": ADMIN_USERNAME,
            "password": ADMIN_PASSWORD
        },
        timeout=5
    )
    if response.status_code == 200:
        return response.json()["access_token"]
    return None


class TestSEOAPI:
    """Test suite for SEO API endpoints"""
    
    def test_health_check(self):
        """Test health check endpoint"""
        response = requests.get(f"{BASE_URL}/health", timeout=5)
        assert response.status_code == 200
        assert response.json()["status"] == "healthy"
    
    def test_check_seo_requires_auth(self):
        """Test that SEO check requires authentication"""
        response = requests.post(
            f"{BASE_URL}/api/seo/check/1",
            timeout=5
        )
        assert response.status_code == 401
    
    def test_get_seo_metrics_requires_auth(self):
        """Test that getting SEO metrics requires authentication"""
        response = requests.get(
            f"{BASE_URL}/api/seo/news/1",
            timeout=5
        )
        assert response.status_code == 401
    
    def test_check_duplicates_requires_auth(self):
        """Test that checking duplicates requires authentication"""
        response = requests.get(
            f"{BASE_URL}/api/seo/duplicates/1",
            timeout=5
        )
        assert response.status_code == 401
    
    def test_check_seo_with_auth(self):
        """Test SEO check with valid authentication"""
        token = get_auth_token()
        if not token:
            pytest.skip("Could not get auth token")
        
        response = requests.post(
            f"{BASE_URL}/api/seo/check/1",
            headers={"Authorization": f"Bearer {token}"},
            timeout=10
        )
        # Should either succeed or return 404 if news doesn't exist
        assert response.status_code in [200, 404, 400]
    
    def test_get_seo_metrics_with_auth(self):
        """Test getting SEO metrics with valid authentication"""
        token = get_auth_token()
        if not token:
            pytest.skip("Could not get auth token")
        
        response = requests.get(
            f"{BASE_URL}/api/seo/news/1",
            headers={"Authorization": f"Bearer {token}"},
            timeout=5
        )
        # Should either succeed or return 404 if metrics don't exist
        assert response.status_code in [200, 404]


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
