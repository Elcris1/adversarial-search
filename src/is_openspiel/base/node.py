"""StateNode — immutable game state wrapper with expansion statistics."""

from __future__ import annotations

from collections import defaultdict
from dataclasses import dataclass, field
from typing import TYPE_CHECKING

import pyspiel

from is_openspiel.base.exceptions import GameStateError


if TYPE_CHECKING:
    from is_openspiel.base.proto import Game, GameState


@dataclass
class NodeStats:
    """Expansion statistics accumulated across a single ``get_action`` call.

    One instance is created per ``get_action`` call and shared by reference
    across all ``StateNode`` objects produced during that search.  Each call
    to ``StateNode.apply_action`` increments the count for the player who is
    acting at that node, giving a per-player breakdown of nodes expanded.
    """

    nodes_expanded: dict[int, int] = field(default_factory=lambda: defaultdict(int))

    @property
    def total(self) -> int:
        """Total nodes expanded across all players."""
        return sum(self.nodes_expanded.values())


class StateNode:
    """Immutable view of a game state with automatic node-expansion tracking.

    Wraps a raw ``GameState`` and replaces the mutable in-place
    ``apply_action`` with a functional variant that returns a new
    ``StateNode`` without modifying the receiver.  A single ``NodeStats``
    instance is shared by reference across the entire search tree so that
    all expansions within one ``get_action`` call are accumulated together.

    The raw ``GameState`` protocol is an internal detail; agent code should
    only ever interact with ``StateNode``.
    """

    def __init__(
        self,
        state: GameState,
        stats: NodeStats | None = None,
        ply: int = 0,
    ) -> None:
        self._state = state
        self._stats = stats if stats is not None else NodeStats()
        self._ply = ply

    @property
    def stats(self) -> NodeStats:
        """Shared expansion statistics for the current search."""
        return self._stats

    @property
    def ply(self) -> int:
        """Number of actions applied since this search's root node.

        One ply is one level of the game tree — every ``apply_action`` call
        counts, regardless of which player (or chance) acted. ``0`` at the
        node the search started from.
        """
        return self._ply

    def action_to_string(self, action: int) -> str:
        """Return a human-readable string for the given action."""
        return self._state.action_to_string(action)

    def apply_action(self, action: int) -> StateNode:
        """Return a new ``StateNode`` reached by applying *action*.

        Increments the expansion count for the current player before
        advancing the state.  The receiver is never modified.

        Args:
            action: A legal action from ``self.legal_actions()``.

        Returns:
            A new ``StateNode`` representing the successor state.
        """
        self._stats.nodes_expanded[self._state.current_player()] += 1
        successor = self._state.clone()
        successor.apply_action(action)
        return StateNode(successor, stats=self._stats, ply=self._ply + 1)

    def clone(self) -> StateNode:
        """Return a new ``StateNode`` wrapping a copy of the underlying state.

        The clone shares the receiver's `NodeStats` and `ply`, so expansion
        counts and depth bookkeeping stay consistent. Useful for snapshotting
        a state before a call that must not mutate it.
        """
        return StateNode(self._state.clone(), stats=self._stats, ply=self._ply)

    def chance_outcomes(self) -> list[tuple[int, float]]:
        """Return (action, probability) pairs for the chance node.

        Raises:
            NotImplementedError: If chance_outcomes are not implemented
                for this node. This happens when the node is not a chance
                node.
        """
        try:
            return self._state.chance_outcomes()
        except pyspiel.SpielError as err:
            msg = str(err)
            if "unimplemented" in msg:
                raise NotImplementedError(msg) from None
            raise

    def current_player(self) -> int:
        """Return the index of the player to move."""
        return self._state.current_player()

    def get_game(self) -> Game:
        """Return the game this state is associated with."""
        return self._state.get_game()

    def is_terminal(self) -> bool:
        """Return True if the state is terminal."""
        return self._state.is_terminal()

    def is_chance_node(self) -> bool:
        """Return True if this is a chance node."""
        return self._state.is_chance_node()

    def legal_actions(self) -> list[int]:
        """Return legal actions for the current player."""
        return self._state.legal_actions()

    def observation_tensor(self, player: int | None = None) -> list[float]:
        """Returns observation tensor (a list of values).

        Args:
            player: Player to return the observation for. Defaults to
                the player returned by `current_player`.

        Returns:
            The values representing the observation for the given
            player.

        Raises:
            GameStateError: If the state is terminal and no explicit player
                is provided, or if player < 0.
        """
        if player is None:
            player = self._state.current_player()
        if player < 0:
            raise GameStateError(
                f"Cannot get observation tensor for player {player}. "
                "State is likely terminal — pass an explicit player argument."
            )
        return self._state.observation_tensor(player)

    def returns(self) -> list[float]:
        """Return the utility values for all players."""
        return self._state.returns()

    def __str__(self) -> str:
        """Return the board representation of this state."""
        return str(self._state)

    def __hash__(self) -> int:
        """Hash based on board position, collapsing transpositions."""
        return hash(str(self._state))

    def __eq__(self, other: object) -> bool:
        """Two nodes are equal if they are the same kind and the same position.

        The kind matters because a subclass may present the *same*
        underlying state as a different search node, and a transposition
        table must not merge those.
        """
        if type(other) is not type(self):
            return NotImplemented
        return str(self._state) == str(other._state)


