# LegacyRyta Studio Packaging Options

This document outlines the three primary strategies for packaging the LegacyRyta python-based publications studio into a standalone installer or executable application that can be easily distributed to non-technical users.

---

## Approach 1: PyInstaller + PyWebView (Selected Approach)
This approach wraps the FastAPI server and static frontend assets into a native desktop window using the `pywebview` library, compiled into a single executable using PyInstaller.

### Architecture
- **Desktop Wrapper (`desktop.py`)**: Launches the FastAPI server on a background thread using a dynamically allocated free local port, and opens a native WebKit/Chromium window pointing to the local host.
- **PyInstaller Bundler**: Packages the Python interpreter, required library binaries (including the native `typst` Rust bindings), and static HTML/CSS/JS files into a single, standalone executable.
- **Persistent User Assets**: Custom fonts downloaded from Google Fonts are stored in the user's home directory (`~/.legacyryta/fonts` on Linux, `%APPDATA%\LegacyRyta\fonts` on Windows) so they survive builds and app closures.

### Pros
- **Single Executable**: Standard `.exe` or executable file that can be distributed directly to users.
- **Small Footprint**: Far lighter than Electron (~25MB packed vs 120MB+).
- **Offline Typst Compiler**: Python bindings compile Typst to PDF natively inside the process; no external compiler CLI installation needed.
- **Pure Python**: Minimal development overhead (no Node.js or Javascript desktop wrappers needed).

### Cons
- **Platform Web Views**: Uses the platform's native web engine (WebKit on macOS/Linux, WebView2/Edge on Windows). Minor CSS rendering differences could arise, although modern engines are highly standards-compliant.

---

## Approach 2: Standard Python Package (Wheel / CLI)
Package the application as a standard Python package wheel and distribute it on PyPI or local files.

### Architecture
- Configure a standard `pyproject.toml` definition.
- Expose the command-line interface entry point `legacyryta = "legacyryta.cli:main"`.
- When the user runs `legacyryta gui`, it opens the server and automatically opens their default system browser tab.

### Pros
- **Standard Process**: Standard, robust Python library packaging.
- **Tiny Size**: Extremely fast to install/update (~300KB code size).

### Cons
- **Developer-Centric**: Requires the end user to have Python 3 and `pip` or `pipx` pre-installed and configured on their system. Not suitable for general non-technical authors.

---

## Approach 3: Electron / Tauri Frontend + PyInstaller Sidecar
Create a fully customized desktop app shell in Electron (Node.js/Chromium) or Tauri (Rust/Webview2), packaging the Python server as an internal executable sidecar.

### Architecture
- **Frontend App**: Electron or Tauri loads the UI and handles OS integration (menus, window frames, installers).
- **Backend Sidecar**: The Python server is compiled using PyInstaller into an internal binary. When the desktop app opens, it spawns this binary as a background child process, communicating over HTTP.

### Pros
- **Maximum Polish**: Complete control over installers, desktop icons, auto-updating, menus, and window Chrome.
- **Consistency**: Under Electron, the exact same Chromium version is guaranteed for all clients.

### Cons
- **High Complexity**: Large codebase overhead, double the dependencies (Node + Python), and heavy download footprint.
