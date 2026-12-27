from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_health_endpoint_returns_ok() -> None:
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_api_metadata_endpoint() -> None:
    response = client.get("/api/v1/meta")
    assert response.status_code == 200
    assert response.json()["version"] == "0.2.0"
    assert response.json()["service"] == "finnest-api"
