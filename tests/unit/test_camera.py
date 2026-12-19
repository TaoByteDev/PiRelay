"""Camera capture branch tests: graceful failure without real hardware."""

from collections.abc import Sequence

import pytest
from pirelay.api.app import _dispatch
from pirelay.control.manager import ControlManager
from pirelay.core.enums import CommandType
from pirelay.core.errors import NotFoundError, ValidationError
from pirelay.core.models import CommandEnvelope
from pirelay.hardware.base import Camera, Motor, Robot, Sensor, Servo
from pirelay.safety.manager import SafetyManager


class _NoCameraRobot(Robot):
    motors: Sequence[Motor] = []
    servos: Sequence[Servo] = []
    sensors: Sequence[Sensor] = []
    cameras: Sequence[Camera] = []

    async def emergency_stop(self) -> None:
        return None

    def all_devices(self) -> list[Motor | Servo | Sensor | Camera]:
        return []


class _FailingCamera(Camera):
    device_id = "camera-broken"

    async def capture(self) -> bytes:
        raise RuntimeError("camera bus unavailable")


class _BrokenCameraRobot(Robot):
    motors: Sequence[Motor] = []
    servos: Sequence[Servo] = []
    sensors: Sequence[Sensor] = []
    cameras: Sequence[Camera] = [_FailingCamera()]

    async def emergency_stop(self) -> None:
        return None

    def all_devices(self) -> list[Motor | Servo | Sensor | Camera]:
        return list(self.cameras)


def _envelope() -> CommandEnvelope:
    return CommandEnvelope(
        request_id="cam-1",
        client_id="a",
        command=CommandType.CAMERA_CAPTURE,
        params={},
    )


def _managers() -> tuple[ControlManager, SafetyManager]:
    robot = _NoCameraRobot()
    return ControlManager(15.0, 10.0), SafetyManager(1.0, robot)


@pytest.mark.asyncio
async def test_capture_with_no_camera_is_a_clear_not_found() -> None:
    control, safety = _managers()
    with pytest.raises(NotFoundError):
        await _dispatch(_envelope(), _NoCameraRobot(), control, safety)


@pytest.mark.asyncio
async def test_failing_capture_is_isolated_as_validation_error() -> None:
    robot = _BrokenCameraRobot()
    control = ControlManager(15.0, 10.0)
    safety = SafetyManager(1.0, robot)
    with pytest.raises(ValidationError, match="camera capture failed"):
        await _dispatch(_envelope(), robot, control, safety)
