"""Runtime settings loaded from an optional YAML file.

Defaults are chosen for a LAN-only development setup. No secret is stored
here; client credentials belong in an out-of-tree config that is never
committed.
"""

from pathlib import Path
from typing import Any, Literal

import yaml
from pydantic import BaseModel, Field


class Settings(BaseModel):
    """Framework runtime settings."""

    api_version: str = "1"
    host: str = "127.0.0.1"
    port: int = 8900
    # Seconds the initial control lease is granted for before the first heartbeat.
    control_lease_seconds: float = 15.0
    # Hard ceiling for any motion command, normalized 0..1.
    max_speed: float = 1.0
    # Seconds without a fresh heartbeat before the lease is reclaimed.
    heartbeat_timeout_seconds: float = 10.0
    # Pre-registered client identities. Empty list means deny all by default.
    # Use the literal "*" only for an open LAN development setup.
    allowed_clients: list[str] = Field(default_factory=list)
    # Privileged clients allowed to clear an emergency stop. Empty = nobody can
    # clear it over the network; recovery stays a local authorized operation.
    admin_clients: list[str] = Field(default_factory=list)
    # The server must never be exposed to the public internet.
    lan_only: bool = True
    # HAL backend. "mock" stays fully in-memory; "yahboom" wires the Raspbot
    # adapter, which still runs on an in-memory transport until the real bus
    # is verified on the physical car.
    robot_backend: Literal["mock", "yahboom"] = "mock"


def load_settings(path: str | Path | None = None) -> Settings:
    """Load settings from ``path`` when it exists, otherwise use defaults."""

    data: dict[str, Any] = {}
    if path is not None:
        cfg = Path(path)
        if cfg.exists():
            with cfg.open(encoding="utf-8") as handle:
                data = yaml.safe_load(handle) or {}
    return Settings(**data)
