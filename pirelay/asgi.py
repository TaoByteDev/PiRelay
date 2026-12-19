"""ASGI entrypoint for local development.

``uvicorn pirelay.asgi:app`` boots a runtime bound to in-memory mock hardware.
"""

from pirelay.config.settings import Settings
from pirelay.server.runtime import build_runtime

app = build_runtime(Settings()).app
