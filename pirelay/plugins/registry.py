"""Plugin descriptor registry.

This round only defines registration and capability declaration. Dynamic
disk discovery, sandboxed loading and third-party driver packaging are
planned (see ROADMAP.md). Every plugin must declare its capabilities so the
core can enforce permission boundaries later.
"""

from dataclasses import dataclass, field

from pirelay.core.errors import NotFoundError


@dataclass(frozen=True)
class PluginDescriptor:
    """Static description of an installed plugin."""

    name: str
    version: str
    description: str = ""
    capabilities: list[str] = field(default_factory=list)


class PluginRegistry:
    """In-memory registry of plugin descriptors."""

    def __init__(self) -> None:
        self._plugins: dict[str, PluginDescriptor] = {}

    def register(self, descriptor: PluginDescriptor) -> None:
        """Register a plugin descriptor; duplicates replace the old entry."""

        self._plugins[descriptor.name] = descriptor

    def get(self, name: str) -> PluginDescriptor:
        """Return a descriptor or raise :class:`NotFoundError`."""

        if name not in self._plugins:
            raise NotFoundError(f"plugin not found: {name}")
        return self._plugins[name]

    def list(self) -> list[PluginDescriptor]:
        """Return all registered descriptors."""

        return list(self._plugins.values())
