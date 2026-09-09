#!/usr/bin/env python3
"""Build the LegacyRyta Python Sidecar binary for Tauri.

This script runs PyInstaller on `legacyryta/desktop_server.py` and produces
a standalone binary named according to Tauri's sidecar naming convention:
`legacyryta/gui/frontend/src-tauri/bin/legacyryta-core-<target-triple>[.exe]`
"""

import os
import shutil
import subprocess
import sys
import PyInstaller.__main__


def get_target_triple() -> str:
    """Retrieve the rustc host target triple (e.g. x86_64-unknown-linux-gnu)."""
    try:
        output = subprocess.check_output(["rustc", "-vV"], text=True)
        for line in output.splitlines():
            if line.startswith("host:"):
                return line.split(":", 1)[1].strip()
    except Exception as e:
        print(f"Warning: Could not determine target triple from rustc ({e}). Falling back to platform detection.")

    # Fallback heuristics
    import platform
    machine = platform.machine().lower()
    system = platform.system().lower()

    if machine in ["x86_64", "amd64"]:
        arch = "x86_64"
    elif machine in ["arm64", "aarch64"]:
        arch = "aarch64"
    else:
        arch = machine

    if system == "linux":
        return f"{arch}-unknown-linux-gnu"
    elif system == "darwin":
        return f"{arch}-apple-darwin"
    elif system == "windows":
        return f"{arch}-pc-windows-msvc"
    return f"{arch}-{system}"


def build_sidecar():
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    target_triple = get_target_triple()
    ext = ".exe" if sys.platform == "win32" else ""

    print("=" * 60)
    print(f"Building LegacyRyta Python Sidecar for Target: {target_triple}")
    print("=" * 60)

    # Destination directory inside src-tauri
    bin_dir = os.path.join(base_dir, "legacyryta", "gui", "frontend", "src-tauri", "bin")
    os.makedirs(bin_dir, exist_ok=True)

    dest_binary_name = f"legacyryta-core-{target_triple}{ext}"
    dest_path = os.path.join(bin_dir, dest_binary_name)

    # Path to static frontend dist and static assets
    dist_dir = os.path.join(base_dir, "legacyryta", "gui", "dist")
    static_dir = os.path.join(base_dir, "legacyryta", "gui", "static")
    entrypoint = os.path.join(base_dir, "legacyryta", "desktop_server.py")

    pyinstaller_args = [
        entrypoint,
        "--name=legacyryta-core",
        "--onefile",
        "--clean",
        "--noconfirm",
        # Hidden imports needed for runtime
        "--hidden-import=uvicorn",
        "--hidden-import=uvicorn.logging",
        "--hidden-import=uvicorn.loops",
        "--hidden-import=uvicorn.loops.auto",
        "--hidden-import=uvicorn.protocols",
        "--hidden-import=uvicorn.protocols.http",
        "--hidden-import=uvicorn.protocols.http.auto",
        "--hidden-import=uvicorn.protocols.websockets",
        "--hidden-import=uvicorn.protocols.websockets.auto",
        "--hidden-import=uvicorn.lifespan",
        "--hidden-import=uvicorn.lifespan.on",
        "--hidden-import=fastapi",
        "--hidden-import=starlette",
        "--hidden-import=typst",
        "--hidden-import=ebooklib",
        "--hidden-import=ebooklib.epub",
        "--hidden-import=pydantic",
        "--hidden-import=pydantic_core",
        "--hidden-import=google.genai",
        "--hidden-import=legacyryta",
        "--hidden-import=legacyryta.gui.server",
        "--hidden-import=legacyryta.parser.md_parser",
        "--hidden-import=legacyryta.parser.docx_parser",
        "--hidden-import=legacyryta.parser.typography",
        "--hidden-import=legacyryta.print_engine.typst_builder",
        "--hidden-import=legacyryta.epub_engine.epub_builder",
        "--hidden-import=legacyryta.preflight.pod_validator",
        "--hidden-import=legacyryta.preflight.style_checker",
        "--hidden-import=legacyryta.analytics.reading_stats",
        "--hidden-import=legacyryta.calculator.print_cost",
        "--hidden-import=legacyryta.cover.cover_generator",
        "--hidden-import=legacyryta.distribution.kdp_packager",
        "--hidden-import=legacyryta.collaboration.session_hub",
        "--distpath", os.path.join(base_dir, "build", "sidecar_dist"),
        "--workpath", os.path.join(base_dir, "build", "sidecar_work"),
    ]

    # Include dist folder if it exists (compiled frontend)
    if os.path.exists(dist_dir):
        pyinstaller_args.append(f"--add-data={dist_dir}{os.pathsep}legacyryta/gui/dist")

    # Include static folder if it exists (fonts, assets)
    if os.path.exists(static_dir):
        pyinstaller_args.append(f"--add-data={static_dir}{os.pathsep}legacyryta/gui/static")

    # Collect all dynamic library dependencies for typst
    try:
        import typst
        typst_dir = os.path.dirname(typst.__file__)
        pyinstaller_args.append(f"--add-data={typst_dir}{os.pathsep}typst")
    except ImportError:
        print("Note: typst package not directly importable during build inspection.")

    print(f"Executing PyInstaller with {len(pyinstaller_args)} arguments...")
    PyInstaller.__main__.run(pyinstaller_args)

    # Locate generated binary
    built_binary = os.path.join(base_dir, "build", "sidecar_dist", f"legacyryta-core{ext}")
    if not os.path.exists(built_binary):
        print(f"Error: Expected binary not found at {built_binary}", file=sys.stderr)
        sys.exit(1)

    # Copy to src-tauri/bin/<target-triple>
    print(f"Copying sidecar binary to {dest_path}...")
    if os.path.exists(dest_path):
        try:
            os.remove(dest_path)
        except Exception as e:
            print(f"Note: Could not pre-remove {dest_path} ({e}), attempting direct copy...")
    shutil.copy2(built_binary, dest_path)
    os.chmod(dest_path, 0o755)

    print("\n" + "=" * 60)
    print(f"Sidecar successfully created at:")
    print(f" -> {dest_path}")
    print("=" * 60)


if __name__ == "__main__":
    build_sidecar()
