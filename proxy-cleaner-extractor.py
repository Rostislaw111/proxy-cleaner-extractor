#!/usr/bin/env python3
"""
Proxy Cleaner & Extractor
Offline CLI & GUI utility for extracting, filtering, deduplicating,
and normalizing proxy lists from raw text, logs, folders, or stdin.
"""

import argparse
import ipaddress
import re
import sys
import tkinter as tk
from pathlib import Path
from tkinter import filedialog, messagebox, ttk

try:
    from tkinterdnd2 import DND_FILES, TkinterDnD

    HAS_DND = True
except ImportError:
    TkinterDnD = None
    DND_FILES = None
    HAS_DND = False


TRANSLATIONS = {
    "ru": {
        "title": "Proxy Cleaner & Extractor",
        "lang_label": "Язык:",
        "theme_label": "Тема:",
        "theme_dark": "Тёмная",
        "theme_light": "Светлая",
        "sec_sources": "1. Источники (файлы, папка, Drag-and-Drop или буфер обмена)",
        "btn_files": "Выбрать файл(ы)",
        "btn_folder": "Выбрать папку",
        "btn_paste": "Вставить из буфера",
        "btn_clear": "Очистить всё",
        "dnd_on": "DnD активен (tkinterdnd2)",
        "dnd_off": "DnD: установите tkinterdnd2 для перетаскивания",
        "none_selected": "Ничего не выбрано",
        "folder_status": "Папка: {name} (найдено файлов: {count})",
        "files_status": "Выбрано файлов: {count}",
        "clip_status": "Фрагментов из буфера: {count}",
        "sec_options": "2. Настройки фильтрации и вывода",
        "chk_recursive": "Искать во вложенных папках (рекурсивно)",
        "chk_dedup": "Удалять дубликаты прокси",
        "chk_bogon": "Фильтровать приватные и зарезервированные IP (Bogon Filter: 127.x, 10.x, 192.168.x, 100.64.x)",
        "chk_proto": "Группировать по протоколам (отдельные файлы http.txt, socks5.txt, unknown.txt и т.д.)",
        "lbl_format": "Формат вывода:",
        "btn_run": "Очистить и сохранить",
        "sec_log": "Лог и статистика",
        "dlg_files": "Выберите файлы с прокси",
        "dlg_filetype": "Текстовые и лог файлы",
        "dlg_folder": "Выберите папку с файлами",
        "warn_clip_title": "Буфер пуст",
        "warn_clip_empty": "В буфере обмена нет текста.",
        "warn_clip_ws": "В буфере обмена только пустые строки.",
        "warn_title": "Внимание",
        "warn_no_input": "Выберите файлы/папку, перетащите их или вставьте текст из буфера.",
        "log_files": "[ВЫБОР] Выбрано файлов: {count}",
        "log_folder": "[ПАПКА] {path} — файлов к обработке: {count}",
        "log_clip": "[БУФЕР] Добавлен фрагмент #{idx} (предварительно найдено совпадений: {count})",
        "log_dnd": "[DND] Добавлено путей: {added} (всего файлов к обработке: {total})",
        "log_clear": "[ОЧИСТКА] Список выбранных источников и буфера сброшен.",
        "log_read_err": "[ОШИБКА ЧТЕНИЯ] {name}: {err}",
        "log_summary_src": "Обработано файлов: {files} | Фрагментов из буфера: {clips}",
        "log_bogon": "[BOGON FILTER] Отброшено приватных/битых IP: {count}",
        "log_total": "\nИТОГО валидных прокси: {count}",
        "log_by_proto": "По протоколам: {summary}",
        "log_out_dir": "Папка вывода: {path}",
        "log_written": "  -> записан файл: {name}",
        "done_title": "Готово",
        "done_msg": "Обработка завершена!\nВсего прокси: {total}\nОтброшено bogon IP: {bogon}",
    },
    "de": {
        "title": "Proxy Cleaner & Extractor",
        "lang_label": "Sprache:",
        "theme_label": "Design:",
        "theme_dark": "Dunkel",
        "theme_light": "Hell",
        "sec_sources": "1. Quellen (Dateien, Ordner, Drag-and-Drop oder Zwischenablage)",
        "btn_files": "Datei(en) wählen",
        "btn_folder": "Ordner wählen",
        "btn_paste": "Aus Zwischenablage",
        "btn_clear": "Alles löschen",
        "dnd_on": "DnD aktiv (tkinterdnd2)",
        "dnd_off": "DnD: tkinterdnd2 für Drag-and-Drop installieren",
        "none_selected": "Nichts ausgewählt",
        "folder_status": "Ordner: {name} (gefundene Dateien: {count})",
        "files_status": "Ausgewählte Dateien: {count}",
        "clip_status": "Zwischenablage-Blöcke: {count}",
        "sec_options": "2. Filter- und Ausgabeoptionen",
        "chk_recursive": "Unterordner durchsuchen (rekursiv)",
        "chk_dedup": "Doppelte Proxys entfernen",
        "chk_bogon": "Private & reservierte IPs filtern (Bogon-Filter: 127.x, 10.x, 192.168.x, 100.64.x)",
        "chk_proto": "Nach Protokoll gruppieren (separate Dateien: http.txt, socks5.txt, unknown.txt usw.)",
        "lbl_format": "Ausgabeformat:",
        "btn_run": "Bereinigen & Speichern",
        "sec_log": "Protokoll & Statistik",
        "dlg_files": "Proxy-Dateien auswählen",
        "dlg_filetype": "Text- und Logdateien",
        "dlg_folder": "Ordner mit Dateien auswählen",
        "warn_clip_title": "Zwischenablage leer",
        "warn_clip_empty": "Die Zwischenablage enthält keinen Text.",
        "warn_clip_ws": "Die Zwischenablage enthält nur Leerzeichen.",
        "warn_title": "Hinweis",
        "warn_no_input": "Bitte wählen Sie Dateien/Ordner aus, ziehen Sie sie hierher oder fügen Sie Text ein.",
        "log_files": "[AUSWAHL] Ausgewählte Dateien: {count}",
        "log_folder": "[ORDNER] {path} — zu verarbeitende Dateien: {count}",
        "log_clip": "[ZWISCHENABLAGE] Block #{idx} hinzugefügt (vorläufige Treffer: {count})",
        "log_dnd": "[DND] Pfade hinzugefügt: {added} (Dateien gesamt: {total})",
        "log_clear": "[BEREINIGT] Auswahl und Zwischenablage wurden zurückgesetzt.",
        "log_read_err": "[LESEFEHLER] {name}: {err}",
        "log_summary_src": "Verarbeitete Dateien: {files} | Zwischenablage-Blöcke: {clips}",
        "log_bogon": "[BOGON-FILTER] Verworfene private/ungültige IPs: {count}",
        "log_total": "\nGESAMT gültige Proxys: {count}",
        "log_by_proto": "Nach Protokoll: {summary}",
        "log_out_dir": "Ausgabeordner: {path}",
        "log_written": "  -> Datei geschrieben: {name}",
        "done_title": "Fertig",
        "done_msg": "Verarbeitung abgeschlossen!\nGültige Proxys: {total}\nVerworfene Bogon-IPs: {bogon}",
    },
    "en": {
        "title": "Proxy Cleaner & Extractor",
        "lang_label": "Language:",
        "theme_label": "Theme:",
        "theme_dark": "Dark",
        "theme_light": "Light",
        "sec_sources": "1. Sources (Files, Folder, Drag-and-Drop, or Clipboard)",
        "btn_files": "Select File(s)",
        "btn_folder": "Select Folder",
        "btn_paste": "Paste from Clipboard",
        "btn_clear": "Clear All",
        "dnd_on": "DnD active (tkinterdnd2)",
        "dnd_off": "DnD: install tkinterdnd2 for drag-and-drop",
        "none_selected": "Nothing selected",
        "folder_status": "Folder: {name} (files found: {count})",
        "files_status": "Selected files: {count}",
        "clip_status": "Clipboard snippets: {count}",
        "sec_options": "2. Filtering & Output Options",
        "chk_recursive": "Search subdirectories (recursive)",
        "chk_dedup": "Remove duplicate proxies",
        "chk_bogon": "Filter private & reserved IPs (Bogon Filter: 127.x, 10.x, 192.168.x, 100.64.x)",
        "chk_proto": "Group by protocol (separate files: http.txt, socks5.txt, unknown.txt, etc.)",
        "lbl_format": "Output format:",
        "btn_run": "Clean & Save",
        "sec_log": "Log & Statistics",
        "dlg_files": "Select proxy files",
        "dlg_filetype": "Text and log files",
        "dlg_folder": "Select folder with files",
        "warn_clip_title": "Clipboard Empty",
        "warn_clip_empty": "No text found in clipboard.",
        "warn_clip_ws": "Clipboard contains only whitespace.",
        "warn_title": "Warning",
        "warn_no_input": "Select files/folder, drag and drop them, or paste text from clipboard.",
        "log_files": "[SELECT] Selected files: {count}",
        "log_folder": "[FOLDER] {path} — files queued: {count}",
        "log_clip": "[CLIPBOARD] Added snippet #{idx} (preliminary matches: {count})",
        "log_dnd": "[DND] Added paths: {added} (total files queued: {total})",
        "log_clear": "[CLEAR] Selected sources and clipboard cleared.",
        "log_read_err": "[READ ERROR] {name}: {err}",
        "log_summary_src": "Processed files: {files} | Clipboard snippets: {clips}",
        "log_bogon": "[BOGON FILTER] Dropped private/invalid IPs: {count}",
        "log_total": "\nTOTAL valid proxies: {count}",
        "log_by_proto": "By protocol: {summary}",
        "log_out_dir": "Output directory: {path}",
        "log_written": "  -> file written: {name}",
        "done_title": "Done",
        "done_msg": "Processing complete!\nTotal proxies: {total}\nDropped bogon IPs: {bogon}",
    },
}

