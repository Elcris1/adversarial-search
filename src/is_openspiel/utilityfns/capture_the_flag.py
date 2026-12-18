"""Utility functions for Capture the Flag.

Two players occupy opposite ends of a grid, each with a home base holding
their own flag. Moving onto the opponent's flag while it is at its home base
picks it up; returning to your own base while carrying the opponent's flag
(and your own flag is still home) scores a capture. A flag carrier caught
Manhattan-adjacent to the defender inside the defender's home territory is
tagged: the carrier respawns at their base and the flag returns home.

First player to reach `score_limit` captures wins; if `horizon` steps pass
with no winner, the game is a draw.

Selected grading heuristic (`heuristic` -> `route_progress`):
    Benchmarked against `flag_possession` (F2), `carrier_interception` (F3),
    and `path_defense` (F4) across 1,120+ games spanning 3x5 and 5x7 open and
    obstacle grids under Expectiminimax (depth 1), Alpha-Beta (depth 2), and
    MCTS-Chance. `route_progress` (F1) is undefeated across all Expectiminimax
    regimes (3W-37D-0L vs F4 on 5x7 open, 1W-39D-0L vs F2 on 5x7 obstacles,
    20W-0L vs Default on 3x5 and 5x7, 18W-2D vs Random on 3x5, 20W-0L vs Random
    on 5x7) and maintains a smooth gradient when both flags are carried.
    See `docs/heuristics/BENCHMARK_REPORT.md` and
    `docs/heuristics/EXECUTION_LOG.md` for full execution details.
"""

from __future__ import annotations

import re
from collections import deque
from functools import cache
from math import inf
from typing import TYPE_CHECKING, NamedTuple, cast

import numpy as np
import numpy.typing as npt

from is_openspiel.utilityfns import utilityfn_registry

if TYPE_CHECKING:
    from collections.abc import Callable

    from is_openspiel.base.node import StateNode


_PLAYER_A_PLANE, _PLAYER_B_PLANE = 0, 1
_FLAG_A_PLANE, _FLAG_B_PLANE = 2, 3
_WALL_PLANE = 4

