"""Utility functions for pig.

Two players race to `winscore`. On your turn you either `roll` or `stop`:
rolling adds the die value to the turn total, except a 1, which wipes the
turn total and passes the turn; stopping banks the turn total into your score.

See: https://simple.wikipedia.org/wiki/Pig_(dice)

Selected grading heuristic (`progress` -> `win_probability` + `expected_turns`):
    Benchmarked against `fixed_hold` (P2), `adaptive_hold` (P3), and
    `expected_turns` (P4) under Expectiminimax (depth 3) across 2,400 pairwise
    games: `win_probability` (P1) ranks #1 overall (638W-562L, +0.063), #1 at
    `winscore=30` (313W-287L, +0.043), #1 at `winscore=100` (169W-131L, +0.127;
    67-33 vs P3, 55-45 vs P2), and #2 on `piglet=True` (156W-144L, +0.040).
    When `winscore > 120`, `progress` automatically falls back to
    `expected_turns` (P4; O(W^2) setup, #2 at `winscore=100` and #1 on Piglet)
    to avoid O(W^3) table-construction latency.
    See `docs/heuristics/BENCHMARK_REPORT.md` and
    `docs/heuristics/EXECUTION_LOG.md` for full execution details.
"""

from __future__ import annotations

from functools import lru_cache
from typing import TYPE_CHECKING, cast

import numpy as np
import numpy.typing as npt

from is_openspiel.utilityfns import utilityfn_registry

if TYPE_CHECKING:
    from is_openspiel.base.node import StateNode
    from is_openspiel.base.proto import UtilityFunction


_VALUE_ITERATION_TOLERANCE = 1e-10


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


def _parameters(state: StateNode) -> tuple[int, int, bool]:
    """Get the goal and die configuration."""
    params = state.get_game().get_parameters()
    return (
        cast("int", params["winscore"]),
        cast("int", params["diceoutcomes"]),
        cast("bool", params["piglet"]),
    )


@lru_cache(maxsize=4)
def _winning_probabilities(
    goal: int, sides: int, piglet: bool
) -> npt.NDArray[np.float64]:
    """Solve the horizon-free Bellman equations from Neller and Presser (2004).

    V[i,j,k] is the current player's chance of winning with both players
    playing optimally. Sweep k backwards so that positive rolls use values
    from this sweep; bust and hold use the preceding sweep's turn starts.
    """
    values = np.full((goal, goal, goal + 1), 0.5)
    values[:, :, goal] = 1.0
    scores = np.arange(goal)
    positive_rolls = [1] * (sides - 1) if piglet else range(2, sides + 1)
    for _ in range(1000):
        previous_starts = values[:, :, 0].copy()
        bust = 1.0 - previous_starts.T
        for total in range(goal - 1, -1, -1):
            roll = bust.copy()
            for outcome in positive_rolls:
                roll += values[:, :, min(goal, total + outcome)]
            roll /= sides
            banked = np.minimum(scores + total, goal - 1)
            hold = 1.0 - previous_starts.T[banked, :]
            values[:, :, total] = np.where(
                (scores + total >= goal)[:, None], 1.0, np.maximum(roll, hold)
            )
        if (
            np.max(np.abs(values[:, :, 0] - previous_starts))
            < _VALUE_ITERATION_TOLERANCE
        ):
            break
    values.setflags(write=False)
    return values


def _chance_value(state: StateNode, player_id: int, utility: UtilityFunction) -> float:
    """Resolve pending rolls probabilistically, including the bust turn switch."""
    expected = sum(
        probability * utility(state.apply_action(action), player_id)
        for action, probability in state.chance_outcomes()
    )
    # Even a pending roll whose outcomes all win is not yet terminal.
    return max(-0.999999, min(0.999999, expected))


@utilityfn_registry.register(game="pig")
def win_probability(state: StateNode, player_id: int) -> float:
    """P1: optimal horizon-free winning probability, scaled for terminal order."""
    if state.is_terminal():
        return state.returns()[player_id]
    if state.is_chance_node():
        return _chance_value(state, player_id, win_probability)
    goal, sides, piglet = _parameters(state)
    total, *scores = _parse_scores(state, player_id)
    turn = state.current_player()
    values = _winning_probabilities(goal, sides, piglet)
    probability = float(values[scores[turn], scores[1 - turn], total])
    value = 0.99 * (2.0 * probability - 1.0)
    return value if turn == player_id else -value


@lru_cache(maxsize=512)
def _expected_bank_table(
    remaining: int, threshold: int, sides: int, piglet: bool
) -> tuple[float, ...]:
    """Expected points banked this turn while following a hold threshold."""
    values = [float(total) for total in range(remaining + 1)]
    for total in range(threshold - 1, -1, -1):
        outcomes = [1] * (sides - 1) if piglet else range(2, sides + 1)
        values[total] = (
            sum(values[min(remaining, total + outcome)] for outcome in outcomes) / sides
        )
    return tuple(values)


