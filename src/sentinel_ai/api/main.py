from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError

from sentinel_ai.agent_api import router as investigation_router
from sentinel_ai.api.events import router
from sentinel_ai.dashboard_api import router as dashboard_router
from sentinel_ai.db import engine


class HealthResponse(BaseModel):
    status: str
    service: str


app = FastAPI(title="SentinelAI", version="0.1.0")
app.include_router(router)
app.include_router(investigation_router)
app.include_router(dashboard_router)


@app.get("/health", response_model=HealthResponse)
def health() -> HealthResponse:
    """Return process liveness, not downstream readiness."""
    return HealthResponse(status="ok", service="sentinel-ai")


@app.exception_handler(SQLAlchemyError)
async def database_error(request: Request, exc: SQLAlchemyError) -> JSONResponse:
    return JSONResponse(status_code=503, content={"detail": "Database unavailable"})


@app.get("/ready")
def ready() -> JSONResponse:
    try:
        with engine().connect() as connection:
            connection.execute(text("SELECT event_id FROM security_events LIMIT 1"))
    except (SQLAlchemyError, ValueError):
        return JSONResponse(status_code=503, content={"status": "not_ready"})
    return JSONResponse(content={"status": "ready"})
