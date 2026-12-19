"""Mock robot kept entirely in memory.

No GPIO, no real hardware output is touched. Command history is recorded so
tests can assert what the framework asked the robot to do.
"""

from __future__ import annotations

from collections.abc import Sequence

from pirelay.hardware.base import Camera, Motor, Robot, Sensor, Servo


class MockMotor(Motor):
    """Records the last drive command instead of spinning a real motor."""

    def __init__(self, device_id: str) -> None:
        self.device_id = device_id
        self.linear = 0.0
        self.angular = 0.0
        self.history: list[dict[str, float | bool]] = []

    async def drive(self, linear: float, angular: float) -> None:
        self.linear = linear
        self.angular = angular
        self.history.append({"linear": linear, "angular": angular})

    async def stop(self) -> None:
        self.linear = 0.0
        self.angular = 0.0
        self.history.append({"stop": True})


class MockServo(Servo):
    """Records the last servo position."""

    def __init__(self, device_id: str) -> None:
        self.device_id = device_id
        self.channel: int | None = None
        self.angle: float | None = None

    async def set_angle(self, channel: int, angle: float) -> None:
        self.channel = channel
        self.angle = angle


class MockUltrasonic(Sensor):
    """Returns a fixed fictional distance reading."""

    def __init__(self, device_id: str) -> None:
        self.device_id = device_id

    async def read(self) -> dict[str, float]:
        return {"distance_cm": 32.5}


class MockCamera(Camera):
    """Returns an empty frame; real capture is out of scope this round."""

    def __init__(self, device_id: str) -> None:
        self.device_id = device_id

    async def capture(self) -> bytes:
        return b""


class MockRobot(Robot):
    """Aggregate mock robot with two motors, two servos, one sensor, one camera."""

    def __init__(self) -> None:
        self.motors: Sequence[MockMotor] = [
            MockMotor("motor-left"),
            MockMotor("motor-right"),
        ]
        self.servos: Sequence[MockServo] = [
            MockServo("servo-pan"),
            MockServo("servo-tilt"),
        ]
        self.sensors: Sequence[MockUltrasonic] = [MockUltrasonic("ultrasonic-front")]
        self.cameras: Sequence[MockCamera] = [MockCamera("camera-main")]
        self.estop = False

    async def emergency_stop(self) -> None:
        self.estop = True
        for motor in self.motors:
            await motor.stop()

    def all_devices(self) -> list[Motor | Servo | Sensor | Camera]:
        """Flat list of every registered mock device."""

        return [*self.motors, *self.servos, *self.sensors, *self.cameras]
