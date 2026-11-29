import json
from pathlib import Path
from unittest.mock import MagicMock
from uuid import uuid4

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.exc import IntegrityError, SQLAlchemyError

from sentinel_ai.api.main import app
from sentinel_ai.db import EventRow, session
from sentinel_ai.events import SecurityEvent
from sentinel_ai.synthetic import generate


def test_dataset(tmp_path: Path) -> None:
    generate(tmp_path)
    events = [
        SecurityEvent.model_validate_json(line)
        for line in (tmp_path / "events.jsonl").read_text().splitlines()
    ]
    truth = json.loads((tmp_path / "ground_truth.json").read_text())
    assert {str(e.event_id) for e in events} == {i for s in truth for i in s["event_ids"]}
    assert len(events) == 19
    with pytest.raises(ValueError):
        SecurityEvent.model_validate({**events[0].model_dump(), "timestamp": "2025-01-01T00:00:00"})


def test_api(tmp_path: Path) -> None:
    generate(tmp_path)
    payload = json.loads((tmp_path / "events.jsonl").read_text().splitlines()[0])
    db = MagicMock()
    app.dependency_overrides[session] = lambda: db
    try:
        client = TestClient(app)
        assert client.post("/api/v1/events", json=payload).status_code == 201
        assert client.post("/api/v1/events", json={}).status_code == 422
        row = EventRow(payload=payload)
        db.get.return_value = row
        assert client.get(f"/api/v1/events/{payload['event_id']}").json() == payload
        db.scalars.return_value = [row]
        assert len(client.get("/api/v1/events?category=authentication").json()) == 1
        assert client.get("/api/v1/events?limit=101").status_code == 422
        db.get.return_value = None
        assert client.get(f"/api/v1/events/{uuid4()}").status_code == 404
        db.commit.side_effect = IntegrityError("", {}, Exception())
        assert client.post("/api/v1/events", json=payload).status_code == 409
        db.scalars.side_effect = SQLAlchemyError()
        assert client.get("/api/v1/events").status_code == 503
    finally:
        app.dependency_overrides.clear()


def test_readiness(monkeypatch: pytest.MonkeyPatch) -> None:
    mock = MagicMock()
    monkeypatch.setattr("sentinel_ai.api.main.engine", lambda: mock)
    client = TestClient(app)
    assert client.get("/ready").status_code == 200
    mock.connect.side_effect = SQLAlchemyError()
    assert client.get("/ready").status_code == 503
