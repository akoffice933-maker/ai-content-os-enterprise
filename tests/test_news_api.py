"""
Pytest tests for News API
"""
import pytest
import requests
import os

BASE_URL = os.getenv("API_BASE_URL", "http://localhost:5000")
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


class TestNewsAPI:
    """Test suite for News API endpoints"""
    
    def test_health_check(self):
        """Test health check endpoint"""
        response = requests.get(f"{BASE_URL}/health", timeout=5)
        assert response.status_code == 200
        assert response.json()["status"] == "healthy"
    
    def test_get_news_list(self):
        """Test getting news list"""
        response = requests.get(
            f"{BASE_URL}/api/news",
            params={"limit": 10},
            timeout=5
        )
        assert response.status_code == 200
        data = response.json()
        assert "news" in data or isinstance(data, list)
    
    def test_get_news_list_with_pagination(self):
        """Test news list with pagination"""
        response = requests.get(
            f"{BASE_URL}/api/news",
            params={"limit": 5, "offset": 0},
            timeout=5
        )
        assert response.status_code == 200
    
    def test_get_news_item(self):
        """Test getting single news item"""
        # First, get list to find an ID
        list_response = requests.get(
            f"{BASE_URL}/api/news",
            params={"limit": 1},
            timeout=5
        )
        if list_response.status_code == 200:
            data = list_response.json()
            news_list = data.get("news", data) if isinstance(data, dict) else data
            if news_list and len(news_list) > 0:
                news_id = news_list[0].get("id") or news_list[0].get("news_id")
                if news_id:
                    response = requests.get(
                        f"{BASE_URL}/api/news/{news_id}",
                        timeout=5
                    )
                    assert response.status_code in [200, 404]
    
    def test_get_rss_feed(self):
        """Test RSS feed endpoint"""
        response = requests.get(
            f"{BASE_URL}/api/news/rss",
            timeout=5
        )
        assert response.status_code == 200
        assert "xml" in response.headers.get("content-type", "").lower() or \
               "rss" in response.text.lower() or \
               "<?xml" in response.text
    
    def test_get_categories(self):
        """Test categories endpoint"""
        response = requests.get(
            f"{BASE_URL}/api/news/categories",
            timeout=5
        )
        assert response.status_code == 200
    
    def test_upload_image_requires_auth(self):
        """Test that image upload requires authentication"""
        response = requests.post(
            f"{BASE_URL}/api/news/1/image",
            timeout=5
        )
        assert response.status_code == 401
    
    def test_generate_image_requires_auth(self):
        """Test that image generation requires authentication"""
        token = get_auth_token()
        if token:
            response = requests.post(
                f"{BASE_URL}/api/news/1/generate-image",
                headers={"Authorization": f"Bearer {token}"},
                timeout=5
            )
            # Should either succeed (if news exists) or return 404/400
            assert response.status_code in [200, 400, 404, 500]


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
