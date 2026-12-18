"""Utility functions for Connect Four."""

from __future__ import annotations

from functools import cache
from typing import TYPE_CHECKING, cast

import numpy as np
import numpy.typing as npt

from is_openspiel.utilityfns import utilityfn_registry

if TYPE_CHECKING:
    from is_openspiel.base.node import StateNode


_WIN_LENGTH = 4
_EMPTY = -1
_MULTIPLE_THREATS = 2


def _parse_board(state: StateNode, player_id: int) -> npt.NDArray[np.int8]:
    """Parse the board from the state observation tensor.

    Returns a 2D numpy array where -1 = empty, 0 = player 0, 1 = player 1.
    """
    # Shape is (3, rows, columns)
    # Where the first '3' represents (player 0, player 1, is_empty)
    obs_shape = state.get_game().observation_tensor_shape()

    # OpenSpiel enumerates rows bottom-to-top; invert to put the floor last.
    obs_array = np.flip(
        np.array(
            state.observation_tensor(player_id),
            dtype=np.int8,
        ).reshape(obs_shape),
        axis=1,
    )
    player_0_pieces = obs_array[0]
    player_1_pieces = obs_array[1]
    if (
        state.get_game().get_parameters().get("egocentric_obs_tensor")
        and player_id == 0
    ):
        # In egocentric mode the first plane is the opponent and the second is self.
        player_0_pieces, player_1_pieces = player_1_pieces, player_0_pieces

    # Build board from boolean masks: -1 = empty, 0 = player 0, 1 = player 1
    board = np.full(player_0_pieces.shape, _EMPTY, dtype=np.int8)
    board[player_0_pieces == 1] = 0
    board[player_1_pieces == 1] = 1
    return board


@cache
def _window_indices(rows: int, columns: int, length: int) -> npt.NDArray[np.intp]:
    """Flat indices of every possible winning line, independent of occupancy."""
    windows = []
    for dr, dc in ((0, 1), (1, 0), (1, 1), (1, -1)):
        for row in range(rows):
            for col in range(columns):
                end_row = row + (length - 1) * dr
                end_col = col + (length - 1) * dc
                if 0 <= end_row < rows and 0 <= end_col < columns:
                    windows.append(
                        [
                            (row + step * dr) * columns + col + step * dc
                            for step in range(length)
                        ]
                    )
    return np.asarray(windows, dtype=np.intp).reshape(-1, length)


def _geometry(state: StateNode, board: npt.NDArray[np.int8]) -> npt.NDArray[np.intp]:
    length = cast(int, state.get_game().get_parameters().get("x_in_row", _WIN_LENGTH))
    return _window_indices(*board.shape, length)


def _landing_cells(board: npt.NDArray[np.int8]) -> npt.NDArray[np.bool_]:
    """Empty cells a disc could reach in a single drop; last row is the floor."""
    supported = np.ones(board.shape, dtype=np.bool_)
    supported[:-1] = board[1:] != _EMPTY
    return cast("npt.NDArray[np.bool_]", (board == _EMPTY) & supported)


def _bounded(raw: float) -> float:
    return raw / (1.0 + abs(raw))


def _line_value(
    lines: npt.NDArray[np.int8],
    playable: npt.NDArray[np.bool_],
    player_id: int,
) -> float:
    """Kang et al. (2019), adapted to open windows and accessible gaps."""
    count = np.count_nonzero(lines == player_id, axis=1)
    unblocked = (count > 0) & np.all(lines != 1 - player_id, axis=1)
    count = count[unblocked]
    gaps = lines.shape[1] - count
    accessible = np.count_nonzero(playable[unblocked], axis=1)
    weights = np.power(4.0, count - (lines.shape[1] - 1))
    return float(np.sum(weights * (1.0 + accessible / np.maximum(gaps, 1))))


@utilityfn_registry.register(game="connect_four")
def line_score(state: StateNode, player_id: int) -> float:
    """C1: value open winning lines and prioritize immediately playable gaps."""
    if state.is_terminal():
        return state.returns()[player_id]
    board = _parse_board(state, player_id)
    indices = _geometry(state, board)
    lines = board.ravel()[indices]
    playable = _landing_cells(board).ravel()[indices]
    raw = _line_value(lines, playable, player_id) - _line_value(
        lines, playable, 1 - player_id
    )
    return _bounded(raw)


@cache
def _positional_weights(
    rows: int, columns: int, length: int
) -> npt.NDArray[np.float64]:
    indices = _window_indices(rows, columns, length)
    weights = np.bincount(indices.ravel(), minlength=rows * columns).astype(float)
    return cast("npt.NDArray[np.float64]", weights / max(1.0, float(weights.max())))


@utilityfn_registry.register(game="connect_four")
def positional_score(state: StateNode, player_id: int) -> float:
    """C2: positional participation in winning lines plus open-line progress."""
    if state.is_terminal():
        return state.returns()[player_id]
    board = _parse_board(state, player_id)
    indices = _geometry(state, board)
    weights = _positional_weights(*board.shape, indices.shape[1])
    flat = board.ravel()
    position = float(
        weights[flat == player_id].sum() - weights[flat == 1 - player_id].sum()
    )
    lines = flat[indices]
    playable = _landing_cells(board).ravel()[indices]
    progress = _line_value(lines, playable, player_id) - _line_value(
        lines, playable, 1 - player_id
    )
    return _bounded(position + 0.25 * progress)


def _group_value(lines: npt.NDArray[np.int8], player_id: int) -> float:
    """Definition 8 of Zuckerman et al. (2007), including their 1/4/8 weights."""
    count = np.count_nonzero(lines == player_id, axis=1)
    unblocked = (count > 0) & np.all(lines != 1 - player_id, axis=1)
    count = count[unblocked]
    return float(np.sum(np.where(count == 1, 1.0, np.power(2.0, count))))


def _winning_landing_count(
    lines: npt.NDArray[np.int8],
    indices: npt.NDArray[np.intp],
    playable: npt.NDArray[np.bool_],
    player_id: int,
) -> int:
    threats = np.count_nonzero(lines == player_id, axis=1) == lines.shape[1] - 1
    gaps = (lines[threats] == _EMPTY) & playable[threats]
    return int(np.unique(indices[threats][gaps]).size)


@utilityfn_registry.register(game="connect_four")
def tactical_threat_score(state: StateNode, player_id: int) -> float:
    """C3: prioritize the next winning drop and independent double threats."""
    if state.is_terminal():
        return state.returns()[player_id]
    board = _parse_board(state, player_id)
    indices = _geometry(state, board)
    lines = board.ravel()[indices]
    playable = _landing_cells(board).ravel()[indices]
    player = state.current_player()
    other = 1 - player
    current_threats = _winning_landing_count(lines, indices, playable, player)
    other_threats = _winning_landing_count(lines, indices, playable, other)
    # Distinct next-turn winning options outrank ordinary group progress.
    raw = _group_value(lines, player) - _group_value(lines, other)
    progress = _bounded(raw)
    if current_threats:
        value = 0.95 + 0.04 * _bounded(float(current_threats))
    elif other_threats >= _MULTIPLE_THREATS:
        value = -0.95 - 0.04 * _bounded(float(other_threats))
    else:
        value = 0.4 * progress - 0.4 * other_threats
    return value if player_id == player else -value
