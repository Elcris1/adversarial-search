"""Utility functions for Connect Four."""

from __future__ import annotations

from typing import TYPE_CHECKING

import numpy as np
import numpy.typing as npt

from is_openspiel.utilityfns import utilityfn_registry


if TYPE_CHECKING:
    from is_openspiel.base.node import StateNode


_WIN_LENGTH = 4
_EMPTY = -1


def _parse_board(state: StateNode, player_id: int) -> npt.NDArray[np.int8]:
    """Parse the board from the state observation tensor.

    Returns a 2D numpy array where -1 = empty, 0 = player 0, 1 = player 1.
    """
    # Shape is (3, rows, columns)
    # Where the first '3' represents (player 0, player 1, is_empty)
    obs_shape = state.get_game().observation_tensor_shape()

    # Flip because original observation is top-to-bottom
    obs_array = np.flip(
        np.array(
            state.observation_tensor(player_id),
            dtype=np.int8,
        ).reshape(obs_shape),
        axis=1,
    )
    player_0_pieces = obs_array[0]
    player_1_pieces = obs_array[1]

    # Build board from boolean masks: -1 = empty, 0 = player 0, 1 = player 1
    board = np.full(player_0_pieces.shape, _EMPTY, dtype=np.int8)
    board[player_0_pieces == 1] = 0
    board[player_1_pieces == 1] = 1
    return board


@utilityfn_registry.register(game="connect_four")
def line_score(state: StateNode, player_id: int) -> float:
    """Evaluate a Connect Four state based on line analysis.

    Scores each line on the board, rewarding for example:
    - Completed 4-in-a-row (win/loss)
    - Threats (3 in a row with an open spot)
    - Partial progress (2 or 1 in a row)
    """
    # board = _parse_board(state, player_id)
    raise NotImplementedError()
