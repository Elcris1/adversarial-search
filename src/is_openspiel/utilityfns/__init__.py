"""Utility function registry and auto-discovery."""

import importlib
import pkgutil

from is_openspiel.utilityfns.registry import UtilityFnRegistry


utilityfn_registry = UtilityFnRegistry()

# Auto-import all modules in utilityfns/ to trigger @register decorators
for _module in pkgutil.iter_modules(__path__):
    if _module.name != "registry":
        importlib.import_module(f"{__package__}.{_module.name}")


__all__ = [
    "UtilityFnRegistry",
    "utilityfn_registry",
]
