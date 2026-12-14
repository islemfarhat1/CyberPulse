from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


def test_health():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "healthy"}


def test_invalid_limit():
    response = client.get("/vulnerabilities?limit=0")
    assert response.status_code == 422


def test_excessive_limit():
    response = client.get("/vulnerabilities?limit=100")
    assert response.status_code == 422