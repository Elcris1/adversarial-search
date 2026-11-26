"""Utility functions for Capture the Flag.

Two players occupy opposite ends of a grid, each with a home base holding
their own flag. Moving onto the opponent's flag while it is at its home base
picks it up; returning to your own base while carrying the opponent's flag
(and your own flag is still home) scores a capture. A flag carrier caught
Manhattan-adjacent to the defender inside the defender's home territory is
tagged: the carrier respawns at their base and the flag returns home.

First player to reach `score_limit` captures wins; if `horizon` steps pass
with no winner, the game is a draw.
"""

from __future__ import annotations

from functools import cache
from typing import TYPE_CHECKING, NamedTuple, cast

import numpy as np
import numpy.typing as npt

from is_openspiel.utilityfns import utilityfn_registry


if TYPE_CHECKING:
    from is_openspiel.base.node import StateNode


_PLAYER_A_PLANE, _PLAYER_B_PLANE = 0, 1
_FLAG_A_PLANE, _FLAG_B_PLANE = 2, 3
_WALL_PLANE = 4


@cache
def _base_positions_from_grid(grid: str) -> tuple[tuple[int, int], tuple[int, int]]:
    """Locate player 0's and player 1's home bases in a `grid` string.

    Cached since a game's `grid` parameter is fixed for its lifetime, so
    repeated lookups on the same grid never need to re-scan it.

    Raises:
        ValueError: If `grid` is missing an `'a'` or `'b'` base.
    """
    base_a: tuple[int, int] | None = None
    base_b: tuple[int, int] | None = None
    for row, line in enumerate(grid.split("\n")):
        for col, char in enumerate(line):
            if char == "a":
                base_a = (row, col)
            elif char == "b":
                base_b = (row, col)
    if base_a is None or base_b is None:
        raise ValueError(f"grid is missing a base: {grid!r}")
    return base_a, base_b


def _base_positions(state: StateNode) -> tuple[tuple[int, int], tuple[int, int]]:
    """Locate player 0's and player 1's home bases from the `grid` parameter.

    Base positions are static for a given game configuration but cannot be
    read off the observation tensor once a flag is picked up, since a
    carried flag's plane tracks the carrier instead of the home base.
    """
    grid = cast("str", state.get_game().get_parameters()["grid"])
    return _base_positions_from_grid(grid)


class Board(NamedTuple):
    """A Capture the Flag position, decoded from the observation tensor.

    Positions follow the Berkeley Pacman convention: each element (player,
    flag) is a `(row, col)` coordinate rather than a dense one-hot plane.

    Attributes:
        walls: Whether each cell is an obstacle, shaped `(rows, cols)`.
        player_positions: `(row, col)` for player 0 and player 1,
            respectively.
        flag_positions: `(row, col)` for player 0's flag and player 1's
            flag, respectively. A flag's position equals its carrier's
            position while held, otherwise its home base.
        flag_carriers: Id of the player carrying player 0's flag and
            player 1's flag, respectively; `None` if that flag is loose
            (at its home base). A flag is only ever carried by the
            opponent, so this is unambiguous.
        base_positions: `(row, col)` of player 0's and player 1's home
            bases, respectively. Unlike `flag_positions`, these never
            move, so they stay meaningful while a flag is being carried.
    """

    walls: npt.NDArray[np.bool_]
    player_positions: tuple[tuple[int, int], tuple[int, int]]
    flag_positions: tuple[tuple[int, int], tuple[int, int]]
    flag_carriers: tuple[int | None, int | None]
    base_positions: tuple[tuple[int, int], tuple[int, int]]


def _parse_state(state: StateNode, player_id: int) -> Board:
    """Decode a Capture the Flag position from the observation tensor.

    Grid dimensions are read from the observation tensor shape, so this
    works for any grid the game is configured with.

    Returns:
        The decoded `Board`.
    """
    obs_shape = state.get_game().observation_tensor_shape()
    planes = np.array(state.observation_tensor(player_id), dtype=np.int8).reshape(
        obs_shape
    )

    def _position(plane: npt.NDArray[np.int8]) -> tuple[int, int]:
        row, col = np.argwhere(plane == 1)[0]
        return int(row), int(col)

    player_positions = (
        _position(planes[_PLAYER_A_PLANE]),
        _position(planes[_PLAYER_B_PLANE]),
    )
    flag_positions = (
        _position(planes[_FLAG_A_PLANE]),
        _position(planes[_FLAG_B_PLANE]),
    )

    def _carrier(owner: int) -> int | None:
        opponent = 1 - owner
        if flag_positions[owner] == player_positions[opponent]:
            return opponent
        return None

    flag_carriers = (_carrier(0), _carrier(1))

    return Board(
        walls=planes[_WALL_PLANE] == 1,
        player_positions=player_positions,
        flag_positions=flag_positions,
        flag_carriers=flag_carriers,
        base_positions=_base_positions(state),
    )


@utilityfn_registry.register(game="capture_the_flag")
def heuristic(state: StateNode, player_id: int) -> float:
    """Evaluate a Capture the Flag state from `player_id`'s perspective."""
    # board = _parse_state(state, player_id)
    raise NotImplementedError()
