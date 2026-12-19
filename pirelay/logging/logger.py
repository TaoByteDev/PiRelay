"""Thin wrapper around the standard library logger."""

import logging

_CONFIGURED = False


def configure(level: int = logging.INFO) -> None:
    """Configure root logging once; safe to call repeatedly."""

    global _CONFIGURED
    if _CONFIGURED:
        return
    logging.basicConfig(
        level=level,
        format="%(asctime)s %(levelname)s %(name)s: %(message)s",
    )
    _CONFIGURED = True


def get_logger(name: str) -> logging.Logger:
    """Return a named framework logger."""

    return logging.getLogger(f"pirelay.{name}")
