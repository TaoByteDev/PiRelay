"""WebSocket route for real-time lease state and heartbeat exchange.

The connection is authenticated against the same client allowlist as the HTTP
API; a self-asserted ``client_id`` alone is not trusted. When a client drops,
only a holder of the control lease triggers a lease release and safety stop.
"""

from fastapi import FastAPI, Query, WebSocket, WebSocketDisconnect

from pirelay.api.auth import authorize
from pirelay.config.settings import Settings
from pirelay.control.manager import ControlManager
from pirelay.core.errors import UnauthorizedError
from pirelay.safety.manager import SafetyManager

WS_POLICY_VIOLATION = 4003


def register_ws(
    app: FastAPI,
    settings: Settings,
    control: ControlManager,
    safety: SafetyManager,
) -> None:
    """Attach the real-time WebSocket endpoint to the application."""

    @app.websocket("/ws")
    async def realtime(websocket: WebSocket, client_id: str = Query(...)) -> None:
        try:
            authorize(client_id, settings)
        except UnauthorizedError:
            await websocket.close(code=WS_POLICY_VIOLATION)
            return

        await websocket.accept()
        await websocket.send_json(
            {
                "type": "state",
                "control": control.status().model_dump(mode="json"),
                "safety": safety.status(),
            }
        )
        try:
            while True:
                message = await websocket.receive_json()
                if message.get("type") == "heartbeat":
                    lease = await control.heartbeat(client_id)
                    await websocket.send_json(
                        {"type": "lease", "data": lease.model_dump(mode="json")}
                    )
        except WebSocketDisconnect:
            # Only the active controller's drop may release its lease and stop
            # the robot; an idle client dropping must not affect other sessions.
            if await control.holds(client_id):
                await control.release(client_id)
                await safety.disconnect_stop()
