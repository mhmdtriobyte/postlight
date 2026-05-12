"""Postlight - A privacy-first API testing TUI application.

This module contains the main Textual TUI application for Postlight,
providing a comprehensive interface for API testing similar to Postman
but running entirely in the terminal.
"""

from __future__ import annotations

import asyncio
import json
from datetime import datetime
from typing import Dict, List, Optional, Any, Callable

from rich.syntax import Syntax
from rich.text import Text
from textual import on, work
from textual.app import App, ComposeResult
from textual.binding import Binding
from textual.containers import Container, Horizontal, Vertical, ScrollableContainer
from textual.css.query import NoMatches
from textual.message import Message
from textual.reactive import reactive
from textual.screen import Screen, ModalScreen
from textual.widgets import (
    Button,
    DataTable,
    Footer,
    Header,
    Input,
    Label,
    ListItem,
    ListView,
    OptionList,
    Select,
    Static,
    TabbedContent,
    TabPane,
    TextArea,
    Tree,
)
from textual.widgets.option_list import Option
from textual.widgets.tree import TreeNode

from postlight.models import (
    Collection,
    Environment,
    Folder,
    Header as RequestHeader,
    HistoryEntry,
    HTTP_METHODS,
    METHOD_COLORS,
    QueryParam,
    Request,
    RequestBody,
    Response,
)
from postlight.storage import (
    add_to_history,
    get_active_environment,
    load_collections,
    load_environments,
    load_history,
    save_collections,
    save_environments,
    set_active_environment,
)
from postlight.request_handler import execute_request, substitute_variables
from postlight.exporter import (
    export_to_curl,
    export_to_javascript,
    export_to_nodejs,
    export_to_python,
)


# ---------------------------------------------------------------------------
# CSS Styling
# ---------------------------------------------------------------------------

APP_CSS = """
/* Main layout */
Screen {
    background: $surface;
}

#main-container {
    layout: grid;
    grid-size: 3 1;
    grid-columns: 22 1fr 1fr;
    grid-gutter: 1;
    height: 100%;
    padding: 1;
}

/* Sidebar styling */
#sidebar {
    width: 100%;
    height: 100%;
    border: solid $primary;
    background: $surface-darken-1;
}

#sidebar-header {
    height: 3;
    background: $primary;
    color: $text;
    text-align: center;
    padding: 1;
    text-style: bold;
}

#collections-tree {
    height: 1fr;
    padding: 1;
    margin: 1;
}

#sidebar-buttons {
    height: auto;
    padding: 1;
    dock: bottom;
    border-top: solid $primary-darken-2;
}

#sidebar-buttons Button {
    width: 100%;
    margin-bottom: 1;
}

/* Request editor styling */
#request-editor {
    width: 100%;
    height: 100%;
    border: solid $primary;
    background: $surface-darken-1;
}

#request-header {
    height: auto;
    padding: 1 2;
    background: $surface-darken-2;
    border-bottom: solid $primary-darken-2;
}

#method-url-row {
    height: 3;
    layout: horizontal;
    margin-top: 1;
}

#method-select {
    width: 14;
    margin-right: 1;
}

#url-input {
    width: 1fr;
}

#send-button {
    width: 12;
    margin-left: 1;
}

#request-tabs {
    height: 1fr;
    padding: 1;
}

/* Headers and params tables */
.kv-table {
    height: 1fr;
    margin: 1 0;
}

.table-controls {
    height: 3;
    padding: 1;
    layout: horizontal;
    background: $surface-darken-2;
}

.table-controls Button {
    margin-right: 1;
    min-width: 12;
}

KeyValueTable {
    height: 100%;
    padding: 0 1;
}

/* Body editor */
#body-container {
    height: 100%;
    padding: 1;
}

#body-type-select {
    width: 20;
    margin: 1 0;
}

#body-editor {
    height: 1fr;
    margin: 1 0;
    border: solid $primary-darken-2;
}

/* Response viewer styling */
#response-viewer {
    width: 100%;
    height: 100%;
    border: solid $primary;
    background: $surface-darken-1;
}

#response-header {
    height: auto;
    padding: 1 2;
    background: $surface-darken-2;
    border-bottom: solid $primary-darken-2;
    layout: horizontal;
    min-height: 3;
}

#response-status {
    width: 1fr;
    padding: 1 0;
}

#response-tabs {
    height: 1fr;
    padding: 1;
}

#response-body-content {
    height: 1fr;
    padding: 1;
    margin: 1;
    border: solid $primary-darken-3;
    overflow-x: auto;
    overflow-y: auto;
}

#response-headers-content {
    height: 1fr;
    padding: 1;
    margin: 1;
    border: solid $primary-darken-3;
    overflow-x: auto;
    overflow-y: auto;
}

#response-info-content {
    height: 1fr;
    padding: 1;
    margin: 1;
    border: solid $primary-darken-3;
    overflow-y: auto;
}

#response-body-text {
    padding: 1;
    width: auto;
    min-width: 100%;
}

#response-headers-text {
    padding: 1;
    width: auto;
}

#response-info-text {
    padding: 1;
}

/* Status bar */
#status-bar {
    height: 1;
    dock: bottom;
    background: $primary;
    color: $text;
    padding: 0 2;
    layout: horizontal;
}

#status-bar Label {
    width: auto;
    margin-right: 3;
}

/* Top bar */
#top-bar {
    height: 5;
    dock: top;
    background: $surface-darken-2;
    padding: 1 2;
    layout: horizontal;
    border-bottom: solid $primary;
}

#top-bar Select {
    width: 24;
    margin-right: 2;
}

#top-bar Button {
    margin-right: 1;
    min-width: 10;
}

/* Method colors */
.method-get {
    color: $success;
}

.method-post {
    color: $warning;
}

.method-put {
    color: $primary;
}

.method-delete {
    color: $error;
}

.method-patch {
    color: magenta;
}

.method-head {
    color: cyan;
}

.method-options {
    color: $text;
}

/* Response status colors */
.status-success {
    color: $success;
}

.status-redirect {
    color: $warning;
}

.status-client-error {
    color: $error;
}

.status-server-error {
    color: $error;
}

.status-error {
    color: $error;
}

/* Modal screens */
ModalScreen {
    align: center middle;
}

#modal-container {
    width: 70;
    height: auto;
    max-height: 80%;
    background: $surface;
    border: thick $primary;
    padding: 2 3;
}

#modal-title {
    text-align: center;
    text-style: bold;
    padding-bottom: 1;
    border-bottom: solid $primary;
    margin-bottom: 2;
}

#modal-buttons {
    layout: horizontal;
    height: 3;
    margin-top: 2;
    align: center middle;
}

#modal-buttons Button {
    margin: 0 2;
    min-width: 12;
}

.modal-input {
    margin-bottom: 1;
}

.modal-label {
    margin-bottom: 1;
    margin-top: 1;
}

/* Export modal */
#export-options {
    height: auto;
    margin: 1 0;
}

#export-preview {
    height: 20;
    border: solid $primary;
    margin: 1 0;
}

#export-format-select {
    margin-bottom: 1;
}

/* Environment modal */
#env-variables-area {
    height: 15;
    margin: 1 0;
    border: solid $primary-darken-2;
}

/* Tree node styling */
Tree {
    padding: 1;
    background: $surface-darken-2;
}

Tree > .tree--cursor {
    background: $primary;
}

Tree > .tree--guides {
    color: $primary-darken-2;
}

/* Scrollable areas */
ScrollableContainer {
    scrollbar-gutter: stable;
}

/* Tab styling */
TabbedContent {
    padding: 0;
}

TabPane {
    padding: 1;
}

/* DataTable styling */
DataTable {
    height: 100%;
}

DataTable > .datatable--header {
    background: $primary-darken-1;
    text-style: bold;
}

DataTable > .datatable--cursor {
    background: $primary;
}

/* Input styling */
Input {
    border: tall $primary-darken-2;
}

Input:focus {
    border: tall $primary;
}

/* Button hover effects */
Button:hover {
    background: $primary-lighten-1;
}

/* TextArea styling */
TextArea {
    border: tall $primary-darken-2;
}

TextArea:focus {
    border: tall $primary;
}
"""


