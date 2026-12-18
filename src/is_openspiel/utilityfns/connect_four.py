"""Utility functions for Connect Four.

Selected grading heuristic (`line_score` -> `parity_threat_score`):
    Benchmarked against `window_line_score` (C1), `positional_score` (C2), and
    `tactical_threat_score` (C3) under Alpha-Beta (depth 4) across empty-board
    pilot matches (20W-0L vs Default, Random, and C3; 0W-20D-0L vs C2), 20
    randomized 2-ply openings on standard 6x7 (62W-17D-41L, +0.175; beats C2
    18-6-16 and C3 29-3-8), and 15 randomized 2-ply openings on alternate 5x6
    `x_in_row=3` boards (#1 at 49W-0D-41L, +0.089, 4.42 ms median; beats C2
    18-12). Leads combined across all 420 opening games (+0.138 vs +0.076).
    See `docs/heuristics/BENCHMARK_REPORT.md` and
    `docs/heuristics/EXECUTION_LOG.md` for full execution details.
"""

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
def window_line_score(state: StateNode, player_id: int) -> float:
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


@utilityfn_registry.register(game="connect_four")
def line_score(state: StateNode, player_id: int) -> float:
    """Selected grading heuristic; delegates to `parity_threat_score` (C4)."""
    return parity_threat_score(state, player_id)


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


@cache
def _odd_row_mask(rows: int) -> npt.NDArray[np.bool_]:
    """Boolean column mask marking 1-indexed odd rows from the bottom floor."""
    return cast("npt.NDArray[np.bool_]", ((rows - np.arange(rows)) % 2 == 1)[:, None])


def _threat_grid(
    lines: npt.NDArray[np.int8],
    indices: npt.NDArray[np.intp],
    threat_windows: npt.NDArray[np.bool_],
    shape: tuple[int, int],
) -> npt.NDArray[np.bool_]:
    """Grid of empty cells that complete a (k-1)-in-a-row open window."""
    grid = np.zeros(shape[0] * shape[1], dtype=np.bool_)
    grid[indices[threat_windows][lines[threat_windows] == _EMPTY]] = True
    return grid.reshape(shape)


def _active_threats(
    t0_grid: npt.NDArray[np.bool_],
    t1_grid: npt.NDArray[np.bool_],
) -> tuple[npt.NDArray[np.bool_], npt.NDArray[np.bool_]]:
    """Filter out threats shadowed by an opponent threat lower in the same column."""
    rows, cols = t0_grid.shape
    opp0_below = np.zeros((rows, cols), dtype=np.bool_)
    opp1_below = np.zeros((rows, cols), dtype=np.bool_)
    if rows > 1:
        opp0_below[:-1] = np.logical_or.accumulate(t1_grid[:0:-1], axis=0)[::-1]
        opp1_below[:-1] = np.logical_or.accumulate(t0_grid[:0:-1], axis=0)[::-1]
    return t0_grid & ~opp0_below, t1_grid & ~opp1_below


def _open_development(
    own_cnt: npt.NDArray[np.intp],
    opp_cnt: npt.NDArray[np.intp],
    k: int,
) -> float:
    """Weighted count of non-threat open windows with 1..(k-2) own stones."""
    mask = (own_cnt > 0) & (own_cnt < k - 1) & (opp_cnt == 0)
    if not np.any(mask):
        return 0.0
    return float(np.sum(np.power(4.0, own_cnt[mask] - (k - 1))))


@utilityfn_registry.register(game="connect_four")
def parity_threat_score(state: StateNode, player_id: int) -> float:
    """C4: Allis (1988) odd/even threat parity, useless-threat filtering and tactics."""
    if state.is_terminal():
        return state.returns()[player_id]
    board = _parse_board(state, player_id)
    rows, cols = board.shape
    indices = _geometry(state, board)
    if indices.size == 0:
        return 0.0

    k = indices.shape[1]
    flat = board.ravel()
    lines = flat[indices]
    playable = _landing_cells(board)

    p0_cnt = np.count_nonzero(lines == 0, axis=1)
    p1_cnt = np.count_nonzero(lines == 1, axis=1)
    t0_grid = _threat_grid(
        lines, indices, (p0_cnt == k - 1) & (p1_cnt == 0), (rows, cols)
    )
    t1_grid = _threat_grid(
        lines, indices, (p1_cnt == k - 1) & (p0_cnt == 0), (rows, cols)
    )
    act0, act1 = _active_threats(t0_grid, t1_grid)

    imm0 = int(np.count_nonzero(act0 & playable))
    imm1 = int(np.count_nonzero(act1 & playable))
    turn = state.current_player()
    imm_turn, imm_other = (imm0, imm1) if turn == 0 else (imm1, imm0)
    if imm_turn > 0:
        val_turn = 0.95 + 0.04 * _bounded(float(imm_turn))
        return val_turn if player_id == turn else -val_turn
    if imm_other >= _MULTIPLE_THREATS:
        val_turn = -0.95 - 0.04 * _bounded(float(imm_other))
        return val_turn if player_id == turn else -val_turn

    odd_rows = _odd_row_mask(rows)
    fut0 = act0 & ~playable
    fut1 = act1 & ~playable
    parity0 = 2.0 * np.count_nonzero(fut0 & odd_rows) + 0.7 * np.count_nonzero(
        fut0 & ~odd_rows
    )
    parity1 = 2.0 * np.count_nonzero(fut1 & ~odd_rows) + 0.7 * np.count_nonzero(
        fut1 & odd_rows
    )
    stacked0 = float(np.count_nonzero(act0[:-1] & act0[1:])) if rows > 1 else 0.0
    stacked1 = float(np.count_nonzero(act1[:-1] & act1[1:])) if rows > 1 else 0.0
    single_threat_p0 = (-2.5 if turn == 0 else 2.5) if imm_other == 1 else 0.0

    weights = _positional_weights(rows, cols, k)
    position_p0 = float(weights[flat == 0].sum() - weights[flat == 1].sum())
    dev0 = _open_development(p0_cnt, p1_cnt, k)
    dev1 = _open_development(p1_cnt, p0_cnt, k)
    raw_p0 = (
        position_p0
        + 0.30 * (dev0 - dev1)
        + (parity0 - parity1)
        + 2.5 * (stacked0 - stacked1)
        + single_threat_p0
    )
    val_p0 = 0.94 * _bounded(raw_p0)
    return val_p0 if player_id == 0 else -val_p0
