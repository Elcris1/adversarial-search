from __future__ import annotations

import importlib
import pkgutil

from is_openspiel.agents.registry import Registry


agent_registry = Registry()


# Auto-import all modules in agents/ to trigger @register decorators
for _module in pkgutil.iter_modules(__path__):
    if _module.name != "registry":
        importlib.import_module(f"{__package__}.{_module.name}")

__all__ = [
    "Registry",
    "agent_registry",
]