# ---------------------------------------------------------------------------
# Custom Messages
# ---------------------------------------------------------------------------

class RequestSelected(Message):
    """Message sent when a request is selected from the sidebar."""

    def __init__(self, request: Request, collection_id: str) -> None:
        self.request = request
        self.collection_id = collection_id
        super().__init__()


class CollectionSelected(Message):
    """Message sent when a collection is selected."""

    def __init__(self, collection: Collection) -> None:
        self.collection = collection
        super().__init__()


class ResponseReceived(Message):
    """Message sent when a response is received."""

    def __init__(self, response: Response) -> None:
        self.response = response
        super().__init__()


# ---------------------------------------------------------------------------
# Modal Screens
# ---------------------------------------------------------------------------

class SaveModal(ModalScreen[Optional[str]]):
    """Modal dialog for saving a request."""

    BINDINGS = [
        Binding("escape", "cancel", "Cancel"),
    ]

    def __init__(
        self,
        title: str = "Save Request",
        default_name: str = "",
        name: str | None = None,
        id: str | None = None,
        classes: str | None = None,
    ) -> None:
        super().__init__(name=name, id=id, classes=classes)
        self.title = title
        self.default_name = default_name

    def compose(self) -> ComposeResult:
        with Container(id="modal-container"):
            yield Label(self.title, id="modal-title")
            yield Label("Request Name:", classes="modal-label")
            yield Input(
                value=self.default_name,
                placeholder="Enter request name...",
                id="save-name-input",
                classes="modal-input",
            )
            with Horizontal(id="modal-buttons"):
                yield Button("Save", variant="primary", id="save-btn")
                yield Button("Cancel", variant="default", id="cancel-btn")

    @on(Button.Pressed, "#save-btn")
    def handle_save(self) -> None:
        name_input = self.query_one("#save-name-input", Input)
        name = name_input.value.strip()
        if name:
            self.dismiss(name)
        else:
            self.notify("Please enter a name", severity="error")

    @on(Button.Pressed, "#cancel-btn")
    def handle_cancel(self) -> None:
        self.dismiss(None)

    def action_cancel(self) -> None:
        self.dismiss(None)


