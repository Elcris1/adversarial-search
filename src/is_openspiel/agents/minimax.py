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
        raise NotImplementedError("Implement minimax search.")
