"""Utility functions for pig.

Two players race to `winscore`. On your turn you either `roll` or `stop`:
rolling adds the die value to the turn total, except a 1, which wipes the
turn total and passes the turn; stopping banks the turn total into your score.

See: https://simple.wikipedia.org/wiki/Pig_(dice)
"""

from __future__ import annotations

from typing import TYPE_CHECKING, cast

from is_openspiel.utilityfns import utilityfn_registry


if TYPE_CHECKING:
    from is_openspiel.base.node import StateNode


def _parse_scores(state: StateNode, player_id: int) -> tuple[int, int, int]:
    """Parse the turn total and both banked scores from the observation tensor.

    The tensor is three one-hot blocks of length `winscore + 1`, holding the
    current turn total followed by player 0's and player 1's banked scores.
    `winscore` is read from the game parameters, so this works for any
    `winscore` the game is configured with.

    Returns:
        `(turn_total, player_0_score, player_1_score)`. The turn total
        belongs to ``state.current_player()``, which is not necessarily
        `player_id`.
    """
    win_score = cast("int", state.get_game().get_parameters()["winscore"])
    block = win_score + 1
    obs = state.observation_tensor(player_id)
    return (
        obs[:block].index(1.0),
        obs[block : 2 * block].index(1.0),
        obs[2 * block : 3 * block].index(1.0),
    )


@utilityfn_registry.register(game="pig")
def progress(state: StateNode, player_id: int) -> float:
    """Evaluate a pig state from `player_id`'s progress toward `winscore`.

    Accounts for example:
    - Each player's banked score, and how far each is from `winscore`
    - The turn total currently at stake, and whose turn it is
    """
    # turn_total, p0_score, p1_score = _parse_scores(state, player_id)
    raise NotImplementedError()
