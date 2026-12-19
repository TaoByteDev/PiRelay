"""FastAPI application factory and HTTP routes."""

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from pydantic import ValidationError as PydValidationError

from pirelay import API_VERSION, __version__
from pirelay.communication.protocol import error_response, ok_response
from pirelay.config.settings import Settings
from pirelay.control.manager import ControlManager
from pirelay.core.enums import CommandType, ControlMode, ErrorCode
from pirelay.core.errors import (
    ControlBusyError,
    PiRelayError,
    UnauthorizedError,
    ValidationError,
)
from pirelay.core.models import ClientIdentity, CommandEnvelope, MotorParams, ServoParams
from pirelay.devices.manager import DeviceManager
from pirelay.hardware.base import Robot
from pirelay.plugins.registry import PluginRegistry
from pirelay.safety.manager import SafetyManager


class ControlRequestBody(BaseModel):
    client_id: str
    mode: ControlMode
    label: str = ""


class ClientRequestBody(BaseModel):
    client_id: str


def _authorize(client_id: str, settings: Settings) -> None:
    """Refuse unknown clients when an allowlist is configured."""

    if settings.allowed_clients and client_id not in settings.allowed_clients:
        raise UnauthorizedError(f"client not allowed: {client_id}")


def create_app(
    settings: Settings,
    robot: Robot,
    control: ControlManager,
    safety: SafetyManager,
    devices: DeviceManager,
    plugins: PluginRegistry,
) -> FastAPI:
    """Build the FastAPI application with all routes wired."""

    app = FastAPI(title="PiRelay", version=__version__)

    @app.get("/health")
    async def health() -> JSONResponse:
        payload = ok_response(
            request_id="health",
            data={
                "status": "ok",
                "version": __version__,
                "api_version": API_VERSION,
                "control": control.status().model_dump(mode="json"),
                "safety": safety.status(),
                "devices": [d.model_dump(mode="json") for d in devices.list_devices()],
                "plugins": [p.name for p in plugins.list()],
            },
        )
        return JSONResponse(payload.model_dump(mode="json"))

    @app.get("/api/v1/devices")
    async def list_devices() -> JSONResponse:
        payload = ok_response(
            request_id="devices",
            data={"devices": [d.model_dump(mode="json") for d in devices.list_devices()]},
        )
        return JSONResponse(payload.model_dump(mode="json"))

    @app.post("/api/v1/control/request")
    async def request_control(body: ControlRequestBody) -> JSONResponse:
        _authorize(body.client_id, settings)
        identity = ClientIdentity(client_id=body.client_id, mode=body.mode, label=body.label)
        lease = control.request(identity)
        payload = ok_response("control.request", data=lease.model_dump(mode="json"))
        return JSONResponse(payload.model_dump(mode="json"))

    @app.post("/api/v1/control/release")
    async def release_control(body: ClientRequestBody) -> JSONResponse:
        _authorize(body.client_id, settings)
        lease = control.release(body.client_id)
        payload = ok_response("control.release", data=lease.model_dump(mode="json"))
        return JSONResponse(payload.model_dump(mode="json"))

    @app.post("/api/v1/control/heartbeat")
    async def heartbeat(body: ClientRequestBody) -> JSONResponse:
        _authorize(body.client_id, settings)
        lease = control.heartbeat(body.client_id)
        payload = ok_response("heartbeat", data=lease.model_dump(mode="json"))
        return JSONResponse(payload.model_dump(mode="json"))

    @app.post("/api/v1/command")
    async def command(envelope: CommandEnvelope) -> JSONResponse:
        _authorize(envelope.client_id, settings)
        data = await _dispatch(envelope, robot, control, safety)
        return JSONResponse(ok_response(envelope.request_id, data=data).model_dump(mode="json"))

    @app.exception_handler(PiRelayError)
    async def _handle_pirelay_error(request: Request, exc: PiRelayError) -> JSONResponse:
        request_id = request.headers.get("x-request-id", "unknown")
        payload = error_response(request_id, ErrorCode(exc.code), str(exc.message))
        return JSONResponse(status_code=exc.status_code, content=payload.model_dump(mode="json"))

    return app


async def _dispatch(
    envelope: CommandEnvelope,
    robot: Robot,
    control: ControlManager,
    safety: SafetyManager,
) -> dict:
    """Route one validated command to the HAL through the safety layer."""

    motion_commands = {CommandType.MOTOR_DRIVE, CommandType.MOTOR_STOP, CommandType.SERVO_SET}
    if envelope.command in motion_commands and not control.holds(envelope.client_id):
        raise ControlBusyError("control lease required before motion commands")

    if envelope.command == CommandType.MOTOR_DRIVE:
        try:
            params = MotorParams(**envelope.params)
        except PydValidationError as exc:
            raise ValidationError("motor parameters are invalid") from exc
        linear, angular = safety.clamp_speed(params.linear, params.angular)
        for motor in robot.motors:
            await motor.drive(linear, angular)
        return {"linear": linear, "angular": angular}

    if envelope.command == CommandType.MOTOR_STOP:
        for motor in robot.motors:
            await motor.stop()
        return {"stopped": True}

    if envelope.command == CommandType.SERVO_SET:
        try:
            servo_params = ServoParams(**envelope.params)
        except PydValidationError as exc:
            raise ValidationError("servo parameters are invalid") from exc
        for servo in robot.servos:
            await servo.set_angle(servo_params.channel, servo_params.angle)
        return {"channel": servo_params.channel, "angle": servo_params.angle}

    if envelope.command == CommandType.SENSOR_READ:
        readings: dict[str, float] = {}
        for sensor in robot.sensors:
            readings.update(await sensor.read())
        return {"readings": readings}

    if envelope.command == CommandType.CAMERA_CAPTURE:
        frames = [await camera.capture() for camera in robot.cameras]
        return {"frames": len(frames)}

    if envelope.command == CommandType.ESTOP:
        await safety.emergency_stop()
        return {"estop": True}

    raise ValidationError(f"unsupported command: {envelope.command.value}")