class ExportModal(ModalScreen[Optional[str]]):
    """Modal dialog for exporting a request to code."""

    BINDINGS = [
        Binding("escape", "cancel", "Cancel"),
    ]

    def __init__(
        self,
        request: Request,
        variables: Dict[str, str],
        name: str | None = None,
        id: str | None = None,
        classes: str | None = None,
    ) -> None:
        super().__init__(name=name, id=id, classes=classes)
        self.request = request
        self.variables = variables
        self.export_formats = {
            "curl": ("cURL", export_to_curl),
            "python": ("Python (requests)", export_to_python),
            "javascript": ("JavaScript (fetch)", export_to_javascript),
            "nodejs": ("Node.js (axios)", export_to_nodejs),
        }
        self.selected_format = "curl"

    def compose(self) -> ComposeResult:
        with Container(id="modal-container"):
            yield Label("Export Request", id="modal-title")
            yield Label("Select format:", classes="modal-label")
            yield Select(
                [(label, key) for key, (label, _) in self.export_formats.items()],
                value="curl",
                id="export-format-select",
            )
            yield Label("Preview:", classes="modal-label")
            yield TextArea(
                self._generate_export("curl"),
                read_only=True,
                id="export-preview",
            )
            with Horizontal(id="modal-buttons"):
                yield Button("Copy to Clipboard", variant="primary", id="copy-btn")
                yield Button("Close", variant="default", id="close-btn")

    def _generate_export(self, format_key: str) -> str:
        """Generate export code for the selected format."""
        if format_key in self.export_formats:
            _, export_func = self.export_formats[format_key]
            return export_func(self.request, self.variables)
        return ""

    @on(Select.Changed, "#export-format-select")
    def handle_format_change(self, event: Select.Changed) -> None:
        if event.value is not None:
            self.selected_format = str(event.value)
            preview = self.query_one("#export-preview", TextArea)
            preview.load_text(self._generate_export(self.selected_format))

    @on(Button.Pressed, "#copy-btn")
    def handle_copy(self) -> None:
        code = self._generate_export(self.selected_format)
        # Note: Textual doesn't have built-in clipboard support,
        # but we can try using pyperclip if available
        try:
            import pyperclip
            pyperclip.copy(code)
            self.notify("Copied to clipboard!", severity="information")
        except ImportError:
            self.notify("Clipboard not available (install pyperclip)", severity="warning")

    @on(Button.Pressed, "#close-btn")
    def handle_close(self) -> None:
        self.dismiss(None)

    def action_cancel(self) -> None:
        self.dismiss(None)


class NewCollectionModal(ModalScreen[Optional[str]]):
    """Modal dialog for creating a new collection."""

    BINDINGS = [
        Binding("escape", "cancel", "Cancel"),
    ]

    def compose(self) -> ComposeResult:
        with Container(id="modal-container"):
            yield Label("New Collection", id="modal-title")
            yield Label("Collection Name:", classes="modal-label")
            yield Input(
                placeholder="Enter collection name...",
                id="collection-name-input",
                classes="modal-input",
            )
            with Horizontal(id="modal-buttons"):
                yield Button("Create", variant="primary", id="create-btn")
                yield Button("Cancel", variant="default", id="cancel-btn")

    @on(Button.Pressed, "#create-btn")
    def handle_create(self) -> None:
        name_input = self.query_one("#collection-name-input", Input)
        name = name_input.value.strip()
        if name:
            self.dismiss(name)
        else:
            self.notify("Please enter a name", severity="error")

    @on(Button.Pressed, "#cancel-btn")
    def handle_cancel(self) -> None:
        self.dismiss(None)

    def action_cancel(self) -> None:
        self.dismiss(None)


class NewFolderModal(ModalScreen[Optional[str]]):
    """Modal dialog for creating a new folder."""

    BINDINGS = [
        Binding("escape", "cancel", "Cancel"),
    ]

    def compose(self) -> ComposeResult:
        with Container(id="modal-container"):
            yield Label("New Folder", id="modal-title")
            yield Label("Folder Name:", classes="modal-label")
            yield Input(
                placeholder="Enter folder name...",
                id="folder-name-input",
                classes="modal-input",
            )
            with Horizontal(id="modal-buttons"):
                yield Button("Create", variant="primary", id="create-btn")
                yield Button("Cancel", variant="default", id="cancel-btn")

    @on(Button.Pressed, "#create-btn")
    def handle_create(self) -> None:
        name_input = self.query_one("#folder-name-input", Input)
        name = name_input.value.strip()
        if name:
            self.dismiss(name)
        else:
            self.notify("Please enter a name", severity="error")

    @on(Button.Pressed, "#cancel-btn")
    def handle_cancel(self) -> None:
        self.dismiss(None)

    def action_cancel(self) -> None:
        self.dismiss(None)


class EnvironmentModal(ModalScreen[Optional[Environment]]):
    """Modal dialog for editing environment variables."""

    BINDINGS = [
        Binding("escape", "cancel", "Cancel"),
    ]

    def __init__(
        self,
        environment: Optional[Environment] = None,
        name: str | None = None,
        id: str | None = None,
        classes: str | None = None,
    ) -> None:
        super().__init__(name=name, id=id, classes=classes)
        self.environment = environment or Environment(name="New Environment")
        self.is_new = environment is None

    def compose(self) -> ComposeResult:
        title = "New Environment" if self.is_new else f"Edit: {self.environment.name}"
        with Container(id="modal-container"):
            yield Label(title, id="modal-title")
            yield Label("Environment Name:", classes="modal-label")
            yield Input(
                value=self.environment.name,
                placeholder="Enter environment name...",
                id="env-name-input",
                classes="modal-input",
            )
            yield Label("Variables (one per line, KEY=VALUE):", classes="modal-label")
            yield TextArea(
                self._variables_to_text(),
                id="env-variables-area",
            )
            with Horizontal(id="modal-buttons"):
                yield Button("Save", variant="primary", id="save-btn")
                yield Button("Cancel", variant="default", id="cancel-btn")

    def _variables_to_text(self) -> str:
        """Convert variables dict to text format."""
        lines = [f"{k}={v}" for k, v in self.environment.variables.items()]
        return "\n".join(lines)

    def _text_to_variables(self, text: str) -> Dict[str, str]:
        """Parse text format to variables dict."""
        variables = {}
        for line in text.strip().split("\n"):
            line = line.strip()
            if "=" in line:
                key, value = line.split("=", 1)
                key = key.strip()
                if key:
                    variables[key] = value
        return variables

    @on(Button.Pressed, "#save-btn")
    def handle_save(self) -> None:
        name_input = self.query_one("#env-name-input", Input)
        variables_area = self.query_one("#env-variables-area", TextArea)

        name = name_input.value.strip()
        if not name:
            self.notify("Please enter an environment name", severity="error")
            return

        self.environment.name = name
        self.environment.variables = self._text_to_variables(variables_area.text)
        self.dismiss(self.environment)

    @on(Button.Pressed, "#cancel-btn")
    def handle_cancel(self) -> None:
        self.dismiss(None)

    def action_cancel(self) -> None:
        self.dismiss(None)


