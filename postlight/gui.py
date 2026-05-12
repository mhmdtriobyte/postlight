"""CustomTkinter GUI for Postlight HTTP client application.

This module provides a modern, Postman/Insomnia-like graphical user interface for
API testing, using customtkinter for a sleek dark-mode appearance.
"""

import json
import logging
import os
import sys
import threading
import tkinter as tk
from datetime import datetime
from pathlib import Path
from tkinter import messagebox
from typing import Any, Callable, Dict, List, Optional, Tuple

import customtkinter as ctk

from postlight.models import (
    Collection,
    Environment,
    Folder,
    Header,
    HistoryEntry,
    HTTP_METHODS,
    QueryParam,
    Request,
    RequestBody,
    Response,
)
from postlight.storage import (
    add_to_history,
    get_active_environment,
    get_storage_dir,
    load_collections,
    load_environments,
    load_history,
    save_collections,
    save_environments,
    set_active_environment,
)
from postlight.request_handler import execute_request
from postlight.exporter import (
    export_to_curl,
    export_to_javascript,
    export_to_nodejs,
    export_to_python,
)

# Configure module logger
logger = logging.getLogger(__name__)

# Application configuration
APP_TITLE = "Postlight"
APP_VERSION = "1.0.0"
DEFAULT_WIDTH = 1400
DEFAULT_HEIGHT = 800
MIN_WIDTH = 1000
MIN_HEIGHT = 600

# Configuration file for window settings
CONFIG_FILE = "gui_config.json"

# Modern dark color scheme (Postman/Insomnia inspired)
COLORS = {
    "bg_dark": "#1a1a2e",
    "bg_medium": "#16213e",
    "bg_light": "#252536",
    "bg_sidebar": "#0f0f1a",
    "bg_input": "#1e1e2e",
    "fg_primary": "#e0e0e0",
    "fg_secondary": "#8892b0",
    "fg_muted": "#5a6788",
    "accent": "#ff6b35",
    "accent_hover": "#ff8c5a",
    "accent_pressed": "#e55a25",
    "success": "#4caf50",
    "success_bg": "#1b3d1b",
    "warning": "#ff9800",
    "warning_bg": "#3d2e0f",
    "error": "#f44336",
    "error_bg": "#3d1b1b",
    "info": "#2196f3",
    "border": "#3d3d5c",
    "border_light": "#4a4a6a",
    "method_get": "#61affe",
    "method_post": "#49cc90",
    "method_put": "#fca130",
    "method_delete": "#f93e3e",
    "method_patch": "#50e3c2",
    "method_head": "#9012fe",
    "method_options": "#0d5aa7",
}

METHOD_COLORS = {
    "GET": COLORS["method_get"],
    "POST": COLORS["method_post"],
    "PUT": COLORS["method_put"],
    "DELETE": COLORS["method_delete"],
    "PATCH": COLORS["method_patch"],
    "HEAD": COLORS["method_head"],
    "OPTIONS": COLORS["method_options"],
}

# Font configuration
FONT_FAMILY = "Segoe UI"
FONT_MONO = "Consolas"


def load_gui_config() -> Dict[str, Any]:
    """Load GUI configuration from file."""
    config_path = get_storage_dir() / CONFIG_FILE
    try:
        if config_path.exists():
            with open(config_path, "r", encoding="utf-8") as f:
                return json.load(f)
    except Exception as e:
        logger.warning(f"Failed to load GUI config: {e}")
    return {}


def save_gui_config(config: Dict[str, Any]) -> None:
    """Save GUI configuration to file."""
    config_path = get_storage_dir() / CONFIG_FILE
    try:
        with open(config_path, "w", encoding="utf-8") as f:
            json.dump(config, f, indent=2)
    except Exception as e:
        logger.warning(f"Failed to save GUI config: {e}")


def get_icon_path() -> Optional[str]:
    """Get the path to the favicon.ico file."""
    possible_paths = [
        Path(__file__).parent.parent / "favicon.ico",
        Path(__file__).parent / "favicon.ico",
        Path.cwd() / "favicon.ico",
    ]
    for path in possible_paths:
        if path.exists():
            return str(path)
    return None


class KeyValueRow(ctk.CTkFrame):
    """A single row in the key-value table."""

    def __init__(
        self,
        parent: ctk.CTkFrame,
        key: str = "",
        value: str = "",
        enabled: bool = True,
        on_delete: Optional[Callable] = None,
        **kwargs
    ):
        super().__init__(parent, fg_color="transparent", **kwargs)
        self._on_delete = on_delete
        self._enabled = enabled

        self.grid_columnconfigure(1, weight=1)
        self.grid_columnconfigure(2, weight=1)

        # Enabled checkbox
        self.enabled_var = ctk.BooleanVar(value=enabled)
        self.enabled_cb = ctk.CTkCheckBox(
            self,
            text="",
            variable=self.enabled_var,
            width=24,
            checkbox_width=18,
            checkbox_height=18,
            corner_radius=4,
            fg_color=COLORS["accent"],
            hover_color=COLORS["accent_hover"],
            border_color=COLORS["border"],
        )
        self.enabled_cb.grid(row=0, column=0, padx=(0, 8), pady=4)

        # Key entry
        self.key_entry = ctk.CTkEntry(
            self,
            placeholder_text="Key",
            height=32,
            corner_radius=6,
            fg_color=COLORS["bg_input"],
            border_color=COLORS["border"],
            text_color=COLORS["fg_primary"],
            placeholder_text_color=COLORS["fg_muted"],
        )
        self.key_entry.grid(row=0, column=1, padx=4, pady=4, sticky="ew")
        self.key_entry.insert(0, key)

        # Value entry
        self.value_entry = ctk.CTkEntry(
            self,
            placeholder_text="Value",
            height=32,
            corner_radius=6,
            fg_color=COLORS["bg_input"],
            border_color=COLORS["border"],
            text_color=COLORS["fg_primary"],
            placeholder_text_color=COLORS["fg_muted"],
        )
        self.value_entry.grid(row=0, column=2, padx=4, pady=4, sticky="ew")
        self.value_entry.insert(0, value)

        # Delete button
        self.delete_btn = ctk.CTkButton(
            self,
            text="x",
            width=28,
            height=28,
            corner_radius=6,
            fg_color=COLORS["bg_light"],
            hover_color=COLORS["error"],
            text_color=COLORS["fg_secondary"],
            command=self._handle_delete,
        )
        self.delete_btn.grid(row=0, column=3, padx=(8, 0), pady=4)

    def _handle_delete(self) -> None:
        """Handle delete button click."""
        if self._on_delete:
            self._on_delete(self)

    def get_data(self) -> Dict[str, Any]:
        """Get the row data."""
        return {
            "key": self.key_entry.get(),
            "value": self.value_entry.get(),
            "enabled": self.enabled_var.get(),
        }

    def set_data(self, key: str, value: str, enabled: bool = True) -> None:
        """Set the row data."""
        self.key_entry.delete(0, "end")
        self.key_entry.insert(0, key)
        self.value_entry.delete(0, "end")
        self.value_entry.insert(0, value)
        self.enabled_var.set(enabled)


