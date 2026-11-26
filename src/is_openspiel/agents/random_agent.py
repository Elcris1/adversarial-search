"""Random agent — picks a uniform random legal action at each step.

Useful as a baseline opponent or for smoke-testing the infrastructure.
"""

import random

from is_openspiel.agents import agent_registry
from is_openspiel.base.agent import Agent
from is_openspiel.base.node import StateNode
from is_openspiel.base.proto import Game


@agent_registry.register("random")
class RandomAgent(Agent):
    """Agent that selects a random legal action."""

    def __init__(
        self,
        game: Game,
        player_id: int,
        seed: int | None = 0,
    ) -> None:
        super().__init__(game=game, player_id=player_id)
        self.rand = random.Random(seed)

    def get_action(self, state: StateNode) -> int:
        """Return a legal action at random for the given state.

        Args:
            state: The current game state (do NOT modify it).

        Returns:
            A legal action (int) from state.legal_actions().
        """
        actions = state.legal_actions()
        return self.rand.choice(actions)
