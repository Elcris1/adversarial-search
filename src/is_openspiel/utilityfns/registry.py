from __future__ import annotations

import inspect
import warnings
from typing import TYPE_CHECKING, overload

from is_openspiel.base.exceptions import UtilityNotFoundError
from is_openspiel.utils.spiel import validate_game_name


if TYPE_CHECKING:
    from collections.abc import Callable, Sequence

    from is_openspiel.base.proto import UtilityFunction


_REQUIRED_PARAMS = 2  # (state, player_id) for __call__


def _extract_utility_fn_name(fn: UtilityFunction) -> str:
    """Return a human-readable name for a utility function or callable class.

    Tries ``__name__`` first (functions, methods, classes), then falls back
    to the class name of the instance.
    """
    if hasattr(fn, "__name__"):
        return fn.__name__  # pyright: ignore[reportAttributeAccessIssue]
    return type(fn).__name__


def _validate_signature(fn: UtilityFunction) -> None:
    """Emit a warning if ``fn`` signature doesn't match the UtilityFunction protocol.

    The protocol expects a callable accepting ``(state, player_id)`` — two
    positional arguments beyond ``self`` for callable classes.
    """
    sig = inspect.signature(fn)
    params = [
        p
        for p in sig.parameters.values()
        if p.name != "self"
        and p.kind
        not in (
            inspect.Parameter.VAR_POSITIONAL,
            inspect.Parameter.VAR_KEYWORD,
        )
    ]
    if len(params) < _REQUIRED_PARAMS:
        name = _extract_utility_fn_name(fn)
        warnings.warn(
            f"Utility '{name}' has {len(params)} parameter(s) "
            f"(expected {_REQUIRED_PARAMS}: state, player_id). "
            f"It may not match the UtilityFunction protocol.",
            stacklevel=3,
        )


class UtilityFnRegistry:
    """Registry that maps game and utility names to functions."""

    def __init__(self) -> None:
        self._utilities: dict[str, dict[str, UtilityFunction]] = {}

    @overload
    def register(
        self,
        game: str,
        name: str | None = None,
        *,
        fn: None = None,
    ) -> Callable[[UtilityFunction], UtilityFunction]: ...

    @overload
    def register(
        self,
        game: str,
        name: str | None = None,
        *,
        fn: UtilityFunction,
    ) -> UtilityFunction: ...

    def register(
        self,
        game: str,
        name: str | None = None,
        *,
        fn: UtilityFunction | None = None,
    ) -> Callable[[UtilityFunction], UtilityFunction] | UtilityFunction:
        """Register a utility function under a (game, name) pair.

        Args:
            game: Name of the game the utility is registered under. Must be
                a registered OpenSpiel game short name (no parameters).
            name: Name of the utility function, defaults to the Python name
                extracted from ``fn`` (works for functions and callable
                classes alike).
            fn: Function or callable class to register, or ``None`` when
                using the method as a decorator.

        Raises:
            ValueError: If ``game`` is not a registered OpenSpiel game.

        Usage:

            Decorator form::

                @registry.register(game="tic_tac_toe")
                def threats(state: StateNode, player_id: int) -> float:
                    ...

            Declarative form::

                registry.register(game="tic_tac_toe", fn=threats)

            Callable class::

                @registry.register(game="tic_tac_toe")
                class ThreatUtility:
                    def __call__(
                        self, state: StateNode, player_id: int
                    ) -> float:
                        ...
        """
        validate_game_name(game)

        if fn is None:

            def decorator(fn: UtilityFunction) -> UtilityFunction:
                return self.register(game, name, fn=fn)

            return decorator

        _validate_signature(fn)

        if game not in self._utilities:
            self._utilities[game] = {}
        name = name or _extract_utility_fn_name(fn)

        if name in self._utilities[game]:
            warnings.warn(
                f"Utility '{name}' for game '{game}' is being overwritten."
                f" A function with that name was already registered.",
                stacklevel=2,
            )

        self._utilities[game][name] = fn
        return fn

    def get(self, game: str, name: str) -> UtilityFunction:
        """Get a utility function registered for a given (game, name) pair.

        Raises:
            UtilityNotFoundError: If no function is registered for the pair.
        """
        if game in self._utilities and name in self._utilities[game]:
            return self._utilities[game][name]

        # Build helpful error message
        available_for_game = self.list_for_game(game)

        parts = [f"No utility registered for (game={game!r}, name={name!r})."]
        if available_for_game:
            parts.append(f"  Available for '{game}': {list(available_for_game)}")
        else:
            all_games = list(self._utilities.keys())
            parts.append(f"  Registered games: {all_games}")

        raise UtilityNotFoundError("\n".join(parts)) from None

    def list_for_game(self, game: str) -> Sequence[str]:
        """List utility function names registered for ``game``."""
        if game in self._utilities:
            return tuple(self._utilities[game].keys())
        return ()

    def has(self, game: str, name: str) -> bool:
        """Returns whether a (game, name) pair exists in the registry."""
        return game in self._utilities and name in self._utilities[game]