class KeyValueTable(ctk.CTkFrame):
    """A table widget for editing key-value pairs (headers, query params)."""

    def __init__(self, parent, **kwargs):
        super().__init__(parent, fg_color=COLORS["bg_light"], corner_radius=8, **kwargs)
        self._rows: List[KeyValueRow] = []
        self._setup_ui()

    def _setup_ui(self) -> None:
        """Set up the table UI."""
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)

        # Header bar with Add button
        header_frame = ctk.CTkFrame(self, fg_color="transparent")
        header_frame.grid(row=0, column=0, sticky="ew", padx=10, pady=(10, 5))
        header_frame.grid_columnconfigure(0, weight=1)

        # Column headers
        headers_inner = ctk.CTkFrame(header_frame, fg_color="transparent")
        headers_inner.grid(row=0, column=0, sticky="ew")
        headers_inner.grid_columnconfigure(1, weight=1)
        headers_inner.grid_columnconfigure(2, weight=1)

        ctk.CTkLabel(
            headers_inner,
            text="",
            width=24,
            text_color=COLORS["fg_secondary"],
            font=(FONT_FAMILY, 11),
        ).grid(row=0, column=0, padx=(0, 8))

        ctk.CTkLabel(
            headers_inner,
            text="Key",
            text_color=COLORS["fg_secondary"],
            font=(FONT_FAMILY, 11),
            anchor="w",
        ).grid(row=0, column=1, padx=4, sticky="w")

        ctk.CTkLabel(
            headers_inner,
            text="Value",
            text_color=COLORS["fg_secondary"],
            font=(FONT_FAMILY, 11),
            anchor="w",
        ).grid(row=0, column=2, padx=4, sticky="w")

        # Add button
        add_btn = ctk.CTkButton(
            header_frame,
            text="+ Add",
            width=70,
            height=28,
            corner_radius=6,
            fg_color=COLORS["accent"],
            hover_color=COLORS["accent_hover"],
            text_color="white",
            font=(FONT_FAMILY, 12, "bold"),
            command=self.add_row,
        )
        add_btn.grid(row=0, column=1, padx=0, sticky="e")

        # Scrollable frame for rows
        self.scroll_frame = ctk.CTkScrollableFrame(
            self,
            fg_color="transparent",
            scrollbar_button_color=COLORS["border"],
            scrollbar_button_hover_color=COLORS["border_light"],
        )
        self.scroll_frame.grid(row=1, column=0, sticky="nsew", padx=5, pady=(0, 10))
        self.scroll_frame.grid_columnconfigure(0, weight=1)

        # Add initial empty row
        self.add_row()

    def add_row(self, key: str = "", value: str = "", enabled: bool = True) -> KeyValueRow:
        """Add a new row to the table."""
        row = KeyValueRow(
            self.scroll_frame,
            key=key,
            value=value,
            enabled=enabled,
            on_delete=self._remove_row,
        )
        row.grid(row=len(self._rows), column=0, sticky="ew", pady=2)
        self._rows.append(row)
        return row

    def _remove_row(self, row: KeyValueRow) -> None:
        """Remove a row from the table."""
        if row in self._rows:
            self._rows.remove(row)
            row.destroy()
            # Re-grid remaining rows
            for i, r in enumerate(self._rows):
                r.grid(row=i, column=0, sticky="ew", pady=2)
            # Ensure at least one row exists
            if not self._rows:
                self.add_row()

    def get_items(self) -> List[Dict[str, Any]]:
        """Get all items from the table."""
        items = []
        for row in self._rows:
            data = row.get_data()
            if data["key"].strip():
                items.append(data)
        return items

    def set_items(self, items: List[Any]) -> None:
        """Set items in the table."""
        self.clear()
        for item in items:
            if hasattr(item, "key"):
                self.add_row(item.key, item.value, item.enabled)
        if not self._rows:
            self.add_row()

    def clear(self) -> None:
        """Clear all rows from the table."""
        for row in self._rows:
            row.destroy()
        self._rows.clear()


class CollectionItem(ctk.CTkFrame):
    """A single item in the collections sidebar (collection, folder, or request)."""

    def __init__(
        self,
        parent: ctk.CTkFrame,
        text: str,
        item_type: str,  # "collection", "folder", "request"
        item_id: str,
        collection_id: Optional[str] = None,
        method: Optional[str] = None,
        level: int = 0,
        on_click: Optional[Callable] = None,
        on_double_click: Optional[Callable] = None,
        on_right_click: Optional[Callable] = None,
        **kwargs
    ):
        super().__init__(parent, fg_color="transparent", **kwargs)
        self.item_type = item_type
        self.item_id = item_id
        self.collection_id = collection_id
        self.method = method
        self._on_click = on_click
        self._on_double_click = on_double_click
        self._on_right_click = on_right_click
        self._expanded = True
        self._selected = False

        self.grid_columnconfigure(1, weight=1)

        indent = level * 16

        # Container frame for hover effect
        self.container = ctk.CTkFrame(
            self,
            fg_color="transparent",
            corner_radius=6,
        )
        self.container.grid(row=0, column=0, sticky="ew", padx=(indent, 0))
        self.container.grid_columnconfigure(1, weight=1)

        # Icon/expand button for collections and folders
        if item_type in ("collection", "folder"):
            self.expand_btn = ctk.CTkButton(
                self.container,
                text="v" if self._expanded else ">",
                width=20,
                height=20,
                corner_radius=4,
                fg_color="transparent",
                hover_color=COLORS["bg_light"],
                text_color=COLORS["fg_secondary"],
                font=(FONT_MONO, 10),
                command=self._toggle_expand,
            )
            self.expand_btn.grid(row=0, column=0, padx=(4, 0), pady=4)
        else:
            # Method badge for requests
            method_color = METHOD_COLORS.get(method, COLORS["fg_secondary"])
            method_text = method[:3] if method else "???"
            self.method_label = ctk.CTkLabel(
                self.container,
                text=method_text,
                width=36,
                height=18,
                corner_radius=4,
                fg_color=method_color,
                text_color="white",
                font=(FONT_MONO, 9, "bold"),
            )
            self.method_label.grid(row=0, column=0, padx=(8, 4), pady=4)

        # Name label
        icon = ""
        if item_type == "collection":
            icon = "[C] "
        elif item_type == "folder":
            icon = "[F] "

        self.name_label = ctk.CTkLabel(
            self.container,
            text=f"{icon}{text}",
            text_color=COLORS["fg_primary"],
            font=(FONT_FAMILY, 11),
            anchor="w",
        )
        self.name_label.grid(row=0, column=1, padx=4, pady=4, sticky="ew")

        # Bind click events
        self._bind_events(self.container)
        self._bind_events(self.name_label)

        # Children container (for collections and folders)
        self.children_frame = ctk.CTkFrame(self, fg_color="transparent")
        if item_type in ("collection", "folder"):
            self.children_frame.grid(row=1, column=0, sticky="ew")
        self.children_frame.grid_columnconfigure(0, weight=1)

    def _bind_events(self, widget: ctk.CTkBaseClass) -> None:
        """Bind click events to a widget."""
        widget.bind("<Button-1>", self._handle_click)
        widget.bind("<Double-Button-1>", self._handle_double_click)
        widget.bind("<Button-3>", self._handle_right_click)
        widget.bind("<Enter>", self._on_enter)
        widget.bind("<Leave>", self._on_leave)

    def _on_enter(self, event=None) -> None:
        """Handle mouse enter."""
        if not self._selected:
            self.container.configure(fg_color=COLORS["bg_light"])

    def _on_leave(self, event=None) -> None:
        """Handle mouse leave."""
        if not self._selected:
            self.container.configure(fg_color="transparent")

    def set_selected(self, selected: bool) -> None:
        """Set selection state."""
        self._selected = selected
        if selected:
            self.container.configure(fg_color=COLORS["accent"])
            self.name_label.configure(text_color="white")
        else:
            self.container.configure(fg_color="transparent")
            self.name_label.configure(text_color=COLORS["fg_primary"])

    def _toggle_expand(self) -> None:
        """Toggle expanded state."""
        self._expanded = not self._expanded
        if hasattr(self, "expand_btn"):
            self.expand_btn.configure(text="v" if self._expanded else ">")
        if self._expanded:
            self.children_frame.grid(row=1, column=0, sticky="ew")
        else:
            self.children_frame.grid_remove()

    def _handle_click(self, event=None) -> None:
        """Handle single click."""
        if self._on_click:
            self._on_click(self)

    def _handle_double_click(self, event=None) -> None:
        """Handle double click."""
        if self._on_double_click:
            self._on_double_click(self)

    def _handle_right_click(self, event=None) -> None:
        """Handle right click."""
        if self._on_right_click:
            self._on_right_click(self, event)


