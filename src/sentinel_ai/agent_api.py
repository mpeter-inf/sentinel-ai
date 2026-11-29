from os import environ
from uuid import UUID

from fastapi import APIRouter, HTTPException
from sqlalchemy import JSON, String, text
from sqlalchemy.orm import Mapped, Session, mapped_column

from sentinel_ai.agent_core import Gateway, HTTPGateway, MockGateway, Report, Scope, investigate
from sentinel_ai.db import Base, engine
from sentinel_ai.investigation import InvestigationTools


class RunRow(Base):
    __tablename__ = "investigation_runs"
    run_id: Mapped[str] = mapped_column(String(36), primary_key=True)
    report: Mapped[dict[str, object]] = mapped_column(JSON)


def gateway() -> Gateway:
    provider = environ.get("SENTINEL_LLM_PROVIDER", "mock")

    if provider == "mock":
        return MockGateway()

    if provider == "openai":
        return HTTPGateway(
            "openai",
            environ["SENTINEL_LLM_MODEL"],
            environ.get("OPENAI_API_KEY", ""),
        )

    if provider == "ollama":
        return HTTPGateway(
            "ollama",
            environ["SENTINEL_LLM_MODEL"],
            "",
        )

    raise ValueError("Unsupported provider")


router = APIRouter(prefix="/api/v1/investigations")


@router.post("", response_model=Report, status_code=201)
def create(scope: Scope) -> Report:
    with Session(engine()) as db:
        db.execute(text("SET TRANSACTION READ ONLY"))
        db.execute(text("SET LOCAL ROLE sentinel_investigator"))
        db.execute(text("SET LOCAL statement_timeout = '3000ms'"))
        report = investigate(scope, InvestigationTools(db), gateway())
    with Session(engine()) as db:
        db.add(RunRow(run_id=str(report.run_id), report=report.model_dump(mode="json")))
        db.commit()
    return report


@router.get("/{run_id}", response_model=Report)
def retrieve(run_id: UUID) -> Report:
    with Session(engine()) as db:
        row = db.get(RunRow, str(run_id))
        if row is None:
            raise HTTPException(status_code=404, detail="Run not found")
        return Report.model_validate(row.report)
