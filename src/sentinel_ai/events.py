from datetime import UTC, datetime
from ipaddress import IPv4Address, IPv6Address
from typing import Literal
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, field_validator


class SecurityEvent(BaseModel):
    model_config = ConfigDict(extra="forbid")
    event_id: UUID
    timestamp: datetime
    category: Literal["authentication", "network", "endpoint"]
    action: str = Field(min_length=1, max_length=80)
    outcome: Literal["success", "failure", "unknown"]
    host: str = Field(min_length=1, max_length=253)
    username: str | None = Field(default=None, max_length=128)
    source_ip: IPv4Address | IPv6Address | None = None
    message: str = Field(max_length=2048)

    @field_validator("timestamp")
    @classmethod
    def utc_timestamp(cls, value: datetime) -> datetime:
        if value.utcoffset() is None:
            raise ValueError("timestamp must include timezone")
        return value.astimezone(UTC)