class CollectionsSidebar(ctk.CTkFrame):
    """Sidebar for displaying and managing collections."""

    def __init__(
        self,
        parent,
        on_request_select: Optional[Callable] = None,
        on_request_load: Optional[Callable] = None,
        **kwargs
    ):
        super().__init__(parent, fg_color=COLORS["bg_sidebar"], corner_radius=0, **kwargs)
        self._collections: List[Collection] = []
        self._items: Dict[str, CollectionItem] = {}
        self._selected_item: Optional[CollectionItem] = None
        self._on_request_select = on_request_select
        self._on_request_load = on_request_load
        self._context_menu: Optional[tk.Menu] = None

        self._setup_ui()

    def _setup_ui(self) -> None:
        """Set up the sidebar UI."""
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)

        # Header
        header_frame = ctk.CTkFrame(self, fg_color="transparent")
        header_frame.grid(row=0, column=0, sticky="ew", padx=10, pady=10)
        header_frame.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            header_frame,
            text="Collections",
            text_color=COLORS["fg_primary"],
            font=(FONT_FAMILY, 14, "bold"),
        ).grid(row=0, column=0, sticky="w")

        # Buttons
        btn_frame = ctk.CTkFrame(header_frame, fg_color="transparent")
        btn_frame.grid(row=0, column=1, sticky="e")

        self.add_collection_btn = ctk.CTkButton(
            btn_frame,
            text="+",
            width=28,
            height=28,
            corner_radius=6,
            fg_color=COLORS["accent"],
            hover_color=COLORS["accent_hover"],
            text_color="white",
            font=(FONT_FAMILY, 14, "bold"),
        )
        self.add_collection_btn.pack(side="left", padx=2)

        self.add_folder_btn = ctk.CTkButton(
            btn_frame,
            text="F+",
            width=28,
            height=28,
            corner_radius=6,
            fg_color=COLORS["bg_light"],
            hover_color=COLORS["border"],
            text_color=COLORS["fg_primary"],
            font=(FONT_FAMILY, 10, "bold"),
        )
        self.add_folder_btn.pack(side="left", padx=2)

        # Scrollable container for collections
        self.scroll_frame = ctk.CTkScrollableFrame(
            self,
            fg_color="transparent",
            scrollbar_button_color=COLORS["border"],
            scrollbar_button_hover_color=COLORS["border_light"],
        )
        self.scroll_frame.grid(row=1, column=0, sticky="nsew", padx=5, pady=(0, 10))
        self.scroll_frame.grid_columnconfigure(0, weight=1)

    def set_collections(self, collections: List[Collection]) -> None:
        """Set the collections to display."""
        self._collections = collections
        self._refresh_tree()

    def _refresh_tree(self) -> None:
        """Refresh the collections tree."""
        # Clear existing items
        for item in self._items.values():
            item.destroy()
        self._items.clear()

        # Build tree
        for collection in self._collections:
            coll_item = CollectionItem(
                self.scroll_frame,
                text=collection.name,
                item_type="collection",
                item_id=collection.id,
                level=0,
                on_click=self._on_item_click,
                on_double_click=self._on_item_double_click,
                on_right_click=self._on_item_right_click,
            )
            coll_item.grid(sticky="ew", pady=1)
            self._items[f"collection_{collection.id}"] = coll_item

            # Track folder items for parenting
            folder_items: Dict[str, CollectionItem] = {}

            # Add folders
            for folder in collection.folders:
                parent_widget = coll_item.children_frame
                level = 1
                if folder.parent_id and f"folder_{folder.parent_id}" in folder_items:
                    parent_widget = folder_items[f"folder_{folder.parent_id}"].children_frame
                    level = 2

                folder_item = CollectionItem(
                    parent_widget,
                    text=folder.name,
                    item_type="folder",
                    item_id=folder.id,
                    collection_id=collection.id,
                    level=level,
                    on_click=self._on_item_click,
                    on_double_click=self._on_item_double_click,
                    on_right_click=self._on_item_right_click,
                )
                folder_item.grid(sticky="ew", pady=1)
                folder_items[f"folder_{folder.id}"] = folder_item
                self._items[f"folder_{folder.id}"] = folder_item

            # Add requests
            for request in collection.requests:
                parent_widget = coll_item.children_frame
                level = 1
                if request.folder_id and f"folder_{request.folder_id}" in folder_items:
                    parent_widget = folder_items[f"folder_{request.folder_id}"].children_frame
                    level = 2

                req_item = CollectionItem(
                    parent_widget,
                    text=request.name,
                    item_type="request",
                    item_id=request.id,
                    collection_id=collection.id,
                    method=request.method,
                    level=level,
                    on_click=self._on_item_click,
                    on_double_click=self._on_item_double_click,
                    on_right_click=self._on_item_right_click,
                )
                req_item.grid(sticky="ew", pady=1)
                self._items[f"request_{request.id}"] = req_item

    def _on_item_click(self, item: CollectionItem) -> None:
        """Handle item click."""
        # Deselect previous
        if self._selected_item:
            self._selected_item.set_selected(False)

        # Select new
        item.set_selected(True)
        self._selected_item = item

        if self._on_request_select:
            self._on_request_select(item)

    def _on_item_double_click(self, item: CollectionItem) -> None:
        """Handle item double click."""
        if item.item_type == "request" and self._on_request_load:
            self._on_request_load(item)

    def _on_item_right_click(self, item: CollectionItem, event) -> None:
        """Handle item right click."""
        # Store for later access
        self._right_click_item = item

        # Create context menu
        if self._context_menu:
            self._context_menu.destroy()

        self._context_menu = tk.Menu(self, tearoff=0)

        if item.item_type == "request":
            self._context_menu.add_command(label="Load", command=self._context_load)
            self._context_menu.add_command(label="Delete", command=self._context_delete)
        elif item.item_type == "collection":
            self._context_menu.add_command(label="New Request", command=self._context_new_request)
            self._context_menu.add_command(label="Delete Collection", command=self._context_delete)
        elif item.item_type == "folder":
            self._context_menu.add_command(label="Delete Folder", command=self._context_delete)

        self._context_menu.tk_popup(event.x_root, event.y_root)

    def _context_load(self) -> None:
        """Context menu: Load request."""
        if hasattr(self, "_right_click_item") and self._on_request_load:
            self._on_request_load(self._right_click_item)

    def _context_new_request(self) -> None:
        """Context menu: New request in collection."""
        pass  # Will be connected to main app

    def _context_delete(self) -> None:
        """Context menu: Delete item."""
        pass  # Will be connected to main app

    def get_selected_collection_id(self) -> Optional[str]:
        """Get the currently selected collection ID."""
        if self._selected_item:
            if self._selected_item.item_type == "collection":
                return self._selected_item.item_id
            return self._selected_item.collection_id
        return None


