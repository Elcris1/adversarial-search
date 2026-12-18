"""Monte Carlo Tree Search agents — student placeholders."""

from __future__ import annotations

import math
from typing import TYPE_CHECKING, override

from is_openspiel.agents import agent_registry
from is_openspiel.base.mcts import MctsAgentBase

if TYPE_CHECKING:
    from pathlib import Path

    from is_openspiel.base.mcts import MctsNode
    from is_openspiel.base.node import StateNode
    from is_openspiel.base.proto import Game, UtilityFunction


@agent_registry.register("mcts")
class MctsAgent(MctsAgentBase):
    """Monte Carlo Tree Search Agent.

    MCTS builds a partial game tree incrementally by repeating four
    phases for `num_simulations` iterations:

    1. **Selection** — walk the tree from the root, choosing children
        by the UCT criterion until the walk cannot descend further.
    2. **Expansion** — add one new child to the selected node by trying
        an untried action.
    3. **Simulation (rollout)** — play out the game from the new child
        to a terminal state using a `rollout_policy` (random by default).
    4. **Backpropagation** — update `visit_count` and `total_returns`
        for every node on the path from the new child back to the root.

    A **Transposition Table** maps game states to `MctsNode` objects
    so that the same state reached via different action sequences
    shares statistics.  Always create nodes via `get_or_create_node`
    rather than constructing `MctsNode` directly.

    `_selection_path` holds the nodes visited by the current simulation:
    selection and expansion extend it, backpropagation consumes it.
    Because of the table, `get_or_create_node` may return a node reached
    through a different path — possibly one already on the current path.

    Useful helpers already provided by `MctsAgentBase`:

    - `rollout_policy` — returns a random legal action; override
        for a smarter rollout.
    - `get_or_create_node` — transposition-table lookup / insert.
    - `MctsNode.pop_untried_action` — take an action not yet expanded.
    """

    def get_action(self, state: StateNode) -> int:
        """Run `num_simulations` MCTS iterations and return the best action.

        Args:
            state: The current game state (do NOT modify it).

        Returns:
            A legal action from `state.legal_actions()`.
        """
        root = self.get_or_create_node(state)
        for _ in range(self.num_simulations):
            expanded_node = self.expand(self.select(root))
            self.backpropagate(self.simulate(expanded_node))

        action, node = max(root.children, key=lambda child: child[1].visit_count)
        return action

    def select(self, node: MctsNode) -> MctsNode:
        """Walk down from `node` using `select_child`.

        Args:
            node: The node to start selection from.

        Returns:
            The node the walk stopped at — a leaf, or a fully-expanded
            non-terminal node when descending further would revisit a
            node already on the path.
        """
        self._selection_path = [node]
        while node.is_fully_expanded() and node.children and not node.is_terminal():
            next_node = self.select_child(node)
            if next_node in self._selection_path:
                break
            node = next_node
            self._selection_path.append(node)

        return node

    def select_child(self, node: MctsNode) -> MctsNode:
        """Return the child of `node` the walk should descend to.

        Args:
            node: The node whose children are the candidates.

        Returns:
            The chosen child.
        """
        best_score = float("-inf")
        best_node = node
        for _, child in node.children:
            score = self.ucb1_score(node, child)
            if score > best_score:
                best_score = score
                best_node = child
        return best_node

    def expand(self, node: MctsNode) -> MctsNode:
        """Add one new child to `node` by trying an untried action.

        Args:
            node: The node selected for expansion.

        Returns:
            The new child, or `node` itself when there is nothing to expand.
        """
        if node.is_fully_expanded():
            return node

        untried_action = node.pop_untried_action(self.rand)
        new_node = self.get_or_create_node(node.state.apply_action(untried_action))
        node.children.append((untried_action, new_node))
        if new_node not in self._selection_path:
            self._selection_path.append(new_node)
        return new_node

    def simulate(self, node: MctsNode) -> list[float]:
        """Run a rollout from `node`, bounded by `rollout_depth`.

        Args:
            node: The node from which the rollout starts.

        Returns:
            A utility vector, one value per player.
        """
        depth = 0
        state = node.state
        while not state.is_terminal() and depth < self.rollout_depth:
            action = self.rollout_policy(state)
            state = state.apply_action(action)
            if state.is_terminal():
                break
            depth += 1

        return self.evaluate(state)

    def backpropagate(self, returns: list[float]) -> None:
        """Propagate `returns` through the current `_selection_path`.

        Args:
            returns: The per-player returns vector, as returned by
                `simulate`.
        """

        while self._selection_path:
            node = self._selection_path.pop()
            node.visit_count += 1
            for player in range(self.game.num_players()):
                node.total_returns[player] += returns[player]

    def ucb1_score(self, parent: MctsNode, child: MctsNode) -> float:
        """Score `child` from `parent`'s perspective for use during selection.

        The exploration term usually is of order one, so the exploitation
        term must be comparable in size: map the child's value onto
        `[0, 1]` with `normalize_utility`.

        Args:
            parent: The parent node in the selection path.
            child: The child node to score after `parent`.

        Returns:
            The UCB1 score, `+inf` for an unvisited child.
        """
        if child.visit_count == 0:
            return float("+inf")

        exploitation = self.normalize_utility(
            child.value(parent.state.current_player())
        )
        exploration = self.exploration * math.sqrt(
            math.log(parent.visit_count) / child.visit_count
        )
        return exploitation + exploration


@agent_registry.register("mcts-chance")
class MctsChanceAgent(MctsAgent):
    """MCTS for games that contain chance nodes.

    `MctsAgent` treats every node as a decision node. Here a chance
    node's successor must be drawn from `state.chance_outcomes()` instead
    of chosen.
    """

    @override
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
        super().__init__(
            game=game,
            player_id=player_id,
            num_simulations=num_simulations,
            exploration=exploration,
            rollout_depth=rollout_depth,
            seed=seed,
            tree_path=tree_path,
            utility=utility,
        )
        self._pending_outcome: int | None = None
        self._cycle_found: bool = False

    @override
    def select(self, node: MctsNode) -> MctsNode:
        self._selection_path = [node]
        self._pending_outcome = None
        self._cycle_found = False
        while node.is_fully_expanded() and node.children and not node.is_terminal():
            state = node.state
            if state.is_chance_node():
                result_action = self.rollout_policy(state)
                existing_child = next(
                    (
                        child
                        for action, child in node.children
                        if action == result_action
                    ),
                    None,
                )
                if existing_child is None:
                    self._pending_outcome = result_action
                    break
                elif existing_child in self._selection_path:
                    self._cycle_found = True
                    break
                else:
                    node = existing_child

            else:
                next_node = self.select_child(node)
                if next_node in self._selection_path:
                    break
                node = next_node
            self._selection_path.append(node)

        return node

    @override
    def expand(self, node: MctsNode) -> MctsNode:
        if not node.state.is_chance_node():
            return super().expand(node)

        if self._cycle_found:
            return node
        
        outcome = self.__get_outcome(node.state)

        new_node = self.get_or_create_node(node.state.apply_action(outcome))
        node.children.append((outcome, new_node))
        self._selection_path.append(new_node)
        return new_node

    def __get_outcome(self, state: StateNode) -> int:
        if self._pending_outcome is not None:
            outcome = self._pending_outcome
            self._pending_outcome = None
            return outcome

        return self.rollout_policy(state)