THEMES = {
    "dark": {
        "bg": "#1e1e24",
        "panel": "#282a36",
        "fg": "#f8f8f2",
        "muted": "#a6accd",
        "accent": "#3b82f6",
        "accent_hover": "#2563eb",
        "btn_bg": "#343746",
        "btn_hover": "#44475a",
        "border": "#44475a",
        "log_bg": "#15161b",
        "log_fg": "#50fa7b",
        "entry_bg": "#282a36",
    },
    "light": {
        "bg": "#f3f4f6",
        "panel": "#ffffff",
        "fg": "#111827",
        "muted": "#4b5563",
        "accent": "#2563eb",
        "accent_hover": "#1d4ed8",
        "btn_bg": "#e5e7eb",
        "btn_hover": "#d1d5db",
        "border": "#d1d5db",
        "log_bg": "#f9fafb",
        "log_fg": "#111827",
        "entry_bg": "#ffffff",
    },
}


class ProxyExtractor:
    """Extracts, filters, and normalizes proxy strings from arbitrary text."""

    HOST_PATTERN = (
        r"(?:(?:25[0-5]|2[0-4]\d|1\d\d|[1-9]?\d)"
        r"(?:\.(?:25[0-5]|2[0-4]\d|1\d\d|[1-9]?\d)){3}"
        r"|(?:[a-zA-Z0-9-]+\.)+[a-zA-Z]{2,})"
    )
    PORT_PATTERN = r"(?:6553[0-5]|655[0-2]\d|65[0-4]\d{2}|6[0-4]\d{3}|[1-5]\d{4}|[1-9]\d{0,3})"
    CRED_PATTERN = r"[a-zA-Z0-9._~%+-]+:[a-zA-Z0-9._~%+!-]+"
    PROTO_PATTERN = r"(?:https?|socks4a?|socks5h?)"

    PROXY_REGEX = re.compile(
        rf"""
        (?<![a-zA-Z0-9.@:-])
        (
            {PROTO_PATTERN}://{CRED_PATTERN}@{HOST_PATTERN}:{PORT_PATTERN} |
            {PROTO_PATTERN}://{HOST_PATTERN}:{PORT_PATTERN}:{CRED_PATTERN} |
            {PROTO_PATTERN}://{HOST_PATTERN}:{PORT_PATTERN} |
            {PROTO_PATTERN}:{CRED_PATTERN}@{HOST_PATTERN}:{PORT_PATTERN} |
            {PROTO_PATTERN}:{HOST_PATTERN}:{PORT_PATTERN}:{CRED_PATTERN} |
            {PROTO_PATTERN}:{HOST_PATTERN}:{PORT_PATTERN} |
            {CRED_PATTERN}@{HOST_PATTERN}:{PORT_PATTERN} |
            {HOST_PATTERN}:{PORT_PATTERN}@{CRED_PATTERN} |
            {HOST_PATTERN}:{PORT_PATTERN}:{CRED_PATTERN} |
            {HOST_PATTERN}:{PORT_PATTERN}
        )
        (?![a-zA-Z0-9.@:-])
        """,
        re.VERBOSE | re.IGNORECASE,
    )

    @classmethod
    def extract_from_text(cls, text: str) -> list[str]:
        return [match.group(1) for match in cls.PROXY_REGEX.finditer(text)]

    @classmethod
    def parse_components(cls, proxy_str: str) -> dict:
        raw = proxy_str.strip()
        proto = "unknown"

        proto_match = re.match(r"^(https?|socks4a?|socks5h?)(?://|:)(.+)$", raw, re.IGNORECASE)
        if proto_match:
            proto = proto_match.group(1).lower()
            rest = proto_match.group(2)
        else:
            rest = raw

        user_pass = None
        host_port = rest

        if "@" in rest:
            left, right = rest.split("@", 1)
            if re.match(r"^[^:]+:\d+$", left):
                host_port, user_pass = left, right
            else:
                user_pass, host_port = left, right
        else:
            parts = rest.split(":")
            if len(parts) == 4:
                host_port = f"{parts[0]}:{parts[1]}"
                user_pass = f"{parts[2]}:{parts[3]}"

        host, port = host_port.rsplit(":", 1)
        return {
            "raw": raw,
            "proto": proto,
            "host": host,
            "port": port,
            "user_pass": user_pass,
        }

    @staticmethod
    def is_bogon_host(host: str) -> bool:
        try:
            ip = ipaddress.ip_address(host)
        except ValueError:
            return False

        if (
            ip.is_private
            or ip.is_loopback
            or ip.is_link_local
            or ip.is_multicast
            or ip.is_reserved
            or ip.is_unspecified
        ):
            return True

        cgnat = ipaddress.ip_network("100.64.0.0/10")
        return ip in cgnat

    @classmethod
    def normalize(cls, proxy_str: str, target_format: str = "original") -> str:
        if target_format == "original":
            return proxy_str.strip()

        parts = cls.parse_components(proxy_str)
        proto = parts["proto"] if parts["proto"] != "unknown" else "http"
        host_port = f"{parts['host']}:{parts['port']}"
        user_pass = parts["user_pass"]

        if target_format == "scheme://user:pass@host:port":
            return f"{proto}://{user_pass}@{host_port}" if user_pass else f"{proto}://{host_port}"
        if target_format == "host:port:user:pass":
            return f"{host_port}:{user_pass}" if user_pass else host_port
        if target_format == "host:port":
            return host_port

        return proxy_str.strip()


