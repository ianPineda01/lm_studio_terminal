import tomllib
import tomli_w
from dataclasses import dataclass
from pathlib import Path

from textual.app import App, ComposeResult
from textual.widgets import Footer, Header, Static, Button, Input, Label
from textual.screen import Screen
from textual.containers import Vertical

from typing import cast

SETTINGS_PATH = Path(__file__).parent / "settings.toml"

@dataclass
class Settings:
    host: str = "localhost"
    port: int = 1234
    theme: str = "dark"

    @classmethod
    def load(cls) -> "Settings":

        if not SETTINGS_PATH.exists():
            return cls()

        with SETTINGS_PATH.open("rb") as f:
            data = tomllib.load(f)

        lm = data.get("lm_studio", {})
        ui = data.get("ui", {})

        return cls(
            host = lm.get("host", "localhost"),
            port = int(lm.get("port", 1234)),
            theme = ui.get("theme", "dark"),
        )

    def save(self) -> None:
        data:dict[str, dict[str, str | int]] = {
            "lm_studio": {"host": self.host, "port": self.port},
            "ui": {"theme": self.theme},
        }

        with SETTINGS_PATH.open("wb") as f:
            tomli_w.dump(data, f)

class SettingsScreen(Screen[None]):

    def compose(self) -> ComposeResult:
        settings = cast(LMStudioTerminalApp, self.app).settings # pyright: ignore[reportUnknownMemberType]

        yield Header()

        with Vertical():
            yield Label("LM Studio Host")
            yield Input(value=settings.host, id="host")
            yield Label("LM Studio Port")
            yield Input(value=str(settings.port), id="port")
            yield Label("Theme")
            yield Input(value=settings.theme, id="theme")
            yield Button("Save", id="save", variant="success")
            yield Button("Return", id="return")

        yield Footer()

    def on_button_pressed(self, event: Button.Pressed) -> None:
        app = cast(LMStudioTerminalApp, self.app)  # pyright: ignore[reportUnknownMemberType]

        if event.button.id == "save":
            app.settings.host = self.query_one("#host", Input).value
            app.settings.port = int(self.query_one("#port", Input).value or "1234")
            app.settings.theme = self.query_one("#theme", Input).value
            app.settings.save()

        elif event.button.id == "return":
            app.pop_screen()

class LMStudioTerminalApp(App[None]):
    BINDINGS = [('q', 'quit', 'Quit')]

    def __init__(self) -> None:
        super().__init__()
        self.settings = Settings.load()

    def compose(self) -> ComposeResult:
        yield Header()
        yield Static('Hello Textual!')
        yield Button('Settings', id = 'settings')
        yield Footer()
    
    def on_button_pressed(self, event: Button.Pressed) -> None:
        if event.button.id == 'settings':
            self.push_screen(SettingsScreen())

if __name__ == '__main__':
    app = LMStudioTerminalApp()
    app.run()