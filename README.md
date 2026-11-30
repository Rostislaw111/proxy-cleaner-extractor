# 🛡️ Proxy Cleaner & Extractor

![Python](https://img.shields.io/badge/Python-3.10%2B-blue?logo=python&logoColor=white)
![Platform](https://img.shields.io/badge/Platform-Linux%20%7C%20Windows%20%7C%20macOS-lightgrey)
![License](https://img.shields.io/badge/License-MIT-green)
![UI](https://img.shields.io/badge/Interface-CLI%20%2B%20GUI%20(Dark%2FLight)-blueviolet)

**Proxy Cleaner & Extractor** is a fast, offline Python utility (CLI + GUI) for extracting, filtering, deduplicating, and normalizing proxy lists from messy logs, text dumps, folders, and clipboard snippets.

> 🇩🇪 **Deutsch:** Eine schnelle Offline-Python-Anwendung (CLI & GUI) zum Extrahieren, Filtern, Deduplizieren und Normalisieren von Proxy-Listen aus Logs, Textdateien, Ordnern und der Zwischenablage.

---

## ✨ Features / Funktionen

- **Smart Multi-Format Extraction:** Parses 10+ proxy formats (`http`, `https`, `socks4`, `socks4a`, `socks5`, `socks5h`) with or without `user:pass` authentication from unstructured text.
- **Bogon IP Filtering:** Automatically drops loopback, private, link-local, multicast, and CGNAT ranges (`127.0.0.0/8`, `10.0.0.0/8`, `192.168.0.0/16`, `100.64.0.0/10`, etc.).
- **Format Normalization:** Convert mixed lists into a unified format:
  - `original`
  - `scheme://user:pass@host:port`
  - `host:port:user:pass`
  - `host:port`
- **Protocol Grouping:** Optionally splits cleaned proxies into separate files (`http.txt`, `socks5.txt`, `unknown.txt`, etc.).
- **Dual Mode (GUI & CLI):**
  - **GUI:** Dark & Light themes, multilingual support (**RU / DE / EN**), clipboard import, and Drag-and-Drop support.
  - **CLI:** Pipe-friendly (`--stdin`), batch folder scanning, and scriptable flags.

---

## 🚀 Installation

No mandatory third-party packages are required (uses Python's standard library).
Optional dependency for **Drag-and-Drop** in GUI mode:

```bash
git clone [https://github.com/Rostislaw111/proxy-cleaner-extractor.git](https://github.com/Rostislaw111/proxy-cleaner-extractor.git)
cd proxy-cleaner-extractor

# Optional: enable Drag-and-Drop support
pip install tkinterdnd2

# (Note for Linux users: make sure python3-tk is installed via your package manager, e.g. sudo apt install python3-tk).
```
---

## 💻 Usage / Verwendung

1. **Graphical Interface (GUI)**

- Run without arguments to launch the **GUI** (defaults to Dark theme):

```bash
python3 proxy_cleaner.py
```
- Or specify initial language and theme:

```bash
python3 proxy_cleaner.py --gui --lang de --theme dark
python3 proxy_cleaner.py --gui --lang en --theme light
```
2. **Command Line Interface (CLI)**

- Process a directory recursively and split output by protocol:

```bash
python3 proxy_cleaner.py -i ./raw_logs -o ./cleaned_proxies --by-proto
```

- Normalize multiple files into `scheme://user:pass@host:port`:

```bash
python3 proxy_cleaner.py -i list1.txt list2.log -f scheme://user:pass@host:port
```

- Read directly from `stdin`:

```bash
cat dump.txt | python3 proxy_cleaner.py --stdin -o ./out
```

## ⚙️ CLI Options

| Flag | Description |
| ----- | ----- |
| `--gui` | Force launch the graphical user interface |
| `--lang {ru,de,en}` | Set GUI language (`ru`, `de`, `en`) |
| `--theme {dark,light}` | Set GUI color theme (`dark`, `light`) |
| `-i, --input PATH [...]` | One or more input files or directories |
| `--stdin` | Read raw text from standard input |
| `-o, --output DIR` | Output directory (default: ./cleaned_proxies) |
| `-f, --format FORMAT` | Target format (original, scheme://user:pass@host:port, host:port:user:pass, host:port) |
| `--no-recursive` | Do not scan subdirectories |
| `--no-dedup` | Keep duplicate entries |
| `--no-bogon` | Disable Bogon/private IP filtering |
| `--by-proto` | Export separate .txt files per protocol |

## 📄 License

Distributed under the MIT License. See LICENSE for more information.

Рекомендуемая структура репозитория на GitHub:
* `proxy_cleaner.py` — основной исполняемый файл[cite: 1].
* `README.md` — документация выше.
* `requirements.txt` — одна строка `tkinterdnd2` (опциональная зависимость)[cite: 1].
* `.gitignore` — добавить `__pycache__/`, `*.pyc`, `cleaned_proxies/`[cite: 1].