def process_text_items(
    items: list[tuple[str, str]],
    target_format: str = "original",
    dedup: bool = True,
    bogon_filter: bool = True,
) -> dict:
    all_proxies: list[str] = []
    by_proto: dict[str, list[str]] = {}
    seen_all: set[str] = set()
    seen_proto: dict[str, set[str]] = {}
    skipped_bogon = 0
    per_source_counts: dict[str, int] = {}

    for source_name, text in items:
        raw_found = ProxyExtractor.extract_from_text(text)
        source_count = 0

        for raw_p in raw_found:
            comp = ProxyExtractor.parse_components(raw_p)
            if bogon_filter and ProxyExtractor.is_bogon_host(comp["host"]):
                skipped_bogon += 1
                continue

            formatted = ProxyExtractor.normalize(raw_p, target_format)
            proto = comp["proto"]
            by_proto.setdefault(proto, [])
            seen_proto.setdefault(proto, set())

            if dedup:
                if formatted not in seen_all:
                    seen_all.add(formatted)
                    all_proxies.append(formatted)
                if formatted not in seen_proto[proto]:
                    seen_proto[proto].add(formatted)
                    by_proto[proto].append(formatted)
            else:
                all_proxies.append(formatted)
                by_proto[proto].append(formatted)

            source_count += 1

        per_source_counts[source_name] = source_count

    return {
        "all": all_proxies,
        "by_proto": by_proto,
        "skipped_bogon": skipped_bogon,
        "per_source_counts": per_source_counts,
    }


