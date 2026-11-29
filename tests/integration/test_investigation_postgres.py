from datetime import UTC, datetime
from uuid import uuid4

import pytest
from sqlalchemy.orm import Session

from sentinel_ai.db import EventRow, engine
from sentinel_ai.detection import detect
from sentinel_ai.events import SecurityEvent
from sentinel_ai.investigation import InvestigationTools, SearchRequest

pytestmark = pytest.mark.integration


def test_database_evidence() -> None:
    now = datetime.now(UTC)
    with Session(engine()) as db:
        events = [
            SecurityEvent.model_validate(
                dict(
                    event_id=uuid4(),
                    timestamp=now,
                    category="authentication",
                    action="login",
                    outcome="failure",
                    host="lab",
                    username="user",
                    source_ip="192.0.2.1",
                    message="untrusted",
                )
            )
            for _ in range(5)
        ]
        for event in events:
            db.add(
                EventRow(
                    event_id=str(event.event_id),
                    category=event.category,
                    timestamp=now.isoformat(timespec="microseconds"),
                    payload=event.model_dump(mode="json"),
                )
            )
        db.flush()
        tools = InvestigationTools(db)
        found = tools.search(SearchRequest(start=now, end=now))
        assert {e.event_id for e in found} == {e.event_id for e in events}
        assert tools.validate(detect(found).findings[0])
        db.rollback()
