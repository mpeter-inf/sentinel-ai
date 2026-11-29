import json
import os
from pathlib import Path
from uuid import uuid4

import pytest
from fastapi.testclient import TestClient

from sentinel_ai.api.main import app
from sentinel_ai.synthetic import generate

pytestmark = pytest.mark.integration


def test_postgres_roundtrip(tmp_path: Path) -> None:
    if not os.environ.get("SENTINEL_DATABASE_URL"):
        pytest.fail("Set test database URL", pytrace=False)
    generate(tmp_path)
    payload = json.loads((tmp_path / "events.jsonl").read_text().splitlines()[0])
    payload["event_id"] = str(uuid4())
    client = TestClient(app)
    assert client.get("/ready").status_code == 200
    assert client.post("/api/v1/events", json=payload).status_code == 201
    assert client.post("/api/v1/events", json=payload).status_code == 409
    assert client.get(f"/api/v1/events/{payload['event_id']}").json() == payload
    assert client.get("/api/v1/events?category=authentication").status_code == 200
