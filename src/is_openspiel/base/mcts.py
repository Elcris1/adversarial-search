"""Monte Carlo Tree Search node and shared agent plumbing."""

from __future__ import annotations

import math
import pickle
import random
import sys
from pathlib import Path
from typing import TYPE_CHECKING

from is_openspiel.base.agent import Agent, default_utility_fn


if TYPE_CHECKING:
    from is_openspiel.base.node import StateNode
    from is_openspiel.base.proto import Game, UtilityFunction


class MctsNode:
    """A node in the MCTS search tree.

    Each node stores the visit count and total returns accumulated by
    simulations that passed through it, as well as child nodes indexed
    by the action that leads to them.

    Attributes:
        visit_count:  Number of times this node has been visited.
        total_returns: Sum of simulation returns seen through this
            node for each player.
        children: List of (action, MctsNode) pairs for expanded children.
        state: The `StateNode` this tree node represents.
    """

    def __init__(
        self,
        state: StateNode,
    ) -> None:
        self.state = state
        self.visit_count: int = 0
        self.total_returns: list[float] = [
            0.0 for _ in range(self.state.get_game().num_players())
        ]
        self.children: list[tuple[int, MctsNode]] = []
        self._untried_actions = (
            [] if self.state.is_chance_node() else self.state.legal_actions()
        )

    def pop_untried_action(self, rand: random.Random) -> int:
        """Remove and return a random untried action.

        Raises:
            ValueError: If no untried action remains in the node.
        """
        if not self._untried_actions:
            raise ValueError("no untried action remaining")
        action = rand.choice(self._untried_actions)
        self._untried_actions.remove(action)
        return action

    def is_fully_expanded(self) -> bool:
        """Return True when no untried action remains."""
        return len(self._untried_actions) == 0

    def is_terminal(self) -> bool:
        """Return True when the underlying state is terminal."""
        return self.state.is_terminal()

    def value(self, player_id: int) -> float:
        """Return the average return seen through this node for `player_id`.

        Returns:
            `0.0` for an unvisited node.
        """
        if self.visit_count == 0:
            return 0.0
        return self.total_returns[player_id] / self.visit_count


class MctsAgentBase(Agent):
    """Monte Carlo Tree Search base agent."""

    def __init__(  # noqa: PLR0913
        self,
        game: Game,
        player_id: int,
        num_simulations: int = 100,
        exploration: float = math.sqrt(2),
        *,
        rollout_depth: int | None = None,
        seed: int | None = None,
        tree_path: str | Path | None = None,
        utility: UtilityFunction | None = None,
    ) -> None:
        """Initialise the MCTS agent.

        Args:
            game: The OpenSpiel game object.
            player_id: The player index this agent controls.
            num_simulations: Number of MCTS iterations per `get_action`
                call.
            rollout_depth: Maximum number of steps to take on
                a single simulation run.
            exploration: UCT exploration constant `c`.
            seed: Random seed for reproducible rollouts.
            tree_path: Optional path to a pickle file for persisting the
                transposition table across sessions.  If the file exists
                it is loaded at the start of the first episode; the table
                is saved after every episode.
            utility: Static evaluation applied to every leaf a rollout stops
                at, terminals included. Defaults to `state.returns()`.
        """
        super().__init__(game=game, player_id=player_id)
        self.num_simulations = num_simulations
        self.rollout_depth = rollout_depth or sys.maxsize
        self.exploration = exploration
        self.rand = random.Random(seed)
        self.tree_path = tree_path
        self.utility = utility or default_utility_fn
        self._value_min = math.inf
        self._value_max = -math.inf
        self._table: dict[StateNode, MctsNode] = {}
        self._selection_path: list[MctsNode] = []

    def on_episode_start(self, game: Game) -> None:  # noqa: ARG002
        """Load the transposition table from `tree_path` on the first episode."""
        if not self._table and self.tree_path:
            path = Path(self.tree_path)
            if path.is_file():
                with path.open("rb") as fh:
                    self._table = pickle.load(fh)  # noqa: S301

    def on_episode_end(self, returns: list[float]) -> None:  # noqa: ARG002
        """Save the transposition table to `tree_path` after each episode."""
        if self.tree_path:
            t_path = Path(self.tree_path)
            t_path.parent.mkdir(parents=True, exist_ok=True)
            with t_path.open("wb") as fh:
                pickle.dump(self._table, fh)

    # --- MCTS helpers ---

    def get_or_create_node(
        self,
        state: StateNode,
    ) -> MctsNode:
        """Return the `MctsNode` for `state`, creating it if necessary.

        Uses the transposition table so that the same board position
        reached via different action sequences shares a single node and
        its accumulated statistics.

        Args:
            state: The `StateNode` to look up or insert.

        Returns:
            The existing or newly created `MctsNode` for `state`.
        """
        if state not in self._table:
            self._table[state] = MctsNode(state)
        return self._table[state]

    def evaluate(self, state: StateNode) -> list[float]:
        """Return every player's value for `state`, for `backpropagate` to spread.

        Args:
            state: The state to evaluate — a terminal, or wherever a rollout was
                cut off by `rollout_depth`.

        Returns:
            One value per player, in player order.
        """
        values = [
            self.utility(state, player)
            for player in range(state.get_game().num_players())
        ]
        self._value_min = min(self._value_min, *values)
        self._value_max = max(self._value_max, *values)
        return values

    def normalize_utility(self, value: float) -> float:
        """Scale `value` into `[0, 1]` against the values seen so far.

        UCB1 adds an exploitation term to an exploration term of order one, so
        the two only balance when the exploitation term is comparable in size.

        Scaling against the game's declared utility bounds would break
        if `utility` used a custom scale.

        Args:
            value: A backed-up value, e.g. `MctsNode.value(player_id)`.

        Returns:
            `value` mapped to `[0, 1]`, or `0.5` before two distinct values have
            been seen and a range exists.
        """
        spread = self._value_max - self._value_min
        if spread <= 0:
            return 0.5
        return (value - self._value_min) / spread

    def rollout_policy(self, state: StateNode) -> int:
        """Return an action to play during simulation.

        The default implementation picks a uniformly random legal action,
        drawing chance outcomes from their own distribution. Students may
        override this with a smarter heuristic.

        Args:
            state: The current state during the rollout.

        Returns:
            A legal action (int).
        """
        if state.is_chance_node():
            actions, probs = zip(*state.chance_outcomes(), strict=True)
            return self.rand.choices(actions, weights=probs, k=1)[0]
        return self.rand.choice(state.legal_actions())
