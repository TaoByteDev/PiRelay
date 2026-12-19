"""Runtime builder: assemble the mock robot and all managers."""

from dataclasses import dataclass

from fastapi import FastAPI

from pirelay.api.app import create_app
from pirelay.api.ws import register_ws
from pirelay.config.settings import Settings
from pirelay.control.manager import ControlManager
from pirelay.devices.manager import DeviceManager
from pirelay.hardware.mocks.mock_robot import MockRobot
from pirelay.plugins.registry import PluginRegistry
from pirelay.safety.manager import SafetyManager


@dataclass
class Runtime:
    """Wired application and its collaborator objects."""

    app: FastAPI
    robot: MockRobot
    control: ControlManager
    safety: SafetyManager
    devices: DeviceManager
    plugins: PluginRegistry


def build_runtime(settings: Settings) -> Runtime:
    """Create a fresh runtime bound to in-memory mock hardware."""

    robot = MockRobot()
    safety = SafetyManager(settings.max_speed, robot)
    control = ControlManager(settings.control_lease_seconds)
    devices = DeviceManager(robot)
    plugins = PluginRegistry()
    app = create_app(settings, robot, control, safety, devices, plugins)
    register_ws(app, control, safety)
    return Runtime(
        app=app,
        robot=robot,
        control=control,
        safety=safety,
        devices=devices,
        plugins=plugins,
    )
