"""HAL adapter for the Yahboom Raspbot 4WD vision car.

The car is a 4WD differential drive: two wheel trains (left pair / right
pair), a two-degree-of-freedom pan/tilt bracket, an ultrasonic ranger plus
infrared obstacle avoidance and four-channel infrared line tracking, and an
FPV camera.

This adapter only speaks the HAL surface. It never touches GPIO directly and
does not assume any board address or pin layout; those belong to a configured
vendor transport. All motion still has to pass the SafetyManager in the core.
"""

from collections.abc import Sequence

from pirelay.hardware.base import Camera, Motor, Robot, Sensor, Servo
from pirelay.hardware.yahboom.transport import InMemoryTransport, YahboomTransport

SIDE_LEFT = "left"
SIDE_RIGHT = "right"

PAN_CHANNEL = 0
TILT_CHANNEL = 1


class _SideTrain(Motor):
    """One side of the differential drive (a wheel pair on the Raspbot)."""

    def __init__(self, device_id: str, side: str, transport: YahboomTransport) -> None:
        self.device_id = device_id
        self._side = side
        self._transport = transport
        self.linear = 0.0
        self.angular = 0.0

    async def drive(self, linear: float, angular: float) -> None:
        # Standard differential split: left = v - w, right = v + w.
        split = linear - angular if self._side == SIDE_LEFT else linear + angular
        side_speed = max(-1.0, min(1.0, split))
        self.linear = linear
        self.angular = angular
        await self._transport.set_side_speed(self._side, side_speed)

    async def stop(self) -> None:
        self.linear = 0.0
        self.angular = 0.0
        await self._transport.set_side_speed(self._side, 0.0)


class _BracketServo(Servo):
    """One servo on the pan/tilt bracket."""

    def __init__(self, device_id: str, channel: int, transport: YahboomTransport) -> None:
        self.device_id = device_id
        self._channel = channel
        self._transport = transport
        self.angle: float | None = None

    async def set_angle(self, channel: int, angle: float) -> None:
        self.angle = angle
        await self._transport.set_servo(channel, angle)


class _Ultrasonic(Sensor):
    """Front ultrasonic distance ranger."""

    def __init__(self, device_id: str, transport: YahboomTransport) -> None:
        self.device_id = device_id
        self._transport = transport

    async def read(self) -> dict[str, float]:
        return await self._transport.read_ranging()


class _IrObstacle(Sensor):
    """Infrared obstacle-avoidance sensors around the chassis."""

    def __init__(self, device_id: str, transport: YahboomTransport) -> None:
        self.device_id = device_id
        self._transport = transport

    async def read(self) -> dict[str, float]:
        return await self._transport.read_obstacle()


class _IrTracker(Sensor):
    """Four-channel infrared line-tracking array."""

    def __init__(self, device_id: str, transport: YahboomTransport) -> None:
        self.device_id = device_id
        self._transport = transport

    async def read(self) -> dict[str, float]:
        return await self._transport.read_tracker()


class _RaspbotCamera(Camera):
    """FPV camera on the bracket."""

    def __init__(self, device_id: str, transport: YahboomTransport) -> None:
        self.device_id = device_id
        self._transport = transport

    async def capture(self) -> bytes:
        return await self._transport.capture()


class RaspbotRobot(Robot):
    """Aggregate HAL root for a Yahboom Raspbot."""

    vendor = "Yahboom"
    model = "Raspbot"

    def __init__(self, transport: YahboomTransport | None = None) -> None:
        self._transport: YahboomTransport = transport or InMemoryTransport()
        self.motors: Sequence[_SideTrain] = [
            _SideTrain("motor-left-train", SIDE_LEFT, self._transport),
            _SideTrain("motor-right-train", SIDE_RIGHT, self._transport),
        ]
        self.servos: Sequence[_BracketServo] = [
            _BracketServo("servo-pan", PAN_CHANNEL, self._transport),
            _BracketServo("servo-tilt", TILT_CHANNEL, self._transport),
        ]
        self.sensors: Sequence[Sensor] = [
            _Ultrasonic("ultrasonic-front", self._transport),
            _IrObstacle("ir-obstacle-front", self._transport),
            _IrTracker("ir-tracker", self._transport),
        ]
        self.cameras: Sequence[Camera] = [_RaspbotCamera("camera-fpv", self._transport)]
        self.estop = False

    async def emergency_stop(self) -> None:
        """Cut motor output; the bracket and sensors are left untouched."""

        self.estop = True
        for motor in self.motors:
            await motor.stop()

    def all_devices(self) -> list[Motor | Servo | Sensor | Camera]:
        """Flat list of every registered Raspbot device."""

        return [*self.motors, *self.servos, *self.sensors, *self.cameras]
