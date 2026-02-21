"""
Pytest tests for Auth API
"""
import pytest
import requests
import os
from datetime import datetime, timedelta

BASE_URL = os.getenv("API_BASE_URL", "http://localhost:5003")
ADMIN_USERNAME = os.getenv("ADMIN_USERNAME", "admin")
ADMIN_PASSWORD = os.getenv("ADMIN_PASSWORD", "admin123")


class TestAuthAPI:
    """Test suite for Auth API endpoints"""
    
    def test_health_check(self):
        """Test health check endpoint"""
        response = requests.get(f"{BASE_URL}/health", timeout=5)
        assert response.status_code == 200
        assert response.json()["status"] == "healthy"
    
    def test_login_success(self):
        """Test successful login"""
        response = requests.post(
            f"{BASE_URL}/api/auth/login",
            json={
                "username": ADMIN_USERNAME,
                "password": ADMIN_PASSWORD
            },
            timeout=5
        )
        assert response.status_code == 200
        data = response.json()
        assert "access_token" in data
        assert "user" in data
        assert data["user"]["username"] == ADMIN_USERNAME
    
    def test_login_invalid_credentials(self):
        """Test login with invalid credentials"""
        response = requests.post(
            f"{BASE_URL}/api/auth/login",
            json={
                "username": "invalid",
                "password": "invalid"
            },
            timeout=5
        )
        assert response.status_code == 401
    
    def test_login_missing_fields(self):
        """Test login with missing fields"""
        response = requests.post(
            f"{BASE_URL}/api/auth/login",
            json={"username": ADMIN_USERNAME},
            timeout=5
        )
        assert response.status_code in [400, 422]
    
    def test_verify_token_valid(self):
        """Test token verification with valid token"""
        # First, get a token
        login_response = requests.post(
            f"{BASE_URL}/api/auth/login",
            json={
                "username": ADMIN_USERNAME,
                "password": ADMIN_PASSWORD
            },
            timeout=5
        )
        assert login_response.status_code == 200
        token = login_response.json()["access_token"]
        
        # Verify token
        response = requests.get(
            f"{BASE_URL}/api/auth/verify",
            headers={"Authorization": f"Bearer {token}"},
            timeout=5
        )
        assert response.status_code == 200
        data = response.json()
        assert "valid" in data or "user" in data
    
    def test_verify_token_invalid(self):
        """Test token verification with invalid token"""
        response = requests.get(
            f"{BASE_URL}/api/auth/verify",
            headers={"Authorization": "Bearer invalid_token"},
            timeout=5
        )
        assert response.status_code == 401
    
    def test_verify_token_missing(self):
        """Test token verification without token"""
        response = requests.get(
            f"{BASE_URL}/api/auth/verify",
            timeout=5
        )
        assert response.status_code == 401
    
    def test_rate_limiting(self):
        """Test rate limiting on login endpoint"""
        # Make multiple rapid requests
        responses = []
        for _ in range(15):  # Should hit rate limit (10/hour)
            try:
                response = requests.post(
                    f"{BASE_URL}/api/auth/login",
                    json={
                        "username": "test",
                        "password": "test"
                    },
                    timeout=2
                )
                responses.append(response.status_code)
            except:
                pass
        
        # At least one should be rate limited (429)
        assert 429 in responses or len([r for r in responses if r == 429]) > 0


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