class ResponsePanel(ctk.CTkFrame):
    """Panel for displaying HTTP response."""

    def __init__(self, parent, **kwargs):
        super().__init__(parent, fg_color=COLORS["bg_medium"], corner_radius=8, **kwargs)
        self._current_response: Optional[Response] = None
        self._setup_ui()

    def _setup_ui(self) -> None:
        """Set up the response panel UI."""
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)

        # Status bar
        status_frame = ctk.CTkFrame(self, fg_color="transparent")
        status_frame.grid(row=0, column=0, sticky="ew", padx=15, pady=(15, 10))

        ctk.CTkLabel(
            status_frame,
            text="Response",
            text_color=COLORS["fg_primary"],
            font=(FONT_FAMILY, 14, "bold"),
        ).pack(side="left")

        self.status_label = ctk.CTkLabel(
            status_frame,
            text="",
            text_color=COLORS["fg_secondary"],
            font=(FONT_MONO, 12, "bold"),
        )
        self.status_label.pack(side="left", padx=20)

        self.time_label = ctk.CTkLabel(
            status_frame,
            text="",
            text_color=COLORS["fg_secondary"],
            font=(FONT_FAMILY, 11),
        )
        self.time_label.pack(side="left", padx=10)

        self.size_label = ctk.CTkLabel(
            status_frame,
            text="",
            text_color=COLORS["fg_secondary"],
            font=(FONT_FAMILY, 11),
        )
        self.size_label.pack(side="left", padx=10)

        # Copy button
        self.copy_btn = ctk.CTkButton(
            status_frame,
            text="Copy",
            width=60,
            height=28,
            corner_radius=6,
            fg_color=COLORS["bg_light"],
            hover_color=COLORS["border"],
            text_color=COLORS["fg_primary"],
            font=(FONT_FAMILY, 11),
            command=self._copy_response,
        )
        self.copy_btn.pack(side="right")

        # Tab view for response body/headers/info
        self.tabview = ctk.CTkTabview(
            self,
            fg_color=COLORS["bg_light"],
            segmented_button_fg_color=COLORS["bg_dark"],
            segmented_button_selected_color=COLORS["accent"],
            segmented_button_selected_hover_color=COLORS["accent_hover"],
            segmented_button_unselected_color=COLORS["bg_dark"],
            segmented_button_unselected_hover_color=COLORS["bg_light"],
            text_color=COLORS["fg_primary"],
            corner_radius=8,
        )
        self.tabview.grid(row=1, column=0, sticky="nsew", padx=10, pady=(0, 10))

        # Body tab
        self.tabview.add("Body")
        body_tab = self.tabview.tab("Body")
        body_tab.grid_columnconfigure(0, weight=1)
        body_tab.grid_rowconfigure(1, weight=1)

        # Options row
        options_frame = ctk.CTkFrame(body_tab, fg_color="transparent")
        options_frame.grid(row=0, column=0, sticky="ew", pady=(5, 5))

        self.wrap_var = ctk.BooleanVar(value=False)
        self.wrap_cb = ctk.CTkCheckBox(
            options_frame,
            text="Word Wrap",
            variable=self.wrap_var,
            command=self._toggle_wrap,
            checkbox_width=18,
            checkbox_height=18,
            corner_radius=4,
            fg_color=COLORS["accent"],
            hover_color=COLORS["accent_hover"],
            border_color=COLORS["border"],
            text_color=COLORS["fg_secondary"],
            font=(FONT_FAMILY, 11),
        )
        self.wrap_cb.pack(side="left", padx=5)

        self.pretty_var = ctk.BooleanVar(value=True)
        self.pretty_cb = ctk.CTkCheckBox(
            options_frame,
            text="Pretty Print",
            variable=self.pretty_var,
            command=self._refresh_body,
            checkbox_width=18,
            checkbox_height=18,
            corner_radius=4,
            fg_color=COLORS["accent"],
            hover_color=COLORS["accent_hover"],
            border_color=COLORS["border"],
            text_color=COLORS["fg_secondary"],
            font=(FONT_FAMILY, 11),
        )
        self.pretty_cb.pack(side="left", padx=10)

        self.body_text = ctk.CTkTextbox(
            body_tab,
            fg_color=COLORS["bg_dark"],
            text_color=COLORS["fg_primary"],
            font=(FONT_MONO, 11),
            corner_radius=6,
            wrap="none",
        )
        self.body_text.grid(row=1, column=0, sticky="nsew", padx=5, pady=5)

        # Headers tab
        self.tabview.add("Headers")
        headers_tab = self.tabview.tab("Headers")
        headers_tab.grid_columnconfigure(0, weight=1)
        headers_tab.grid_rowconfigure(0, weight=1)

        self.headers_text = ctk.CTkTextbox(
            headers_tab,
            fg_color=COLORS["bg_dark"],
            text_color=COLORS["fg_primary"],
            font=(FONT_MONO, 11),
            corner_radius=6,
        )
        self.headers_text.grid(row=0, column=0, sticky="nsew", padx=5, pady=5)

        # Info tab
        self.tabview.add("Info")
        info_tab = self.tabview.tab("Info")
        info_tab.grid_columnconfigure(0, weight=1)
        info_tab.grid_rowconfigure(0, weight=1)

        self.info_text = ctk.CTkTextbox(
            info_tab,
            fg_color=COLORS["bg_dark"],
            text_color=COLORS["fg_primary"],
            font=(FONT_MONO, 11),
            corner_radius=6,
        )
        self.info_text.grid(row=0, column=0, sticky="nsew", padx=5, pady=5)

    def set_response(self, response: Response) -> None:
        """Set the response to display."""
        self._current_response = response

        # Update status
        if response.status_code == 0:
            self.status_label.configure(text="Error", text_color=COLORS["error"])
        else:
            color = self._get_status_color(response.status_code)
            self.status_label.configure(
                text=f"{response.status_code} {response.status_text}",
                text_color=color,
            )

        self.time_label.configure(text=f"{response.elapsed_ms:.0f} ms")
        self.size_label.configure(text=self._format_size(response.size_bytes))

        # Update body
        self._refresh_body()

        # Update headers
        if response.headers:
            headers_text = "\n".join(f"{k}: {v}" for k, v in response.headers.items())
            self._set_textbox(self.headers_text, headers_text)
        else:
            self._set_textbox(self.headers_text, "No headers")

        # Update info
        info_lines = [
            f"Status Code: {response.status_code}",
            f"Status Text: {response.status_text}",
            f"Response Time: {response.elapsed_ms:.2f} ms",
            f"Response Size: {self._format_size(response.size_bytes)}",
            f"Timestamp: {response.timestamp}",
        ]
        self._set_textbox(self.info_text, "\n".join(info_lines))

    def clear(self) -> None:
        """Clear the response display."""
        self._current_response = None
        self.status_label.configure(text="", text_color=COLORS["fg_secondary"])
        self.time_label.configure(text="")
        self.size_label.configure(text="")
        self._set_textbox(self.body_text, "")
        self._set_textbox(self.headers_text, "")
        self._set_textbox(self.info_text, "")

    def _refresh_body(self) -> None:
        """Refresh the response body display."""
        if not self._current_response:
            return

        body = self._current_response.body

        if self.pretty_var.get() and body:
            try:
                parsed = json.loads(body)
                body = json.dumps(parsed, indent=2)
            except json.JSONDecodeError:
                pass

        self._set_textbox(self.body_text, body if body else "(empty response)")

    def _toggle_wrap(self) -> None:
        """Toggle word wrap on response body."""
        wrap = "word" if self.wrap_var.get() else "none"
        self.body_text.configure(wrap=wrap)

    def _set_textbox(self, textbox: ctk.CTkTextbox, content: str) -> None:
        """Set content in a textbox."""
        textbox.configure(state="normal")
        textbox.delete("1.0", "end")
        textbox.insert("1.0", content)
        textbox.configure(state="disabled")

    def _copy_response(self) -> None:
        """Copy response body to clipboard."""
        if self._current_response:
            self.clipboard_clear()
            self.clipboard_append(self._current_response.body)
            messagebox.showinfo("Copied", "Response body copied to clipboard!")

    def _get_status_color(self, status_code: int) -> str:
        """Get color for status code."""
        if 200 <= status_code < 300:
            return COLORS["success"]
        elif 300 <= status_code < 400:
            return COLORS["warning"]
        else:
            return COLORS["error"]

    def _format_size(self, size_bytes: int) -> str:
        """Format size in bytes to human readable string."""
        if size_bytes < 1024:
            return f"{size_bytes} B"
        elif size_bytes < 1024 * 1024:
            return f"{size_bytes / 1024:.1f} KB"
        else:
            return f"{size_bytes / (1024 * 1024):.1f} MB"


class SaveRequestDialog(ctk.CTkToplevel):
    """Dialog for saving a request."""

    def __init__(
        self,
        parent: ctk.CTkFrame,
        collections: List[Collection],
        current_collection_id: Optional[str] = None,
        default_name: str = "",
    ):
        super().__init__(parent)
        self.collections = collections
        self.current_collection_id = current_collection_id
        self.default_name = default_name
        self.result_name: Optional[str] = None
        self.result_collection_id: Optional[str] = None

        self.title("Save Request")
        self.geometry("400x220")
        self.resizable(False, False)
        self.transient(parent)
        self.grab_set()

        # Center on parent
        self.update_idletasks()

        self._setup_ui()

    def _setup_ui(self) -> None:
        """Set up dialog UI."""
        self.configure(fg_color=COLORS["bg_medium"])

        main_frame = ctk.CTkFrame(self, fg_color="transparent")
        main_frame.pack(fill="both", expand=True, padx=20, pady=20)

        # Request name
        ctk.CTkLabel(
            main_frame,
            text="Request Name:",
            text_color=COLORS["fg_primary"],
            font=(FONT_FAMILY, 12),
            anchor="w",
        ).pack(fill="x", pady=(0, 5))

        self.name_entry = ctk.CTkEntry(
            main_frame,
            height=36,
            corner_radius=6,
            fg_color=COLORS["bg_input"],
            border_color=COLORS["border"],
            text_color=COLORS["fg_primary"],
        )
        self.name_entry.pack(fill="x", pady=(0, 15))
        self.name_entry.insert(0, self.default_name)

        # Collection selector
        ctk.CTkLabel(
            main_frame,
            text="Collection:",
            text_color=COLORS["fg_primary"],
            font=(FONT_FAMILY, 12),
            anchor="w",
        ).pack(fill="x", pady=(0, 5))

        collection_names = [c.name for c in self.collections] if self.collections else ["Default Collection"]
        default_idx = 0
        if self.current_collection_id:
            for i, c in enumerate(self.collections):
                if c.id == self.current_collection_id:
                    default_idx = i
                    break

        self.collection_var = ctk.StringVar(value=collection_names[default_idx] if collection_names else "")
        self.collection_combo = ctk.CTkComboBox(
            main_frame,
            values=collection_names,
            variable=self.collection_var,
            height=36,
            corner_radius=6,
            fg_color=COLORS["bg_input"],
            border_color=COLORS["border"],
            button_color=COLORS["accent"],
            button_hover_color=COLORS["accent_hover"],
            dropdown_fg_color=COLORS["bg_dark"],
            dropdown_hover_color=COLORS["bg_light"],
            text_color=COLORS["fg_primary"],
        )
        self.collection_combo.pack(fill="x", pady=(0, 20))

        # Buttons
        btn_frame = ctk.CTkFrame(main_frame, fg_color="transparent")
        btn_frame.pack(fill="x")

        ctk.CTkButton(
            btn_frame,
            text="Cancel",
            width=100,
            height=36,
            corner_radius=6,
            fg_color=COLORS["bg_light"],
            hover_color=COLORS["border"],
            text_color=COLORS["fg_primary"],
            command=self.destroy,
        ).pack(side="right", padx=(10, 0))

        ctk.CTkButton(
            btn_frame,
            text="Save",
            width=100,
            height=36,
            corner_radius=6,
            fg_color=COLORS["accent"],
            hover_color=COLORS["accent_hover"],
            text_color="white",
            font=(FONT_FAMILY, 12, "bold"),
            command=self._save,
        ).pack(side="right")

    def _save(self) -> None:
        """Handle save button."""
        self.result_name = self.name_entry.get().strip()
        if not self.result_name:
            messagebox.showwarning("Warning", "Please enter a request name")
            return

        selected_name = self.collection_var.get()
        for i, c in enumerate(self.collections):
            if c.name == selected_name:
                self.result_collection_id = c.id
                break

        self.destroy()


