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
npx tauri build

echo ""
echo "============================================================"
echo " Build Succeeded! Installers generated in:                  "
echo " ${FRONTEND_DIR}/src-tauri/target/release/bundle/           "
echo "============================================================"
