"""Utilities for inspecting and validating agent constructor parameters."""

from __future__ import annotations

import inspect
from types import UnionType
from typing import TYPE_CHECKING, Any, get_args, get_origin, get_type_hints
from typing import Union as TypingUnion

from is_openspiel.base.proto import UtilityFunction


if TYPE_CHECKING:
    from is_openspiel.utilityfns.registry import UtilityFnRegistry


_SKIP = frozenset({"self", "game", "player_id"})


def get_agent_params(agent_cls: type) -> dict[str, inspect.Parameter]:
    """Return the user-facing constructor parameters of an agent class.

    Strips ``self``, ``game``, and ``player_id`` — those are always supplied
    by the infrastructure and are never set from a config file.

    Args:
        agent_cls: An agent class whose ``__init__`` will be inspected.

    Returns:
        An ordered dict mapping parameter name to its ``inspect.Parameter``.
    """
    init: Any = agent_cls.__init__  # type: ignore[misc]
    sig = inspect.signature(init)
    return {
        name: param
        for name, param in sig.parameters.items()
        if name not in _SKIP
        and param.kind
        not in (
            inspect.Parameter.VAR_POSITIONAL,
            inspect.Parameter.VAR_KEYWORD,
        )
    }


def _format_param(name: str, param: inspect.Parameter) -> str:
    if param.annotation is inspect.Parameter.empty:
        annotation = "Any"
    elif isinstance(param.annotation, type):
        annotation = param.annotation.__name__
    else:
        annotation = str(param.annotation).replace("typing.", "")

    if param.default is inspect.Parameter.empty:
        return f"{name}: {annotation}"
    return f"{name}: {annotation} = {param.default!r}"


def validate_agent_params(
    agent_cls: type,
    agent_name: str,
    params: dict[str, Any],
) -> None:
    """Validate that `params` are accepted by the given agent class.

    Raises ``ValueError`` with a human-readable message when:

    - an unknown parameter is passed, or
    - a required parameter (no default) is missing.

    Args:
        agent_cls:        The agent class to validate against.
        agent_name: The registry key used in error messages.
        params:     The keyword arguments to be passed to the constructor.
    """
    supported = get_agent_params(agent_cls)
    user_params = {k: v for k, v in params.items() if k not in _SKIP}

    unknown = sorted(set(user_params) - set(supported))
    if unknown:
        valid_str = (
            ", ".join(_format_param(n, p) for n, p in supported.items()) or "(none)"
        )
        raise ValueError(
            f"Unknown parameter(s) for agent '{agent_name}': {', '.join(unknown)}\n"
            f"  Supported parameters: {valid_str}"
        )

    missing = sorted(
        name
        for name, param in supported.items()
        if param.default is inspect.Parameter.empty and name not in user_params
    )
    if missing:
        valid_str = ", ".join(_format_param(n, p) for n, p in supported.items())
        missing_str = ", ".join(missing)
        raise ValueError(
            f"Missing required parameter(s) for agent '{agent_name}': {missing_str}\n"
            f"  Supported parameters: {valid_str}"
        )


def _is_utility_annotation(annotation: object) -> bool:
    """Check if an annotation is `UtilityFunction`.

    Handles both direct type references and string annotations
    resolved via `get_type_hints`.
    """
    origin = get_origin(annotation)
    if origin is None:
        # Direct type: UtilityFunction
        return annotation is UtilityFunction

    # types.UnionType (Python 3.10+): UtilityFunction | None
    if origin is UnionType:
        args = get_args(annotation)
        return UtilityFunction in args

    # typing.Union (explicit Union[...] syntax)
    if origin is TypingUnion:
        args = get_args(annotation)
        return UtilityFunction in args

    return False


def get_utility_params(agent_cls: type) -> list[str]:
    """Return parameter names annotated as `UtilityFunction`.

    Note:
        It also handles parameters annotated as a union that
        has `UtilityFunction` as one of its components.

    Args:
        agent_cls: An agent class whose ``__init__`` will be inspected.

    Returns:
        List of parameter names that accept utility functions.
    """
    try:
        hints = get_type_hints(agent_cls.__init__)  # type: ignore[misc]
    except Exception:  # noqa: BLE001
        # If type hints can't be resolved (e.g. forward refs), return empty
        return []

    params = get_agent_params(agent_cls)
    return [
        name
        for name, param in params.items()
        if name in hints and _is_utility_annotation(hints[name])
    ]


def resolve_utility_params(
    params: dict[str, Any],
    agent_cls: type,
    game: str,
    registry: UtilityFnRegistry,
) -> dict[str, Any]:
    """Resolve string utility function names to callables from the registry.

    Inspects ``agent_cls`` for parameters annotated as ``UtilityFunction``
    (or ``UtilityFunction | None``). If the corresponding value in ``params``
    is a string, it is looked up in the utility registry and replaced with
    the actual callable.

    Args:
        params: Keyword arguments to be passed to the agent constructor.
        agent_cls: The agent class to inspect for utility parameters.
        game: Base game short name (e.g. `get_type().short_name`) used
            for registry lookup.
        registry: The utility function registry.

    Returns:
        A new dict with string utility names resolved to callables.
    """
    resolved = dict(params)
    utility_param_names = get_utility_params(agent_cls)

    for name in utility_param_names:
        value = resolved.get(name)
        if isinstance(value, str):
            resolved[name] = registry.get(game, value)

    return resolved