Position = tuple[int, int]
_STEPS = ((-1, 0), (0, 1), (1, 0), (0, -1))
_ACTIONS = (*_STEPS, (0, 0))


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
        scores: Completed captures for each player.
    """

    walls: npt.NDArray[np.bool_]
    player_positions: tuple[tuple[int, int], tuple[int, int]]
    flag_positions: tuple[tuple[int, int], tuple[int, int]]
    flag_carriers: tuple[int | None, int | None]
    base_positions: tuple[tuple[int, int], tuple[int, int]]
    scores: tuple[int, int] = (0, 0)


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

    # The five tensor planes omit scores and explicit carrying status.
    # The public state representation includes both, including when a flag
    # is being carried at its original base or players overlap after a tag.
    snapshot = str(state)
    carriers = re.search(
        r"Carrier\(A's flag\): (-?\d+) Carrier\(B's flag\): (-?\d+)", snapshot
    )
    scores = re.search(r"Score: A=(\d+) B=(\d+)", snapshot)
    if carriers is None or scores is None:
        raise ValueError("Missing Capture the Flag score or carrier status")
    carrier_a, carrier_b = (int(value) for value in carriers.groups())
    flag_carriers = (
        None if carrier_a < 0 else carrier_a,
        None if carrier_b < 0 else carrier_b,
    )

    return Board(
        walls=planes[_WALL_PLANE] == 1,
        player_positions=player_positions,
        flag_positions=flag_positions,
        flag_carriers=flag_carriers,
        base_positions=_base_positions(state),
        scores=(int(scores[1]), int(scores[2])),
    )


@cache
def _distances(
    shape: tuple[int, int], walls: bytes, source: Position
) -> dict[Position, int]:
    """Shortest unobstructed path length from a fixed base to every cell."""
    obstacles = np.frombuffer(walls, dtype=np.bool_).reshape(shape)
    distances = {source: 0}
    frontier = deque([source])
    rows, cols = shape
    while frontier:
        row, col = frontier.popleft()
        for dr, dc in _STEPS:
            nr, nc = row + dr, col + dc
            neighbor = nr, nc
            if (
                0 <= nr < rows
                and 0 <= nc < cols
                and not obstacles[neighbor]
                and neighbor not in distances
            ):
                distances[neighbor] = distances[row, col] + 1
                frontier.append(neighbor)
    return distances


def _route_distances(board: Board, player: int) -> tuple[float, float, float]:
    """Return distance to own base, opponent base and between bases."""
    rows, cols = board.walls.shape
    shape = rows, cols
    walls = board.walls.tobytes()
    home = _distances(shape, walls, board.base_positions[player])
    enemy = _distances(shape, walls, board.base_positions[1 - player])
    position = board.player_positions[player]
    return (
        home.get(position, inf),
        enemy.get(position, inf),
        home.get(board.base_positions[1 - player], inf),
    )


def _proximity(distance: float, base_distance: float) -> float:
    if base_distance == inf:
        return 0.0
    return 1.0 / (1.0 + distance / max(1.0, base_distance))


def _route_potential(board: Board, player: int) -> float:
    home, enemy, base_distance = _route_distances(board, player)
    carrying = board.flag_carriers[1 - player] == player
    remaining = home if carrying else enemy + base_distance
    progress = _proximity(remaining, base_distance)
    if carrying:
        # A carrier cannot score while their own flag is away.
        readiness = 1.0 if board.flag_carriers[player] is None else 0.5
        return 0.25 + readiness * progress
    return progress


def _possession_potential(board: Board, player: int) -> float:
    home, enemy, base_distance = _route_distances(board, player)
    if board.flag_carriers[1 - player] != player:
        return 0.25 * _proximity(enemy, base_distance)
    # Pickup is valuable independently of distance; return proximity matters
    # only when the carrier can actually score.
    return 1.0 + (
        _proximity(home, base_distance) if board.flag_carriers[player] is None else 0.0
    )


def _home_territory(player: int, position: Position, cols: int) -> bool:
    col = position[1]
    return col < cols // 2 if player == 0 else col >= (cols + 1) // 2


def _destination(board: Board, position: Position, step: Position) -> Position:
    row, col = position[0] + step[0], position[1] + step[1]
    rows, cols = board.walls.shape
    if 0 <= row < rows and 0 <= col < cols and not board.walls[row, col]:
        return row, col
    return position


def _tag_exposure(board: Board, carrier: int) -> float:
    """One-round opportunity for the defender to tag the existing carrier."""
    defender = 1 - carrier
    if board.flag_carriers[defender] != carrier:
        return 0.0

    carrier_pos = board.player_positions[carrier]
    defender_pos = board.player_positions[defender]
    carrier_moves = [_destination(board, carrier_pos, step) for step in _ACTIONS]
    defender_moves = [_destination(board, defender_pos, step) for step in _ACTIONS]
    cols = board.walls.shape[1]
    if not any(_home_territory(defender, move, cols) for move in carrier_moves):
        return 0.0

    def threatens(carrier_end: Position, defender_end: Position) -> bool:
        if (
            carrier_end != carrier_pos
            and carrier_end == board.base_positions[carrier]
            and board.flag_carriers[carrier] is None
        ):
            return False  # Capture resolves during movement, before tags.
        distance = abs(carrier_end[0] - defender_end[0]) + abs(
            carrier_end[1] - defender_end[1]
        )
        return distance == 1 and _home_territory(defender, carrier_end, cols)

    best = 0
    for defender_move in defender_moves:
        opportunities = 0
        for carrier_move in carrier_moves:
            # Both initiative orders are equally probable. The opponent's
            # current cell blocks movement until that opponent moves away.
            carrier_first = (
                carrier_pos if carrier_move == defender_pos else carrier_move
            )
            defender_second = (
                defender_pos if defender_move == carrier_first else defender_move
            )
            opportunities += threatens(carrier_first, defender_second)

            defender_first = (
                defender_pos if defender_move == carrier_pos else defender_move
            )
            carrier_second = (
                carrier_pos if carrier_move == defender_first else carrier_move
            )
            opportunities += threatens(carrier_second, defender_first)
        best = max(best, opportunities)
    return best / (2 * len(_ACTIONS))


def _interception_potential(board: Board, player: int) -> float:
    return _route_potential(board, player) - 1.5 * _tag_exposure(board, player)


@cache
def _border_cells(
    shape: tuple[int, int], walls: bytes, defender: int
) -> tuple[Position, ...]:
    """Walkable cells in defender's home territory adjacent to non-home cells."""
    obstacles = np.frombuffer(walls, dtype=np.bool_).reshape(shape)
    rows, cols = shape
    border: list[Position] = []
    for row in range(rows):
        for col in range(cols):
            if obstacles[row, col] or not _home_territory(defender, (row, col), cols):
                continue
            for dr, dc in _STEPS:
                nr, nc = row + dr, col + dc
                if (
                    0 <= nr < rows
                    and 0 <= nc < cols
                    and not obstacles[nr, nc]
                    and not _home_territory(defender, (nr, nc), cols)
                ):
                    border.append((row, col))
                    break
    return tuple(border)


