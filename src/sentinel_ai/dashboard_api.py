from typing import Annotated, Literal

from fastapi import APIRouter, Depends, Query
from pydantic import BaseModel
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from sentinel_ai.agent_api import RunRow
from sentinel_ai.agent_core import Report
from sentinel_ai.db import EventRow, session

router = APIRouter(prefix="/api/v1/dashboard", tags=["dashboard"])
Database = Annotated[Session, Depends(session)]
Classification = Literal["suspicious", "likely_benign", "inconclusive"]


class History(BaseModel):
    items: list[Report]
    total: int


class Overview(BaseModel):
    events: int
    investigations: int
    classifications: dict[str, int]


@router.get("/history")
def history(
    db: Database,
    limit: Annotated[int, Query(ge=1, le=100)] = 20,
    offset: Annotated[int, Query(ge=0, le=10000)] = 0,
    classification: Classification | None = None,
) -> History:
    stmt = select(RunRow)
    count = select(func.count()).select_from(RunRow)
    if classification is not None:
        condition = RunRow.report["assessment"]["classification"].as_string() == classification
        stmt = stmt.where(condition)
        count = count.where(condition)
    rows = db.scalars(stmt.order_by(RunRow.run_id).offset(offset).limit(limit))
    return History(
        items=[Report.model_validate(row.report) for row in rows], total=db.scalar(count) or 0
    )


@router.get("/overview")
def overview(db: Database) -> Overview:
    classification = RunRow.report["assessment"]["classification"].as_string()
    rows = db.execute(select(classification, func.count()).group_by(classification))
    counts: dict[str, int] = {}
    for key, value in rows:
        if not isinstance(value, int):
            raise TypeError("Expected an integer classification count")
        counts[str(key)] = value
    return Overview(
        events=db.scalar(select(func.count()).select_from(EventRow)) or 0,
        investigations=sum(counts.values()),
        classifications=counts,
    )
