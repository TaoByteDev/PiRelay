"""Runtime settings loaded from an optional YAML file.

Defaults are chosen for a LAN-only development setup. No secret is stored
here; client credentials belong in an out-of-tree config that is never
committed.
"""

from pathlib import Path
from typing import Any

import yaml
from pydantic import BaseModel, Field


class Settings(BaseModel):
    """Framework runtime settings."""

    api_version: str = "1"
    host: str = "127.0.0.1"
    port: int = 8900
    # Seconds a control lease stays valid without a fresh heartbeat.
    control_lease_seconds: float = 15.0
    # Hard ceiling for any motion command, normalized 0..1.
    max_speed: float = 1.0
    # Seconds without a heartbeat before the lease is reclaimed.
    heartbeat_timeout_seconds: float = 10.0
    # Unknown clients are refused unless this list is empty (open LAN dev).
    allowed_clients: list[str] = Field(default_factory=list)
    # The server must never be exposed to the public internet.
    lan_only: bool = True


def load_settings(path: str | Path | None = None) -> Settings:
    """Load settings from ``path`` when it exists, otherwise use defaults."""

    data: dict[str, Any] = {}
    if path is not None:
        cfg = Path(path)
        if cfg.exists():
            with cfg.open(encoding="utf-8") as handle:
                data = yaml.safe_load(handle) or {}
    return Settings(**data)
