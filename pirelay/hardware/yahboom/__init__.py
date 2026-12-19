"""Yahboom vendor adapter package.

Only the HAL-facing adapter lives here; real bus details are configured per
deployment and must be verified against the physical car.
"""

from pirelay.hardware.yahboom.robot import RaspbotRobot
from pirelay.hardware.yahboom.transport import (
    InMemoryTransport,
    UnavailableTransport,
    YahboomTransport,
)

__all__ = [
    "RaspbotRobot",
    "InMemoryTransport",
    "UnavailableTransport",
    "YahboomTransport",
]
