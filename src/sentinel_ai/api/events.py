from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from sentinel_ai.db import EventRow, find_event, session
from sentinel_ai.events import SecurityEvent

router = APIRouter(prefix="/api/v1/events", tags=["events"])
Database = Annotated[Session, Depends(session)]


@router.post("", status_code=201)
def ingest(event: SecurityEvent, db: Database) -> SecurityEvent:
    db.add(
        EventRow(
            event_id=str(event.event_id),
            category=event.category,
            timestamp=event.timestamp.isoformat(timespec="microseconds"),
            payload=event.model_dump(mode="json"),
        )
    )
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(409, "Event already exists") from None
    return event


@router.get("")
def list_events(
    db: Database,
    limit: Annotated[int, Query(ge=1, le=100)] = 50,
    offset: Annotated[int, Query(ge=0, le=10000)] = 0,
    category: Annotated[str | None, Query(max_length=32)] = None,
) -> list[SecurityEvent]:
    stmt = select(EventRow)
    if category is not None:
        stmt = stmt.where(EventRow.category == category)
    stmt = stmt.order_by(EventRow.timestamp.desc(), EventRow.event_id).offset(offset).limit(limit)
    return [SecurityEvent.model_validate(row.payload) for row in db.scalars(stmt)]


@router.get("/{event_id}")
def get_event(event_id: UUID, db: Database) -> SecurityEvent:
    row = find_event(db, event_id)
    if row is None:
        raise HTTPException(404, "Event not found")
    return SecurityEvent.model_validate(row.payload)
