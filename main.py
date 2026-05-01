from textual.app import App, ComposeResult
from textual.widgets import Footer, Header, Static

class LMStudioTerminalApp(App):
    BINDINGS = [('q', 'quit', 'Quit')]

    def compose(self) -> ComposeResult:
        yield Header()
        yield Static('Hello Textual!')
        yield Footer()

if __name__ == '__main__':
    app = LMStudioTerminalApp()
    app.run()