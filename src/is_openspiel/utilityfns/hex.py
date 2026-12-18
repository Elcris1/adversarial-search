"""Utility functions for Hex.

Players alternate placing a stone on any empty cell; stones are never captured
or moved. Player 0 (`x`) wins by connecting the top edge to the bottom edge,
player 1 (`o`) by connecting the left edge to the right edge, through an
unbroken chain of their own adjacent stones.

A filled board always contains exactly one such chain, so Hex can never end in
a draw.

Cells are hexagonal, thereby in row-major layout, each row is offset half a
cell to the right of the one above it, so the six neighbours of `(row, col)`
are the two cells beside it, `(row - 1, col)` and `(row - 1, col + 1)` above,
and `(row + 1, col - 1)` and `(row + 1, col)` below.

Selected grading heuristic (`heuristic` -> `two_distance`):
    Benchmarked against `shortest_path` (H1) and `electrical_resistance` (H2)
    under Alpha-Beta (depth 2) across 5x5 pilot matches (40W-0L pairwise,
    20W-0L vs Default and Random), 15 randomized 2-ply openings on 5x5
    (50W-10L: 23-7 vs H2, 27-3 vs H1; 18.2 ms median vs 40.2 ms for H2), and
    rectangular 4x5 boards (44W-16L: 20-10 vs H2, 24-6 vs H1).
    See `docs/heuristics/BENCHMARK_REPORT.md` for full execution details.
"""

from __future__ import annotations

from collections import deque
from functools import lru_cache
from itertools import combinations
from math import log
from typing import TYPE_CHECKING, NamedTuple

import numpy as np
import numpy.typing as npt

from is_openspiel.utilityfns import utilityfn_registry

if TYPE_CHECKING:
    from is_openspiel.base.node import StateNode


EMPTY = -1
"""Value marking an unoccupied cell in `Board.cells`."""

NEIGHBORS_OFFSETS = ((-1, 0), (-1, 1), (0, -1), (0, 1), (1, -1), (1, 0))
"""`(d_row, d_col)` offsets of a cell's six neighbors."""

_PLAYER_CHARS = ("x", "o")
_TWO_DISTANCE_NEIGHBORS = 2


class CellPosition(NamedTuple):
    """Board cell position."""

    row: int
    column: int


class Board(NamedTuple):
    """A Hex position.

    Attributes:
        cells: Owner of each cell, shaped `(rows, cols)`; `EMPTY` if the cell
            is empty, otherwise the player id that occupies it.
        connects_rows: For each player, whether they win by connecting the
            first row to the last (player 0) rather than the first column to
            the last (player 1).
    """

    cells: npt.NDArray[np.int8]
    connects_rows: tuple[bool, bool] = (True, False)

    def neighbours(self, row: int, col: int) -> list[CellPosition]:
        """Return the on-board neighbours of `(row, col)`.

        Args:
            row: Row index of the cell.
            col: Column index of the cell.

        Returns:
            Up to six `(row, col)` pairs, omitting any off the board.
        """
        rows, cols = self.cells.shape
        return [
            CellPosition(row + d_row, col + d_col)
            for d_row, d_col in NEIGHBORS_OFFSETS
            if 0 <= row + d_row < rows and 0 <= col + d_col < cols
        ]

    def get_player_edges(
        self,
        player_id: int,
    ) -> tuple[list[CellPosition], list[CellPosition]]:
        """Get cells near the edges for each player.

        Args:
            player_id: Player whose edges to retrieve.

        Returns:
            The list of edges (north, south) for player 0
            and (west, east) for player 1.
        """
        rows, cols = self.cells.shape
        if player_id not in (0, 1):
            msg = f"invalid player id {player_id}"
            raise ValueError(msg)
        if self.connects_rows[player_id]:
            return (
                [CellPosition(0, col) for col in range(cols)],
                [CellPosition(rows - 1, col) for col in range(cols)],
            )
        return (
            [CellPosition(row, 0) for row in range(rows)],
            [CellPosition(row, cols - 1) for row in range(rows)],
        )


@lru_cache(maxsize=2048)
def _parse_str_board(board: str) -> npt.NDArray[np.int8]:
    """Cached parsing function."""
    rows = [line.split() for line in board.rstrip("\n").split("\n")]

    n_rows = len(rows[0])
    if any(len(row) != n_rows for row in rows):
        msg = f"hex rows have differing lengths: {sorted(map(len, rows))}"
        raise ValueError(msg)

    cells = np.full((len(rows), len(rows[0])), EMPTY, dtype=np.int8)
    for player_id, char in enumerate(_PLAYER_CHARS):
        for row_index, row in enumerate(rows):
            for col_index, cell in enumerate(row):
                if cell == char:
                    cells[row_index, col_index] = player_id

    return cells


