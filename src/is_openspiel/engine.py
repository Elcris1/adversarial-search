from __future__ import annotations

import random
import time
from collections import defaultdict
from dataclasses import dataclass, field
from typing import TYPE_CHECKING, Final

import pyspiel

from is_openspiel.base.node import StateNode, wrap_state


if TYPE_CHECKING:
    from collections.abc import Iterator

    from is_openspiel.base.agent import Agent
    from is_openspiel.base.proto import Game, GameState


CHANCE_PLAYER: Final[int] = -100
SIMULTANEOUS_PLAYER: Final[int] = -200
"""Sentinel reported by `StepResult.acting_player` when every player acted."""


@dataclass
class StepTiming:
    """Timing measurements for a single agent decision step.

    Wall time captures real-world latency including OS scheduling and I/O,
    while CPU time isolates actual compute work for fairer agent comparisons.
    """

    wall_ms: float
    """Elapsed wall-clock time in milliseconds."""

    cpu_ms: float
    """Elapsed CPU time in milliseconds. Excludes sleep, I/O wait, and
    other OS scheduling overhead."""


@dataclass
class StepResult:
    """Result of a single environment step."""

    action: int
    """The action taken."""

    action_label: str
    """Human-readable string representation of the action."""

    acting_player: int
    """Index of the player who took the action."""

    is_chance: bool
    """Whether this step was a chance node (environment-sampled, not agent-chosen)."""

    timing: StepTiming
    """Timing measurements for this step."""


@dataclass
class EpisodeResult:
    """Result of a single game episode."""

    final_state: GameState
    """The terminal state, as a clone (safe to inspect)."""

    agents_actions: dict[int, list[int]] = field(default_factory=dict)
    actions: list[int] = field(default_factory=list)
    length: int = 0

    @property
    def returns(self) -> list[float]:
        """Episode's final state returns."""
        return self.final_state.returns()


@dataclass
class MatchResult:
    """Result of match (multiple episodes)."""

    results: list[EpisodeResult]

    def compute_avg_returns(self) -> list[float]:
        """Average returns per agent across all episodes.

        Returns:
            A list indexed by agent_id with the average returns
            obtained by each agent.
        """
        if not self.results:
            return []

        avg = [0.0 for _ in self.results[0].returns]
        for result in self.results:
            # extend avg to match returns size
            avg.extend(0.0 for _ in range(len(result.returns) - len(avg)))
            for idx, returns in enumerate(result.returns):
                avg[idx] += returns

        for idx in range(len(avg)):
            avg[idx] /= len(self.results)

        return avg


@dataclass
class GameEpisode:
    """Game episode state."""

    game: Game
    agents: dict[int, Agent]
    record_actions: bool = False

    def __post_init__(self) -> None:
        """Attributes derived from dataclass init parameters."""
        self.state: GameState = self.game.new_initial_state()
        self.agents_actions: defaultdict[int, list[int]] = defaultdict(list)
        self.actions: list[int] = []
        self.length: int = 0

    def begin(self) -> None:
        """Fire ``on_episode_start`` on all agents."""
        for agent in self.agents.values():
            agent.on_episode_start(self.game)

    def end(self) -> None:
        """Fire ``on_episode_end`` on all agents with the final returns."""
        for agent in self.agents.values():
            agent.on_episode_end(self.state.returns())

    def create_result(self) -> EpisodeResult:
        """Result object from current episode state."""
        return EpisodeResult(
            final_state=self.state.clone(),
            actions=self.actions,
            length=self.length,
        )


def action_string(state: GameState, action: int) -> str:
    """Return a human-readable string for an action, falling back to its int repr."""
    try:
        return state.action_to_string(action)
    except Exception:  # noqa: BLE001
        return str(action)


