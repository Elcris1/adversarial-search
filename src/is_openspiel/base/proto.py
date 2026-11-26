from __future__ import annotations

from typing import TYPE_CHECKING, Protocol, overload


if TYPE_CHECKING:
    from is_openspiel.base.node import StateNode


class GameState(Protocol):
    """Python protocol for pyspiel wrapped game states."""

    def action_to_string(self, action: int) -> str:
        """Return a human-readable string for the given action."""
        ...

    def apply_action(self, action: int) -> None:
        """Apply an action, advancing the state in-place."""
        ...

    def apply_actions(self, actions: list[int]) -> None:
        """Apply one action per player, resolving a simultaneous round in-place.

        Only meaningful at a simultaneous-move node; other states raise.
        """
        ...

    def chance_outcomes(self) -> list[tuple[int, float]]:
        """Return (action, probability) pairs for the chance node."""
        ...

    def clone(self) -> GameState:
        """Return a deep copy of this state."""
        ...

    def current_player(self) -> int:
        """Return the index of the player to move."""
        ...

    def get_game(self) -> Game:
        """Return the game this state is associated with."""
        ...

    def is_terminal(self) -> bool:
        """Return True if the state is terminal."""
        ...

    def is_chance_node(self) -> bool:
        """Return True if this is a chance node."""
        ...

    @overload
    def legal_actions(self) -> list[int]: ...

    @overload
    def legal_actions(self, player: int, /) -> list[int]: ...

    def legal_actions(self, *args: int) -> list[int]:
        """Return legal actions at this state.

        If `player` is provided only actions for this player are
        returned. With no argument at a simultaneous-move node
        this returns the flattened *joint* action space of all
        players.

        Args:
            args: Only one optional `player` id is allowed,
                in which case only the provided `player`
                actions will be returned.

        Returns:
            A list of valid actions for the given `player` or
            a flattened joint action space for all players if
            `player` is not provided.
        """
        ...

    def observation_tensor(self, player: int) -> list[float]:
        """Returns observation tensor (a list of values).

        Args:
            player: Player to return the observation for.

        Returns:
            The values representing the observation for the given
            player.
        """
        ...

    def returns(self) -> list[float]:
        """Return the utility values for all players."""
        ...


class UtilityFunction(Protocol):
    """Callable that evaluates a game state for a specific player.

    Used by algorithms that admit heuristic evaluation
    (Minimax, Alpha-Beta, Expectimax).
    """

    def __call__(self, state: StateNode, player_id: int) -> float:
        """Evaluate a game state and return the utility for the given player.

        Args:
            state: The game state to evaluate.
            player_id: The player whose perspective to evaluate from.
        """
        ...


class Game(Protocol):
    """Python protocol for pyspiel wrapped game objects."""

    def new_initial_state(self) -> GameState:
        """Return a fresh initial game state."""
        ...

    def num_players(self) -> int:
        """Return the number of players in the game."""
        ...

    def num_distinct_actions(self) -> int:
        """Return the total number of distinct actions."""
        ...

    def max_utility(self) -> float:
        """Return the maximum possible utility value."""
        ...

    def min_utility(self) -> float:
        """Return the minimum possible utility value."""
        ...

    def observation_tensor_shape(self) -> list[int]:
        """The game's states observation tensor's shape.

        Returns:
            A list of integers representing the size of each dimension.
        """
        ...

    def get_type(self) -> object:
        """Return the game type descriptor."""
        ...

    def get_parameters(self) -> dict[str, object]:
        """Return the game parameters."""
        ...
