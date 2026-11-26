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


@utilityfn_registry.register(game="dots_and_boxes")
def heuristic(state: StateNode, player_id: int) -> float:
    """Evaluate a Dots and Boxes state from ``player_id``'s perspective.

    Unlike the other heuristics in this package, no approach is prescribed:
    the design is yours, and it is graded on how well it plays rather than on
    matching a reference. `returns()` is `0.0` at every non-terminal state,
    and the board size varies between evaluations.
    """
    # board = _parse_board(state, player_id)
    raise NotImplementedError()
