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
"""

from __future__ import annotations

from functools import lru_cache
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
        if player_id == 0:
            return (
                [CellPosition(0, col) for col in range(cols)],
                [CellPosition(rows - 1, col) for col in range(cols)],
            )
        if player_id == 1:
            return (
                [CellPosition(row, 0) for row in range(rows)],
                [CellPosition(row, cols - 1) for row in range(rows)],
            )

        msg = f"invalid player id {player_id}"
        raise ValueError(msg)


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


@utilityfn_registry.register(game="hex")
def heuristic(state: StateNode, player_id: int) -> float:
    """Evaluate a Hex state from `player_id`'s perspective."""
    # board = _parse_board(state)
    raise NotImplementedError()
