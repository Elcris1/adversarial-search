"""Utility functions for Dots and Boxes.

Players alternate drawing one edge between two adjacent dots. Drawing a box's
fourth edge claims that box and earns the player another turn, so turns do not
simply alternate. Whoever claims more boxes wins.

A box with three of its edges already drawn can be claimed by whoever moves
next:

    +---+
    |        three edges drawn; the fourth claims the box
    +---+

Reference online game: https://dotsandboxes.org/

Selected grading heuristic (`heuristic` -> `chain_control`):
    Benchmarked against `capturable_boxes` (D1) and `endgame_value` (D3) across
    2x2 pilot matches under Expectiminimax depth 3 (19W-5D-16L pairwise, #1
    overall) and 3x3 boards with 15 randomized 6-ply openings under Alpha-Beta
    depth 3 (54W-0D-6L, +0.800: 28-2 vs D1 and 26-4 vs D3; fastest at 5.8 ms
    median vs 8.2 ms for D1 and 14.1 ms for D3).
    See `docs/heuristics/BENCHMARK_REPORT.md` for full execution details.
"""

from __future__ import annotations

from typing import TYPE_CHECKING, NamedTuple, cast

import numpy as np
import numpy.typing as npt

from is_openspiel.utilityfns import utilityfn_registry

if TYPE_CHECKING:
    from is_openspiel.base.node import StateNode


_PLAYER_0_PLANE, _PLAYER_1_PLANE = 1, 2
_H_EDGE, _V_EDGE, _BOX = 0, 1, 2
_UNCLAIMED = -1
_CHAIN_EDGES = 2
_CAPTURABLE_EDGES = 3
_CLOSED_CHAIN_CAPTURES = 2
_MIN_LONG_CHAIN = 3
_MIN_LOOP = 4
_CONTROLLED_VALUE_THRESHOLD = 2
_ODD_CHAIN_REMAINDER = 3
_EVEN_BOX_REMAINDER = 2


class Board(NamedTuple):
    """A Dots and Boxes position, decoded from the observation tensor.

    On a board of `rows` x `cols` boxes there are `rows + 1` rows of
    horizontal edges and `cols + 1` columns of vertical edges.

    Attributes:
        boxes: Owner of each box, shaped `(rows, cols)`; -1 if unclaimed,
            otherwise the player id.
        horizontal: Whether each horizontal edge is drawn, shaped
            `(rows + 1, cols)`. `horizontal[r, c]` is the edge above box
            `(r, c)`, so row `rows` is the bottom border.
        vertical: Whether each vertical edge is drawn, shaped
            `(rows, cols + 1)`. `vertical[r, c]` is the edge left of box
            `(r, c)`, so column `cols` is the right border.
        edges_per_box: How many of a box's four edges are drawn, shaped
            `(rows, cols)` with values 0 to 4. A box reaches 4 exactly when
            it is claimed, and a box at 3 can be claimed by whoever moves
            next.
    """

    boxes: npt.NDArray[np.int8]
    horizontal: npt.NDArray[np.bool_]
    vertical: npt.NDArray[np.bool_]
    edges_per_box: npt.NDArray[np.int8]