class ConfirmModal(ModalScreen[bool]):
    """Modal dialog for confirmation prompts."""

    BINDINGS = [
        Binding("escape", "cancel", "Cancel"),
    ]

    def __init__(
        self,
        message: str,
        title: str = "Confirm",
        name: str | None = None,
        id: str | None = None,
        classes: str | None = None,
    ) -> None:
        super().__init__(name=name, id=id, classes=classes)
        self.message = message
        self.title = title

    def compose(self) -> ComposeResult:
        with Container(id="modal-container"):
            yield Label(self.title, id="modal-title")
            yield Label(self.message)
            with Horizontal(id="modal-buttons"):
                yield Button("Yes", variant="error", id="yes-btn")
                yield Button("No", variant="default", id="no-btn")

    @on(Button.Pressed, "#yes-btn")
    def handle_yes(self) -> None:
        self.dismiss(True)

    @on(Button.Pressed, "#no-btn")
    def handle_no(self) -> None:
        self.dismiss(False)

    def action_cancel(self) -> None:
        self.dismiss(False)


# ---------------------------------------------------------------------------
# Custom Widgets
# ---------------------------------------------------------------------------

class CollectionsTree(Tree):
    """Tree widget for displaying collections, folders, and requests."""

    def __init__(
        self,
        label: str = "Collections",
        data: Any = None,
        name: str | None = None,
        id: str | None = None,
        classes: str | None = None,
    ) -> None:
        super().__init__(label, data=data, name=name, id=id, classes=classes)
        self.collections: List[Collection] = []

    def load_collections(self, collections: List[Collection]) -> None:
        """Load collections into the tree."""
        self.collections = collections
        self.clear()

        for collection in collections:
            coll_node = self.root.add(
                f"[bold]{collection.name}[/bold]",
                data={"type": "collection", "id": collection.id, "item": collection},
                expand=True,
            )

            # Add folders
            folder_nodes = {}
            for folder in collection.folders:
                parent_node = coll_node
                if folder.parent_id and folder.parent_id in folder_nodes:
                    parent_node = folder_nodes[folder.parent_id]

                folder_node = parent_node.add(
                    f"[dim]{folder.name}/[/dim]",
                    data={"type": "folder", "id": folder.id, "item": folder, "collection_id": collection.id},
                )
                folder_nodes[folder.id] = folder_node

            # Add requests
            for request in collection.requests:
                parent_node = coll_node
                if request.folder_id and request.folder_id in folder_nodes:
                    parent_node = folder_nodes[request.folder_id]

                method_color = METHOD_COLORS.get(request.method, "white")
                parent_node.add_leaf(
                    f"[{method_color}]{request.method}[/{method_color}] {request.name}",
                    data={"type": "request", "id": request.id, "item": request, "collection_id": collection.id},
                )

        self.root.expand()


