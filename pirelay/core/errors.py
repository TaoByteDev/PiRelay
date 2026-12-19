"""Framework exception types mapped to API error codes and HTTP statuses."""


class PiRelayError(Exception):
    """Base class for all PiRelay errors."""

    code: str = "internal_error"
    status_code: int = 500

    def __init__(self, message: str) -> None:
        super().__init__(message)
        self.message = message


class ValidationError(PiRelayError):
    """Request payload failed schema or range validation."""

    code = "validation_error"
    status_code = 422


class UnauthorizedError(PiRelayError):
    """Client identity is missing, unknown or not allowed."""

    code = "unauthorized"
    status_code = 401


class ControlBusyError(PiRelayError):
    """Another client currently holds the motion control lease."""

    code = "control_busy"
    status_code = 409


class SafetyLockedError(PiRelayError):
    """The robot is emergency-stopped or safety-locked; motion is refused."""

    code = "safety_locked"
    status_code = 423


class NotFoundError(PiRelayError):
    """Requested device or resource does not exist."""

    code = "not_found"
    status_code = 404


class HardwareUnavailableError(PiRelayError):
    """A required hardware bus or device is not available on this host."""

    code = "hardware_unavailable"
    status_code = 503
