"""Smoke test for the process health check."""

from fastapi.testclient import TestClient

from cardagent.app import create_app


def test_healthz_returns_ok() -> None:
    client = TestClient(create_app())

    response = client.get("/healthz")

    assert response.status_code == 200
    body = response.json()
    assert set(body) == {"status", "version", "search"}
    assert isinstance(body["search"], bool)
    assert body["status"] == "ok"
    assert isinstance(body["version"], str)
    assert body["version"] != ""
