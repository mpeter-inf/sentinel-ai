from collections.abc import Iterator
from functools import lru_cache
from uuid import UUID

from sqlalchemy import JSON, String, create_engine
from sqlalchemy.engine import Engine
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import DeclarativeBase, Mapped, Session, mapped_column

from sentinel_ai.config import settings


class Base(DeclarativeBase):
    pass


class EventRow(Base):
    __tablename__ = "security_events"
    event_id: Mapped[str] = mapped_column(String(36), primary_key=True)
    category: Mapped[str] = mapped_column(String(32), index=True)
    timestamp: Mapped[str] = mapped_column(String(40), index=True)
    payload: Mapped[dict[str, object]] = mapped_column(JSON)


@lru_cache
def engine() -> Engine:
    url = settings().database_url.get_secret_value()
    if not url.startswith("postgresql+psycopg://"):
        raise SQLAlchemyError("Configure SENTINEL_DATABASE_URL for PostgreSQL")
    return create_engine(url, pool_pre_ping=True, connect_args={"connect_timeout": 3})


def session() -> Iterator[Session]:
    with Session(engine()) as db:
        yield db


def find_event(db: Session, event_id: UUID) -> EventRow | None:
    return db.get(EventRow, str(event_id))
