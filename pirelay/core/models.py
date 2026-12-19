"""Pydantic data models for requests, responses and device state."""

from datetime import UTC, datetime
from typing import Any

from pydantic import BaseModel, Field, field_validator

from .enums import CommandType, ControlMode, DeviceKind


def utcnow() -> datetime:
    """Return the current UTC timestamp."""

    return datetime.now(UTC)


class ClientIdentity(BaseModel):
    """Identifies a connected client (human panel or AI agent)."""

    client_id: str = Field(min_length=1, max_length=64)
    mode: ControlMode
    label: str = Field(default="", max_length=128)


class CommandEnvelope(BaseModel):
    """Unified request envelope sent over HTTP or WebSocket."""

    request_id: str = Field(min_length=1, max_length=64)
    client_id: str = Field(min_length=1, max_length=64)
    command: CommandType
    params: dict[str, Any] = Field(default_factory=dict)
    api_version: str = Field(default="1")
    timestamp: datetime = Field(default_factory=utcnow)


class MotorParams(BaseModel):
    """Differential drive command; values are normalized to [-1, 1]."""

    linear: float = Field(ge=-1.0, le=1.0)
    angular: float = Field(ge=-1.0, le=1.0)

    @field_validator("linear", "angular")
    @classmethod
    def _finite(cls, value: float) -> float:
        if not value * 0 == 0:  # NaN check
            raise ValueError("motor parameter must be finite")
        return value


class ServoParams(BaseModel):
    """Servo position command."""

    channel: int = Field(ge=0, le=15)
    angle: float = Field(ge=0.0, le=180.0)


class ResponseEnvelope(BaseModel):
    """Unified response envelope returned to clients."""

    request_id: str
    ok: bool
    status: str = "ok"
    data: dict[str, Any] | None = None
    error: dict[str, str] | None = None
    timestamp: datetime = Field(default_factory=utcnow)


class DeviceInfo(BaseModel):
    """Public description of a registered hardware device."""

    device_id: str
    kind: DeviceKind
    name: str
    online: bool = True
    capabilities: list[str] = Field(default_factory=list)


class LeaseInfo(BaseModel):
    """Current control lease state exposed to clients."""

    state: str
    client_id: str | None = None
    mode: ControlMode | None = None
    acquired_at: datetime | None = None
    expires_at: datetime | None = None
    heartbeat_at: datetime | None = None
