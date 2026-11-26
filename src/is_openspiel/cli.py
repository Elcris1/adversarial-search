"""CLI entry point for running games.

Usage:
    is-openspiel config.toml
    is-openspiel config.toml --episodes 1000
    is-openspiel config.toml --game tic_tac_toe
"""

import argparse
import sys
import tomllib
from dataclasses import dataclass
from pathlib import Path
from typing import Any, NoReturn

import pyspiel

from is_openspiel.agents import agent_registry
from is_openspiel.base.agent import Agent
from is_openspiel.base.params import resolve_utility_params
from is_openspiel.engine import run_match
from is_openspiel.utilityfns import utilityfn_registry
from is_openspiel.visualization.plain import print_action_trace, visualize_plain
from is_openspiel.visualization.textual_ui import visualize_textual


@dataclass(frozen=True)
class GameConfig:
    """Typed view of the fields of a TOML configuration file.

    Attributes:
        game: Game name or full game spec (e.g. ``"pig(winscore=20)"``).
        game_args: Parameters for ``pyspiel.load_game`` from the optional
            ``[game_args]`` table; empty when the table is absent.
        episodes: Number of episodes to run (default 100).
        agents: The ``[agents]`` table, keyed by player id.
    """

    game: str
    game_args: dict[str, Any]
    episodes: int
    agents: dict[int, Any]


def _die(message: str) -> NoReturn:
    """Print an error message and exit with a non-zero status."""
    print(f"Error: {message}", file=sys.stderr)
    sys.exit(1)


def load_config(path: Path) -> GameConfig:
    """Load and validate a TOML configuration file.

    Exits with an error message if a required field is missing or a field
    has the wrong type.

    Args:
        path: Path to the TOML configuration file.

    Returns:
        The validated config as a `GameConfig`.
    """
    with open(path, "rb") as f:
        raw = tomllib.load(f)

    game = raw.get("game", "")
    if not isinstance(game, str) or not game:
        _die(f"no game specified. Set 'game' in the TOML config ({path}).")

    game_args = raw.get("game_args", {})
    if not isinstance(game_args, dict):
        _die(f"'game_args' must be a table, got {type(game_args).__name__}.")

    episodes = raw.get("episodes", 100)
    if not isinstance(episodes, int) or isinstance(episodes, bool):
        _die(f"'episodes' must be an integer, got {episodes!r}.")

    agents = raw.get("agents", {})
    if not isinstance(agents, dict):
        _die(f"'agents' must be a table, got {type(agents).__name__}.")

    for agent_id in tuple(agents.keys()):  # avoid changing keys during iteration
        try:
            agents[int(agent_id)] = agents.pop(agent_id)
        except ValueError:
            _die(f"agent's id must be a valid integer value, got: {agent_id}")

    return GameConfig(game=game, game_args=game_args, episodes=episodes, agents=agents)


def load_game_or_die(config: GameConfig) -> tuple[pyspiel.Game, str]:
    """Load the game described by a validated config, or exit with an error.

    Args:
        config: The validated config to load the game from.

    Returns:
        The loaded game and a display name for it — the full spec
        (e.g. ``"pig(winscore=30)"``) when ``game_args`` is used, the raw
        ``game`` string otherwise.
    """
    if config.game_args and "(" in config.game:
        _die(
            f"'game' already carries parameters ('{config.game}') and "
            f"'game_args' is also set. Use one or the other, not both."
        )

    try:
        if config.game_args:
            game = pyspiel.load_game(config.game, config.game_args)
        else:
            game = pyspiel.load_game(config.game)
    except Exception as e:  # noqa: BLE001
        _die(f"cannot load game '{config.game}': {e}")

    display_name = str(game) if config.game_args else config.game
    return game, display_name


def resolve_agent_or_die(key: str) -> type:
    """Resolve an agent key to a registered class, or exit with an error."""
    if key in agent_registry.list_agents():
        return agent_registry.get_agent(key)

    available = agent_registry.list_agents()
    _die(
        f"agent '{key}' not found in registry.\n"
        f"  Available agents: {', '.join(available)}"
    )


