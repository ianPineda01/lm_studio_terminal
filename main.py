from textual.app import App, ComposeResult
from textual.widgets import Footer, Header, Static, Button
from textual.screen import Screen

from typing import cast

class SettingsScreen(Screen[None]):
    def compose(self) -> ComposeResult:
        yield Header()
        yield Static('Hello Screen!')
        yield Button('Return', id = 'return')
        yield Footer()
    
    def on_button_pressed(self, event: Button.Pressed) -> None:
        if event.button.id == 'return':
            app = cast(LMStudioTerminalApp, self.app) # pyright: ignore[reportUnknownMemberType]
            app.pop_screen()

class LMStudioTerminalApp(App[None]):
    BINDINGS = [('q', 'quit', 'Quit')]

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