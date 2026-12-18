from is_openspiel.base.agent import SearchAgent
from is_openspiel.base.node import StateNode


def get_best_value(is_max: bool, v1: float, v2: float) -> float:
    if is_max:
        return max(v1, v2)
    return min(v1, v2)


def update_best_actions(
    action: int,
    value: float,
    best_actions: list[int],
    best_value: float,
    prune_on_equality: bool = False,
) -> tuple[list[int], float]:
    if value > best_value or not best_actions:
        return [action], value

    if value == best_value and not prune_on_equality:
        best_actions.append(action)
        return best_actions, best_value

    return best_actions, best_value


def is_current_player(agent: SearchAgent, state: StateNode) -> bool:
    return agent.player_id == state.current_player()
