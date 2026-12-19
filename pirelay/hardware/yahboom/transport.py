"""Vendor transport contract for the Yahboom Raspbot adapter.

The real I2C bus number, driver-board address and GPIO mapping are NOT pinned
here: they must be verified on the physical car before a real transport is
wired. This module defines the contract plus an in-memory recording transport
used by tests and safe offline runs. The unavailable transport makes the
"real bus" path fail loudly instead of silently driving mock values.
"""

from typing import Protocol, runtime_checkable

from pirelay.core.errors import HardwareUnavailableError

BUS_NOT_CONFIGURED = (
    "real Yahboom bus not configured: verify the driver-board model, I2C "
    "address and GPIO mapping on the physical car before enabling this backend"
)


@runtime_checkable
class YahboomTransport(Protocol):
    """Lowest-level vendor commands the HAL adapter delegates to."""

    async def set_side_speed(self, side: str, speed: float) -> None:
        """Drive one wheel train (``left`` or ``right``) at normalized speed."""

    async def set_servo(self, channel: int, angle: float) -> None:
        """Move the bracket servo on ``channel`` to ``angle`` degrees."""

    async def read_ranging(self) -> dict[str, float]:
        """Return the ultrasonic distance reading in centimeters."""

    async def read_obstacle(self) -> dict[str, float]:
        """Return the infrared obstacle-avoidance reading."""

    async def read_tracker(self) -> dict[str, float]:
        """Return the four-channel infrared line-tracking reading."""

    async def capture(self) -> bytes:
        """Return one still FPV camera frame encoded for transport."""


class InMemoryTransport:
    """Records vendor commands in memory; touches no real hardware.

    Command history and current side/servo states are exposed so tests and the
    offline panel can observe what the framework asked the robot to do.
    """

    def __init__(self) -> None:
        self.side_speeds: dict[str, float] = {"left": 0.0, "right": 0.0}
        self.servo_positions: dict[int, float] = {}
        self.commands: list[dict[str, object]] = []

    async def set_side_speed(self, side: str, speed: float) -> None:
        self.side_speeds[side] = speed
        self.commands.append({"op": "side_speed", "side": side, "speed": speed})

    async def set_servo(self, channel: int, angle: float) -> None:
        self.servo_positions[channel] = angle
        self.commands.append({"op": "servo", "channel": channel, "angle": angle})

    async def read_ranging(self) -> dict[str, float]:
        return {"distance_cm": 32.5}

    async def read_obstacle(self) -> dict[str, float]:
        return {"obstacle_detected": 0.0}

    async def read_tracker(self) -> dict[str, float]:
        return {
            "tracker_l": 0.0,
            "tracker_lr": 0.0,
            "tracker_rl": 0.0,
            "tracker_r": 0.0,
        }

    async def capture(self) -> bytes:
        return b""


class UnavailableTransport:
    """Fails every vendor command because the real bus is not configured."""

    async def set_side_speed(self, side: str, speed: float) -> None:
        raise HardwareUnavailableError(BUS_NOT_CONFIGURED)

    async def set_servo(self, channel: int, angle: float) -> None:
        raise HardwareUnavailableError(BUS_NOT_CONFIGURED)

    async def read_ranging(self) -> dict[str, float]:
        raise HardwareUnavailableError(BUS_NOT_CONFIGURED)

    async def read_obstacle(self) -> dict[str, float]:
        raise HardwareUnavailableError(BUS_NOT_CONFIGURED)

    async def read_tracker(self) -> dict[str, float]:
        raise HardwareUnavailableError(BUS_NOT_CONFIGURED)

    async def capture(self) -> bytes:
        raise HardwareUnavailableError(BUS_NOT_CONFIGURED)
