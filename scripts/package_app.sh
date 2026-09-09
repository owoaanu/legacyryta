#!/usr/bin/env bash
set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ROOT_DIR="$(cd "${SCRIPT_DIR}/.." && pwd)"
FRONTEND_DIR="${ROOT_DIR}/legacyryta/gui/frontend"

echo "============================================================"
echo " LegacyRyta Studio Desktop Packaging Pipeline (Tauri v2)    "
echo "============================================================"

# 1. Check Python Virtual Environment
if [ -f "${ROOT_DIR}/.venv/bin/python" ]; then
    PYTHON="${ROOT_DIR}/.venv/bin/python"
elif command -v python3 &>/dev/null; then
    PYTHON="python3"
else
    echo "Error: Python 3 not found."
    exit 1
fi

echo "[1/4] Checking environment..."
echo " -> Python: $($PYTHON --version)"
echo " -> Rust: $(rustc --version)"
echo " -> Node: $(node --version)"

# 2. Build Svelte 5 Frontend
echo ""
echo "[2/4] Compiling frontend assets..."
cd "${FRONTEND_DIR}"
if [ ! -d "${FRONTEND_DIR}/node_modules/@tauri-apps" ]; then
    echo "Installing frontend dependencies..."
    npm install
fi
npm run build

# 3. Build Python Sidecar Binary
echo ""
echo "[3/4] Freezing Python backend sidecar (PyInstaller)..."
cd "${ROOT_DIR}"
$PYTHON scripts/build_sidecar.py

# 4. Compile Tauri Desktop Bundle
echo ""
echo "[4/4] Building Tauri native installer and bundle..."
cd "${FRONTEND_DIR}"

if [[ "$OSTYPE" == "linux-gnu"* ]]; then
    if ! pkg-config --exists webkit2gtk-4.1 2>/dev/null && ! pkg-config --exists webkit2gtk-4.0 2>/dev/null; then
        echo "------------------------------------------------------------"
        echo " Warning: Missing Linux system dev libraries for Tauri.    "
        echo " Tauri requires WebKit2GTK and librsvg headers on Linux.   "
        echo " To build locally on Ubuntu/Debian, please run:             "
        echo "   sudo apt update && sudo apt install -y \\"
        echo "     libwebkit2gtk-4.1-dev libgtk-3-dev librsvg2-dev \\"
        echo "     libayatana-appindicator3-dev libssl-dev build-essential"
        echo " (Note: In GitHub Actions CI/CD, these are installed automatically)"
        echo "------------------------------------------------------------"
        exit 1
    fi
fi

npm run desktop:build

echo ""
echo "============================================================"
echo " Build Succeeded! Installers generated in:                  "
echo " ${FRONTEND_DIR}/src-tauri/target/release/bundle/           "
echo "============================================================"