def run_step(state: GameState, agents: dict[int, Agent]) -> StepResult:
    """Advance the state by one step, applying the chosen action in-place.

    Args:
        state: The current game state (modified in-place).
        agents: Mapping from player id to agent.

    Returns:
        StepResult describing the action taken and who took it.
    """
    timing = StepTiming(wall_ms=0, cpu_ms=0)

    if state.is_chance_node():
        action = _sample_chance_action(state.chance_outcomes())
        label = f"chance → {action_string(state, action)}"
        acting_player = CHANCE_PLAYER
        is_chance = True
    elif state.current_player() == int(pyspiel.PlayerId.SIMULTANEOUS):
        # Every player acts at once. They all receive the *same* pre-commitment
        # node and the collected actions are applied together, so no player can
        # respond to another's choice.
        start_cpu = time.process_time()
        start_wall = time.perf_counter()
        joint = [
            agents[player].get_action(wrap_state(state, player))
            for player in sorted(agents)
        ]
        timing = StepTiming(
            wall_ms=(time.perf_counter() - start_wall) * 1000,
            cpu_ms=(time.process_time() - start_cpu) * 1000,
        )
        state.apply_actions(joint)
        return StepResult(
            action=joint[0],
            action_label="joint → " + ", ".join(str(a) for a in joint),
            acting_player=SIMULTANEOUS_PLAYER,
            is_chance=False,
            timing=timing,
        )
    else:
        acting_player = state.current_player()
        agent = agents[acting_player]
        node = StateNode(state)

        start_cpu = time.process_time()
        start_wall = time.perf_counter()
        action = agent.get_action(node)
        timing = StepTiming(
            wall_ms=(time.perf_counter() - start_wall) * 1000,
            cpu_ms=(time.process_time() - start_cpu) * 1000,
        )

        label = f"{type(agent).__name__} → {action_string(state, action)}"
        is_chance = False

    state.apply_action(action)

    return StepResult(
        action=action,
        action_label=label,
        acting_player=acting_player,
        is_chance=is_chance,
        timing=timing,
    )


def iter_episode(episode: GameEpisode) -> Iterator[StepResult]:
    """Iterate over steps of a single episode, yielding each StepResult.

    Fires ``episode.begin()`` before the first step and ``episode.end()``
    after the last.

    Args:
        episode: A fresh ``GameEpisode`` instance to drive.

    Yields:
        StepResult for each step until the state is terminal.
    """
    episode.begin()
    while not episode.state.is_terminal():
        result = run_step(episode.state, episode.agents)
        if episode.record_actions:
            episode.actions.append(result.action)
            if not result.is_chance:
                episode.agents_actions[result.acting_player].append(result.action)
        episode.length += 1
        yield result
    episode.end()


def run_episode(
    game: Game,
    agents: dict[int, Agent],
    *,
    record_actions: bool = False,
) -> EpisodeResult:
    """Run a single episode of a game with the given agents.

    Args:
        game: The OpenSpiel game instance.
        agents: Mapping from player id to agent.
        record_actions: If True, record the sequence of actions per player.

    Returns:
        EpisodeResult with final returns and optionally recorded actions.
    """
    episode = GameEpisode(game, agents, record_actions=record_actions)
    for _ in iter_episode(episode):
        pass
    return episode.create_result()


def run_match(
    game: Game,
    agents: dict[int, Agent],
    episodes: int = 100,
    *,
    record_actions: bool = False,
) -> MatchResult:
    """Run multiple episodes and return average returns per player.

    Args:
        game: The OpenSpiel game instance.
        agents: Mapping from player id to agent.
        episodes: Number of episodes to play.
        record_actions: If True, record the sequence of actions per player.

    Returns:
        Result of all episodes within the match (wrapped in a utility class).
    """
    results = [
        run_episode(game, agents, record_actions=record_actions)
        for _ in range(episodes)
    ]
    return MatchResult(results=results)


def _sample_chance_action(outcomes: list[tuple[int, float]]) -> int:
    """Sample an action from chance node outcomes."""
    actions, probs = zip(*outcomes, strict=True)
    return random.choices(actions, weights=probs, k=1)[0]  # noqa: S311
