"""Minimax agent — student placeholder."""

from __future__ import annotations

from typing import TYPE_CHECKING

from is_openspiel.agents import agent_registry
from is_openspiel.base.agent import SearchAgent

if TYPE_CHECKING:
    from is_openspiel.base.node import StateNode


@agent_registry.register("minimax")
class MinimaxAgent(SearchAgent):
    """Minimax agent.

    See `SearchAgent` for depth/cutoff/evaluation helpers.
    """

    def get_action(self, state: StateNode) -> int:
        """Return a legal action for the given state."""
        best_action = None
        best_value = float("-inf");

        for action in state.legal_actions():
            current_value = self.minimax(state.apply_action(action), False)
            if current_value > best_value:
                best_value = current_value 
                best_action = action

        return best_action
    
    def minimax(self, state: StateNode, is_max: bool) -> float:
        if self.is_terminal(state):
            return self.evaluate(state)

        value = float("-inf") if is_max else float("inf")
        for action in state.legal_actions():
            v = self.minimax(state.apply_action(action), not is_max)
            value = self.best_value(is_max, v, value)

        return value

    def best_value(self, is_max: bool, v1: float, v2: float) -> float:
        if is_max:
            return max(v1, v2)
        return min(v1,v2)