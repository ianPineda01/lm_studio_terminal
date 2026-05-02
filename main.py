import tomllib
import tomli_w
import darkdetect # pyright: ignore[reportMissingTypeStubs]
from dataclasses import dataclass
from pathlib import Path

from textual.app import App, ComposeResult
from textual.widgets import Footer, Header, Button, Input, Label, Select
from textual.screen import Screen
from textual.containers import Vertical

from Screens.ModelsScreen import ModelsScreen

from typing import cast

SETTINGS_PATH = Path(__file__).parent / "settings.toml"

THEME_OPTIONS: list[tuple[str, str]] = [
    ("Dark", "dark"),
    ("Light", "light"),
    ("Auto", "auto"),
]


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

        theme = ui.get("theme", "dark")
        if theme not in ("dark", "light", "auto"):
            theme = "dark"

        return cls(
            host=lm.get("host", "localhost"),
            port=int(lm.get("port", 1234)),
            theme=theme,
        )

    def save(self) -> None:
        data: dict[str, dict[str, str | int]] = {
            "lm_studio": {"host": self.host, "port": self.port},
            "ui": {"theme": self.theme},
        }

        with SETTINGS_PATH.open("wb") as f:
            tomli_w.dump(data, f)

class SettingsScreen(Screen[None]):

    def compose(self) -> ComposeResult:
        settings = cast(LMStudioTerminalApp, self.app).settings  # pyright: ignore[reportUnknownMemberType]

        yield Header()

        with Vertical():
            yield Label("LM Studio Host")
            yield Input(value=settings.host, id="host")
            yield Label("LM Studio Port")
            yield Input(value=str(settings.port), id="port")
            yield Label("Theme")
            yield Select(THEME_OPTIONS, value=settings.theme, id="theme")
            yield Button("Save", id="save", variant="success")
            yield Button("Return", id="return")

        yield Footer()

    def on_button_pressed(self, event: Button.Pressed) -> None:
        app = cast(LMStudioTerminalApp, self.app)  # pyright: ignore[reportUnknownMemberType]

        if event.button.id == "save":
            theme_select = cast(Select[str], self.query_one("#theme", Select))
            app.settings.host = self.query_one("#host", Input).value
            app.settings.port = int(self.query_one("#port", Input).value or "1234")
            if isinstance(theme_select.value, str):
                app.settings.theme = theme_select.value
            app.settings.save()
            app.apply_theme()

        elif event.button.id == "return":
            app.pop_screen()


class LMStudioTerminalApp(App[None]):
    BINDINGS = [('q', 'quit', 'Quit')]

    def __init__(self) -> None:
        super().__init__()
        self.settings = Settings.load()

    def on_mount(self) -> None:
        self.apply_theme()

    def apply_theme(self) -> None:
        theme = self.settings.theme
        if theme == "auto":
            dark = darkdetect.isDark() or False
        else:
            dark = theme == "dark"
        self.theme = "textual-dark" if dark else "textual-light"

    def compose(self) -> ComposeResult:
        yield Header()
        with Vertical():
            yield Button("Models", id="models", variant="primary")
            yield Button("Settings", id="settings")
        yield Footer()

    def on_button_pressed(self, event: Button.Pressed) -> None:
        if event.button.id == "models":
            self.push_screen(ModelsScreen())
        elif event.button.id == "settings":
            self.push_screen(SettingsScreen())


if __name__ == '__main__':
    app = LMStudioTerminalApp()
    app.run()