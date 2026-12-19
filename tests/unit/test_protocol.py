"""Protocol envelope builder tests."""

from pirelay.communication.protocol import error_response, ok_response
from pirelay.core.enums import ErrorCode


def test_ok_response() -> None:
    response = ok_response("r1", {"a": 1})
    assert response.ok is True
    assert response.status == "ok"
    assert response.data == {"a": 1}


def test_error_response() -> None:
    response = error_response("r2", ErrorCode.CONTROL_BUSY, "busy")
    assert response.ok is False
    assert response.error is not None
    assert response.error["code"] == "control_busy"
