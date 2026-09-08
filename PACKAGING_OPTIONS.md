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

## Approach 3: Tauri v2 Native Desktop Shell + PyInstaller Sidecar (Primary Multi-OS Solution)
Creates a lightweight, polished, native desktop application using **Tauri v2 (Rust + native system Webview)** and a **PyInstaller-frozen Python sidecar** (`legacyryta-core`).

### Architecture
- **Desktop Shell (`src-tauri/`)**: Built with Rust & Tauri v2. Provides native window management, high-DPI scaling, native menus, dock icons, and automatic cleanup of child processes upon exit.
- **Python Sidecar (`legacyryta/desktop_server.py`)**: Packaged via PyInstaller into an OS-native binary (`legacyryta-core-<target-triple>`). Discovers an open port on localhost, emits a handshake to Tauri, and launches the FastAPI backend without requiring Python or Node.js on the client's OS.
- **Frontend App**: Built with Svelte 5 + Vite, rendered inside the native system webview with full offline capability.
- **Multi-OS Installer Output**:
  - **Linux**: Debian packages (`.deb`) and portable `.AppImage`
  - **Windows**: Microsoft Installer (`.msi`) and NSIS installer (`.exe`)
  - **macOS**: Apple Disk Image (`.dmg`) and `.app` bundles

### How to Build
```bash
# Automated single-command build:
./scripts/package_app.sh

# Or step-by-step:
npm --prefix legacyryta/gui/frontend run build
python scripts/build_sidecar.py
npm --prefix legacyryta/gui/frontend run desktop:build
```

### Automated CI/CD
A GitHub Actions workflow is located in `.github/workflows/desktop-release.yml` to automatically compile native installers for Ubuntu, Windows, and macOS on every release tag.

### Pros
- **True Standalone**: Zero dependencies on the target computer. Works completely offline.
- **Ultra-light Footprint**: Uses the OS native web engine (WebKit / WebView2); binary size is a fraction of Electron.
- **Robust Multi-OS Installers**: Native `.deb`, `.AppImage`, `.msi`, `.exe`, and `.dmg`.
- **Zero Orphan Processes**: Process supervision guarantees clean sidecar termination when the window closes.