class KeyValueTable(Container):
    """A table widget for editing key-value pairs (headers, params)."""

    class RowAdded(Message):
        """Message sent when a row is added."""
        pass

    class RowRemoved(Message):
        """Message sent when a row is removed."""
        pass

    class ValueChanged(Message):
        """Message sent when a value changes."""
        pass

    def __init__(
        self,
        title: str = "Key-Value Pairs",
        name: str | None = None,
        id: str | None = None,
        classes: str | None = None,
    ) -> None:
        super().__init__(name=name, id=id, classes=classes)
        self.title = title
        self._rows: List[Dict[str, Any]] = []
        self._row_keys: List[Any] = []  # Track row keys for removal

    def compose(self) -> ComposeResult:
        with Horizontal(classes="table-controls"):
            yield Button("+ Add", id="add-row-btn", variant="success")
            yield Button("- Remove", id="remove-row-btn", variant="error")
        yield DataTable(classes="kv-table")

    def on_mount(self) -> None:
        table = self.query_one(DataTable)
        table.add_columns("Enabled", "Key", "Value")
        table.cursor_type = "row"
        # Add an initial empty row
        self.add_row()

    @on(Button.Pressed, "#add-row-btn")
    def handle_add(self) -> None:
        self.add_row()

    @on(Button.Pressed, "#remove-row-btn")
    def handle_remove(self) -> None:
        self.remove_selected_row()

    def add_row(self, key: str = "", value: str = "", enabled: bool = True) -> None:
        """Add a new row to the table."""
        table = self.query_one(DataTable)
        row_data = {"key": key, "value": value, "enabled": enabled}
        self._rows.append(row_data)
        enabled_str = "[green]Y[/green]" if enabled else "[red]N[/red]"
        row_key = table.add_row(enabled_str, key, value)
        self._row_keys.append(row_key)
        self.post_message(self.RowAdded())

    def remove_selected_row(self) -> None:
        """Remove the currently selected row."""
        table = self.query_one(DataTable)
        if table.cursor_row is not None and len(self._rows) > 0:
            row_idx = table.cursor_row
            if 0 <= row_idx < len(self._rows):
                self._rows.pop(row_idx)
                row_key = self._row_keys.pop(row_idx)
                table.remove_row(row_key)
                self.post_message(self.RowRemoved())

    def get_items(self) -> List[Dict[str, Any]]:
        """Get all items from the table."""
        return [row for row in self._rows if row["key"].strip()]

    def set_items(self, items: List[Any]) -> None:
        """Set items in the table from a list of Header/QueryParam objects."""
        table = self.query_one(DataTable)
        table.clear()
        self._rows.clear()
        self._row_keys.clear()

        for item in items:
            if hasattr(item, "key"):
                self.add_row(item.key, item.value, item.enabled)

        # Ensure at least one empty row
        if not self._rows:
            self.add_row()

    def clear(self) -> None:
        """Clear all rows from the table."""
        table = self.query_one(DataTable)
        table.clear()
        self._rows.clear()
        self._row_keys.clear()
        self.add_row()


class ResponseDisplay(Container):
    """Widget for displaying API response with syntax highlighting."""

    def __init__(
        self,
        name: str | None = None,
        id: str | None = None,
        classes: str | None = None,
    ) -> None:
        super().__init__(name=name, id=id, classes=classes)
        self.response: Optional[Response] = None

    def compose(self) -> ComposeResult:
        with Horizontal(id="response-header"):
            yield Label("No response yet", id="response-status")
        with TabbedContent(id="response-tabs"):
            with TabPane("Body", id="body-tab"):
                yield ScrollableContainer(
                    Static("Send a request to see the response", id="response-body-text", markup=False, expand=True, shrink=False),
                    id="response-body-content",
                )
            with TabPane("Headers", id="headers-tab"):
                yield ScrollableContainer(
                    Static("No headers", id="response-headers-text", markup=False, expand=True, shrink=False),
                    id="response-headers-content",
                )
            with TabPane("Info", id="info-tab"):
                yield ScrollableContainer(
                    Static("No request info", id="response-info-text", markup=False, expand=True),
                    id="response-info-content",
                )

    def update_response(self, response: Response) -> None:
        """Update the display with a new response."""
        self.response = response

        # Update status label
        status_label = self.query_one("#response-status", Label)
        status_class = self._get_status_class(response.status_code)
        if response.status_code == 0:
            status_label.update(f"[{status_class}]Error[/{status_class}]")
        else:
            status_label.update(
                f"[{status_class}]{response.status_code} {response.status_text}[/{status_class}] "
                f"| {response.elapsed_ms:.0f}ms | {self._format_size(response.size_bytes)}"
            )

        # Update body with syntax highlighting
        body_text = self.query_one("#response-body-text", Static)
        try:
            # Try to parse as JSON for pretty printing
            parsed = json.loads(response.body)
            formatted = json.dumps(parsed, indent=2)
            syntax = Syntax(
                formatted,
                "json",
                theme="monokai",
                line_numbers=True,
                word_wrap=False,
            )
            body_text.update(syntax)
        except json.JSONDecodeError:
            # Not JSON, display as plain text using Text to avoid markup issues
            body_text.update(Text(response.body if response.body else "(empty response)"))

        # Update headers using Text to avoid markup issues
        headers_text = self.query_one("#response-headers-text", Static)
        if response.headers:
            headers_str = "\n".join(f"{k}: {v}" for k, v in response.headers.items())
            headers_text.update(Text(headers_str))
        else:
            headers_text.update(Text("No headers in response"))

        # Update info
        info_text = self.query_one("#response-info-text", Static)
        info_lines = [
            f"Status Code: {response.status_code}",
            f"Status Text: {response.status_text}",
            f"Time: {response.elapsed_ms:.2f} ms",
            f"Size: {self._format_size(response.size_bytes)}",
            f"Timestamp: {response.timestamp}",
        ]
        info_text.update(Text("\n".join(info_lines)))

    def _get_status_class(self, status_code: int) -> str:
        """Get the CSS class for a status code."""
        if status_code == 0:
            return "red"
        elif 200 <= status_code < 300:
            return "green"
        elif 300 <= status_code < 400:
            return "yellow"
        elif 400 <= status_code < 500:
            return "red"
        elif status_code >= 500:
            return "red"
        return "white"

    def _format_size(self, size_bytes: int) -> str:
        """Format size in bytes to human readable string."""
        if size_bytes < 1024:
            return f"{size_bytes} B"
        elif size_bytes < 1024 * 1024:
            return f"{size_bytes / 1024:.1f} KB"
        else:
            return f"{size_bytes / (1024 * 1024):.1f} MB"

    def clear(self) -> None:
        """Clear the response display."""
        self.response = None
        status_label = self.query_one("#response-status", Label)
        status_label.update("No response yet")

        body_text = self.query_one("#response-body-text", Static)
        body_text.update("Send a request to see the response")

        headers_text = self.query_one("#response-headers-text", Static)
        headers_text.update("No headers")

        info_text = self.query_one("#response-info-text", Static)
        info_text.update("No request info")