def _policy_value(state: StateNode, player_id: int, *, adaptive: bool) -> float:
    goal, sides, piglet = _parameters(state)
    total, *scores = _parse_scores(state, player_id)
    turn = state.current_player()
    own, opponent = scores[turn], scores[1 - turn]
    remaining = goal - own
    threshold = 20
    if adaptive:
        # Keep Pace and End Race: the 2010 policy uses a base of 21,
        # rounded score-gap / 8, and a 29-point end race for goal 100.
        threshold = 21 + (opponent - own + 4) // 8
        if max(own, opponent) * 100 >= 71 * goal:
            threshold = remaining
    threshold = max(1, min(remaining, threshold))
    expected = _expected_bank_table(remaining, threshold, sides, piglet)[
        min(total, remaining)
    ]
    value = 0.99 * (own + expected - opponent) / goal
    return value if turn == player_id else -value


@utilityfn_registry.register(game="pig")
def fixed_hold(state: StateNode, player_id: int) -> float:
    """P2: expected banked progress under a hold-at-20 policy."""
    if state.is_terminal():
        return state.returns()[player_id]
    if state.is_chance_node():
        return _chance_value(state, player_id, fixed_hold)
    return _policy_value(state, player_id, adaptive=False)


_MAX_EXACT_WIN_PROB_GOAL = 120


@utilityfn_registry.register(game="pig")
def adaptive_hold(state: StateNode, player_id: int) -> float:
    """P3: expected banked progress under an adaptive hold policy."""
    if state.is_terminal():
        return state.returns()[player_id]
    if state.is_chance_node():
        return _chance_value(state, player_id, adaptive_hold)
    return _policy_value(state, player_id, adaptive=True)


@utilityfn_registry.register(game="pig")
def progress(state: StateNode, player_id: int) -> float:
    """Selected grading heuristic; P1 `win_probability` with P4 large-goal fallback."""
    goal = cast("int", state.get_game().get_parameters()["winscore"])
    if goal > _MAX_EXACT_WIN_PROB_GOAL:
        return expected_turns(state, player_id)
    return win_probability(state, player_id)


_MIN_DICE_SIDES = 2
_POLICY_TIE_TOLERANCE = 1e-12


@lru_cache(maxsize=4)
def _expected_turns_table(
    goal: int, sides: int, piglet: bool
) -> tuple[tuple[float, ...], ...]:
    """Solve Haigh & Roters (2000) solitaire minimum expected turns to reach `goal`.

    Returns `table[r][k]`, the minimum expected number of turns (including the
    current turn) to reach the goal with `r` points remaining and `k` unbanked
    points accumulated on the current turn.
    """
    if sides < _MIN_DICE_SIDES:
        msg = f"sides must be >= {_MIN_DICE_SIDES}, got {sides}"
        raise ValueError(msg)
    outcomes = [1] * (sides - 1) if piglet else list(range(2, sides + 1))
    t0 = [0.0] * (goal + 1)
    table: list[tuple[float, ...]] = [(0.0,)]
    for r in range(1, goal + 1):
        roll_policy = [True] + [False] * (r - 1)
        x = 0.0
        vals: list[float] = []
        for _ in range(100):
            a = [0.0] * (r + 1)
            b = [0.0] * (r + 1)
            a[r] = 1.0
            for k in range(r - 1, -1, -1):
                if roll_policy[k]:
                    a[k] = (1.0 + sum(a[min(r, k + d)] for d in outcomes)) / sides
                    b[k] = (1.0 + sum(b[min(r, k + d)] for d in outcomes)) / sides
                else:
                    a[k] = 1.0 + t0[r - k]
                    b[k] = 0.0
            x = a[0] / (1.0 - b[0])
            vals = [a[k] + b[k] * x for k in range(r + 1)]
            improved = False
            for k in range(1, r):
                roll_sum = sum(vals[min(r, k + d)] for d in outcomes)
                roll_val = (1.0 + x + roll_sum) / sides
                hold_val = 1.0 + t0[r - k]
                new_roll = roll_val < hold_val - _POLICY_TIE_TOLERANCE
                if new_roll != roll_policy[k]:
                    roll_policy[k] = new_roll
                    improved = True
            if not improved:
                break
        t0[r] = x
        table.append(tuple(vals))
    return tuple(table)


@utilityfn_registry.register(game="pig")
def expected_turns(state: StateNode, player_id: int) -> float:
    """P4: solitaire minimum expected turns race (Haigh & Roters 2000)."""
    if state.is_terminal():
        return state.returns()[player_id]
    if state.is_chance_node():
        return _chance_value(state, player_id, expected_turns)
    goal, sides, piglet = _parameters(state)
    total, *scores = _parse_scores(state, player_id)
    turn = state.current_player()
    own, opp = scores[turn], scores[1 - turn]
    r_own, r_opp = goal - own, goal - opp
    if total >= r_own:
        value = 0.99
    else:
        table = _expected_turns_table(goal, sides, piglet)
        t_own = table[r_own][total] - 0.5
        t_opp = table[r_opp][0]
        value = 0.99 * (t_opp - t_own) / (t_opp + t_own)
    return value if turn == player_id else -value
