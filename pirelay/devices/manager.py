"""Device manager exposing the registered robot's hardware as device info."""

from pirelay.core.enums import DeviceKind
from pirelay.core.errors import NotFoundError
from pirelay.core.models import DeviceInfo
from pirelay.hardware.base import Camera, Motor, Robot, Sensor, Servo


class DeviceManager:
    """Maps HAL devices to public :class:`DeviceInfo` records."""

    def __init__(self, robot: Robot) -> None:
        self._robot = robot

    @staticmethod
    def _kind(device: Motor | Servo | Sensor | Camera) -> DeviceKind:
        if isinstance(device, Motor):
            return DeviceKind.MOTOR
        if isinstance(device, Servo):
            return DeviceKind.SERVO
        if isinstance(device, Sensor):
            return DeviceKind.SENSOR
        return DeviceKind.CAMERA

    def list_devices(self) -> list[DeviceInfo]:
        """Return info for every registered device."""

        devices = self._robot.all_devices()
        infos: list[DeviceInfo] = []
        for device in devices:
            kind = self._kind(device)
            infos.append(
                DeviceInfo(
                    device_id=device.device_id,
                    kind=kind,
                    name=device.device_id,
                    online=True,
                    capabilities=[kind.value],
                )
            )
        return infos

    def get(self, device_id: str) -> DeviceInfo:
        """Look up one device by id or raise :class:`NotFoundError`."""

        for info in self.list_devices():
            if info.device_id == device_id:
                return info
        raise NotFoundError(f"device not found: {device_id}")
