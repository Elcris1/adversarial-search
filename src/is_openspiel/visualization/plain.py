"""Plain terminal visualizer — prints state + info after each step."""

from __future__ import annotations

from typing import TYPE_CHECKING

from is_openspiel.engine import SIMULTANEOUS_PLAYER, run_step
from is_openspiel.utils.spiel import is_simultaneous_state


if TYPE_CHECKING:
    from is_openspiel.base.agent import Agent
    from is_openspiel.base.proto import Game


def print_action_trace(
    actions: list[int],
    agents_actions: dict[int, list[int]],
) -> None:
    """Print the recorded action trace for a single episode.

    Args:
        actions: Full sequence of actions taken, including chance outcomes.
        agents_actions: Actions taken per player id (chance excluded).
    """
    print("\nAction trace:")
    print(f"  All actions : {actions}")
    for pid in sorted(agents_actions):
        label = "All players" if pid == SIMULTANEOUS_PLAYER else f"Player {pid}"
        print(f"  {label:12s} : {agents_actions[pid]}")


def visualize_plain(
    game: Game,
    agents: dict[int, Agent],
    game_name: str,
    *,
    show_actions: bool = False,
) -> None:
    """Run a single episode, printing state and info after each step.

    Args:
        game: The OpenSpiel game instance.
        agents: Mapping from player id to agent.
        game_name: Display name for the game.
        show_actions: If True, print the full action trace at the end.
    """
    state = game.new_initial_state()
    step_num = 0
    actions: list[int] = []
    agents_actions: dict[int, list[int]] = {}

    print("=" * 60)
    print(f"  {game_name} — step-by-step")
    print("=" * 60)

    while not state.is_terminal():
        print(f"\n--- Step {step_num} ---")
        print(state)
        print(f"  Step    : {step_num}")
        if state.is_chance_node():
            print("  Player  : chance")
        elif is_simultaneous_state(state):
            print("  Player  : All")
        else:
            print(f"  Player  : {state.current_player()}")
        print(f"  Legal   : {state.legal_actions()}")

        result = run_step(state, agents)
        actions.append(result.action)
        if not result.is_chance:
            agents_actions.setdefault(result.acting_player, []).append(result.action)
        print(f"  Action  : {result.action_label}")
        step_num += 1

    print(f"\n--- Terminal (step {step_num}) ---")
    print(state)
    print(f"  Returns : {state.returns()}")
    if show_actions:
        print_action_trace(actions, agents_actions)
    print("=" * 60)
