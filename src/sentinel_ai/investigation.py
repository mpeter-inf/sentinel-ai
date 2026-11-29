from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, model_validator
from sqlalchemy import select
from sqlalchemy.orm import Session

from sentinel_ai.db import EventRow
from sentinel_ai.detection import Finding
from sentinel_ai.events import SecurityEvent


class SearchRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")
    start: datetime
    end: datetime
    limit: int = Field(default=100, ge=1, le=1000)

    @model_validator(mode="after")
    def validate_range(self) -> "SearchRequest":
        if self.start.utcoffset() is None or self.end.utcoffset() is None:
            raise ValueError("Timezone required")
        if self.start > self.end:
            raise ValueError("Invalid time range")
        return self


class InvestigationTools:
    def __init__(self, db: Session) -> None:
        self.db = db
        self.retrieved: dict[UUID, SecurityEvent] = {}

    def search(self, request: SearchRequest) -> list[SecurityEvent]:
        from datetime import UTC

        start = request.start.astimezone(UTC).isoformat(timespec="microseconds")
        end = request.end.astimezone(UTC).isoformat(timespec="microseconds")
        stmt = (
            select(EventRow)
            .where(EventRow.timestamp >= start, EventRow.timestamp <= end)
            .order_by(EventRow.timestamp, EventRow.event_id)
            .limit(request.limit + 1)
        )
        events = [SecurityEvent.model_validate(row.payload) for row in self.db.scalars(stmt)]
        if len(events) > request.limit:
            raise ValueError("Window exceeds limit; narrow the time range")
        self.retrieved.update((e.event_id, e) for e in events)
        return events

    def evidence(self, event_id: UUID) -> SecurityEvent | None:
        row = self.db.get(EventRow, str(event_id))
        if row is None:
            return None
        event = SecurityEvent.model_validate(row.payload)
        self.retrieved[event_id] = event
        return event

    def validate(self, finding: Finding) -> bool:
        return len(set(finding.evidence_ids)) == len(finding.evidence_ids) and all(
            event_id in self.retrieved for event_id in finding.evidence_ids
        )