def _parse_board(state: StateNode) -> Board:
    """Decode a Hex position from the state's string representation.

    Board dimensions are taken from the representation itself, so this works
    for any `num_rows` and `num_cols` the game is configured with.

    Args:
        state: State to decode. The position does not depend on a perspective,
            so no player id is needed.

    Returns:
        The decoded `Board`.

    Raises:
        ValueError: If the rows do not all have the same length, which would
            mean the representation is not the expected rhombus.
    """
    return Board(cells=_parse_str_board(str(state)).copy())


class ConnectionGraph(NamedTuple):
    """Passable cell graph, including both virtual target edges."""

    neighbours: dict[int, set[int]]
    costs: dict[int, int]
    source: int
    target: int


@lru_cache(maxsize=32)
def _geometry(rows: int, columns: int) -> tuple[tuple[int, ...], ...]:
    """Cache physical adjacency for a board shape."""
    return tuple(
        tuple(
            (row + dr) * columns + col + dc
            for dr, dc in NEIGHBORS_OFFSETS
            if 0 <= row + dr < rows and 0 <= col + dc < columns
        )
        for row in range(rows)
        for col in range(columns)
    )


def _connection_graph(board: Board, player_id: int) -> ConnectionGraph:
    """Remove opposing stones and connect virtual vertices to goal edges."""
    rows, columns = board.cells.shape
    cells = board.cells.ravel().tolist()
    source, target = len(cells), len(cells) + 1
    costs = {
        index: int(owner == EMPTY)
        for index, owner in enumerate(cells)
        if owner in (EMPTY, player_id)
    }
    geometry = _geometry(rows, columns)
    neighbours = {
        cell: {adj for adj in geometry[cell] if adj in costs} for cell in costs
    }
    for boundary, edge in zip(
        (source, target), board.get_player_edges(player_id), strict=True
    ):
        neighbours[boundary] = set()
        for row, col in edge:
            cell = row * columns + col
            if cell in costs:
                neighbours[boundary].add(cell)
                neighbours[cell].add(boundary)
        costs[boundary] = 0

    return ConnectionGraph(neighbours, costs, source, target)


def _bounded(raw: float) -> float:
    return raw / (1.0 + abs(raw))


def _shortest_connection(graph: ConnectionGraph) -> int:
    """Minimum empty cells required along a route, using 0–1 BFS."""
    frontier = deque([graph.source])
    unreachable = graph.target + 1
    distance = {graph.source: 0}
    while frontier:
        cell = frontier.popleft()
        for adj in graph.neighbours[cell]:
            candidate = distance[cell] + graph.costs[adj]
            if candidate >= distance.get(adj, unreachable):
                continue
            distance[adj] = candidate
            if graph.costs[adj]:
                frontier.append(adj)
            else:
                frontier.appendleft(adj)
    return distance.get(graph.target, unreachable)


@utilityfn_registry.register(game="hex")
def shortest_path(state: StateNode, player_id: int) -> float:
    """H1: compare minimal empty-cell connection costs."""
    if state.is_terminal():
        return state.returns()[player_id]
    board = _parse_board(state)
    own = _shortest_connection(_connection_graph(board, player_id))
    enemy = _shortest_connection(_connection_graph(board, 1 - player_id))
    return _bounded(float(enemy - own))


def _zero_components(graph: ConnectionGraph) -> dict[int, int]:
    """Contract zero-resistance connected components."""
    representative: dict[int, int] = {}
    for vertex, cost in graph.costs.items():
        if vertex in representative:
            continue
        representative[vertex] = vertex
        if cost:
            continue
        frontier = [vertex]
        while frontier:
            current = frontier.pop()
            for adj in graph.neighbours[current]:
                if graph.costs[adj] == 0 and adj not in representative:
                    representative[adj] = vertex
                    frontier.append(adj)
    return representative


def _conductances(
    graph: ConnectionGraph, representative: dict[int, int]
) -> dict[int, dict[int, float]]:
    """Construct the circuit, preserving parallel resistor conductances."""
    conductance: dict[int, dict[int, float]] = {
        vertex: {} for vertex in representative.values()
    }
    for vertex, adjacent in graph.neighbours.items():
        start = representative[vertex]
        for adj in adjacent:
            end = representative[adj]
            if vertex >= adj or start == end:
                continue
            amount = 1.0 / (graph.costs[vertex] + graph.costs[adj])
            conductance[start][end] = conductance[start].get(end, 0.0) + amount
            conductance[end][start] = conductance[end].get(start, 0.0) + amount
    return conductance


