"""Response envelope builders for the unified PiRelay protocol."""

from typing import Any

from pirelay.core.enums import ErrorCode
from pirelay.core.models import ResponseEnvelope


def ok_response(request_id: str, data: dict[str, Any] | None = None) -> ResponseEnvelope:
    """Build a successful response envelope."""

    return ResponseEnvelope(request_id=request_id, ok=True, status="ok", data=data)


def error_response(
    request_id: str,
    code: ErrorCode,
    message: str,
) -> ResponseEnvelope:
    """Build an error response envelope with a machine-readable code."""

    return ResponseEnvelope(
        request_id=request_id,
        ok=False,
        status=code.value,
        error={"code": code.value, "message": message},
    )
