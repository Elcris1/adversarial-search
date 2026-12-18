"""Small helpers for working with OpenSpiel game specs."""

from __future__ import annotations

import difflib
from typing import TYPE_CHECKING

import pyspiel

if TYPE_CHECKING:
    from is_openspiel.base.proto import GameState


def canonical_game_name(spec: str) -> str:
    """Return the canonical short name for a game spec, validating it exists.

    Loads `spec` with OpenSpiel and reads back `get_type().short_name`.
    A game spec may include parameters (e.g. ``"pig(winscore=20)"``); the
    returned short name never does.

    Args:
        spec: A game name or full game spec accepted by `pyspiel.load_game`.

    Returns:
        The game's canonical short name.
    """
    return str(pyspiel.load_game(spec).get_type().short_name)


_REGISTERED_GAMES = tuple(gt.short_name for gt in pyspiel.registered_games())


def validate_game_name(game_name: str) -> None:
    """Verify that `game_name` is a registered OpenSpiel game short name.

    Args:
        game_name: A game short name (no parameters).

    Raises:
        ValueError: If `game_name` is not a registered OpenSpiel game.
    """
    if game_name not in _REGISTERED_GAMES:
        close = difflib.get_close_matches(game_name, _REGISTERED_GAMES, n=3)
        hint = f" Did you mean: {', '.join(close)}?" if close else ""
        msg = f"'{game_name}' is not a registered OpenSpiel game.{hint}"
        raise ValueError(msg)


def is_simultaneous_state(game_state: GameState) -> bool:
    """Tests if in the state agents act simultaneously.

    Args:
        game_state: An OpenSpiel game state.

    Returns:
        True if all agents act simultaneously on `game_state`,
        otherwise False.
    """
    return game_state.current_player() == int(pyspiel.PlayerId.SIMULTANEOUS)