def _defense_potential(board: Board, defender: int) -> float:
    """Path-defense border control + direct pursuit against an invading carrier."""
    carrier = 1 - defender
    if board.flag_carriers[defender] != carrier:
        return 0.0

    rows, cols = board.walls.shape
    carrier_pos = board.player_positions[carrier]
    if not _home_territory(defender, carrier_pos, cols):
        return 0.0

    shape = (rows, cols)
    walls = board.walls.tobytes()
    defender_pos = board.player_positions[defender]

    dist_to_carrier = _distances(shape, walls, defender_pos).get(carrier_pos, inf)
    pursuit = 0.0 if dist_to_carrier == inf else 1.0 / (1.0 + dist_to_carrier)

    worst_margin = inf
    for border_cell in _border_cells(shape, walls, defender):
        b_dists = _distances(shape, walls, border_cell)
        d_carrier = b_dists.get(carrier_pos, inf)
        if d_carrier == inf:
            continue
        d_defender = b_dists.get(defender_pos, inf)
        margin = d_carrier - (d_defender - 1) if d_defender < inf else -inf
        worst_margin = min(worst_margin, margin)

    if worst_margin == inf:
        border_control = 1.0
    elif worst_margin == -inf:
        border_control = 0.0
    else:
        border_control = 0.5 * (1.0 + worst_margin / (1.0 + abs(worst_margin)))

    return 0.45 * (0.6 * pursuit + 0.4 * border_control)


def _path_defense_potential(board: Board, player: int) -> float:
    return _route_potential(board, player) + _defense_potential(board, player)


def _evaluate(
    state: StateNode,
    player_id: int,
    potential: Callable[[Board, int], float],
    capture_weight: float,
) -> float:
    if state.is_terminal():
        return state.returns()[player_id]
    if state.is_chance_node():
        expected = sum(
            probability
            * _evaluate(
                state.apply_action(action), player_id, potential, capture_weight
            )
            for action, probability in state.chance_outcomes()
        )
        # Preserve strict terminal ordering, including a forced chance result.
        zero_sum = cast("bool", state.get_game().get_parameters()["zero_sum"])
        low = -1.0 + 1e-12 if zero_sum else 1e-12
        return max(low, min(1.0 - 1e-12, expected))

    board = _parse_state(state, player_id)
    params = state.get_game().get_parameters()
    opponent = 1 - player_id
    score_limit = cast("int", params["score_limit"])
    score_margin = board.scores[player_id] - board.scores[opponent]
    raw = (
        capture_weight * score_margin
        + potential(board, player_id)
        - potential(board, opponent)
    ) / score_limit
    value = raw / (1.0 + abs(raw))
    # In the optional general-sum variant a loss and a draw both return zero.
    return value if cast("bool", params["zero_sum"]) else (1.0 + value) / 2.0


@utilityfn_registry.register(game="capture_the_flag")
def route_progress(state: StateNode, player_id: int) -> float:
    """F1: Phase-dependent wall-aware routes to a complete capture."""
    return _evaluate(state, player_id, _route_potential, 4.0)


@utilityfn_registry.register(game="capture_the_flag")
def flag_possession(state: StateNode, player_id: int) -> float:
    """F2: Event-inspired possession and scoring potential."""
    return _evaluate(state, player_id, _possession_potential, 6.0)


@utilityfn_registry.register(game="capture_the_flag")
def carrier_interception(state: StateNode, player_id: int) -> float:
    """F3: Route progress adjusted for one-round legal interception threats."""
    return _evaluate(state, player_id, _interception_potential, 4.0)


@utilityfn_registry.register(game="capture_the_flag")
def path_defense(state: StateNode, player_id: int) -> float:
    """F4: Route progress plus reach-avoid exit-border defense and pursuit."""
    return _evaluate(state, player_id, _path_defense_potential, 4.0)


@utilityfn_registry.register(game="capture_the_flag")
def heuristic(state: StateNode, player_id: int) -> float:
    """Selected grading heuristic; delegates to `route_progress` (F1)."""
    return route_progress(state, player_id)
