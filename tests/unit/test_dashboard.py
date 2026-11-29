from collections.abc import Iterator
from datetime import UTC, datetime
from typing import Literal
from uuid import UUID

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import Session
from sqlalchemy.pool import StaticPool

from sentinel_ai.agent_api import RunRow
from sentinel_ai.agent_core import Report, Scope
from sentinel_ai.api.main import app
from sentinel_ai.db import Base, session
from sentinel_ai.detection import Assessment

Classification = Literal["suspicious", "likely_benign", "inconclusive"]


@pytest.fixture
def database() -> Iterator[Session]:
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(engine)

    try:
        with Session(engine) as db:
            yield db
    finally:
        engine.dispose()


@pytest.fixture
def client(database: Session) -> Iterator[TestClient]:
    app.dependency_overrides[session] = lambda: database

    try:
        with TestClient(app) as test_client:
            yield test_client
    finally:
        app.dependency_overrides.pop(session, None)


def make_report(
    number: int,
    classification: Classification,
) -> Report:
    timestamp = datetime(2025, 1, 1, tzinfo=UTC)

    return Report(
        run_id=UUID(int=number),
        scope=Scope(
            start=timestamp,
            end=timestamp,
            limit=100,
        ),
        assessment=Assessment(
            classification=classification,
            findings=[],
        ),
        evidence_ids=[],
        trace=[
            "triage:plan",
            "tool:search",
            "critic:validate",
            "triage:plan",
        ],
        status=("inconclusive" if classification == "inconclusive" else "complete"),
    )


@pytest.fixture
def reports(database: Session) -> list[Report]:
    items = [
        make_report(1, "suspicious"),
        make_report(2, "suspicious"),
        make_report(3, "likely_benign"),
        make_report(4, "inconclusive"),
    ]

    for report in items:
        database.add(
            RunRow(
                run_id=str(report.run_id),
                report=report.model_dump(mode="json"),
            )
        )

    database.commit()
    return items


def test_dashboard_empty(client: TestClient) -> None:
    response = client.get("/api/v1/dashboard/overview")

    assert response.status_code == 200
    assert response.json() == {
        "events": 0,
        "investigations": 0,
        "classifications": {},
    }

    response = client.get("/api/v1/dashboard/history")

    assert response.status_code == 200
    assert response.json() == {
        "items": [],
        "total": 0,
    }


def test_dashboard_overview(
    client: TestClient,
    reports: list[Report],
) -> None:
    response = client.get("/api/v1/dashboard/overview")

    assert response.status_code == 200
    assert response.json() == {
        "events": 0,
        "investigations": len(reports),
        "classifications": {
            "suspicious": 2,
            "likely_benign": 1,
            "inconclusive": 1,
        },
    }


def test_dashboard_history(
    client: TestClient,
    reports: list[Report],
) -> None:
    response = client.get("/api/v1/dashboard/history")

    assert response.status_code == 200

    payload = response.json()

    assert payload["total"] == len(reports)
    assert payload["items"] == [report.model_dump(mode="json") for report in reports]


def test_dashboard_classification_filter(
    client: TestClient,
    reports: list[Report],
) -> None:
    for classification in (
        "suspicious",
        "likely_benign",
        "inconclusive",
    ):
        response = client.get(
            "/api/v1/dashboard/history",
            params={"classification": classification},
        )

        assert response.status_code == 200

        expected = [
            report.model_dump(mode="json")
            for report in reports
            if report.assessment.classification == classification
        ]

        assert response.json() == {
            "items": expected,
            "total": len(expected),
        }


def test_dashboard_pagination(
    client: TestClient,
    reports: list[Report],
) -> None:
    for offset in (0, 2, 4):
        response = client.get(
            "/api/v1/dashboard/history",
            params={"limit": 2, "offset": offset},
        )

        assert response.status_code == 200
        assert response.json() == {
            "items": [report.model_dump(mode="json") for report in reports[offset : offset + 2]],
            "total": len(reports),
        }


def test_dashboard_filtered_pagination(
    client: TestClient,
    reports: list[Report],
) -> None:
    response = client.get(
        "/api/v1/dashboard/history",
        params={
            "classification": "suspicious",
            "limit": 1,
            "offset": 1,
        },
    )

    assert response.status_code == 200
    assert response.json() == {
        "items": [reports[1].model_dump(mode="json")],
        "total": 2,
    }


@pytest.mark.parametrize(
    "query",
    [
        "limit=0",
        "limit=101",
        "offset=-1",
        "offset=10001",
        "classification=invalid",
    ],
)
def test_dashboard_invalid_parameters(
    client: TestClient,
    query: str,
) -> None:
    response = client.get(f"/api/v1/dashboard/history?{query}")

    assert response.status_code == 422
