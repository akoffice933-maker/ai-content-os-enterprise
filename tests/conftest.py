"""
Pytest configuration and fixtures
"""
import pytest
import os
import sys

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


@pytest.fixture(scope="session")
def api_base_url():
    """Base URL for API tests"""
    return os.getenv("API_BASE_URL", "http://localhost")


@pytest.fixture(scope="session")
def auth_token():
    """Get authentication token for tests"""
    import requests
    
    auth_url = os.getenv("AUTH_API_URL", "http://localhost:5003")
    username = os.getenv("ADMIN_USERNAME", "admin")
    password = os.getenv("ADMIN_PASSWORD", "admin123")
    
    try:
        response = requests.post(
            f"{auth_url}/api/auth/login",
            json={"username": username, "password": password},
            timeout=5
        )
        if response.status_code == 200:
            return response.json()["access_token"]
    except:
        pass
    
    return None


@pytest.fixture(autouse=True)
def skip_if_no_services():
    """Skip tests if services are not available"""
    import requests
    
    try:
        # Try to connect to health endpoint
        requests.get("http://localhost:5000/health", timeout=2)
    except:
        pytest.skip("Services are not running. Start with: make up")