# ---------------------------------------------------------------------------
# Main Application
# ---------------------------------------------------------------------------

class PostlightApp(App):
    """Postlight - Privacy-first API Testing TUI."""

    TITLE = "Postlight"
    SUB_TITLE = "API Testing Made Simple"
    CSS = APP_CSS

    BINDINGS = [
        Binding("ctrl+enter", "send_request", "Send Request", priority=True),
        Binding("ctrl+s", "save_request", "Save Request", priority=True),
        Binding("ctrl+e", "export_request", "Export", priority=True),
        Binding("ctrl+n", "new_request", "New Request"),
        Binding("ctrl+q", "quit", "Quit"),
        Binding("f1", "show_help", "Help"),
        Binding("escape", "cancel", "Cancel"),
    ]

    # Reactive attributes
    current_request: reactive[Request] = reactive(Request, recompose=False)
    current_collection_id: reactive[Optional[str]] = reactive(None)
    current_response: reactive[Optional[Response]] = reactive(None)
    is_loading: reactive[bool] = reactive(False)

    def __init__(self) -> None:
        super().__init__()
        self.collections: List[Collection] = []
        self.environments: List[Environment] = []
        self.history: List[HistoryEntry] = []
        self.active_environment: Optional[Environment] = None

    def compose(self) -> ComposeResult:
        yield Header()

        # Top bar with environment selector and action buttons
        with Horizontal(id="top-bar"):
            yield Select(
                [(env.name, env.id) for env in self.environments] + [("No Environment", "")],
                value=self.active_environment.id if self.active_environment else "",
                prompt="Environment",
                id="env-select",
            )
            yield Button("Save", id="save-btn", variant="primary")
            yield Button("Export", id="export-btn", variant="default")
            yield Button("+ Env", id="new-env-btn", variant="success")

        # Main container with sidebar, request editor, response viewer
        with Horizontal(id="main-container"):
            # Sidebar
            with Vertical(id="sidebar"):
                yield Label("Collections", id="sidebar-header")
                yield CollectionsTree(label="Collections", id="collections-tree")
                with Vertical(id="sidebar-buttons"):
                    yield Button("+ Collection", id="new-collection-btn", variant="success")
                    yield Button("+ Folder", id="new-folder-btn", variant="default")
                    yield Button("+ Request", id="new-request-btn", variant="primary")

            # Request Editor
            with Vertical(id="request-editor"):
                with Container(id="request-header"):
                    with Horizontal(id="method-url-row"):
                        yield Select(
                            [(m, m) for m in HTTP_METHODS],
                            value="GET",
                            id="method-select",
                        )
                        yield Input(
                            placeholder="Enter URL (e.g., https://api.example.com/users)",
                            id="url-input",
                        )
                        yield Button("Send", id="send-button", variant="success")

                with TabbedContent(id="request-tabs"):
                    with TabPane("Headers", id="headers-pane"):
                        yield KeyValueTable(title="Headers", id="headers-table")
                    with TabPane("Params", id="params-pane"):
                        yield KeyValueTable(title="Query Params", id="params-table")
                    with TabPane("Body", id="body-pane"):
                        with Vertical(id="body-container"):
                            yield Select(
                                [
                                    ("None", "none"),
                                    ("JSON", "json"),
                                    ("Form Data", "form-data"),
                                    ("Raw", "raw"),
                                ],
                                value="none",
                                id="body-type-select",
                            )
                            yield TextArea(id="body-editor", language="json")

            # Response Viewer
            yield ResponseDisplay(id="response-viewer")

        # Status bar
        with Horizontal(id="status-bar"):
            yield Label("Ready", id="status-text")
            yield Label("", id="status-env")
            yield Label("", id="status-time")

        yield Footer()

    def on_mount(self) -> None:
        """Load data when app starts."""
        self._load_data()
        self._update_collections_tree()
        self._update_environment_select()
        self._update_status_bar()

    def _load_data(self) -> None:
        """Load collections, environments, and history from storage."""
        try:
            self.collections = load_collections()
            self.environments = load_environments()
            self.history = load_history()
            self.active_environment = get_active_environment()
        except Exception as e:
            self.notify(f"Error loading data: {e}", severity="error")

    def _save_data(self) -> None:
        """Save all data to storage."""
        try:
            save_collections(self.collections)
            save_environments(self.environments)
        except Exception as e:
            self.notify(f"Error saving data: {e}", severity="error")

    def _update_collections_tree(self) -> None:
        """Update the collections tree widget."""
        try:
            tree = self.query_one("#collections-tree", CollectionsTree)
            tree.load_collections(self.collections)
        except NoMatches:
            pass

    def _update_environment_select(self) -> None:
        """Update the environment selector."""
        try:
            env_select = self.query_one("#env-select", Select)
            options = [(env.name, env.id) for env in self.environments]
            options.append(("No Environment", ""))
            # Note: Select widget doesn't support dynamic option updates easily,
            # so we just update the value
            if self.active_environment:
                env_select.value = self.active_environment.id
        except NoMatches:
            pass

    def _update_status_bar(self) -> None:
        """Update the status bar."""
        try:
            status_env = self.query_one("#status-env", Label)
            if self.active_environment:
                status_env.update(f"Env: {self.active_environment.name}")
            else:
                status_env.update("No environment")

            status_time = self.query_one("#status-time", Label)
            status_time.update(datetime.now().strftime("%H:%M:%S"))
        except NoMatches:
            pass

    def _get_current_variables(self) -> Dict[str, str]:
        """Get variables from the active environment."""
        if self.active_environment:
            return self.active_environment.variables
        return {}

    def _build_request_from_ui(self) -> Request:
        """Build a Request object from the current UI state."""
        try:
            method_select = self.query_one("#method-select", Select)
            url_input = self.query_one("#url-input", Input)
            body_type_select = self.query_one("#body-type-select", Select)
            body_editor = self.query_one("#body-editor", TextArea)
            headers_table = self.query_one("#headers-table", KeyValueTable)
            params_table = self.query_one("#params-table", KeyValueTable)

            # Build headers
            headers = [
                RequestHeader(key=h["key"], value=h["value"], enabled=h["enabled"])
                for h in headers_table.get_items()
            ]

            # Build params
            params = [
                QueryParam(key=p["key"], value=p["value"], enabled=p["enabled"])
                for p in params_table.get_items()
            ]

            # Build body
            body = RequestBody(
                content_type=str(body_type_select.value) if body_type_select.value else "none",
                content=body_editor.text,
            )

            request = Request(
                id=self.current_request.id if self.current_request else None,
                name=self.current_request.name if self.current_request else "New Request",
                method=str(method_select.value) if method_select.value else "GET",
                url=url_input.value,
                headers=headers,
                params=params,
                body=body,
                folder_id=self.current_request.folder_id if self.current_request else None,
            )
            return request
        except NoMatches as e:
            self.notify(f"Error building request: {e}", severity="error")
            return Request()

    def _load_request_to_ui(self, request: Request) -> None:
        """Load a request into the UI widgets."""
        try:
            method_select = self.query_one("#method-select", Select)
            url_input = self.query_one("#url-input", Input)
            body_type_select = self.query_one("#body-type-select", Select)
            body_editor = self.query_one("#body-editor", TextArea)
            headers_table = self.query_one("#headers-table", KeyValueTable)
            params_table = self.query_one("#params-table", KeyValueTable)

            method_select.value = request.method
            url_input.value = request.url
            body_type_select.value = request.body.content_type
            body_editor.load_text(request.body.content)
            headers_table.set_items(request.headers)
            params_table.set_items(request.params)

            self.current_request = request
        except NoMatches as e:
            self.notify(f"Error loading request: {e}", severity="error")

    def _clear_request_ui(self) -> None:
        """Clear the request UI to default state."""
        try:
            method_select = self.query_one("#method-select", Select)
            url_input = self.query_one("#url-input", Input)
            body_type_select = self.query_one("#body-type-select", Select)
            body_editor = self.query_one("#body-editor", TextArea)
            headers_table = self.query_one("#headers-table", KeyValueTable)
            params_table = self.query_one("#params-table", KeyValueTable)

            method_select.value = "GET"
            url_input.value = ""
            body_type_select.value = "none"
            body_editor.load_text("")
            headers_table.clear()
            params_table.clear()

            self.current_request = Request()
            self.current_collection_id = None
        except NoMatches:
            pass

    # -------------------------------------------------------------------------
    # Event Handlers
    # -------------------------------------------------------------------------

    @on(Tree.NodeSelected)
    def handle_tree_selection(self, event: Tree.NodeSelected) -> None:
        """Handle selection in the collections tree."""
        node_data = event.node.data
        if not node_data:
            return

        if node_data["type"] == "request":
            request = node_data["item"]
            collection_id = node_data["collection_id"]
            self._load_request_to_ui(request)
            self.current_collection_id = collection_id
            self._update_status_text(f"Loaded: {request.name}")

    @on(Button.Pressed, "#send-button")
    def handle_send_button(self) -> None:
        """Handle send button press."""
        self.action_send_request()

    @on(Button.Pressed, "#save-btn")
    def handle_save_button(self) -> None:
        """Handle save button press."""
        self.action_save_request()

    @on(Button.Pressed, "#export-btn")
    def handle_export_button(self) -> None:
        """Handle export button press."""
        self.action_export_request()

    @on(Button.Pressed, "#new-collection-btn")
    def handle_new_collection(self) -> None:
        """Handle new collection button press."""
        def on_collection_created(result: Optional[str]) -> None:
            if result:
                collection = Collection(name=result)
                self.collections.append(collection)
                self._save_data()
                self._update_collections_tree()
                self.notify(f"Created collection: {result}", severity="information")

        self.push_screen(NewCollectionModal(), on_collection_created)

    @on(Button.Pressed, "#new-folder-btn")
    def handle_new_folder(self) -> None:
        """Handle new folder button press."""
        if not self.current_collection_id:
            self.notify("Please select a collection first", severity="warning")
            return

        def on_folder_created(result: Optional[str]) -> None:
            if result:
                for collection in self.collections:
                    if collection.id == self.current_collection_id:
                        folder = Folder(name=result)
                        collection.folders.append(folder)
                        break
                self._save_data()
                self._update_collections_tree()
                self.notify(f"Created folder: {result}", severity="information")

        self.push_screen(NewFolderModal(), on_folder_created)

    @on(Button.Pressed, "#new-request-btn")
    def handle_new_request(self) -> None:
        """Handle new request button press."""
        self.action_new_request()

    @on(Button.Pressed, "#new-env-btn")
    def handle_new_environment(self) -> None:
        """Handle new environment button press."""
        def on_environment_created(result: Optional[Environment]) -> None:
            if result:
                self.environments.append(result)
                save_environments(self.environments)
                self._update_environment_select()
                self.notify(f"Created environment: {result.name}", severity="information")

        self.push_screen(EnvironmentModal(), on_environment_created)

    @on(Select.Changed, "#env-select")
    def handle_environment_change(self, event: Select.Changed) -> None:
        """Handle environment selection change."""
        env_id = str(event.value) if event.value else None

        # Find and set the active environment
        self.active_environment = None
        for env in self.environments:
            if env.id == env_id:
                self.active_environment = env
                break

        # Update storage
        set_active_environment(env_id if env_id else None)
        self._update_status_bar()

        if self.active_environment:
            self.notify(f"Switched to: {self.active_environment.name}", severity="information")
        else:
            self.notify("No environment selected", severity="information")

    @on(Select.Changed, "#method-select")
    def handle_method_change(self, event: Select.Changed) -> None:
        """Handle HTTP method change."""
        # Could add visual feedback here based on method
        pass

    # -------------------------------------------------------------------------
    # Actions
    # -------------------------------------------------------------------------

    def action_send_request(self) -> None:
        """Send the current request."""
        request = self._build_request_from_ui()

        if not request.url:
            self.notify("Please enter a URL", severity="error")
            return

        self._update_status_text("Sending request...")
        self.is_loading = True
        self._execute_request(request)

    @work(thread=True)
    def _execute_request(self, request: Request) -> None:
        """Execute the request in a background thread."""
        variables = self._get_current_variables()
        response = execute_request(request, variables)

        # Add to history
        entry = HistoryEntry(request=request, response=response)
        add_to_history(entry)

        # Post response to main thread
        self.call_from_thread(self._handle_response, response)

    def _handle_response(self, response: Response) -> None:
        """Handle the response in the main thread."""
        self.is_loading = False
        self.current_response = response

        try:
            response_display = self.query_one("#response-viewer", ResponseDisplay)
            response_display.update_response(response)
        except NoMatches:
            pass

        if response.status_code == 0:
            self._update_status_text(f"Error: {response.status_text}")
            self.notify(f"Request failed: {response.body}", severity="error")
        else:
            self._update_status_text(
                f"{response.status_code} {response.status_text} | {response.elapsed_ms:.0f}ms"
            )

    def action_save_request(self) -> None:
        """Save the current request."""
        request = self._build_request_from_ui()

        def do_save(name: Optional[str]) -> None:
            if name:
                request.name = name
                request.updated_at = datetime.now().isoformat()

                # Add/update request in collection
                for collection in self.collections:
                    if collection.id == self.current_collection_id:
                        # Check if updating existing request
                        existing_idx = next(
                            (i for i, r in enumerate(collection.requests) if r.id == request.id),
                            None,
                        )
                        if existing_idx is not None:
                            collection.requests[existing_idx] = request
                        else:
                            collection.requests.append(request)
                        break

                self.current_request = request
                self._save_data()
                self._update_collections_tree()
                self.notify(f"Saved: {request.name}", severity="information")

        def on_collection_created(result: Optional[str]) -> None:
            if result:
                collection = Collection(name=result)
                self.collections.append(collection)
                self.current_collection_id = collection.id
                self._save_data()
                self._update_collections_tree()
                # Now show save dialog
                self.push_screen(SaveModal(default_name=request.name), do_save)

        if not self.collections:
            # Create a default collection first
            self.push_screen(NewCollectionModal(), on_collection_created)
            return

        if not self.current_collection_id and self.collections:
            self.current_collection_id = self.collections[0].id

        # Ask for request name
        self.push_screen(SaveModal(default_name=request.name), do_save)

    def action_export_request(self) -> None:
        """Export the current request to code."""
        request = self._build_request_from_ui()

        if not request.url:
            self.notify("Please enter a URL first", severity="warning")
            return

        variables = self._get_current_variables()
        self.push_screen(ExportModal(request, variables))

    def action_new_request(self) -> None:
        """Create a new request."""
        self._clear_request_ui()
        self._update_status_text("New request")

        try:
            response_display = self.query_one("#response-viewer", ResponseDisplay)
            response_display.clear()
        except NoMatches:
            pass

    def action_cancel(self) -> None:
        """Cancel current operation."""
        if self.is_loading:
            self.is_loading = False
            self._update_status_text("Request cancelled")
            self.notify("Request cancelled", severity="warning")

    def action_show_help(self) -> None:
        """Show help information."""
        help_text = """
Postlight - Keyboard Shortcuts

Ctrl+Enter  Send request
Ctrl+S      Save request
Ctrl+E      Export request
Ctrl+N      New request
Ctrl+Q      Quit
Escape      Cancel/Close
F1          This help

Navigation:
- Use Tab to move between fields
- Use arrow keys in trees and tables
"""
        self.notify(help_text, severity="information", timeout=10)

    def action_quit(self) -> None:
        """Quit the application."""
        self._save_data()
        self.exit()

    def _update_status_text(self, text: str) -> None:
        """Update the status bar text."""
        try:
            status_text = self.query_one("#status-text", Label)
            status_text.update(text)
            self._update_status_bar()
        except NoMatches:
            pass


# ---------------------------------------------------------------------------
# Entry Point
# ---------------------------------------------------------------------------

def main() -> None:
    """Run the Postlight application."""
    app = PostlightApp()
    app.run()


if __name__ == "__main__":
    main()