def _parse_board(state: StateNode, player_id: int) -> Board:
    """Decode a Dots and Boxes position from the observation tensor.

    Board dimensions are read from the game parameters, so this works for any
    board size the game is configured with.

    Returns:
        The decoded `Board`.
    """
    params = state.get_game().get_parameters()
    rows = cast("int", params["num_rows"])
    cols = cast("int", params["num_cols"])

    # Original shape contains information at the dot level. This
    # is why there is one extra row and column (one more than boxes).
    #
    # Since boxes and edges are anchored to the top-left dot
    # right(bottom)-most dots only store vertical(horizontal)
    # edge information. Following this argument, the bottom-right
    # dot stores neither edge nor box information.
    #
    # Tensor shape is: (3, `rows + 1` x `cols + 1`, 3)
    planes = np.array(state.observation_tensor(player_id), dtype=np.int8)
    planes = planes.reshape(state.get_game().observation_tensor_shape())

    # Collapse 3 planes into one with -1, 0 and 1 to indicate
    # box or edge owner
    flat = np.full(planes.shape[1:], _UNCLAIMED, dtype=np.int8)
    flat[planes[_PLAYER_0_PLANE] == 1] = 0
    flat[planes[_PLAYER_1_PLANE] == 1] = 1
    owner = flat.reshape(rows + 1, cols + 1, planes.shape[2])

    # Drop last (+1) column, right-most H-edge cannot be claimed
    horizontal = owner[:, :cols, _H_EDGE] != _UNCLAIMED
    # Drop last (+1) row, bottom-most V-edge cannot be claimed
    vertical = owner[:rows, :, _V_EDGE] != _UNCLAIMED
    # Drop last (+1) row and column, these boxes cannot be claimed
    boxes = owner[:rows, :cols, _BOX]

    # Cast to int otherwise '+' may act as logical OR
    edges_per_box = (
        horizontal[:-1].astype(np.int8)
        + horizontal[1:].astype(np.int8)
        + vertical[:, :-1].astype(np.int8)
        + vertical[:, 1:].astype(np.int8)
    )
    return Board(
        boxes=boxes,
        horizontal=horizontal,
        vertical=vertical,
        edges_per_box=edges_per_box,
    )


def _claimed_margin(board: Board, player_id: int) -> int:
    return int(np.count_nonzero(board.boxes == player_id)) - int(
        np.count_nonzero(board.boxes == 1 - player_id),
    )


def _bounded(raw: float) -> float:
    return raw / (1 + abs(raw))


def _capture_margin(board: Board, turn_sign: int) -> float:
    available = int(np.count_nonzero(board.edges_per_box == _CAPTURABLE_EDGES))
    return turn_sign * 0.5 * available


@utilityfn_registry.register(game="dots_and_boxes")
def capturable_boxes(state: StateNode, player_id: int) -> float:
    """D1: banked box margin and immediately available captures."""
    if state.is_terminal():
        return float(state.returns()[player_id])

    board = _parse_board(state, player_id)
    turn_sign = 1 if state.current_player() == player_id else -1
    return _bounded(
        _claimed_margin(board, player_id) + _capture_margin(board, turn_sign),
    )


class Component(NamedTuple):
    """Path or cycle of unclaimed boxes connected by undrawn edges.

    A loop is unopened. A path has zero, one or two capturable ends;
    its other ends have undrawn exterior edges.
    """

    size: int
    captures: int
    loop: bool


def _simple_components(board: Board) -> list[Component] | None:
    """Find components only when every remaining box has one or two gaps."""
    remaining = board.boxes == _UNCLAIMED
    if np.any(remaining & (board.edges_per_box < _CHAIN_EDGES)):
        return None

    rows, cols = board.boxes.shape
    unseen = {(int(row), int(col)) for row, col in np.argwhere(remaining)}
    components: list[Component] = []
    while unseen:
        pending = [unseen.pop()]
        size, captures, exterior = 0, 0, 0
        while pending:
            row, col = pending.pop()
            size += 1
            captures += int(board.edges_per_box[row, col] == _CAPTURABLE_EDGES)
            neighbors = (
                (row - 1, col, board.horizontal[row, col]),
                (row + 1, col, board.horizontal[row + 1, col]),
                (row, col - 1, board.vertical[row, col]),
                (row, col + 1, board.vertical[row, col + 1]),
            )
            for nr, nc, drawn in neighbors:
                if drawn:
                    continue
                if nr < 0 or nr >= rows or nc < 0 or nc >= cols:
                    exterior += 1
                elif (nr, nc) in unseen:
                    unseen.remove((nr, nc))
                    pending.append((nr, nc))
        ends = exterior + captures
        if ends not in (0, 2):
            return None
        components.append(Component(size, captures, ends == 0))
    return components


def _handout_size(component: Component) -> int:
    return 4 if component.loop or component.captures == _CLOSED_CHAIN_CAPTURES else 2


