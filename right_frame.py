import json
import os
import webbrowser
import customtkinter as ctk
from app_constants import appColor
from file_manager import HISTORY_FILE, QUEUE_FILE, SETTINGS_FILE, get_queue


def get_download_folder():
    try:
        with open(SETTINGS_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
            return data.get("downloadFolder", "downloads")
    except (FileNotFoundError, json.JSONDecodeError) as e:
        print(f"[Settings Error] Could not read {SETTINGS_FILE}: {e}")
        return os.path.abspath("downloads")


def get_history():
    try:
        with open(HISTORY_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
            return data if isinstance(data, list) else []
    except (FileNotFoundError, json.JSONDecodeError):
        return []


class RightFrame(ctk.CTkFrame):
    def __init__(self, master, **kwargs):
        super().__init__(
            master=master,
            fg_color=appColor["sidebar"],
            corner_radius=0,
            **kwargs,
        )

        # Snapshots so periodic reloads don't flicker or reset scroll position
        self._last_queue_snapshot = None
        self._last_history_snapshot = None

        # Queue Header 
        self.header = ctk.CTkFrame(self, fg_color="transparent")
        self.header.pack(fill="x", padx=16, pady=(14, 6))

        self.folder_btn = ctk.CTkButton(
            self.header,
            text="📁",
            width=36,
            height=34,
            font=("Segoe UI Emoji", 20),
            fg_color="transparent",
            hover=False,
            text_color=appColor["yellow"],
            corner_radius=0,
            command=self.open_downloads_folder,
        )
        self.folder_btn.bind(
            "<Enter>", lambda e: self.folder_btn.configure(text_color="#ffe08a")
        )
        self.folder_btn.bind(
            "<Leave>", lambda e: self.folder_btn.configure(text_color=appColor["yellow"])
        )
        self.folder_btn.pack(side="left")

        self.queue_title = ctk.CTkLabel(
            self.header,
            text="Queue",
            font=("Consolas", 18, "bold"),
            text_color="#ffffff",
        )
        self.queue_title.pack(side="left", expand=True)

        self.reload_btn = ctk.CTkButton(
            self.header,
            text="⟳",
            width=36,
            height=34,
            font=("Segoe UI Symbol", 20),
            fg_color="transparent",
            hover=False,
            text_color="#ffffff",
            corner_radius=0,
            command=lambda: self.refresh_all(force=True),
        )
        self.reload_btn.bind(
            "<Enter>", lambda e: self.reload_btn.configure(text_color=appColor["grey"])
        )
        self.reload_btn.bind(
            "<Leave>", lambda e: self.reload_btn.configure(text_color="#ffffff")
        )
        self.reload_btn.pack(side="right")

        # Scrollable Queue Card
        self.queue_frame = ctk.CTkScrollableFrame(
            self,
            fg_color=appColor["card"],
            corner_radius=16,
            scrollbar_button_color=appColor["primary"],
            scrollbar_button_hover_color=appColor["primary_hover"],
        )
        self.queue_frame.pack(fill="both", expand=True, padx=14, pady=(0, 10))

        # History Header 
        self.history_header = ctk.CTkFrame(self, fg_color="transparent")
        self.history_header.pack(fill="x", padx=16, pady=(4, 6))

        self.history_title = ctk.CTkLabel(
            self.history_header,
            text="History",
            font=("Consolas", 18, "bold"),
            text_color="#ffffff",
        )
        self.history_title.pack(expand=True)

        #  Scrollable History Card
        self.history_frame = ctk.CTkScrollableFrame(
            self,
            fg_color=appColor["card"],
            corner_radius=16,
            scrollbar_button_color=appColor["primary"],
            scrollbar_button_hover_color=appColor["primary_hover"],
        )
        self.history_frame.pack(fill="both", expand=True, padx=14, pady=(0, 14))

        # Initial load + start periodic auto-refresh
        self.refresh_all(force=True)
        self._auto_refresh()

    def open_downloads_folder(self):
        folder = get_download_folder()
        os.makedirs(folder, exist_ok=True)
        os.startfile(folder)

    def _open_url(self, url):
        if url:
            webbrowser.open(url)

    def _auto_refresh(self):
        self.refresh_all(force=False)
        self.after(1000, self._auto_refresh)  # check every 1 seconds

    def refresh_all(self, force=False):
        self.refresh_queue(force=force)
        self.refresh_history(force=force)

    def _render_list(self, container, items, empty_text, on_delete, clickable=False):
        for widget in container.winfo_children():
            widget.destroy()

        if not items:
            empty = ctk.CTkLabel(
                container,
                text=empty_text,
                font=("Consolas", 13),
                text_color=appColor["muted"],
            )
            empty.pack(pady=24)
            return

        for idx, item in enumerate(items):
            url = None
            if isinstance(item, dict):
                label_text = item.get("title") or item.get("url", "Unknown")
                url = item.get("url")
            elif isinstance(item, (list, tuple)):
                label_text = str(item[0])
            else:
                label_text = str(item)

            if len(label_text) > 28:
                label_text = label_text[:25] + "..."

            row = ctk.CTkFrame(container, fg_color="transparent")
            row.pack(fill="x", padx=6, pady=5)

            if clickable and url:
                name_lbl = ctk.CTkLabel(
                    row,
                    text=label_text,
                    font=("Consolas", 13),
                    text_color=appColor["text"],
                    anchor="w",
                    cursor="hand2",
                )
                name_lbl.bind("<Button-1>", lambda e, u=url: self._open_url(u))
                name_lbl.bind(
                    "<Enter>", lambda e, lbl=name_lbl: lbl.configure(text_color=appColor["primary"])
                )
                name_lbl.bind(
                    "<Leave>", lambda e, lbl=name_lbl: lbl.configure(text_color=appColor["text"])
                )
            else:
                name_lbl = ctk.CTkLabel(
                    row,
                    text=label_text,
                    font=("Consolas", 13),
                    text_color=appColor["text"],
                    anchor="w",
                )
            name_lbl.pack(side="left", fill="x", expand=True, padx=(4, 6))

            del_btn = ctk.CTkButton(
                row,
                text="🗑️",
                width=32,
                height=30,
                font=("Segoe UI Emoji", 15),
                fg_color="transparent",
                hover=False,
                text_color=appColor["text"],
                corner_radius=0,
                command=lambda i=idx: on_delete(i),
            )
            del_btn.pack(side="right")

    def refresh_queue(self, force=False):
        queue_items = get_queue() or []
        snapshot = json.dumps(queue_items, sort_keys=True)
        if not force and snapshot == self._last_queue_snapshot:
            return
        self._last_queue_snapshot = snapshot

        self._render_list(
            self.queue_frame,
            queue_items,
            "Queue is empty",
            self.delete_queue_item,
            clickable=False,
        )

    def refresh_history(self, force=False):
        history_items = get_history()
        snapshot = json.dumps(history_items, sort_keys=True)
        if not force and snapshot == self._last_history_snapshot:
            return
        self._last_history_snapshot = snapshot

        self._render_list(
            self.history_frame,
            history_items,
            "No download history",
            self.delete_history_item,
            clickable=True,
        )

    def delete_queue_item(self, index):
        queue_items = get_queue() or []
        if 0 <= index < len(queue_items):
            queue_items.pop(index)
            with open(QUEUE_FILE, "w", encoding="utf-8") as f:
                json.dump(queue_items, f, indent=4)
        self.refresh_queue(force=True)

    def delete_history_item(self, index):
        history_items = get_history()
        if 0 <= index < len(history_items):
            history_items.pop(index)
            with open(HISTORY_FILE, "w", encoding="utf-8") as f:
                json.dump(history_items, f, indent=4)
        self.refresh_history(force=True)