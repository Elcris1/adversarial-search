"""Minimax agent — student placeholder."""

from __future__ import annotations

from typing import TYPE_CHECKING

from is_openspiel.agents import agent_registry
from is_openspiel.base.agent import SearchAgent
from is_openspiel.utils import get_best_value, is_current_player, update_best_actions

if TYPE_CHECKING:
    from is_openspiel.base.node import StateNode


@agent_registry.register("minimax")
class MinimaxAgent(SearchAgent):
    """Minimax agent.

    See `SearchAgent` for depth/cutoff/evaluation helpers.
    """

    def get_action(self, state: StateNode) -> int:
        """Return a legal action for the given state."""
        best_value = float("-inf")
        best_actions: list[int] = []

        for action in state.legal_actions():
            current_value = self.minimax(state.apply_action(action))

            best_actions, best_value = update_best_actions(
                action, current_value, best_actions, best_value
            )

        return self.break_tie(best_actions)

    def minimax(self, state: StateNode) -> float:
        if self.is_terminal(state):
            return self.evaluate(state)

        is_max = is_current_player(self, state)

        value = float("-inf") if is_max else float("inf")
        for action in state.legal_actions():
            v = self.minimax(state.apply_action(action))
            value = get_best_value(is_max, v, value)

        return value
