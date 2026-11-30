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
pip install tkinterdnd2```

(Note for Linux users: make sure python3-tk is installed via your package manager, e.g. sudo apt install python3-tk).

💻 Usage / Verwendung
1. Graphical Interface (GUI)

Run without arguments to launch the GUI (defaults to Dark theme):
