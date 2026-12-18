"""Expectiminimax agent — student placeholder."""

from __future__ import annotations

from typing import TYPE_CHECKING

from is_openspiel.agents import agent_registry
from is_openspiel.base.agent import SearchAgent
from is_openspiel.utils import get_best_value, is_current_player, update_best_actions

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
        best_value = float("-inf")
        best_actions: list[int] = []

        for action in state.legal_actions():
            v = self.expectimax(state.apply_action(action))

            best_actions, best_value = update_best_actions(
                action, v, best_actions, best_value
            )

        return self.break_tie(best_actions)

    def expectimax(self, state: StateNode) -> float:
        if self.is_terminal(state):
            return self.evaluate(state)

        is_max = is_current_player(self, state)

        if state.is_chance_node():
            return self.__handle_chance_state(state)

        return self.__handle_regular_state(state, is_max)

    def __handle_chance_state(self, state: StateNode) -> float:

        expected_value = 0.0
        for action, probability in state.chance_outcomes():
            expected_value += probability * self.expectimax(state.apply_action(action))
        return expected_value

    def __handle_regular_state(self, state: StateNode, is_max: bool) -> float:

        value = float("-inf") if is_max else float("inf")
        for action in state.legal_actions():
            v = self.expectimax(state.apply_action(action))
            value = get_best_value(is_max, v, value)

        return value
