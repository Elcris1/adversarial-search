"""Alpha-beta pruning agent — student placeholder."""

from __future__ import annotations

from typing import TYPE_CHECKING

from is_openspiel.agents import agent_registry
from is_openspiel.base.agent import SearchAgent


if TYPE_CHECKING:
    from is_openspiel.base.node import StateNode
    from is_openspiel.base.proto import Game, UtilityFunction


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
        raise NotImplementedError("Implement alpha-beta search.")