def collect_files(paths: list[Path], recursive: bool = True) -> list[Path]:
    files: list[Path] = []
    seen_files: set[Path] = set()
    allowed_ext = {".txt", ".log", ".csv", ".json", ".lst", ""}

    for p in paths:
        resolved = p.resolve()
        if resolved.is_file():
            if resolved not in seen_files:
                seen_files.add(resolved)
                files.append(resolved)
        elif resolved.is_dir():
            iterator = resolved.rglob("*") if recursive else resolved.glob("*")
            for item in sorted(iterator):
                res_item = item.resolve()
                if res_item.is_file() and item.suffix.lower() in allowed_ext and res_item not in seen_files:
                    seen_files.add(res_item)
                    files.append(res_item)
    return files


def write_outputs(
    result: dict,
    out_dir: Path,
    by_proto_files: bool = False,
    single_file_name: str = "cleaned_proxies.txt",
) -> list[Path]:
    out_dir.mkdir(parents=True, exist_ok=True)
    written: list[Path] = []

    if result["all"]:
        main_file = out_dir / single_file_name
        main_file.write_text("\n".join(result["all"]) + "\n", encoding="utf-8")
        written.append(main_file)

    if by_proto_files:
        for proto, plist in result["by_proto"].items():
            if plist:
                pfile = out_dir / f"{proto}.txt"
                pfile.write_text("\n".join(plist) + "\n", encoding="utf-8")
                written.append(pfile)

    return written


BaseWindow = TkinterDnD.Tk if HAS_DND else tk.Tk