class ExportDialog(ctk.CTkToplevel):
    """Dialog for exporting a request to code."""

    def __init__(
        self,
        parent: ctk.CTkFrame,
        request: Request,
        variables: Dict[str, str],
    ):
        super().__init__(parent)
        self.request = request
        self.variables = variables

        self.title("Export Request")
        self.geometry("750x550")
        self.transient(parent)
        self.grab_set()

        self.export_formats = {
            "cURL": export_to_curl,
            "Python (requests)": export_to_python,
            "JavaScript (fetch)": export_to_javascript,
            "Node.js (axios)": export_to_nodejs,
        }

        self._setup_ui()
        self._update_preview()

    def _setup_ui(self) -> None:
        """Set up dialog UI."""
        self.configure(fg_color=COLORS["bg_medium"])

        main_frame = ctk.CTkFrame(self, fg_color="transparent")
        main_frame.pack(fill="both", expand=True, padx=20, pady=20)
        main_frame.grid_columnconfigure(0, weight=1)
        main_frame.grid_rowconfigure(1, weight=1)

        # Format selector
        format_frame = ctk.CTkFrame(main_frame, fg_color="transparent")
        format_frame.grid(row=0, column=0, sticky="ew", pady=(0, 15))

        ctk.CTkLabel(
            format_frame,
            text="Format:",
            text_color=COLORS["fg_primary"],
            font=(FONT_FAMILY, 12),
        ).pack(side="left", padx=(0, 10))

        self.format_var = ctk.StringVar(value="cURL")
        self.format_combo = ctk.CTkComboBox(
            format_frame,
            values=list(self.export_formats.keys()),
            variable=self.format_var,
            width=200,
            height=32,
            corner_radius=6,
            fg_color=COLORS["bg_input"],
            border_color=COLORS["border"],
            button_color=COLORS["accent"],
            button_hover_color=COLORS["accent_hover"],
            dropdown_fg_color=COLORS["bg_dark"],
            dropdown_hover_color=COLORS["bg_light"],
            text_color=COLORS["fg_primary"],
            command=lambda _: self._update_preview(),
        )
        self.format_combo.pack(side="left")

        # Preview
        preview_frame = ctk.CTkFrame(main_frame, fg_color=COLORS["bg_light"], corner_radius=8)
        preview_frame.grid(row=1, column=0, sticky="nsew", pady=(0, 15))
        preview_frame.grid_columnconfigure(0, weight=1)
        preview_frame.grid_rowconfigure(1, weight=1)

        ctk.CTkLabel(
            preview_frame,
            text="Code Preview:",
            text_color=COLORS["fg_secondary"],
            font=(FONT_FAMILY, 11),
            anchor="w",
        ).grid(row=0, column=0, sticky="w", padx=10, pady=(10, 5))

        self.preview_text = ctk.CTkTextbox(
            preview_frame,
            fg_color=COLORS["bg_dark"],
            text_color=COLORS["fg_primary"],
            font=(FONT_MONO, 11),
            corner_radius=6,
        )
        self.preview_text.grid(row=1, column=0, sticky="nsew", padx=10, pady=(0, 10))

        # Buttons
        btn_frame = ctk.CTkFrame(main_frame, fg_color="transparent")
        btn_frame.grid(row=2, column=0, sticky="ew")

        ctk.CTkButton(
            btn_frame,
            text="Copy to Clipboard",
            width=140,
            height=36,
            corner_radius=6,
            fg_color=COLORS["accent"],
            hover_color=COLORS["accent_hover"],
            text_color="white",
            font=(FONT_FAMILY, 12, "bold"),
            command=self._copy,
        ).pack(side="left")

        ctk.CTkButton(
            btn_frame,
            text="Close",
            width=100,
            height=36,
            corner_radius=6,
            fg_color=COLORS["bg_light"],
            hover_color=COLORS["border"],
            text_color=COLORS["fg_primary"],
            command=self.destroy,
        ).pack(side="right")

    def _update_preview(self) -> None:
        """Update the code preview."""
        format_name = self.format_var.get()
        if format_name in self.export_formats:
            code = self.export_formats[format_name](self.request, self.variables)
            self.preview_text.configure(state="normal")
            self.preview_text.delete("1.0", "end")
            self.preview_text.insert("1.0", code)
            self.preview_text.configure(state="disabled")

    def _copy(self) -> None:
        """Copy code to clipboard."""
        code = self.preview_text.get("1.0", "end").strip()
        self.clipboard_clear()
        self.clipboard_append(code)
        messagebox.showinfo("Copied", "Code copied to clipboard!", parent=self)


class EnvironmentDialog(ctk.CTkToplevel):
    """Dialog for editing environment variables."""

    def __init__(
        self,
        parent: ctk.CTkFrame,
        environment: Optional[Environment] = None,
    ):
        super().__init__(parent)
        self.environment = environment or Environment(name="New Environment")
        self.is_new = environment is None
        self.result_environment: Optional[Environment] = None

        title = "New Environment" if self.is_new else f"Edit: {self.environment.name}"
        self.title(title)
        self.geometry("500x450")
        self.transient(parent)
        self.grab_set()

        self._setup_ui()

    def _setup_ui(self) -> None:
        """Set up dialog UI."""
        self.configure(fg_color=COLORS["bg_medium"])

        main_frame = ctk.CTkFrame(self, fg_color="transparent")
        main_frame.pack(fill="both", expand=True, padx=20, pady=20)
        main_frame.grid_columnconfigure(0, weight=1)
        main_frame.grid_rowconfigure(2, weight=1)

        # Environment name
        ctk.CTkLabel(
            main_frame,
            text="Environment Name:",
            text_color=COLORS["fg_primary"],
            font=(FONT_FAMILY, 12),
            anchor="w",
        ).grid(row=0, column=0, sticky="w", pady=(0, 5))

        self.name_entry = ctk.CTkEntry(
            main_frame,
            height=36,
            corner_radius=6,
            fg_color=COLORS["bg_input"],
            border_color=COLORS["border"],
            text_color=COLORS["fg_primary"],
        )
        self.name_entry.grid(row=1, column=0, sticky="ew", pady=(0, 15))
        self.name_entry.insert(0, self.environment.name)

        # Variables
        ctk.CTkLabel(
            main_frame,
            text="Variables (one per line, KEY=VALUE):",
            text_color=COLORS["fg_primary"],
            font=(FONT_FAMILY, 12),
            anchor="w",
        ).grid(row=2, column=0, sticky="nw", pady=(0, 5))

        self.variables_text = ctk.CTkTextbox(
            main_frame,
            fg_color=COLORS["bg_dark"],
            text_color=COLORS["fg_primary"],
            font=(FONT_MONO, 11),
            corner_radius=6,
        )
        self.variables_text.grid(row=3, column=0, sticky="nsew", pady=(0, 15))

        # Populate variables
        lines = [f"{k}={v}" for k, v in self.environment.variables.items()]
        self.variables_text.insert("1.0", "\n".join(lines))

        # Buttons
        btn_frame = ctk.CTkFrame(main_frame, fg_color="transparent")
        btn_frame.grid(row=4, column=0, sticky="ew")

        ctk.CTkButton(
            btn_frame,
            text="Cancel",
            width=100,
            height=36,
            corner_radius=6,
            fg_color=COLORS["bg_light"],
            hover_color=COLORS["border"],
            text_color=COLORS["fg_primary"],
            command=self.destroy,
        ).pack(side="right", padx=(10, 0))

        ctk.CTkButton(
            btn_frame,
            text="Save",
            width=100,
            height=36,
            corner_radius=6,
            fg_color=COLORS["accent"],
            hover_color=COLORS["accent_hover"],
            text_color="white",
            font=(FONT_FAMILY, 12, "bold"),
            command=self._save,
        ).pack(side="right")

    def _save(self) -> None:
        """Handle save button."""
        name = self.name_entry.get().strip()
        if not name:
            messagebox.showwarning("Warning", "Please enter an environment name")
            return

        # Parse variables
        variables = {}
        text = self.variables_text.get("1.0", "end")
        for line in text.strip().split("\n"):
            line = line.strip()
            if "=" in line:
                key, value = line.split("=", 1)
                key = key.strip()
                if key:
                    variables[key] = value

        self.environment.name = name
        self.environment.variables = variables
        self.result_environment = self.environment
        self.destroy()


