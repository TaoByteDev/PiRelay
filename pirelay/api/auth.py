"""Shared client authorization for HTTP and WebSocket channels."""

from pirelay.config.settings import Settings
from pirelay.core.errors import UnauthorizedError


def authorize(client_id: str, settings: Settings) -> None:
    """Refuse clients not present in the configured allowlist.

    An empty allowlist denies everybody by default. The literal "*" only
    unlocks an open LAN development setup.
    """

    if not client_id:
        raise UnauthorizedError("client_id is required")
    if not settings.allowed_clients:
        raise UnauthorizedError("client allowlist is empty; all clients refused")
    if "*" not in settings.allowed_clients and client_id not in settings.allowed_clients:
        raise UnauthorizedError(f"client not allowed: {client_id}")


def authorize_admin(client_id: str, settings: Settings) -> None:
    """Refuse emergency-stop recovery unless the caller is a privileged admin.

    Admins are registered separately in ``admin_clients`` and do not need a
    regular allowlist entry, but an empty identity is still refused.
    """

    if not client_id:
        raise UnauthorizedError("client_id is required")
    if client_id not in settings.admin_clients:
        authorize(client_id, settings)
        raise UnauthorizedError("only an admin client may clear the emergency stop")