class ProxyCleanerApp(BaseWindow):
    def __init__(self, initial_lang: str = "ru", initial_theme: str = "dark"):
        super().__init__()
        self.lang = initial_lang if initial_lang in TRANSLATIONS else "ru"
        self.theme_name = initial_theme if initial_theme in THEMES else "dark"

        self.geometry("800x620")
        self.minsize(720, 540)

        self.style = ttk.Style(self)
        self.style.theme_use("clam")

        self.selected_paths: list[Path] = []
        self.clipboard_chunks: list[tuple[str, str]] = []

        self._build_ui()
        self.apply_theme()
        self.apply_language()

        if HAS_DND:
            self.drop_target_register(DND_FILES)
            self.dnd_bind("<<Drop>>", self._on_drop)

    def tr(self, key: str, **kwargs) -> str:
        text = TRANSLATIONS[self.lang].get(key, key)
        return text.format(**kwargs) if kwargs else text

    def _build_ui(self):
        pad = {"padx": 14, "pady": 6}

        # Top toolbar: Language & Theme switcher
        top_bar = ttk.Frame(self)
        top_bar.pack(fill="x", padx=14, pady=(10, 2))

        self.lbl_app_header = ttk.Label(top_bar, text="Proxy Cleaner & Extractor", font=("Sans", 12, "bold"))
        self.lbl_app_header.pack(side="left")

        controls_right = ttk.Frame(top_bar)
        controls_right.pack(side="right")

        self.lbl_lang = ttk.Label(controls_right)
        self.lbl_lang.pack(side="left", padx=(0, 4))

        self.var_lang = tk.StringVar(value=self.lang.upper())
        cb_lang = ttk.Combobox(
            controls_right,
            textvariable=self.var_lang,
            state="readonly",
            width=5,
            values=["RU", "DE", "EN"],
        )
        cb_lang.pack(side="left", padx=(0, 12))
        cb_lang.bind("<<ComboboxSelected>>", self._on_lang_change)

        self.lbl_theme = ttk.Label(controls_right)
        self.lbl_theme.pack(side="left", padx=(0, 4))

        self.btn_theme_toggle = ttk.Button(controls_right, width=10, command=self.toggle_theme)
        self.btn_theme_toggle.pack(side="left")

        # Section 1: Sources
        self.src_frame = ttk.LabelFrame(self)
        self.src_frame.pack(fill="x", **pad)

        btn_row = ttk.Frame(self.src_frame)
        btn_row.pack(fill="x", padx=10, pady=8)

        self.btn_files = ttk.Button(btn_row, command=self.select_files)
        self.btn_files.pack(side="left", padx=(0, 6))

        self.btn_folder = ttk.Button(btn_row, command=self.select_folder)
        self.btn_folder.pack(side="left", padx=(0, 6))

        self.btn_paste = ttk.Button(btn_row, command=self.paste_from_clipboard)
        self.btn_paste.pack(side="left", padx=(0, 6))

        self.btn_clear = ttk.Button(btn_row, command=self.clear_selection)
        self.btn_clear.pack(side="left")

        self.lbl_selected = ttk.Label(self.src_frame, style="Muted.TLabel")
        self.lbl_selected.pack(anchor="w", padx=10, pady=(0, 8))

        # Section 2: Options
        self.opt_frame = ttk.LabelFrame(self)
        self.opt_frame.pack(fill="x", **pad)

        self.var_recursive = tk.BooleanVar(value=True)
        self.var_dedup = tk.BooleanVar(value=True)
        self.var_bogon = tk.BooleanVar(value=True)
        self.var_by_proto = tk.BooleanVar(value=True)

        self.chk_recursive = ttk.Checkbutton(
            self.opt_frame, variable=self.var_recursive, command=self._refresh_status_label
        )
        self.chk_recursive.pack(anchor="w", padx=10, pady=2)

        self.chk_dedup = ttk.Checkbutton(self.opt_frame, variable=self.var_dedup)
        self.chk_dedup.pack(anchor="w", padx=10, pady=2)

        self.chk_bogon = ttk.Checkbutton(self.opt_frame, variable=self.var_bogon)
        self.chk_bogon.pack(anchor="w", padx=10, pady=2)

        self.chk_proto = ttk.Checkbutton(self.opt_frame, variable=self.var_by_proto)
        self.chk_proto.pack(anchor="w", padx=10, pady=2)

        fmt_row = ttk.Frame(self.opt_frame)
        fmt_row.pack(fill="x", padx=10, pady=8)

        self.lbl_format = ttk.Label(fmt_row)
        self.lbl_format.pack(side="left", padx=(0, 8))

        self.var_format = tk.StringVar(value="original")
        ttk.Combobox(
            fmt_row,
            textvariable=self.var_format,
            state="readonly",
            width=32,
            values=[
                "original",
                "scheme://user:pass@host:port",
                "host:port:user:pass",
                "host:port",
            ],
        ).pack(side="left")

        # Run button
        self.btn_run = ttk.Button(self, style="Accent.TButton", command=self.process)
        self.btn_run.pack(pady=8, ipadx=22, ipady=5)

        # Section 3: Log
        self.log_frame = ttk.LabelFrame(self)
        self.log_frame.pack(fill="both", expand=True, padx=14, pady=(6, 12))

        self.log_box = tk.Text(self.log_frame, height=12, state="disabled", font=("Monospace", 9), relief="flat", bd=4)
        self.log_box.pack(fill="both", expand=True, padx=8, pady=8)

    def apply_theme(self):
        t = THEMES[self.theme_name]
        self.configure(bg=t["bg"])

        self.style.configure(".", background=t["bg"], foreground=t["fg"], bordercolor=t["border"])
        self.style.configure("TFrame", background=t["bg"])
        self.style.configure("TLabel", background=t["bg"], foreground=t["fg"])
        self.style.configure("Muted.TLabel", background=t["bg"], foreground=t["muted"])

        self.style.configure("TLabelframe", background=t["bg"], bordercolor=t["border"])
        self.style.configure("TLabelframe.Label", background=t["bg"], foreground=t["fg"], font=("Sans", 9, "bold"))

        self.style.configure("TCheckbutton", background=t["bg"], foreground=t["fg"])
        self.style.map("TCheckbutton", background=[("active", t["bg"])])

        self.style.configure("TButton", background=t["btn_bg"], foreground=t["fg"], padding=(8, 4))
        self.style.map("TButton", background=[("active", t["btn_hover"])])

        self.style.configure("Accent.TButton", background=t["accent"], foreground="#ffffff", font=("Sans", 10, "bold"))
        self.style.map("Accent.TButton", background=[("active", t["accent_hover"])])

        self.style.configure(
            "TCombobox",
            fieldbackground=t["entry_bg"],
            background=t["btn_bg"],
            foreground=t["fg"],
            arrowcolor=t["fg"],
        )
        self.style.map(
            "TCombobox",
            fieldbackground=[("readonly", t["entry_bg"])],
            selectbackground=[("readonly", t["entry_bg"])],
            selectforeground=[("readonly", t["fg"])],
        )

        self.log_box.configure(
            bg=t["log_bg"],
            fg=t["log_fg"],
            insertbackground=t["fg"],
            highlightthickness=1,
            highlightbackground=t["border"],
        )

        theme_btn_key = "theme_light" if self.theme_name == "dark" else "theme_dark"
        self.btn_theme_toggle.configure(text=self.tr(theme_btn_key))

    def toggle_theme(self):
        self.theme_name = "light" if self.theme_name == "dark" else "dark"
        self.apply_theme()

    def _on_lang_change(self, _event=None):
        selected = self.var_lang.get().lower()
        if selected in TRANSLATIONS:
            self.lang = selected
            self.apply_language()

    def apply_language(self):
        self.title(self.tr("title"))
        self.lbl_lang.configure(text=self.tr("lang_label"))
        self.lbl_theme.configure(text=self.tr("theme_label"))

        theme_btn_key = "theme_light" if self.theme_name == "dark" else "theme_dark"
        self.btn_theme_toggle.configure(text=self.tr(theme_btn_key))

        self.src_frame.configure(text=self.tr("sec_sources"))
        self.btn_files.configure(text=self.tr("btn_files"))
        self.btn_folder.configure(text=self.tr("btn_folder"))
        self.btn_paste.configure(text=self.tr("btn_paste"))
        self.btn_clear.configure(text=self.tr("btn_clear"))

        self.opt_frame.configure(text=self.tr("sec_options"))
        self.chk_recursive.configure(text=self.tr("chk_recursive"))
        self.chk_dedup.configure(text=self.tr("chk_dedup"))
        self.chk_bogon.configure(text=self.tr("chk_bogon"))
        self.chk_proto.configure(text=self.tr("chk_proto"))
        self.lbl_format.configure(text=self.tr("lbl_format"))

        self.btn_run.configure(text=self.tr("btn_run"))
        self.log_frame.configure(text=self.tr("sec_log"))
        self._refresh_status_label()

    def log(self, message: str):
        self.log_box.configure(state="normal")
        self.log_box.insert("end", message + "\n")
        self.log_box.see("end")
        self.log_box.configure(state="disabled")
        self.update_idletasks()

    def _refresh_status_label(self):
        dnd_hint = self.tr("dnd_on") if HAS_DND else self.tr("dnd_off")
        parts: list[str] = []

        if self.selected_paths:
            if len(self.selected_paths) == 1 and self.selected_paths[0].is_dir():
                folder = self.selected_paths[0]
                matched = collect_files([folder], recursive=self.var_recursive.get())
                parts.append(self.tr("folder_status", name=folder.name, count=len(matched)))
            else:
                files = collect_files(self.selected_paths, recursive=self.var_recursive.get())
                parts.append(self.tr("files_status", count=len(files)))

        if self.clipboard_chunks:
            parts.append(self.tr("clip_status", count=len(self.clipboard_chunks)))

        if not parts:
            self.lbl_selected.config(text=f"{self.tr('none_selected')} | {dnd_hint}")
        else:
            self.lbl_selected.config(text=" | ".join(parts) + f" | {dnd_hint}")

    def select_files(self):
        files = filedialog.askopenfilenames(
            title=self.tr("dlg_files"),
            filetypes=[(self.tr("dlg_filetype"), "*.txt *.log *.csv *.json *.lst *.*")],
        )
        if files:
            self.selected_paths = [Path(f) for f in files]
            self._refresh_status_label()
            self.log(self.tr("log_files", count=len(self.selected_paths)))

    def select_folder(self):
        folder = filedialog.askdirectory(title=self.tr("dlg_folder"))
        if folder:
            self.selected_paths = [Path(folder)]
            self._refresh_status_label()
            matched = collect_files(self.selected_paths, recursive=self.var_recursive.get())
            self.log(self.tr("log_folder", path=folder, count=len(matched)))

    def paste_from_clipboard(self):
        try:
            text = self.clipboard_get()
        except tk.TclError:
            messagebox.showwarning(self.tr("warn_clip_title"), self.tr("warn_clip_empty"))
            return

        if not text.strip():
            messagebox.showwarning(self.tr("warn_clip_title"), self.tr("warn_clip_ws"))
            return

        idx = len(self.clipboard_chunks) + 1
        self.clipboard_chunks.append((f"clipboard_{idx}.txt", text))
        self._refresh_status_label()
        preview_count = len(ProxyExtractor.extract_from_text(text))
        self.log(self.tr("log_clip", idx=idx, count=preview_count))

    def _on_drop(self, event):
        raw_paths = self.tk.splitlist(event.data)
        dropped = [Path(p) for p in raw_paths]
        if dropped:
            self.selected_paths.extend(dropped)
            self._refresh_status_label()
            files = collect_files(self.selected_paths, recursive=self.var_recursive.get())
            self.log(self.tr("log_dnd", added=len(dropped), total=len(files)))

    def clear_selection(self):
        self.selected_paths.clear()
        self.clipboard_chunks.clear()
        self._refresh_status_label()
        self.log(self.tr("log_clear"))

    def process(self):
        files = collect_files(self.selected_paths, recursive=self.var_recursive.get())
        if not files and not self.clipboard_chunks:
            messagebox.showwarning(self.tr("warn_title"), self.tr("warn_no_input"))
            return

        self.log_box.configure(state="normal")
        self.log_box.delete("1.0", "end")
        self.log_box.configure(state="disabled")

        items: list[tuple[str, str]] = []
        for f in files:
            try:
                items.append((f.name, f.read_text(encoding="utf-8", errors="ignore")))
            except Exception as e:
                self.log(self.tr("log_read_err", name=f.name, err=e))

        items.extend(self.clipboard_chunks)

        if self.selected_paths:
            base_dir = (
                self.selected_paths[0].parent
                if self.selected_paths[0].is_file()
                else self.selected_paths[0]
            )
            out_dir = base_dir / "cleaned_proxies"
        else:
            out_dir = Path.cwd() / "cleaned_proxies"

        res = process_text_items(
            items=items,
            target_format=self.var_format.get(),
            dedup=self.var_dedup.get(),
            bogon_filter=self.var_bogon.get(),
        )

        written = write_outputs(
            result=res,
            out_dir=out_dir,
            by_proto_files=self.var_by_proto.get(),
        )

        self.log(self.tr("log_summary_src", files=len(files), clips=len(self.clipboard_chunks)))
        for src_name, cnt in res["per_source_counts"].items():
            self.log(f"  - {src_name}: {cnt}")

        if res["skipped_bogon"]:
            self.log(self.tr("log_bogon", count=res["skipped_bogon"]))

        proto_summary = ", ".join(f"{k}: {len(v)}" for k, v in sorted(res["by_proto"].items()))
        self.log(self.tr("log_total", count=len(res["all"])))
        if proto_summary:
            self.log(self.tr("log_by_proto", summary=proto_summary))
        self.log(self.tr("log_out_dir", path=out_dir))
        for wf in written:
            self.log(self.tr("log_written", name=wf.name))

        messagebox.showinfo(
            self.tr("done_title"),
            self.tr("done_msg", total=len(res["all"]), bogon=res["skipped_bogon"]),
        )


