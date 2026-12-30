import json
import threading
import tkinter as tk
from tkinter import filedialog
from urllib.parse import urlparse
import customtkinter as ctk
from app_constants import appColor, appSettings
from file_manager import SETTINGS_FILE,ICO_PATH
from queue_handler import enqueue
from server import generate_qr, run_server


def is_valid_url(url: str) -> bool:
    url = url.strip()
    if not url:
        return False
    parsed = urlparse(url)
    return parsed.scheme in ("http", "https") and bool(parsed.netloc) and "." in parsed.netloc


def load_settings() -> dict:
    try:
        with open(SETTINGS_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        return {
            "downloadFolder": "",
            "audioQuality": 320,
            "audioFormat": "mp3",
            "videoFormat": "mp4",
        }


def save_settings(data: dict) -> None:
    with open(SETTINGS_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=4)


class SettingsWindow(ctk.CTkToplevel):
    def __init__(self, master):
        super().__init__(master)
        self.title("Settings")
        self.configure(fg_color=appColor["card"])
        self.geometry("460x360")
        self.resizable(False, False)
        self.attributes("-topmost", True)
        self.after(100, self.lift)
        self.after(100, self.focus_force)
        self.after(200, lambda: self.wm_iconbitmap(default=ICO_PATH))

        settings = load_settings()

        title = ctk.CTkLabel(
            self,
            text="Settings",
            font=("Consolas", 18, "bold"),
            text_color=appColor["text"],
        )
        title.pack(pady=(18, 12))

        form = ctk.CTkFrame(self, fg_color="transparent")
        form.pack(fill="both", expand=True, padx=24)

        # Download Folder
        ctk.CTkLabel(
            form,
            text="Download Folder",
            font=("Consolas", 13),
            text_color=appColor["text"],
            anchor="w",
        ).pack(fill="x", pady=(6, 2))
        dl_row = ctk.CTkFrame(form, fg_color="transparent")
        dl_row.pack(fill="x", pady=(0, 8))
        self.download_folder_var = ctk.StringVar(value=settings.get("downloadFolder", ""))
        ctk.CTkEntry(
            dl_row,
            textvariable=self.download_folder_var,
            font=("Consolas", 13),
            fg_color=appColor["bg"],
            text_color=appColor["text"],
            border_color=appColor["grey"],
        ).pack(side="left", fill="x", expand=True, padx=(0, 8))
        ctk.CTkButton(
            dl_row,
            text="Browse",
            width=75,
            font=("Consolas", 13),
            fg_color=appColor["grey"],
            hover_color="#d1d5db",
            text_color=appColor["text"],
            command=lambda: self._browse(self.download_folder_var),
        ).pack(side="right")

        # Audio Quality
        ctk.CTkLabel(
            form,
            text="Audio Quality (kbps)",
            font=("Consolas", 13),
            text_color=appColor["text"],
            anchor="w",
        ).pack(fill="x", pady=(6, 2))
        self.audio_quality_var = ctk.StringVar(value=str(settings.get("audioQuality", 320)))
        ctk.CTkOptionMenu(
            form,
            variable=self.audio_quality_var,
            values=["128", "192", "256", "320"],
            font=("Consolas", 13),
            fg_color=appColor["bg"],
            text_color=appColor["text"],
            button_color=appColor["primary"],
            button_hover_color=appColor["primary_hover"],
            dropdown_fg_color=appColor["card"],
            dropdown_text_color=appColor["text"],
            dropdown_hover_color=appColor["grey"],
            dropdown_font=("Consolas", 13),
        ).pack(fill="x", pady=(0, 8))

        # Audio Format & Video Format side by side
        fmt_row = ctk.CTkFrame(form, fg_color="transparent")
        fmt_row.pack(fill="x", pady=(6, 8))

        audio_col = ctk.CTkFrame(fmt_row, fg_color="transparent")
        audio_col.pack(side="left", fill="x", expand=True, padx=(0, 8))
        ctk.CTkLabel(
            audio_col,
            text="Audio Format",
            font=("Consolas", 13),
            text_color=appColor["text"],
            anchor="w",
        ).pack(fill="x", pady=(0, 2))
        self.audio_format_var = ctk.StringVar(value=settings.get("audioFormat", "mp3"))
        ctk.CTkOptionMenu(
            audio_col,
            variable=self.audio_format_var,
            values=["mp3", "m4a", "wav", "ogg", "flac"],
            font=("Consolas", 13),
            fg_color=appColor["bg"],
            text_color=appColor["text"],
            button_color=appColor["primary"],
            button_hover_color=appColor["primary_hover"],
            dropdown_fg_color=appColor["card"],
            dropdown_text_color=appColor["text"],
            dropdown_hover_color=appColor["grey"],
            dropdown_font=("Consolas", 13),
        ).pack(fill="x")

        video_col = ctk.CTkFrame(fmt_row, fg_color="transparent")
        video_col.pack(side="right", fill="x", expand=True, padx=(8, 0))
        ctk.CTkLabel(
            video_col,
            text="Video Format",
            font=("Consolas", 13),
            text_color=appColor["text"],
            anchor="w",
        ).pack(fill="x", pady=(0, 2))
        self.video_format_var = ctk.StringVar(value=settings.get("videoFormat", "mp4"))
        ctk.CTkOptionMenu(
            video_col,
            variable=self.video_format_var,
            values=["mp4", "mkv", "webm"],
            font=("Consolas", 13),
            fg_color=appColor["bg"],
            text_color=appColor["text"],
            button_color=appColor["primary"],
            button_hover_color=appColor["primary_hover"],
            dropdown_fg_color=appColor["card"],
            dropdown_text_color=appColor["text"],
            dropdown_hover_color=appColor["grey"],
            dropdown_font=("Consolas", 13),
        ).pack(fill="x")

        # Save Button
        ctk.CTkButton(
            self,
            text="Save Settings",
            height=38,
            font=("Consolas", 14),
            fg_color=appColor["primary"],
            hover_color=appColor["primary_hover"],
            text_color="#ffffff",
            corner_radius=10,
            command=self._save_and_close,
        ).pack(pady=(8, 18), padx=24, fill="x")

    def _browse(self, target_var: ctk.StringVar):
        folder = filedialog.askdirectory(initialdir=target_var.get() or None)
        if folder:
            target_var.set(folder)

    def _save_and_close(self):
        updated = {
            "downloadFolder": self.download_folder_var.get().strip(),
            "audioQuality": int(self.audio_quality_var.get()),
            "audioFormat": self.audio_format_var.get(),
            "videoFormat": self.video_format_var.get(),
        }
        save_settings(updated)
        print("[Settings] Saved to settings.json")
        self.destroy()


class InputUrl(ctk.CTkFrame):
    def __init__(self, master, **kwargs):
        super().__init__(
            master=master,
            fg_color=appColor["card"],
            bg_color="transparent",
            border_color=appColor["grey"],
            border_width=2,
            corner_radius=100,
            **kwargs,
        )

        # Search bar
        self.searchBar = ctk.CTkEntry(
            master=self,
            placeholder_text="Enter url of video / audio".capitalize(),
            fg_color="transparent",
            text_color=appColor["text"],
            placeholder_text_color=appColor["muted"],
            font=("Consolas", 15),
            border_width=0,
        )
        self.searchBar.pack(pady=5, padx=(25, 10), expand=True, side="left", fill="both")

        # Enter button (transparent background, text-only hover)
        self.enter_button = ctk.CTkButton(
            master=self,
            text="Enter",
            width=60,
            text_color=appColor["primary"],
            font=("Consolas", 15),
            fg_color="transparent",
            hover=False,
            corner_radius=0,
            command=self.master.send_input,
        )
        self.enter_button.bind(
            "<Enter>", lambda e: self.enter_button.configure(text_color=appColor["primary_hover"])
        )
        self.enter_button.bind(
            "<Leave>", lambda e: self.enter_button.configure(text_color=appColor["primary"])
        )
        self.searchBar.bind("<Return>", self.master.send_input)
        self.enter_button.pack(side="left", padx=(0, 26), pady=12, fill="y")

    def get_inputURL(self, event=None):
        url = self.searchBar.get()
        self.searchBar.delete(0, "end")
        self.searchBar.focus()
        print(url)
        return url


class InputFrame(ctk.CTkFrame):
    def __init__(self, master, **kwargs):
        super().__init__(master=master, **kwargs)

        # Variables / logic
        self.selectedOption = "audio"
        self.downloadNum = 1
        self._last_clipboard = ""
        self._clipboard_job = None

        # Input URL
        self.input_url = InputUrl(master=self)
        self.input_url.place(relx=0.2, rely=0.40, relwidth=0.70, relheight=0.09)

        # Clipboard copy checkbox (placed below URL input)
        self.clipboard_var = ctk.BooleanVar(value=False)
        self.clipboard_checkbox = ctk.CTkCheckBox(
            master=self,
            text="Clipboard copy",
            variable=self.clipboard_var,
            onvalue=True,
            offvalue=False,
            font=("Consolas", 14),
            text_color=appColor["text"],
            fg_color=appColor["primary"],
            hover_color=appColor["primary_hover"],
            border_color=appColor["muted"],
            checkmark_color="#ffffff",
            corner_radius=6,
            command=self._toggle_clipboard,
        )
        self.clipboard_checkbox.place(relx=0.55, rely=0.53, anchor="center")

        # Input Top Frame
        self.buttonFrame = ctk.CTkFrame(master=self, fg_color="transparent")

        # Number input
        self.entry_Number = ctk.StringVar()
        self.entry_Number.trace_add("write", self.validate_number)
        self.number_input = ctk.CTkEntry(
            master=self.buttonFrame,
            text_color=appColor["text"],
            font=("Consolas", 15),
            fg_color=appColor["card"],
            border_color=appColor["primary"],
            border_width=2,
            justify="center",
            width=45,
            textvariable=self.entry_Number,
        )
        self.entry_Number.set("1")
        self.number_input.pack(side="left", padx=10, pady=5)

        # Video / Audio toggle buttons
        self.video_button = ctk.CTkButton(
            master=self.buttonFrame,
            text="Video",
            text_color=appColor["text"],
            font=("Consolas", 15),
            fg_color=appColor["grey"],
            hover_color="#d1d5db",
            corner_radius=30,
            height=40,
            command=self.vbutton_clicked,
        )
        self.video_button.pack(side="left", padx=10)

        self.audio_button = ctk.CTkButton(
            master=self.buttonFrame,
            text="Audio",
            text_color="#ffffff",
            font=("Consolas", 15),
            fg_color=appColor["primary"],
            hover_color=appColor["primary_hover"],
            corner_radius=30,
            height=40,
            command=self.abutton_clicked,
        )
        self.audio_button.pack(side="left", padx=10)
        self.buttonFrame.place(relx=0.35, rely=0.30, relwidth=0.40, relheight=0.1)

    def _read_clipboard(self) -> str:
        try:
            return self.clipboard_get().strip()
        except tk.TclError:
            return ""

    def _toggle_clipboard(self):
        if self.clipboard_var.get():
            # Snapshot current clipboard so checking the box doesn't re-process an old link
            self._last_clipboard = self._read_clipboard()
            self._poll_clipboard()
            print("[Clipboard] Auto-copy enabled")
        else:
            if self._clipboard_job is not None:
                self.after_cancel(self._clipboard_job)
                self._clipboard_job = None
            print("[Clipboard] Auto-copy disabled")

    def _poll_clipboard(self):
        if not self.clipboard_var.get():
            self._clipboard_job = None
            return

        current = self._read_clipboard()
        if current and current != self._last_clipboard:
            self._last_clipboard = current
            if is_valid_url(current):
                print(f"[Clipboard] Detected: {current}")
                self.input_url.searchBar.delete(0, "end")
                self.input_url.searchBar.insert(0, current)
                self.send_input()

        self._clipboard_job = self.after(1000, self._poll_clipboard)

    def vbutton_clicked(self):
        self.selectedOption = "video"
        self.video_button.configure(
            fg_color=appColor["primary"],
            hover_color=appColor["primary_hover"],
            text_color="#ffffff",
        )
        self.audio_button.configure(
            fg_color=appColor["grey"],
            hover_color="#d1d5db",
            text_color=appColor["text"],
        )

    def abutton_clicked(self):
        self.selectedOption = "audio"
        self.video_button.configure(
            fg_color=appColor["grey"],
            hover_color="#d1d5db",
            text_color=appColor["text"],
        )
        self.audio_button.configure(
            fg_color=appColor["primary"],
            hover_color=appColor["primary_hover"],
            text_color="#ffffff",
        )

    def validate_number(self, var_name, index, mode):
        current_text = self.entry_Number.get()
        MAX_DOWNLOAD = appSettings["MAX_DOWNLOAD"]
        if current_text == "":
            return
        if not current_text.isdigit():
            self.entry_Number.set(str(self.downloadNum))
            return

        number = int(current_text)
        if number <= 0:
            self.entry_Number.set("1")
            self.downloadNum = 1
        elif number > MAX_DOWNLOAD:
            self.entry_Number.set(str(MAX_DOWNLOAD))
            self.downloadNum = MAX_DOWNLOAD
        else:
            self.downloadNum = number

    def send_input(self, event=None):
        url = self.input_url.searchBar.get().strip()

        if not is_valid_url(url):
            print(f"[Invalid URL] Please enter a valid http/https URL: {url}")
            self.input_url.configure(border_color="#ef4444")
            self.after(1200, lambda: self.input_url.configure(border_color=appColor["grey"]))
            return

        self.input_url.get_inputURL()
        enqueue(url, self.selectedOption, self.downloadNum)


# Left frame
class LeftFrame(ctk.CTkFrame):
    def __init__(self, master, **kwargs):
        super().__init__(
            master=master,
            fg_color=appColor["bg"],
            corner_radius=0,
            **kwargs,
        )
        self.input_frame = InputFrame(master=self, fg_color="transparent")
        self.input_frame.place(relx=0, rely=0, relwidth=1, relheight=1)

        # Wi-Fi Transfer button
        self.my_wifi_transfer_button = ctk.CTkButton(
            master=self,
            text="Wi-Fi Transfer",
            fg_color=appColor["card"],
            hover_color=appColor["grey"],
            text_color=appColor["primary"],
            border_color=appColor["primary"],
            border_width=2,
            font=("Consolas", 14),
            corner_radius=10,
            height=36,
            command=self.wifi_transfer_qr,
        )
        self.my_wifi_transfer_button.place(relx=0.71, rely=0.02, relwidth=0.18)

        # Settings icon button (no box, text-only hover)
        self.settings_button = ctk.CTkButton(
            master=self,
            text="⚙",
            width=36,
            height=36,
            fg_color="transparent",
            hover=False,
            border_width=0,
            text_color=appColor["primary"],
            font=("Segoe UI Symbol", 24),
            corner_radius=0,
            command=self.open_settings,
        )
        self.settings_button.bind(
            "<Enter>", lambda e: self.settings_button.configure(text_color=appColor["primary_hover"])
        )
        self.settings_button.bind(
            "<Leave>", lambda e: self.settings_button.configure(text_color=appColor["primary"])
        )
        self.settings_button.place(relx=0.905, rely=0.02)

    def open_settings(self):
        SettingsWindow(self)

    def wifi_transfer_qr(self):
        qr_window = ctk.CTkToplevel(self)
        qr_window.title("Scan to Transfer")
        qr_window.configure(fg_color=appColor["card"])
        qr_window.geometry("350x400")
        qr_window.attributes("-topmost", True)
        qr_window.after(100, qr_window.lift)
        qr_window.after(100, qr_window.focus_force)

        qr = generate_qr().get_image()
        qr_image = ctk.CTkImage(light_image=qr, size=(250, 250))

        label = ctk.CTkLabel(qr_window, image=qr_image, text="")
        label.pack(padx=20, pady=(25, 10))
        label.image = qr_image

        instruction_label = ctk.CTkLabel(
            qr_window,
            text="1. Connect phone to same Wi-Fi\n2. Scan with camera to open website",
            text_color=appColor["text"],
            font=("Consolas", 13),
        )
        instruction_label.pack(pady=10)

        threading.Thread(target=run_server, daemon=True).start()