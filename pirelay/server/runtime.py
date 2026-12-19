"""Runtime builder: assemble the robot HAL and all managers."""

from dataclasses import dataclass

from fastapi import FastAPI

from pirelay.api.app import create_app
from pirelay.api.ws import register_ws
from pirelay.config.settings import Settings
from pirelay.control.manager import ControlManager
from pirelay.devices.manager import DeviceManager
from pirelay.hardware.base import Robot
from pirelay.hardware.mocks.mock_robot import MockRobot
from pirelay.hardware.yahboom import RaspbotRobot
from pirelay.plugins.registry import PluginRegistry
from pirelay.safety.manager import SafetyManager


@dataclass
class Runtime:
    """Wired application and its collaborator objects."""

    app: FastAPI
    robot: Robot
    control: ControlManager
    safety: SafetyManager
    devices: DeviceManager
    plugins: PluginRegistry


def _build_robot(settings: Settings) -> Robot:
    """Create the HAL root for the configured backend.

    The yahboom backend still delegates to an in-memory transport here; the
    real I2C bus/GPIO mapping is enabled only after hardware verification.
    """

    if settings.robot_backend == "yahboom":
        return RaspbotRobot()
    return MockRobot()


def build_runtime(settings: Settings) -> Runtime:
    """Create a fresh runtime bound to the configured HAL backend."""

    robot = _build_robot(settings)
    safety = SafetyManager(settings.max_speed, robot)

    async def _on_lease_expired() -> None:
        # Heartbeat deadline passed: hold the motion and stop the robot.
        await safety.disconnect_stop()

    control = ControlManager(
        lease_seconds=settings.control_lease_seconds,
        heartbeat_timeout_seconds=settings.heartbeat_timeout_seconds,
        on_expired=_on_lease_expired,
    )
    devices = DeviceManager(robot)
    plugins = PluginRegistry()
    app = create_app(settings, robot, control, safety, devices, plugins)
    register_ws(app, settings, control, safety)
    return Runtime(
        app=app,
        robot=robot,
        control=control,
        safety=safety,
        devices=devices,
        plugins=plugins,
    )
