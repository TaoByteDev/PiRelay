"""WebSocket route for real-time lease state and heartbeat exchange."""

from fastapi import FastAPI, Query, WebSocket, WebSocketDisconnect

from pirelay.control.manager import ControlManager
from pirelay.safety.manager import SafetyManager


def register_ws(app: FastAPI, control: ControlManager, safety: SafetyManager) -> None:
    """Attach the real-time WebSocket endpoint to the application."""

    @app.websocket("/ws")
    async def realtime(websocket: WebSocket, client_id: str = Query(...)) -> None:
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
                    lease = control.heartbeat(client_id)
                    await websocket.send_json(
                        {"type": "lease", "data": lease.model_dump(mode="json")}
                    )
        except WebSocketDisconnect:
            await safety.disconnect_stop()
