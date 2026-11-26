"""Abstract base classes for adversarial search algorithms."""

import random
from abc import ABC, abstractmethod

from is_openspiel.base.node import StateNode
from is_openspiel.base.proto import Game, UtilityFunction


def default_utility_fn(state: StateNode, player_id: int) -> float:
    """Default utility falls back to return the accumulated returns."""
    return state.returns()[player_id]


class Agent(ABC):
    """Base class for all adversarial search algorithms."""

    def __init__(
        self,
        game: Game,
        player_id: int,
    ) -> None:
        """Initialize the agent.

        Args:
            game: The OpenSpiel game object.
            player_id: The player index this agent controls.
        """
        self.game = game
        self.player_id = player_id

    @abstractmethod
    def get_action(self, state: StateNode) -> int:
        """Return a legal action for the given state.

        This method MUST be overridden by your agent.

        Args:
            state: The current game state (use ``state.apply_action(action)``
                   to produce successor states — do NOT mutate *state* itself).

        Returns:
            A legal action (int) from state.legal_actions().
        """
        raise NotImplementedError

    def on_episode_start(self, game: Game) -> None:  # noqa: B027
        """Called once before each episode begins.

        Use this method to set up per-game run state.
        """

    def on_episode_end(self, returns: list[float]) -> None:  # noqa: B027
        """Called once after each episode ends.

        Use this to tear down or save agent infrastructure.
        """


class SearchAgent(Agent):
    """Base for search agents that rely on depth-limited tree search.

    Adds a shared ``utility`` parameter and an ``evaluate`` method used
    at depth-limit cutoffs.  Minimax, Alpha-Beta, and Expectiminimax all
    inherit from this class.  Agents that do not use a static evaluation
    function (e.g. MCTS, Random) should inherit from ``Agent`` directly.
    """

    def __init__(
        self,
        game: Game,
        player_id: int,
        depth_limit: int | None = None,
        utility: UtilityFunction | None = None,
        seed: int | None = None,
    ) -> None:
        super().__init__(game, player_id)
        self.depth_limit = depth_limit
        self.utility = utility or default_utility_fn
        self.rand = random.Random(seed)  # noqa: S311

    def is_terminal(self, state: StateNode) -> bool:
        """Test if search should stop at *state*.

        Returns ``True`` when the state is a terminal game state or when
        ``state.ply`` has reached ``self.depth_limit``.

        Args:
            state: The game state to check.

        Returns:
            ``True`` if the state is terminal or the depth limit is reached.
        """
        return state.is_terminal() or (
            self.depth_limit is not None and state.ply >= self.depth_limit
        )

    def evaluate(self, state: StateNode) -> float:
        """Return a heuristic value of *state* for this agent's player.

        Args:
            state: The game state to evaluate.

        Returns:
            A float where higher values are better for this agent.
        """
        return self.utility(state, self.player_id)

    def break_tie(self, best_actions: list[int]) -> int:
        """Return one action from `best_actions`, uniformly at random.

        Args:
            best_actions: Every action that achieved the best backed-up
                value at the root. Must be non-empty.

        Returns:
            One action from `best_actions`.
        """
        return self.rand.choice(best_actions)