def build_cli_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="proxy_cleaner.py",
        description="Offline utility for extracting, normalizing, and grouping proxies from files, folders, or stdin.",
        epilog=(
            "Examples:\n"
            "  python3 proxy_cleaner.py --gui --lang de --theme dark\n"
            "  python3 proxy_cleaner.py -i ./raw_logs -o ./out --by-proto\n"
            "  python3 proxy_cleaner.py -i list1.txt list2.log -f scheme://user:pass@host:port\n"
            "  cat dump.txt | python3 proxy_cleaner.py --stdin -o ./out\n"
        ),
        formatter_class=argparse.RawTextHelpFormatter,
    )
    parser.add_argument(
        "--gui",
        action="store_true",
        help="Launch graphical interface (default when no arguments are passed)",
    )
    parser.add_argument(
        "--lang",
        choices=["ru", "de", "en"],
        default="ru",
        help="GUI language: ru, de, or en (default: ru)",
    )
    parser.add_argument(
        "--theme",
        choices=["dark", "light"],
        default="dark",
        help="GUI color theme: dark or light (default: dark)",
    )
    parser.add_argument(
        "-i",
        "--input",
        nargs="+",
        type=Path,
        metavar="PATH",
        help="One or more files or folders containing raw text/logs",
    )
    parser.add_argument(
        "--stdin",
        action="store_true",
        help="Read raw text directly from standard input (stdin)",
    )
    parser.add_argument(
        "-o",
        "--output",
        type=Path,
        default=Path("./cleaned_proxies"),
        metavar="DIR",
        help="Output directory for cleaned files (default: ./cleaned_proxies)",
    )
    parser.add_argument(
        "-f",
        "--format",
        choices=["original", "scheme://user:pass@host:port", "host:port:user:pass", "host:port"],
        default="original",
        help="Output proxy format (default: original)",
    )
    parser.add_argument(
        "--no-recursive",
        action="store_true",
        help="Disable recursive directory scanning",
    )
    parser.add_argument(
        "--no-dedup",
        action="store_true",
        help="Disable proxy deduplication",
    )
    parser.add_argument(
        "--no-bogon",
        action="store_true",
        help="Disable filtering of private and reserved IPs (127.0.0.1, 10.x, 192.168.x, etc.)",
    )
    parser.add_argument(
        "--by-proto",
        action="store_true",
        help="Save separate files per protocol (http.txt, socks5.txt, unknown.txt, etc.)",
    )
    return parser


