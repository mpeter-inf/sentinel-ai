from datetime import UTC, datetime
from unittest.mock import MagicMock
from uuid import uuid4

import pytest
from sqlalchemy.orm import Session

from sentinel_ai.db import EventRow
from sentinel_ai.detection import detect
from sentinel_ai.events import SecurityEvent
from sentinel_ai.investigation import InvestigationTools, SearchRequest


def test_tools() -> None:
    db = MagicMock(spec=Session)
    tools = InvestigationTools(db)
    now = datetime.now(UTC)
    request = SearchRequest(start=now, end=now, limit=5)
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
                message="DROP TABLE",
            )
        )
        for _ in range(5)
    ]
    rows = [EventRow(payload=e.model_dump(mode="json")) for e in events]
    finding = detect(events).findings[0]
    assert not tools.validate(finding)
    db.scalars.return_value = rows
    assert tools.search(request) == events
    assert tools.validate(finding)
    assert not tools.validate(
        finding.model_copy(update={"evidence_ids": (events[0].event_id,) * 2})
    )
    db.get.return_value = rows[0]
    assert tools.evidence(events[0].event_id) == events[0]
    db.get.return_value = None
    assert tools.evidence(uuid4()) is None
    db.scalars.return_value = rows + rows
    with pytest.raises(ValueError):
        tools.search(request)
    with pytest.raises(ValueError):
        SearchRequest(start=now.replace(tzinfo=None), end=now)
    with pytest.raises(ValueError):
        SearchRequest(start=now, end=now.replace(year=now.year - 1))
    db.commit.assert_not_called()
    db.execute.assert_not_called()
