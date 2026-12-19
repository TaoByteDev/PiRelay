"""Async Python Agent SDK.

This round ships the typed client surface. Session management, automatic
reconnect and higher-level motion helpers are planned in ROADMAP.md.
"""

from __future__ import annotations

import uuid
from typing import Any

import httpx
from pirelay.core.enums import ControlMode


class AgentClient:
    """Thin async HTTP client for one AI Agent connection."""

    def __init__(
        self,
        base_url: str,
        client_id: str | None = None,
        mode: ControlMode = ControlMode.AGENT,
    ) -> None:
        self.base_url = base_url.rstrip("/")
        self.client_id = client_id or f"agent-{uuid.uuid4().hex[:12]}"
        self.mode = mode
        self._http = httpx.AsyncClient(base_url=self.base_url, timeout=10.0)

    async def request_control(self, label: str = "") -> dict[str, Any]:
        """Ask the core for the motion control lease."""

        resp = await self._http.post(
            "/api/v1/control/request",
            json={"client_id": self.client_id, "mode": self.mode.value, "label": label},
        )
        resp.raise_for_status()
        return resp.json()

    async def release(self) -> dict[str, Any]:
        """Release the current lease."""

        resp = await self._http.post(
            "/api/v1/control/release",
            json={"client_id": self.client_id},
        )
        resp.raise_for_status()
        return resp.json()

    async def heartbeat(self) -> dict[str, Any]:
        """Refresh the lease deadline."""

        resp = await self._http.post(
            "/api/v1/control/heartbeat",
            json={"client_id": self.client_id},
        )
        resp.raise_for_status()
        return resp.json()

    async def send_command(self, command: str, params: dict[str, Any]) -> dict[str, Any]:
        """Send a single command envelope to the core."""

        resp = await self._http.post(
            "/api/v1/command",
            json={
                "request_id": uuid.uuid4().hex,
                "client_id": self.client_id,
                "command": command,
                "params": params,
            },
        )
        resp.raise_for_status()
        return resp.json()

    async def close(self) -> None:
        """Close the underlying HTTP connection."""

        await self._http.aclose()