def build_agents_or_die(
    config: GameConfig,
    game: pyspiel.Game,
) -> dict[int, Agent]:
    """Instantiate all agents from the config, or exit with an error."""
    agents: dict[int, Agent] = {}

    for pid in range(game.num_players()):
        agent_entry = config.agents.get(pid)
        if not agent_entry:
            _die(
                f"no agent specified for player {pid}. "
                f"Set 'agents.{pid}' in the TOML config."
            )

        if isinstance(agent_entry, str):
            key = agent_entry
            params: dict[str, Any] = {}
        else:
            key = agent_entry["key"]
            params = {k: v for k, v in agent_entry.items() if k != "key"}

        try:
            params = resolve_utility_params(
                params,
                agent_registry.get_agent(key),
                game.get_type().short_name,
                utilityfn_registry,
            )
            agents[pid] = agent_registry(key, game, player_id=pid, **params)
        except (KeyError, ValueError) as e:
            _die(str(e))

        player_params_str = f", params={params}" if params else ""
        agent_key_str = f"'{key}'{player_params_str}"
        print(f"  Player {pid}: {agents[pid].__class__.__name__} (key={agent_key_str})")

    return agents


@dataclass
class VisConfig:
    """Visualization options."""

    enabled: bool
    mode: str
    show_actions: bool = False


def run_or_visualize(
    game: pyspiel.Game,
    agents: dict[int, Agent],
    game_name: str,
    episodes: int,
    vis: VisConfig,
) -> None:
    """Run a match or launch the visualizer.

    Args:
        game: The OpenSpiel game instance.
        agents: Mapping from player id to agent.
        game_name: Display name for the game.
        episodes: Number of episodes to run (ignored when visualizing).
        vis: Visualization options.
    """
    if vis.enabled:
        if vis.mode == "plain":
            visualize_plain(
                game,
                agents,
                game_name,
                show_actions=vis.show_actions,
            )
        else:
            visualize_textual(game, agents, game_name)
    elif episodes > 0:
        match_result = run_match(
            game,
            agents,
            episodes=episodes,
            record_actions=vis.show_actions,
        )
        print(f"\nResults over {episodes} episodes:")
        for pid, avg in enumerate(match_result.compute_avg_returns()):
            name = type(agents[pid]).__name__
            print(f"  Player {pid} ({name:20s})  avg return: {avg:+.4f}")

        if vis.show_actions:
            for episode, result in enumerate(match_result.results):
                if episode > 0:
                    print("=" * 50)
                print_action_trace(
                    actions=result.actions,
                    agents_actions=result.agents_actions,
                )


def main() -> None:
    """Run agents against each other in an OpenSpiel game."""
    parser = argparse.ArgumentParser(
        prog="is-openspiel",
        description="Run agents against each other in OpenSpiel games.",
    )
    parser.add_argument("config", type=Path, help="Path to a TOML configuration file.")
    parser.add_argument(
        "--episodes",
        "-n",
        type=int,
        default=None,
        help="Override number of episodes from config.",
    )
    parser.add_argument(
        "--visualize",
        "-v",
        action="store_true",
        help="Run a single episode with visualization.",
    )
    parser.add_argument(
        "--vis-mode",
        choices=["plain", "textual"],
        default="textual",
        help="Visualization mode (default: textual).",
    )
    parser.add_argument(
        "--actions",
        "-a",
        action="store_true",
        help="Display the action trace (all actions and per-agent actions).",
    )
    args = parser.parse_args()

    if not args.config.exists():
        _die(f"config file not found: {args.config}")

    config = load_config(args.config)
    episodes = args.episodes if args.episodes is not None else config.episodes
    game, display_name = load_game_or_die(config)

    print(f"Game: {display_name} ({game.num_players()} players, {episodes} episodes)")
    agents = build_agents_or_die(config, game)
    vis = VisConfig(
        enabled=args.visualize, mode=args.vis_mode, show_actions=args.actions
    )
    run_or_visualize(game, agents, display_name, episodes, vis)


if __name__ == "__main__":
    main()
