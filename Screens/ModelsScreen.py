from __future__ import annotations
import httpx

from textual.app import ComposeResult
from textual.screen import Screen
from textual.containers import Horizontal
from textual.widgets import Header, DataTable, Footer, Label, Button
from textual.containers import Vertical
from textual import work

from utils.typing import runtime_placeholder

from typing import TYPE_CHECKING, cast

if TYPE_CHECKING:
    from main import LMStudioTerminalApp
else:
    @runtime_placeholder
    class LMStudioTerminalApp:...

class ModelsScreen(Screen[None]):
    BINDINGS = [("escape", "action_go_back", "Back")]

    CSS = """
    ModelsScreen Vertical { height: 1fr; }
    ModelsScreen DataTable { height: 1fr; }
    ModelsScreen #button-row { height: auto; }
    ModelsScreen #status { height: 1; padding: 0 1; }
    """

    def compose(self) -> ComposeResult:
        yield Header()
        with Vertical():
            yield DataTable(id="models-table", cursor_type="row")
            with Horizontal(id="button-row"):
                yield Button("Refresh", id="refresh", variant="primary")
                yield Button("Load", id="load", variant="success")
                yield Button("Unload", id="unload", variant="warning")
                yield Button("Back", id="back")
            yield Label("Ready", id="status")
        yield Footer()

    def on_mount(self) -> None:
        table = cast(DataTable[str], self.query_one("#models-table", DataTable))
        table.add_columns("Model ID", "Status", "Type")
        self.fetch_models()

    def _base_url(self) -> str:
        app = cast(LMStudioTerminalApp, self.app) #pyright: ignore[reportUnknownMemberType]
        return f"http://{app.settings.host}:{app.settings.port}"

    def _set_status(self, msg: str) -> None:
        self.query_one("#status", Label).update(msg)

    def _selected_model_id(self) -> str | None:
        table = cast(DataTable[str], self.query_one("#models-table", DataTable))
        if table.row_count == 0:
            return None
        row = table.get_row_at(table.cursor_row)
        return str(row[0])

    @work
    async def fetch_models(self) -> None:
        self._set_status("Fetching models...")
        try:
            async with httpx.AsyncClient() as client:
                resp = await client.get(f"{self._base_url()}/api/v1/models", timeout=5.0)
                resp.raise_for_status()
                data = resp.json()
        except Exception as e:
            self._set_status(f"Error: {e}")
            return

        table = cast(DataTable[str], self.query_one("#models-table", DataTable))
        table.clear()

        models: list[dict[str, str]] = data.get("models", [])
        for model in models:
            model_id = model.get("key", model.get("id", "unknown"))
            state = "loaded" if model.get("loaded_instances") else "not-loaded"
            model_type = model.get("type", "llm")
            table.add_row(model_id, state, model_type, key=model_id)

        self._set_status(f"{len(models)} model(s) found")

    @work
    async def load_model(self, model_id: str) -> None:
        self._set_status(f"Loading {model_id}...")
        try:
            async with httpx.AsyncClient() as client:
                resp = await client.post(
                    f"{self._base_url()}/api/v1/models/load",
                    json={"model": model_id},
                    timeout=30.0,
                )
                resp.raise_for_status()
        except Exception as e:
            self._set_status(f"Error: {e}")
            return

        self._set_status(f"Loaded {model_id}")
        self.fetch_models()

    @work
    async def unload_model(self, model_id: str) -> None:
        self._set_status(f"Unloading {model_id}...")
        try:
            async with httpx.AsyncClient() as client:
                resp = await client.post(
                    f"{self._base_url()}/api/v1/models/unload",
                    json={"model": model_id},
                    timeout=10.0,
                )
                resp.raise_for_status()
        except Exception as e:
            self._set_status(f"Error: {e}")
            return

        self._set_status(f"Unloaded {model_id}")
        self.fetch_models()

    def on_button_pressed(self, event: Button.Pressed) -> None:
        if event.button.id == "refresh":
            self.fetch_models()
        elif event.button.id == "load":
            model_id = self._selected_model_id()
            if model_id:
                self.load_model(model_id)
            else:
                self._set_status("No model selected")
        elif event.button.id == "unload":
            model_id = self._selected_model_id()
            if model_id:
                self.unload_model(model_id)
            else:
                self._set_status("No model selected")
        elif event.button.id == "back":
            app = cast(LMStudioTerminalApp ,self.app) # pyright: ignore[reportUnknownMemberType]
            app.pop_screen()

    def action_go_back(self) -> None:
        app = cast(LMStudioTerminalApp ,self.app) # pyright: ignore[reportUnknownMemberType]
        app.pop_screen()