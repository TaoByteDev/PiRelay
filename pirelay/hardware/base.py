"""Abstract hardware interfaces shared by real drivers and mocks."""

from abc import ABC, abstractmethod
from collections.abc import Sequence


class Motor(ABC):
    """A drive motor or motor pair controlled by normalized velocity."""

    device_id: str

    @abstractmethod
    async def drive(self, linear: float, angular: float) -> None:
        """Set normalized drive velocities in [-1, 1]."""

    @abstractmethod
    async def stop(self) -> None:
        """Cut motor output immediately."""


class Servo(ABC):
    """A position-controlled servo mounted on a pan/tilt bracket."""

    device_id: str

    @abstractmethod
    async def set_angle(self, channel: int, angle: float) -> None:
        """Move the servo on ``channel`` to ``angle`` degrees."""


class Sensor(ABC):
    """A ranging or environment sensor."""

    device_id: str

    @abstractmethod
    async def read(self) -> dict[str, float]:
        """Return the latest sensor readings as named numeric values."""


class Camera(ABC):
    """A camera device able to capture a single frame."""

    device_id: str

    @abstractmethod
    async def capture(self) -> bytes:
        """Return one still frame encoded for transport."""


class Robot(ABC):
    """Aggregate root representing a complete controllable robot."""

    motors: Sequence[Motor]
    servos: Sequence[Servo]
    sensors: Sequence[Sensor]
    cameras: Sequence[Camera]

    @abstractmethod
    async def emergency_stop(self) -> None:
        """Stop all motion; the robot stays locked until authorized recovery."""

    @abstractmethod
    def all_devices(self) -> list[Motor | Servo | Sensor | Camera]:
        """Flat list of every registered device on the robot."""
