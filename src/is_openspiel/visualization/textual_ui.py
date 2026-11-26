"""Textual TUI visualizer — interactive board + info panel."""

from __future__ import annotations

from typing import TYPE_CHECKING, ClassVar

from textual import work
from textual.app import App, ComposeResult
from textual.binding import Binding
from textual.containers import Horizontal, Vertical
from textual.widgets import Footer, Label, ListItem, ListView, Static

from is_openspiel.engine import CHANCE_PLAYER, GameEpisode, StepResult, run_step
from is_openspiel.utils.spiel import is_simultaneous_state


if TYPE_CHECKING:
    from is_openspiel.base.agent import Agent
    from is_openspiel.base.proto import Game


_MAX_ACTION_HISTORY = 100


class GameViewer(App[None]):
    """Interactive TUI for watching agents play."""

    CSS = """
    Horizontal {
        height: 100%;
    }

    #board {
        width: 65%;
        height: 100%;
        border: solid green;
        padding: 1;
        content-align: center middle;
        overflow-y: auto;
    }

    #info-panel {
        width: 35%;
        height: 100%;
        border: solid blue;
        padding: 1;
    }

    #info-meta {
        height: auto;
    }

    ListView {
        height: 1fr;
    }
    """

    BINDINGS: ClassVar[list[Binding | tuple[str, str] | tuple[str, str, str]]] = [
        Binding("space", "step", "Next step"),
        Binding("r", "restart", "Restart"),
        Binding("q", "quit", "Quit"),
    ]

    def __init__(
        self,
        game: Game,
        agents: dict[int, Agent],
        game_name: str,
    ) -> None:
        super().__init__()
        self.game = game
        self.agents = agents
        self.game_name = game_name
        self.episode: GameEpisode = GameEpisode(game, agents)
        self.step_count: int = 0
        self.episode_count: int = 1
        self.history: list[StepResult] = []
        self._done: bool = False
        self._thinking: bool = False

    def compose(self) -> ComposeResult:
        """Build the widget layout."""
        with Horizontal():
            yield Static(id="board")
            with Vertical(id="info-panel"):
                yield Static(id="info-meta")
                yield Static("History:", id="history-label")
                yield ListView(id="history")
        yield Footer()

    def on_mount(self) -> None:
        """Initialize display after mounting."""
        self.episode.begin()
        self._refresh()

    def _do_step(self) -> StepResult | None:
        """Advance one step and return the StepResult, or None if already terminal."""
        if self.episode.state.is_terminal():
            return None

        result = run_step(self.episode.state, self.agents)
        self.step_count += 1
        self.history.append(result)

        if self.episode.state.is_terminal():
            self.episode.end()

        return result

    def _refresh(self, step_result: StepResult | None = None) -> None:
        """Update both panels."""
        board = self.query_one("#board", Static)
        meta = self.query_one("#info-meta", Static)
        history_lv = self.query_one("#history", ListView)

        board.update(str(self.episode.state))

        next_player = (
            self.episode.state.current_player()
            if not self.episode.state.is_terminal()
            else -1
        )

        meta_lines = [
            f"Episode : {self.episode_count}",
            f"Step    : {self.step_count}",
        ]

        if self.episode.state.is_terminal():
            meta_lines.append(f"Returns : {self.episode.state.returns()}")
            meta_lines.append("")
            meta_lines.append("[bold green]Game over[/]")
        elif self.episode.state.is_chance_node():
            # Must check chance before _thinking: chance nodes have no entry in
            # self.agents (current_player() == -1), so looking up next_player
            # would raise a KeyError.
            meta_lines.append("Next Player : chance")
        elif is_simultaneous_state(self.episode.state):
            meta_lines.append("Next Player : All")
        elif self._thinking:
            agent_name = type(self.agents[next_player]).__name__
            meta_lines.append(f"Next Player : {next_player} ({agent_name})")
            meta_lines.append("")
            meta_lines.append("[bold yellow]Thinking…[/]")
        elif step_result is not None:
            agent_name = type(self.agents[next_player]).__name__
            meta_lines.append(f"Next Player : {next_player} ({agent_name})")
            meta_lines.append("")
            meta_lines.append(
                f"[bold yellow]Thinking took {step_result.timing.cpu_ms:.2f} ms[/]",
            )
        else:
            agent_name = type(self.agents[next_player]).__name__
            meta_lines.append(f"Next Player : {next_player} ({agent_name})")

        meta.update("\n".join(meta_lines))

        if step_result is not None:
            idx = len(self.history)
            acting_player = step_result.acting_player
            player_str = (
                "chance"
                if acting_player is None or acting_player == CHANCE_PLAYER
                else str(acting_player)
            )
            history_lv.append(
                ListItem(Label(f"  {idx}. [{player_str}] {step_result.action_label}")),
            )
            while len(history_lv.children) > _MAX_ACTION_HISTORY:
                history_lv.children[0].remove()
            history_lv.scroll_end(animate=False)

    @work(thread=True)
    def _step_worker(self, episode_count: int) -> None:
        """Run one game step in a background thread."""
        step_r = self._do_step()
        self.call_from_thread(self._finish_step, step_r, episode_count)

    def _finish_step(self, step_result: StepResult, episode_count: int) -> None:
        """Called on the main thread once the worker completes."""
        if episode_count != self.episode_count:
            return
        self._thinking = False
        self._refresh(step_result=step_result)

    def action_step(self) -> None:
        """Advance one step and refresh the display."""
        if self._thinking or self.episode.state.is_terminal():
            return
        self._thinking = True
        self._refresh()
        self._step_worker(self.episode_count)

    def action_restart(self) -> None:
        """Reset the game to the initial state."""
        self.episode_count += 1
        self.episode = GameEpisode(self.game, self.agents)
        self.step_count = 0
        self.history = []
        self._thinking = False
        self.query_one("#history", ListView).clear()
        self.episode.begin()
        self._refresh()


def visualize_textual(game: Game, agents: dict[int, Agent], game_name: str) -> None:
    """Launch the interactive Textual TUI."""
    app = GameViewer(game, agents, game_name)
    app.run()
