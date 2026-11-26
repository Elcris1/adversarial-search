"""Expectiminimax agent — student placeholder."""

from __future__ import annotations

from typing import TYPE_CHECKING

from is_openspiel.agents import agent_registry
from is_openspiel.base.agent import SearchAgent


if TYPE_CHECKING:
    from is_openspiel.base.node import StateNode


@agent_registry.register("expectiminimax")
class ExpectiminimaxAgent(SearchAgent):
    """Expectiminimax agent.

    Expectiminimax extends minimax to games with chance nodes. At each
    node the algorithm distinguishes three cases:

    - Max node: the agent picks the action with the highest value.
    - Min node: the opponent picks the action with the lowest value.
    - Chance node: picks the outcome according to `state.chance_outcomes()`.

    See `SearchAgent` for depth/cutoff/evaluation helpers.
    """

    def get_action(self, state: StateNode) -> int:
        """Return a legal action for the given state."""
        raise NotImplementedError("Implement expectiminimax search.")
