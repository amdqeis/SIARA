from __future__ import annotations

from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_root_health() -> None:
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_api_health() -> None:
    response = client.get("/api/v1/health")

    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_openapi_contains_srs_routes() -> None:
    response = client.get("/openapi.json")

    assert response.status_code == 200
    paths = response.json()["paths"]
    assert "/api/v1/auth/login" in paths
    assert "/api/v1/admin/teachers" in paths
    assert "/api/v1/student/chat-sessions/{id}/messages" in paths
    assert "/api/v1/exports/chat-history/pdf" in paths


def test_placeholder_endpoint_returns_standard_501() -> None:
    response = client.post(
        "/api/v1/auth/login",
        json={"email": "student@example.com", "password": "secret"},
    )

    assert response.status_code == 501
    body = response.json()
    assert body["success"] is False
    assert body["error"]["code"] == "FEATURE_NOT_IMPLEMENTED"
    assert body["error"]["feature"] == "FR-AUTH-001"
