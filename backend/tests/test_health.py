from fastapi.testclient import TestClient

from app.main import app, WorkspaceCreate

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


def test_duplicate_personal_workspace_import_is_opt_in() -> None:
    normal = WorkspaceCreate(name="Personal", kind="Personal")
    imported = WorkspaceCreate(name="Personal", kind="Personal", allow_duplicate_personal=True)
    assert normal.allow_duplicate_personal is False
    assert imported.allow_duplicate_personal is True
