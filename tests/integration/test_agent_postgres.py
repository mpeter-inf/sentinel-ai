from datetime import UTC, datetime

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import text
from sqlalchemy.exc import DBAPIError
from sqlalchemy.orm import Session

from sentinel_ai.api.main import app
from sentinel_ai.db import engine

pytestmark = pytest.mark.integration


def test_investigation_persistence_and_role() -> None:
    now = datetime.now(UTC).isoformat()
    client = TestClient(app)
    response = client.post("/api/v1/investigations", json={"start": now, "end": now})
    assert response.status_code == 201
    report = response.json()
    assert client.get(f"/api/v1/investigations/{report['run_id']}").json() == report
    with Session(engine()) as db:
        db.execute(text("SET LOCAL ROLE sentinel_investigator"))
        with pytest.raises(DBAPIError):
            db.execute(text("DELETE FROM security_events WHERE false"))