class PostlightApp:
    """Main Postlight GUI application with modern customtkinter interface."""

    def __init__(self):
        # Configure customtkinter
        ctk.set_appearance_mode("dark")
        ctk.set_default_color_theme("dark-blue")

        self.root = ctk.CTk()
        self.root.title(f"{APP_TITLE} - API Testing")
        # Don't withdraw - show immediately
        # self.root.withdraw()

        # Resize throttling to prevent lag during window scaling
        self._resize_after_id: Optional[str] = None
        self._is_resizing: bool = False

        # Set window icon
        icon_path = get_icon_path()
        if icon_path:
            try:
                self.root.iconbitmap(icon_path)
            except Exception as e:
                logger.warning(f"Failed to set window icon: {e}")

        # Application state
        self.collections: List[Collection] = []
        self.environments: List[Environment] = []
        self.history: List[HistoryEntry] = []
        self.active_environment: Optional[Environment] = None
        self.current_request: Request = Request()
        self.current_collection_id: Optional[str] = None
        self.current_response: Optional[Response] = None
        self.is_loading: bool = False

        # Load GUI config
        self.gui_config = load_gui_config()

        # Set up UI
        self._setup_window()
        self._setup_ui()
        self._setup_bindings()

        # Load data
        self._load_data()
        self._update_collections_sidebar()
        self._update_environment_selector()

        # Show window (already visible since we don't withdraw)
        # self.root.deiconify()

    def _setup_window(self) -> None:
        """Configure main window."""
        width = self.gui_config.get("width", DEFAULT_WIDTH)
        height = self.gui_config.get("height", DEFAULT_HEIGHT)
        x = self.gui_config.get("x")
        y = self.gui_config.get("y")

        if x is not None and y is not None:
            self.root.geometry(f"{width}x{height}+{x}+{y}")
        else:
            self.root.geometry(f"{width}x{height}")

        self.root.minsize(MIN_WIDTH, MIN_HEIGHT)
        self.root.configure(fg_color=COLORS["bg_dark"])
        self.root.protocol("WM_DELETE_WINDOW", self._on_close)

        # Bind resize event with throttling to prevent lag
        self.root.bind("<Configure>", self._on_window_configure)

    def _on_window_configure(self, event) -> None:
        """Handle window configure events with throttling to prevent resize lag."""
        # Only process events from the root window, not child widgets
        if event.widget != self.root:
            return

        # Cancel any pending resize completion callback
        if self._resize_after_id is not None:
            self.root.after_cancel(self._resize_after_id)

        # If not already in resizing mode, enter it and pause heavy updates
        if not self._is_resizing:
            self._is_resizing = True
            self._set_resize_mode(True)

        # Schedule resize completion after user stops resizing (50ms delay)
        self._resize_after_id = self.root.after(50, self._on_resize_complete)

    def _on_resize_complete(self) -> None:
        """Called when resize operation completes (user stopped dragging)."""
        self._resize_after_id = None
        self._is_resizing = False
        self._set_resize_mode(False)

    def _set_resize_mode(self, resizing: bool) -> None:
        """Enable or disable resize optimization mode.

        During resize, we reduce rendering overhead by:
        1. Disabling CTkScrollableFrame internal canvas bindings temporarily
        2. Preventing scroll region recalculation until resize ends
        3. Pausing textbox updates (they are expensive during resize)
        """
        try:
            # Collect all scrollable frames
            scrollable_frames = []
            if hasattr(self, 'sidebar') and hasattr(self.sidebar, 'scroll_frame'):
                scrollable_frames.append(self.sidebar.scroll_frame)
            if hasattr(self, 'headers_table') and hasattr(self.headers_table, 'scroll_frame'):
                scrollable_frames.append(self.headers_table.scroll_frame)
            if hasattr(self, 'params_table') and hasattr(self.params_table, 'scroll_frame'):
                scrollable_frames.append(self.params_table.scroll_frame)

            for frame in scrollable_frames:
                if hasattr(frame, '_parent_canvas'):
                    canvas = frame._parent_canvas
                    if resizing:
                        # Store the current scrollregion and unbind configure events
                        if not hasattr(frame, '_resize_orig_scrollregion'):
                            frame._resize_orig_scrollregion = canvas.cget('scrollregion')
                        # Temporarily unbind the internal frame configure that causes recalc
                        if hasattr(frame, '_parent_frame'):
                            frame._parent_frame.unbind("<Configure>")
                    else:
                        # Rebind and update scrollregion after resize
                        if hasattr(frame, '_parent_frame'):
                            # Rebind the configure event for proper scrollbar updates
                            frame._parent_frame.bind("<Configure>", lambda e, c=canvas: c.configure(
                                scrollregion=c.bbox("all") if c.bbox("all") else (0, 0, 1, 1)
                            ))
                        # Force scroll region update
                        canvas.configure(scrollregion=canvas.bbox("all") if canvas.bbox("all") else (0, 0, 1, 1))
                        if hasattr(frame, '_resize_orig_scrollregion'):
                            delattr(frame, '_resize_orig_scrollregion')

            # Also optimize CTkTextbox widgets - they redraw text on every resize
            textboxes = []
            if hasattr(self, 'response_panel'):
                if hasattr(self.response_panel, 'body_text'):
                    textboxes.append(self.response_panel.body_text)
                if hasattr(self.response_panel, 'headers_text'):
                    textboxes.append(self.response_panel.headers_text)
                if hasattr(self.response_panel, 'info_text'):
                    textboxes.append(self.response_panel.info_text)
            if hasattr(self, 'body_text'):
                textboxes.append(self.body_text)

            for textbox in textboxes:
                if hasattr(textbox, '_textbox'):
                    inner_text = textbox._textbox
                    if resizing:
                        # Disable auto-sync of scrollbars during resize
                        inner_text.configure(autoseparators=False)
                    else:
                        inner_text.configure(autoseparators=True)
        except Exception:
            # Ignore errors if widgets aren't fully initialized yet
            pass

    def _setup_ui(self) -> None:
        """Set up the main UI layout."""
        self.root.grid_columnconfigure(1, weight=1)
        self.root.grid_rowconfigure(1, weight=1)

        # Top bar
        self._setup_top_bar()

        # Sidebar
        self.sidebar = CollectionsSidebar(
            self.root,
            on_request_select=self._on_collection_item_select,
            on_request_load=self._on_collection_item_load,
        )
        self.sidebar.grid(row=1, column=0, sticky="nsew", rowspan=2)
        self.sidebar.add_collection_btn.configure(command=self._new_collection)
        self.sidebar.add_folder_btn.configure(command=self._new_folder)

        # Main content area
        content_frame = ctk.CTkFrame(self.root, fg_color="transparent")
        content_frame.grid(row=1, column=1, sticky="nsew", padx=10, pady=10)
        content_frame.grid_columnconfigure(0, weight=1)
        content_frame.grid_rowconfigure(0, weight=1)
        content_frame.grid_rowconfigure(1, weight=1)

        # Request section
        self._setup_request_section(content_frame)

        # Response section
        self.response_panel = ResponsePanel(content_frame)
        self.response_panel.grid(row=1, column=0, sticky="nsew", pady=(10, 0))

        # Status bar
        self._setup_status_bar()

    def _setup_top_bar(self) -> None:
        """Set up the top bar with method, URL, and send button."""
        top_frame = ctk.CTkFrame(self.root, fg_color=COLORS["bg_medium"], corner_radius=0, height=60)
        top_frame.grid(row=0, column=0, columnspan=2, sticky="ew")
        top_frame.grid_columnconfigure(2, weight=1)

        # Method dropdown
        self.method_var = ctk.StringVar(value="GET")
        self.method_combo = ctk.CTkComboBox(
            top_frame,
            values=HTTP_METHODS,
            variable=self.method_var,
            width=100,
            height=40,
            corner_radius=6,
            fg_color=COLORS["method_get"],
            border_color=COLORS["method_get"],
            button_color=COLORS["bg_light"],
            button_hover_color=COLORS["bg_light"],
            dropdown_fg_color=COLORS["bg_dark"],
            dropdown_hover_color=COLORS["bg_light"],
            text_color="white",
            font=(FONT_MONO, 12, "bold"),
            command=self._on_method_change,
        )
        self.method_combo.grid(row=0, column=0, padx=(15, 5), pady=10)

        # URL entry
        self.url_var = ctk.StringVar()
        self.url_entry = ctk.CTkEntry(
            top_frame,
            textvariable=self.url_var,
            height=40,
            corner_radius=6,
            fg_color=COLORS["bg_input"],
            border_color=COLORS["border"],
            text_color=COLORS["fg_primary"],
            placeholder_text="Enter request URL...",
            placeholder_text_color=COLORS["fg_muted"],
            font=(FONT_FAMILY, 12),
        )
        self.url_entry.grid(row=0, column=2, sticky="ew", padx=5, pady=10)

        # Send button
        self.send_btn = ctk.CTkButton(
            top_frame,
            text="Send",
            width=100,
            height=40,
            corner_radius=6,
            fg_color=COLORS["accent"],
            hover_color=COLORS["accent_hover"],
            text_color="white",
            font=(FONT_FAMILY, 14, "bold"),
            command=self._send_request,
        )
        self.send_btn.grid(row=0, column=3, padx=5, pady=10)

        # Environment selector
        env_frame = ctk.CTkFrame(top_frame, fg_color="transparent")
        env_frame.grid(row=0, column=4, padx=10, pady=10)

        ctk.CTkLabel(
            env_frame,
            text="Env:",
            text_color=COLORS["fg_secondary"],
            font=(FONT_FAMILY, 11),
        ).pack(side="left", padx=(0, 5))

        self.env_var = ctk.StringVar(value="No Environment")
        self.env_combo = ctk.CTkComboBox(
            env_frame,
            variable=self.env_var,
            width=150,
            height=32,
            corner_radius=6,
            fg_color=COLORS["bg_input"],
            border_color=COLORS["border"],
            button_color=COLORS["accent"],
            button_hover_color=COLORS["accent_hover"],
            dropdown_fg_color=COLORS["bg_dark"],
            dropdown_hover_color=COLORS["bg_light"],
            text_color=COLORS["fg_primary"],
            font=(FONT_FAMILY, 11),
            command=self._on_environment_change,
        )
        self.env_combo.pack(side="left")

        # Save button
        self.save_btn = ctk.CTkButton(
            top_frame,
            text="Save",
            width=70,
            height=32,
            corner_radius=6,
            fg_color=COLORS["bg_light"],
            hover_color=COLORS["border"],
            text_color=COLORS["fg_primary"],
            font=(FONT_FAMILY, 11),
            command=self._save_request,
        )
        self.save_btn.grid(row=0, column=5, padx=5, pady=10)

        # Export button
        self.export_btn = ctk.CTkButton(
            top_frame,
            text="Export",
            width=70,
            height=32,
            corner_radius=6,
            fg_color=COLORS["bg_light"],
            hover_color=COLORS["border"],
            text_color=COLORS["fg_primary"],
            font=(FONT_FAMILY, 11),
            command=self._export_request,
        )
        self.export_btn.grid(row=0, column=6, padx=(5, 15), pady=10)

    def _setup_request_section(self, parent: ctk.CTkFrame) -> None:
        """Set up the request editing section."""
        request_frame = ctk.CTkFrame(parent, fg_color=COLORS["bg_medium"], corner_radius=8)
        request_frame.grid(row=0, column=0, sticky="nsew")
        request_frame.grid_columnconfigure(0, weight=1)
        request_frame.grid_rowconfigure(0, weight=1)

        # Tab view for request tabs
        self.request_tabview = ctk.CTkTabview(
            request_frame,
            fg_color=COLORS["bg_light"],
            segmented_button_fg_color=COLORS["bg_dark"],
            segmented_button_selected_color=COLORS["accent"],
            segmented_button_selected_hover_color=COLORS["accent_hover"],
            segmented_button_unselected_color=COLORS["bg_dark"],
            segmented_button_unselected_hover_color=COLORS["bg_light"],
            text_color=COLORS["fg_primary"],
            corner_radius=8,
        )
        self.request_tabview.grid(row=0, column=0, sticky="nsew", padx=10, pady=10)

        # Headers tab
        self.request_tabview.add("Headers")
        headers_tab = self.request_tabview.tab("Headers")
        headers_tab.grid_columnconfigure(0, weight=1)
        headers_tab.grid_rowconfigure(0, weight=1)

        self.headers_table = KeyValueTable(headers_tab)
        self.headers_table.grid(row=0, column=0, sticky="nsew", padx=5, pady=5)

        # Params tab
        self.request_tabview.add("Params")
        params_tab = self.request_tabview.tab("Params")
        params_tab.grid_columnconfigure(0, weight=1)
        params_tab.grid_rowconfigure(0, weight=1)

        self.params_table = KeyValueTable(params_tab)
        self.params_table.grid(row=0, column=0, sticky="nsew", padx=5, pady=5)

        # Body tab
        self.request_tabview.add("Body")
        body_tab = self.request_tabview.tab("Body")
        body_tab.grid_columnconfigure(0, weight=1)
        body_tab.grid_rowconfigure(1, weight=1)

        # Body type selector
        type_frame = ctk.CTkFrame(body_tab, fg_color="transparent")
        type_frame.grid(row=0, column=0, sticky="ew", pady=(5, 10))

        ctk.CTkLabel(
            type_frame,
            text="Content Type:",
            text_color=COLORS["fg_secondary"],
            font=(FONT_FAMILY, 11),
        ).pack(side="left", padx=(5, 10))

        self.body_type_var = ctk.StringVar(value="none")
        body_types = [("None", "none"), ("JSON", "json"), ("Form Data", "form-data"), ("Raw", "raw")]

        for text, value in body_types:
            btn = ctk.CTkRadioButton(
                type_frame,
                text=text,
                variable=self.body_type_var,
                value=value,
                fg_color=COLORS["accent"],
                hover_color=COLORS["accent_hover"],
                border_color=COLORS["border"],
                text_color=COLORS["fg_primary"],
                font=(FONT_FAMILY, 11),
            )
            btn.pack(side="left", padx=10)

        # Body text area
        self.body_text = ctk.CTkTextbox(
            body_tab,
            fg_color=COLORS["bg_dark"],
            text_color=COLORS["fg_primary"],
            font=(FONT_MONO, 11),
            corner_radius=6,
        )
        self.body_text.grid(row=1, column=0, sticky="nsew", padx=5, pady=5)

    def _setup_status_bar(self) -> None:
        """Set up the bottom status bar."""
        status_frame = ctk.CTkFrame(self.root, fg_color=COLORS["bg_sidebar"], corner_radius=0, height=30)
        status_frame.grid(row=2, column=1, sticky="ew")

        self.status_label = ctk.CTkLabel(
            status_frame,
            text="Ready",
            text_color=COLORS["fg_secondary"],
            font=(FONT_FAMILY, 10),
        )
        self.status_label.pack(side="left", padx=15, pady=5)

        self.env_status_label = ctk.CTkLabel(
            status_frame,
            text="No environment",
            text_color=COLORS["fg_muted"],
            font=(FONT_FAMILY, 10),
        )
        self.env_status_label.pack(side="right", padx=15, pady=5)

    def _setup_bindings(self) -> None:
        """Set up keyboard shortcuts."""
        self.root.bind("<Control-Return>", lambda e: self._send_request())
        self.root.bind("<Control-s>", lambda e: self._save_request())
        self.root.bind("<Control-S>", lambda e: self._save_request())
        self.root.bind("<Control-n>", lambda e: self._new_request())
        self.root.bind("<Control-N>", lambda e: self._new_request())
        self.root.bind("<Control-e>", lambda e: self._export_request())
        self.root.bind("<Control-E>", lambda e: self._export_request())
        self.root.bind("<F5>", lambda e: self._send_request())

    def _load_data(self) -> None:
        """Load collections, environments, and history from storage."""
        try:
            self.collections = load_collections()
            self.environments = load_environments()
            self.history = load_history()
            self.active_environment = get_active_environment()
        except Exception as e:
            logger.error(f"Error loading data: {e}")
            messagebox.showerror("Error", f"Failed to load data: {e}")

    def _save_data(self) -> None:
        """Save all data to storage."""
        try:
            save_collections(self.collections)
            save_environments(self.environments)
        except Exception as e:
            logger.error(f"Error saving data: {e}")
            messagebox.showerror("Error", f"Failed to save data: {e}")

    def _update_collections_sidebar(self) -> None:
        """Update the collections sidebar."""
        self.sidebar.set_collections(self.collections)

    def _update_environment_selector(self) -> None:
        """Update the environment dropdown."""
        env_names = ["No Environment"] + [env.name for env in self.environments]
        self.env_combo.configure(values=env_names)

        if self.active_environment:
            idx = 1 + next(
                (i for i, e in enumerate(self.environments) if e.id == self.active_environment.id),
                -1,
            )
            if idx > 0 and idx < len(env_names):
                self.env_var.set(env_names[idx])
            else:
                self.env_var.set("No Environment")
        else:
            self.env_var.set("No Environment")

        self._update_env_status()

    def _update_env_status(self) -> None:
        """Update environment status in status bar."""
        if self.active_environment:
            self.env_status_label.configure(text=f"Env: {self.active_environment.name}")
        else:
            self.env_status_label.configure(text="No environment")

    def _get_current_variables(self) -> Dict[str, str]:
        """Get variables from the active environment."""
        if self.active_environment:
            return self.active_environment.variables
        return {}

    def _build_request_from_ui(self) -> Request:
        """Build a Request object from the current UI state."""
        headers = [
            Header(key=h["key"], value=h["value"], enabled=h["enabled"])
            for h in self.headers_table.get_items()
        ]

        params = [
            QueryParam(key=p["key"], value=p["value"], enabled=p["enabled"])
            for p in self.params_table.get_items()
        ]

        body = RequestBody(
            content_type=self.body_type_var.get(),
            content=self.body_text.get("1.0", "end").strip(),
        )

        return Request(
            id=self.current_request.id if self.current_request else None,
            name=self.current_request.name if self.current_request else "New Request",
            method=self.method_var.get(),
            url=self.url_var.get(),
            headers=headers,
            params=params,
            body=body,
            folder_id=self.current_request.folder_id if self.current_request else None,
        )

    def _load_request_to_ui(self, request: Request) -> None:
        """Load a request into the UI widgets."""
        self.current_request = request
        self.method_var.set(request.method)
        self._on_method_change(request.method)
        self.url_var.set(request.url)
        self.body_type_var.set(request.body.content_type)

        self.body_text.delete("1.0", "end")
        self.body_text.insert("1.0", request.body.content)

        self.headers_table.set_items(request.headers)
        self.params_table.set_items(request.params)

        self._update_status(f"Loaded: {request.name}")

    def _clear_request(self) -> None:
        """Clear the request UI."""
        self.current_request = Request()
        self.current_collection_id = None
        self.method_var.set("GET")
        self._on_method_change("GET")
        self.url_var.set("")
        self.body_type_var.set("none")
        self.body_text.delete("1.0", "end")
        self.headers_table.clear()
        self.headers_table.add_row()
        self.params_table.clear()
        self.params_table.add_row()
        self._update_status("Request cleared")

    def _clear_response(self) -> None:
        """Clear the response display."""
        self.current_response = None
        self.response_panel.clear()

    def _send_request(self) -> None:
        """Send the current request."""
        url = self.url_var.get().strip()
        if not url:
            messagebox.showwarning("Warning", "Please enter a URL")
            return

        if self.is_loading:
            return

        self.is_loading = True
        self._update_status("Sending request...")
        self.send_btn.configure(state="disabled", text="...")
        self._clear_response()

        request = self._build_request_from_ui()
        variables = self._get_current_variables()

        thread = threading.Thread(
            target=self._execute_request_thread,
            args=(request, variables),
            daemon=True,
        )
        thread.start()

    def _execute_request_thread(self, request: Request, variables: Dict[str, str]) -> None:
        """Execute request in background thread."""
        try:
            response = execute_request(request, variables)
            entry = HistoryEntry(request=request, response=response)
            add_to_history(entry)
            self.root.after(0, self._handle_response, response)
        except Exception as e:
            logger.error(f"Request execution error: {e}")
            self.root.after(0, self._handle_error, str(e))

    def _handle_response(self, response: Response) -> None:
        """Handle response in main thread."""
        self.is_loading = False
        self.send_btn.configure(state="normal", text="Send")
        self.current_response = response
        self.response_panel.set_response(response)

        if response.status_code == 0:
            self._update_status(f"Error: {response.status_text}")
        else:
            self._update_status(
                f"{response.status_code} {response.status_text} | {response.elapsed_ms:.0f} ms"
            )

    def _handle_error(self, error_message: str) -> None:
        """Handle error in main thread."""
        self.is_loading = False
        self.send_btn.configure(state="normal", text="Send")
        self._update_status(f"Error: {error_message}")
        messagebox.showerror("Request Error", error_message)

    def _on_method_change(self, method: str) -> None:
        """Handle method change to update dropdown color."""
        color = METHOD_COLORS.get(method, COLORS["fg_secondary"])
        self.method_combo.configure(fg_color=color, border_color=color)

    def _on_environment_change(self, selected: str) -> None:
        """Handle environment selection change."""
        if selected == "No Environment":
            self.active_environment = None
            set_active_environment(None)
        else:
            for env in self.environments:
                if env.name == selected:
                    self.active_environment = env
                    set_active_environment(env.id)
                    break

        self._update_env_status()

    def _on_collection_item_select(self, item: CollectionItem) -> None:
        """Handle collection item selection."""
        if item.item_type == "collection":
            self.current_collection_id = item.item_id
        elif item.collection_id:
            self.current_collection_id = item.collection_id

    def _on_collection_item_load(self, item: CollectionItem) -> None:
        """Handle collection item double-click (load request)."""
        if item.item_type != "request":
            return

        for collection in self.collections:
            if item.collection_id and collection.id != item.collection_id:
                continue
            for request in collection.requests:
                if request.id == item.item_id:
                    self._load_request_to_ui(request)
                    self.current_collection_id = collection.id
                    return

    def _new_request(self) -> None:
        """Create a new request."""
        self._clear_request()
        self._clear_response()
        self._update_status("New request")

    def _save_request(self) -> None:
        """Save the current request."""
        if not self.collections:
            name = ctk.CTkInputDialog(
                text="Enter collection name:",
                title="New Collection",
            ).get_input()
            if name:
                collection = Collection(name=name)
                self.collections.append(collection)
                self.current_collection_id = collection.id
                self._save_data()
                self._update_collections_sidebar()
            else:
                return

        dialog = SaveRequestDialog(
            self.root,
            self.collections,
            self.current_collection_id,
            self.current_request.name if self.current_request else "New Request",
        )
        self.root.wait_window(dialog)

        if dialog.result_name and dialog.result_collection_id:
            request = self._build_request_from_ui()
            request.name = dialog.result_name
            request.updated_at = datetime.now().isoformat()

            for collection in self.collections:
                if collection.id == dialog.result_collection_id:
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
            self.current_collection_id = dialog.result_collection_id
            self._save_data()
            self._update_collections_sidebar()
            self._update_status(f"Saved: {request.name}")

    def _export_request(self) -> None:
        """Export the current request to code."""
        url = self.url_var.get().strip()
        if not url:
            messagebox.showwarning("Warning", "Please enter a URL first")
            return

        request = self._build_request_from_ui()
        variables = self._get_current_variables()

        ExportDialog(self.root, request, variables)

    def _new_collection(self) -> None:
        """Create a new collection."""
        dialog = ctk.CTkInputDialog(
            text="Enter collection name:",
            title="New Collection",
        )
        name = dialog.get_input()
        if name:
            collection = Collection(name=name)
            self.collections.append(collection)
            self._save_data()
            self._update_collections_sidebar()
            self._update_status(f"Created collection: {name}")

    def _new_folder(self) -> None:
        """Create a new folder in the current collection."""
        if not self.current_collection_id:
            messagebox.showwarning("Warning", "Please select a collection first")
            return

        dialog = ctk.CTkInputDialog(
            text="Enter folder name:",
            title="New Folder",
        )
        name = dialog.get_input()
        if name:
            for collection in self.collections:
                if collection.id == self.current_collection_id:
                    folder = Folder(name=name)
                    collection.folders.append(folder)
                    break

            self._save_data()
            self._update_collections_sidebar()
            self._update_status(f"Created folder: {name}")

    def _update_status(self, text: str) -> None:
        """Update the status bar text."""
        self.status_label.configure(text=text)

    def _on_close(self) -> None:
        """Handle window close."""
        geometry = self.root.geometry()
        try:
            size_pos = geometry.replace("x", "+").split("+")
            self.gui_config["width"] = int(size_pos[0])
            self.gui_config["height"] = int(size_pos[1])
            if len(size_pos) >= 4:
                self.gui_config["x"] = int(size_pos[2])
                self.gui_config["y"] = int(size_pos[3])
            save_gui_config(self.gui_config)
        except Exception as e:
            logger.warning(f"Failed to save geometry: {e}")

        self._save_data()
        self.root.destroy()

    def run(self) -> None:
        """Run the application main loop."""
        self.root.mainloop()


def main() -> None:
    """Run the Postlight GUI application."""
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    )

    app = PostlightApp()
    app.run()


if __name__ == "__main__":
    main()