def run_cli(args: argparse.Namespace) -> int:
    items: list[tuple[str, str]] = []
    files: list[Path] = []

    if args.input:
        files = collect_files(args.input, recursive=not args.no_recursive)
        for f in files:
            try:
                items.append((f.name, f.read_text(encoding="utf-8", errors="ignore")))
            except Exception as e:
                print(f"[ERROR] Failed to read {f}: {e}", file=sys.stderr)

    if args.stdin:
        if sys.stdin.isatty():
            print("[WARN] --stdin flag passed, but stdin is empty or attached to terminal.", file=sys.stderr)
        else:
            stdin_data = sys.stdin.read()
            if stdin_data.strip():
                items.append(("stdin", stdin_data))

    if not items:
        print("[ERROR] No input data provided. Use -i/--input or --stdin, or run with -h.", file=sys.stderr)
        return 1

    res = process_text_items(
        items=items,
        target_format=args.format,
        dedup=not args.no_dedup,
        bogon_filter=not args.no_bogon,
    )
    written = write_outputs(
        result=res,
        out_dir=args.output,
        by_proto_files=args.by_proto,
    )

    print(f"Files processed: {len(files)} | Valid proxies: {len(res['all'])} | Dropped bogon: {res['skipped_bogon']}")
    if res["by_proto"]:
        summary = ", ".join(f"{k}={len(v)}" for k, v in sorted(res["by_proto"].items()))
        print(f"By protocol: {summary}")
    for wf in written:
        print(f"Saved: {wf}")

    return 0


def main():
    parser = build_cli_parser()

    if len(sys.argv) == 1:
        app = ProxyCleanerApp()
        app.mainloop()
        return

    args = parser.parse_args()
    if args.gui:
        app = ProxyCleanerApp(initial_lang=args.lang, initial_theme=args.theme)
        app.mainloop()
        return

    sys.exit(run_cli(args))


if __name__ == "__main__":
    main()