def _reachable(conductance: dict[int, dict[int, float]], source: int) -> set[int]:
    reached = {source}
    pending = [source]
    while pending:
        for adj in conductance[pending.pop()]:
            if adj not in reached:
                reached.add(adj)
                pending.append(adj)
    return reached


def _circuit_resistance(graph: ConnectionGraph) -> float:
    """Effective goal-to-goal resistance under a one-volt potential."""
    representative = _zero_components(graph)
    source, target = representative[graph.source], representative[graph.target]
    limit = float(2 * graph.target + 2)
    if source == target:
        return 1.0 / limit
    circuit = _conductances(graph, representative)
    reached = _reachable(circuit, source)
    if target not in reached:
        return limit

    interior = sorted(reached - {source, target})
    index = {vertex: i for i, vertex in enumerate(interior)}
    matrix = np.zeros((len(interior), len(interior)))
    rhs = np.zeros(len(interior))
    for vertex, i in index.items():
        matrix[i, i] = sum(circuit[vertex].values())
        for adj, conductance in circuit[vertex].items():
            if adj == source:
                rhs[i] += conductance
            elif adj != target:
                matrix[i, index[adj]] -= conductance
    voltage = {source: 1.0, target: 0.0}
    if interior:
        voltage.update(
            zip(interior, np.linalg.solve(matrix, rhs).tolist(), strict=True)
        )
    # Unit voltage makes total dissipated power equal to effective conductance.
    power = sum(
        conductance * (voltage[vertex] - voltage[adj]) ** 2
        for vertex in reached
        for adj, conductance in circuit[vertex].items()
        if vertex < adj
    )
    return min(limit, max(1.0 / limit, 1.0 / max(power, 1.0 / limit)))


@utilityfn_registry.register(game="hex")
def electrical_resistance(state: StateNode, player_id: int) -> float:
    """H2: compare the effective electrical resistance of both circuits."""
    if state.is_terminal():
        return state.returns()[player_id]
    board = _parse_board(state)
    own = _circuit_resistance(_connection_graph(board, player_id))
    enemy = _circuit_resistance(_connection_graph(board, 1 - player_id))
    return _bounded(log(enemy) - log(own))


def _reduce_graph(graph: ConnectionGraph) -> dict[int, set[int]]:
    """Eliminate friendly stones, retaining all connections between neighbours."""
    reduced = {cell: set(adj) for cell, adj in graph.neighbours.items()}
    for cell, cost in graph.costs.items():
        if cost or cell in (graph.source, graph.target):
            continue
        adjacent = reduced.pop(cell)
        for adj in adjacent:
            reduced[adj].remove(cell)
        for first, second in combinations(adjacent, 2):
            reduced[first].add(second)
            reduced[second].add(first)
    return reduced


def _two_distances(graph: dict[int, set[int]], source: int) -> dict[int, int]:
    """Propagate when the second distinct settled neighbour is available."""
    distance = dict.fromkeys(graph[source], 1)
    distance[source] = 0
    frontier = deque([source, *graph[source]])
    counts: dict[int, int] = dict.fromkeys(graph, 0)
    while frontier:
        cell = frontier.popleft()
        for adj in graph[cell]:
            if adj in distance:
                continue
            counts[adj] += 1
            if counts[adj] == _TWO_DISTANCE_NEIGHBORS:
                distance[adj] = distance[cell] + 1
                frontier.append(adj)
    return distance


def _two_distance_cost(graph: ConnectionGraph) -> float:
    """Queenbee's minimum two-distance sum, with a potential tie-breaker."""
    reduced = _reduce_graph(graph)
    left = _two_distances(reduced, graph.source)
    right = _two_distances(reduced, graph.target)
    sums = [
        left[cell] + right[cell]
        for cell in reduced
        if cell not in (graph.source, graph.target) and cell in left and cell in right
    ]
    if not sums:
        # Unreachable two-distance is not a proven defeat. Distinguish such
        # positions by their ordinary path cost, below one metric unit.
        scale = graph.target + 1
        return float(2 * scale + 1) + _shortest_connection(graph) / (scale + 1)
    best = min(sums)
    return best - sums.count(best) / (graph.target + 1)


@utilityfn_registry.register(game="hex")
def two_distance(state: StateNode, player_id: int) -> float:
    """H3: compare two-route distance potentials from both target edges."""
    if state.is_terminal():
        return state.returns()[player_id]
    board = _parse_board(state)
    own = _two_distance_cost(_connection_graph(board, player_id))
    enemy = _two_distance_cost(_connection_graph(board, 1 - player_id))
    return _bounded(enemy - own)


@utilityfn_registry.register(game="hex")
def heuristic(state: StateNode, player_id: int) -> float:
    """Selected grading entry point; delegates to `two_distance` (H3)."""
    return two_distance(state, player_id)