def _ordered_endgame_margin(components: list[Component]) -> int:
    """Approximate controller margin with a fixed shortest-first opening order."""
    value = 0
    for component in sorted(components, key=lambda c: (c.size, c.loop), reverse=True):
        surrender = component.size - value
        handout = _handout_size(component)
        keep = component.size - 2 * handout + value
        value = (
            max(surrender, keep)
            if component.loop or component.size > handout
            else surrender
        )
    return value


def _chain_margin(components: list[Component]) -> int:
    """Predict the remaining box margin for the actual player to move."""
    opened = [component for component in components if component.captures]
    unopened = [component for component in components if not component.captures]
    future = _ordered_endgame_margin(unopened)
    captured = sum(component.size for component in opened)
    # Taking every open chain leaves the current player to open the next one.
    take_all = captured - future
    # Alternatively take every chain except a final legal handout, keeping control.
    handouts = [
        _handout_size(component)
        for component in opened
        if component.size >= _handout_size(component)
    ]
    if handouts:
        keep_control = captured - 2 * min(handouts) + future
        return max(take_all, keep_control)
    return take_all


@utilityfn_registry.register(game="dots_and_boxes")
def chain_control(state: StateNode, player_id: int) -> float:
    """D2: capture-versus-handout projection for paths and loops."""
    if state.is_terminal():
        return float(state.returns()[player_id])

    board = _parse_board(state, player_id)
    turn_sign = 1 if state.current_player() == player_id else -1
    components = _simple_components(board)
    future = (
        _capture_margin(board, turn_sign)
        if components is None
        else turn_sign * _chain_margin(components)
    )
    return _bounded(_claimed_margin(board, player_id) + future)


def _closed_endgame_value(components: list[Component]) -> int:
    """Exact controller margin for unopened long chains and loops (Allcock, 2021)."""
    if not components:
        return 0
    chains = [component.size for component in components if not component.loop]
    loops = [component.size for component in components if component.loop]
    size = sum(chains) + sum(loops)
    threes = chains.count(3)
    fours = loops.count(4)
    bonus = 8 if not chains else 6 if loops and threes == len(chains) else 4
    controlled = size - 4 * len(chains) - 8 * len(loops) + bonus

    if controlled >= _CONTROLLED_VALUE_THRESHOLD:
        return controlled
    if controlled == 0 and fours and not (chains == [3, 3] and loops == [4]):
        return 0
    if threes == 0 or (threes == 1 and size % 4 == _ODD_CHAIN_REMAINDER):
        return _small_controlled_value(controlled, fours, size)
    return 1 if size % 2 else 2


def _small_controlled_value(controlled: int, fours: int, size: int) -> int:
    """Allcock's remaining cases for zero three-chains or the odd-chain case."""
    if controlled + 4 * fours >= _CONTROLLED_VALUE_THRESHOLD:
        remainder = controlled % 8
        return min(remainder, 8 - remainder)
    if size % 2:
        return 1 if fours % 2 else 3
    if size % 4 == _EVEN_BOX_REMAINDER:
        return 2
    return 0 if fours % 2 else 4


@utilityfn_registry.register(game="dots_and_boxes")
def endgame_value(state: StateNode, player_id: int) -> float:
    """D3: exact unopened long-chain/loop value, D1 elsewhere."""
    if state.is_terminal():
        return float(state.returns()[player_id])

    board = _parse_board(state, player_id)
    turn_sign = 1 if state.current_player() == player_id else -1
    components = _simple_components(board)
    if components is not None and all(
        not component.captures
        and (
            component.size >= _MIN_LOOP
            if component.loop
            else component.size >= _MIN_LONG_CHAIN
        )
        for component in components
    ):
        # The current player opens a component, making the opponent controller.
        future: float = -turn_sign * _closed_endgame_value(components)
    else:
        future = _capture_margin(board, turn_sign)
    return _bounded(_claimed_margin(board, player_id) + future)


@utilityfn_registry.register(game="dots_and_boxes")
def heuristic(state: StateNode, player_id: int) -> float:
    """Selected grading entry point; delegates to `chain_control` (D2)."""
    return chain_control(state, player_id)
