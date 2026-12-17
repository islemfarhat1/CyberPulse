from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


def test_metrics_endpoint():
    response = client.get("/metrics")
    assert response.status_code == 200
    assert "http_requests_total" in response.text


def test_request_id_header():
    response = client.get("/health")
    assert "x-request-id" in response.headers


def test_request_id_uniqueness():
    first = client.get("/health")
    second = client.get("/health")

    assert first.headers["x-request-id"] != second.headers["x-request-id"]


def test_http_request_metrics():
    client.get("/threats?limit=0")

    response = client.get("/metrics")

    assert 'http_requests_total{handler="/threats",method="GET",status="4xx"}' in response.text


def test_latency_metrics():
    client.get("/news?limit=0")

    response = client.get("/metrics")

    assert "http_request_duration_seconds_count" in response.text
    assert "http_request_duration_seconds_sum" in response.text