class SimultaneousStateNode(StateNode):
    """A simultaneous-move node seen from one player's side.

    Some games have every player act at once. A tree search takes one action per
    node, so such a node has to be presented as several levels.

    Applying `acting_player`'s action returns a *pending* node reporting itself
    as a chance node whose outcomes are the next player's actions, uniformly
    weighted, and one such level is returned per remaining player.

    No new concept is necessary to search it: a min/max search reads the
    virtual chance layers adversarially, expectiminimax takes the expectation
    over them, and chance-aware MCTS samples from them.

    Once every player has chosen, the round resolves and an
    ordinary `StateNode` is returned.

    `ply` advances only when a round resolves, so a depth limit counts rounds
    rather than levels and a search can never stop midway through one.
    """

    def __init__(
        self,
        state: GameState,
        acting_player: int,
        *,
        stats: NodeStats | None = None,
        ply: int = 0,
        chosen: dict[int, int] | None = None,
    ) -> None:
        """Wrap a simultaneous `state` from `acting_player`'s perspective.

        Args:
            state: The simultaneous-move game state.
            acting_player: The player whose search this node serves. It chooses
                first in this construction.
            stats: Shared expansion statistics; a new instance when omitted.
            ply: Rounds resolved since the search root.
            chosen: Actions already chosen this round, keyed by player. Empty at
                the start of a round.
        """
        super().__init__(state, stats=stats, ply=ply)
        self.__sim_state = state
        self.__acting_player = acting_player
        self.__chosen: dict[int, int] = dict(chosen) if chosen else {}

    def clone(self) -> SimultaneousStateNode:
        """Copy the simultaneous position, perspective, and pending choices.

        Returns:
            A simultaneous node wrapping a cloned game state, preserving the
            acting player and chosen actions while sharing statistics and ply.
        """
        return SimultaneousStateNode(
            self.__sim_state.clone(),
            self.__acting_player,
            stats=self._stats,
            ply=self._ply,
            chosen=self.__chosen,
        )

    @property
    def acting_player(self) -> int:
        """The player whose search this node serves."""
        return self.__acting_player

    def _next_chooser(self) -> int:
        """Return the next player yet to choose, walking players circularly.

        Players choose in a circle starting at ``acting_player``, so the next one
        follows from how many have chosen. The order among the others does not
        matter: uniform chance layers commute, and the joint action is assembled
        by player id.
        """
        return (
            self.__acting_player + len(self.__chosen)
        ) % self.__sim_state.get_game().num_players()

    def is_chance_node(self) -> bool:
        """Return whether the next chooser is someone other than the acting player."""
        return bool(self.__chosen)

    def current_player(self) -> int:
        """Return ``acting_player``, or the chance player once it has chosen."""
        if not self.__chosen:
            return self.__acting_player
        return int(pyspiel.PlayerId.CHANCE)

    def legal_actions(self) -> list[int]:
        """Return the moves of whichever player chooses at this level.

        Never the flattened joint action space: at a simultaneous node
        ``GameState.legal_actions()`` with no argument returns every combination
        of all players' moves, and choosing one of those would mean choosing
        other players' moves too.
        """
        return self.__sim_state.legal_actions(self._next_chooser())

    def chance_outcomes(self) -> list[tuple[int, float]]:
        """Return the next player's actions, uniformly weighted.

        Raises:
            GameStateError: If called before ``acting_player`` has chosen.
        """
        if not self.__chosen:
            msg = "chance_outcomes() is only valid once acting_player has chosen"
            raise GameStateError(msg)
        actions = self.__sim_state.legal_actions(self._next_chooser())
        weight = 1.0 / len(actions)
        return [(action, weight) for action in actions]

    def __hash__(self) -> int:
        """Hash the position together with the choices already made this round.

        A pending node shares the underlying state with the round's
        start, so hashing the position alone would collapse every
        partially chosen node onto it.
        """
        return hash(
            (
                str(self.__sim_state),
                self.__acting_player,
                *sorted(self.__chosen.items()),
            )
        )

    def __eq__(self, other: object) -> bool:
        """Two simultaneous nodes match on position, perspective and choices."""
        if type(other) is not type(self):
            return NotImplemented
        return (
            str(self.__sim_state) == str(other.__sim_state)
            and self.__acting_player == other.__acting_player
            and self.__chosen == other.__chosen
        )

    def apply_action(self, action: int) -> StateNode:
        """Record one player's choice, resolving the round once all have chosen.

        Args:
            action: The move of the player returned by the current level, i.e.
                ``acting_player`` at the start of a round and one of the others
                afterwards.

        Returns:
            A pending `SimultaneousStateNode` while players remain to choose.
            Once the round resolves, whichever node suits the successor.
        """
        num_players = self.__sim_state.get_game().num_players()
        chosen = {**self.__chosen, self._next_chooser(): action}

        # Some players have not acted yet
        if len(chosen) < num_players:
            return SimultaneousStateNode(
                self.__sim_state,
                self.__acting_player,
                stats=self._stats,
                ply=self._ply,
                chosen=chosen,
            )

        # All player actions decided
        joint = [chosen[player] for player in range(num_players)]
        successor = self.__sim_state.clone()
        successor.apply_actions(joint)
        self._stats.nodes_expanded[self.__acting_player] += 1
        return wrap_state(
            successor, self.__acting_player, stats=self._stats, ply=self._ply + 1
        )


def wrap_state(
    state: GameState,
    acting_player: int,
    *,
    stats: NodeStats | None = None,
    ply: int = 0,
) -> StateNode:
    """Return the node type appropriate for `state`.

    Args:
        state: The state to wrap.
        acting_player: The player whose search the node serves; only used when
            ``state`` is a simultaneous-move node.
        stats: Shared expansion statistics; a new instance when omitted.
        ply: Actions applied since the search root.

    Returns:
        A `SimultaneousStateNode` when every player acts at ``state``, otherwise
        a plain `StateNode`.
    """
    if not state.is_terminal() and state.current_player() == int(
        pyspiel.PlayerId.SIMULTANEOUS
    ):
        return SimultaneousStateNode(state, acting_player, stats=stats, ply=ply)
    return StateNode(state, stats=stats, ply=ply)
