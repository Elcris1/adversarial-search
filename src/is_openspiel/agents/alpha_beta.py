"""Alpha-beta pruning agent — student placeholder."""

from __future__ import annotations

from typing import TYPE_CHECKING

from is_openspiel.agents import agent_registry
from is_openspiel.base.agent import SearchAgent
from is_openspiel.base.proto import Game, UtilityFunction

if TYPE_CHECKING:
    from is_openspiel.base.node import StateNode


@agent_registry.register("alpha-beta")
class AlphaBetaAgent(SearchAgent):
    """Alpha-beta pruning agent.

    Alpha-beta is an optimization of minimax that prunes branches which
    cannot affect the final decision, reducing the effective search space
    from ``O(b^d)`` to ``O(b^(d/2))`` in the best case.

    See `SearchAgent` for depth/cutoff/evaluation helpers.
    """

    def __init__(  # noqa: PLR0913
        self,
        game: Game,
        player_id: int,
        depth_limit: int | None = None,
        utility: UtilityFunction | None = None,
        seed: int | None = None,
        *,
        prune_on_equality: bool = True,
    ) -> None:
        """Initialize alpha-beta options.

        Args:
            game: The OpenSpiel game object.
            player_id: The player index this agent controls.
            depth_limit: Optional maximum search depth.
            utility: Optional state evaluation function.
            seed: Optional random seed for tie-breaking.
            prune_on_equality: Whether cutoffs occur when value equals a bound.
        """
        super().__init__(game, player_id, depth_limit, utility, seed)
        self.prune_on_equality = prune_on_equality

    def get_action(self, state: StateNode) -> int:
        """Return a legal action for the given state."""
        alpha = float("-inf")
        beta = float("inf")
        best_actions = []

        for action in state.legal_actions():
            current_value = self.__min(state.apply_action(action), alpha, beta)

            if not best_actions or current_value > alpha:
                alpha = current_value
                best_actions = [action]
            elif current_value == alpha and not self.prune_on_equality:
                best_actions.append(action)

        return self.break_tie(best_actions)

    def __max(self, state: StateNode, alpha: float, beta: float) -> float: 
        if self.is_terminal(state):
            return self.evaluate(state)

        v = float("-inf")
        for action in state.legal_actions():
            v = max(v, self.__min(state.apply_action(action), alpha, beta))
            if self.__should_prune(True, v, beta):
                return v
            
            alpha = max(alpha, v)

        return v
    
    def __min(self, state: StateNode, alpha: float, beta: float) -> float: 
        if self.is_terminal(state):
            return self.evaluate(state)

        v = float("inf")
        for action in state.legal_actions():
            v = min(v, self.__max(state.apply_action(action), alpha, beta))
            if self.__should_prune(False, v, alpha):
                return v
            
            beta = min(beta, v)
        return v

    def __should_prune(self, is_max: bool, current_value: float, previous_value: float) -> bool:
        if self.prune_on_equality:
            return (is_max and current_value >= previous_value) or (not is_max and current_value <= previous_value)
         
        return (is_max and current_value > previous_value) or (not is_max and current_value < previous_value)



        
