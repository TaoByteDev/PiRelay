"""Shared enumerations for PiRelay."""

from enum import StrEnum


class ControlMode(StrEnum):
    """Who is currently allowed to drive the robot."""

    MANUAL = "manual"
    AGENT = "agent"


class CommandType(StrEnum):
    """Known command types exchanged over the control channel."""

    MOTOR_DRIVE = "motor.drive"
    MOTOR_STOP = "motor.stop"
    SERVO_SET = "servo.set"
    SENSOR_READ = "sensor.read"
    CAMERA_CAPTURE = "camera.capture"
    HEARTBEAT = "heartbeat"
    CONTROL_REQUEST = "control.request"
    CONTROL_RELEASE = "control.release"
    ESTOP = "safety.estop"


class DeviceKind(StrEnum):
    """Hardware device categories."""

    MOTOR = "motor"
    SERVO = "servo"
    SENSOR = "sensor"
    CAMERA = "camera"


class ControlState(StrEnum):
    """Lifecycle state of the control lease."""

    IDLE = "idle"
    HELD = "held"
    LOCKED = "locked"


class ErrorCode(StrEnum):
    """Machine-readable error codes returned in API responses."""

    OK = "ok"
    VALIDATION = "validation_error"
    UNAUTHORIZED = "unauthorized"
    CONTROL_BUSY = "control_busy"
    SAFETY_LOCKED = "safety_locked"
    NOT_FOUND = "not_found"
    HARDWARE_UNAVAILABLE = "hardware_unavailable"
    INTERNAL = "internal_error"
