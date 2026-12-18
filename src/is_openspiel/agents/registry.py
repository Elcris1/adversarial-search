"""Agent registry — discover and instantiate agents by name."""

from collections.abc import Callable
from typing import Any

from is_openspiel.base.agent import Agent
from is_openspiel.base.params import validate_agent_params


class Registry:
    """Registry that maps string names to agent classes."""

    def __init__(self) -> None:
        self._agents: dict[str, type[Agent]] = {}

    def register[A: Agent](self, name: str) -> Callable[[type[A]], type[A]]:
        """Decorator to register an agent class under a name.

        Usage:
            @registry.register("random")
            class RandomAgent(Agent):
                ...
        """

        def decorator(cls: type[A]) -> type[A]:
            self._agents[name] = cls
            return cls

        return decorator

    def __call__(self, name: str, *args: Any, **kwargs: Any) -> Agent:  # noqa: ANN401
        """Instantiate an agent by name.

        Args:
            name: Registered agent name.
            *args: Positional arguments passed to the agent constructor.
            **kwargs: Keyword arguments passed to the agent constructor.

        Returns:
            An instance of the registered agent class.
        """
        if name not in self._agents:
            raise KeyError(
                f"Agent '{name}' not found in registry. Available: {self.list_agents()}"
            )
        agent_cls = self._agents[name]
        validate_agent_params(agent_cls, name, kwargs)
        return agent_cls(*args, **kwargs)

    def list_agents(self) -> list[str]:
        """Return the list of registered agent names."""
        return list(self._agents.keys())

    def get_agent(self, name: str) -> type[Agent]:
        """Return the class registered under the given name."""
        if name not in self._agents:
            raise KeyError(
                f"Agent '{name}' not found in registry. Available: {self.list_agents()}"
            )
        return self._agents[name]
