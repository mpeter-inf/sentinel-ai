from fastapi.testclient import TestClient

from sentinel_ai.api.main import app


def test_health() -> None:
    with TestClient(app) as client:
        response = client.get("/health")
        assert response.status_code == 200
        assert response.json() == {"status": "ok", "service": "sentinel-ai"}


def test_unknown_route() -> None:
    with TestClient(app) as client:
        assert client.get("/unknown").status_code == 404
