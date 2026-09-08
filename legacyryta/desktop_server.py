"""LegacyRyta Desktop Server Entrypoint.

This module serves as the standalone sidecar server invoked by the Tauri
desktop shell. It allocates an available local port, emits an unbuffered
handshake signal to stdout ('LEGACYRYTA_READY:http://127.0.0.1:<PORT>'),
and launches the FastAPI application with Uvicorn.
"""

import argparse
import os
import socket
import sys
import threading
import time
import uvicorn

from legacyryta.gui.server import app


def find_free_port(preferred: int = 25887) -> int:
    """Check if the preferred port is free; if not, find an available ephemeral port."""
    # First try preferred port
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        try:
            s.bind(('127.0.0.1', preferred))
            return preferred
        except OSError:
            pass

    # Find an open port
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.bind(('127.0.0.1', 0))
        return s.getsockname()[1]


def parent_watchdog(parent_pid: int | None):
    """Monitor parent PID if provided; exit if parent process terminates."""
    if not parent_pid or parent_pid <= 0:
        return

    def _monitor():
        while True:
            time.sleep(2)
            try:
                # Signal 0 checks if process exists without killing it (POSIX)
                if sys.platform != 'win32':
                    os.kill(parent_pid, 0)
                else:
                    import ctypes
                    kernel32 = ctypes.windll.kernel32
                    handle = kernel32.OpenProcess(0x1000, False, parent_pid)  # PROCESS_QUERY_LIMITED_INFORMATION
                    if not handle:
                        break
                    kernel32.CloseHandle(handle)
            except (OSError, ProcessLookupError):
                # Parent exited, terminate sidecar gracefully
                os._exit(0)

    t = threading.Thread(target=_monitor, daemon=True, name="ParentWatchdog")
    t.start()


def main():
    parser = argparse.ArgumentParser(description="LegacyRyta Desktop Sidecar Server")
    parser.add_argument("--host", default="127.0.0.1", help="Host interface to bind to")
    parser.add_argument("-p", "--port", type=int, default=None, help="Specific port (default: auto-find free port)")
    parser.add_argument("--parent-pid", type=int, default=None, help="Parent process ID to monitor")
    args = parser.parse_args()

    port = args.port if args.port else find_free_port()
    url = f"http://{args.host}:{port}"

    # Start parent watchdog if parent_pid passed
    if args.parent_pid:
        parent_watchdog(args.parent_pid)

    # Print unbuffered handshake signal for Tauri Rust shell to capture
    print(f"LEGACYRYTA_READY:{url}", flush=True)

    # Launch Uvicorn with the FastAPI application instance
    uvicorn.run(
        app,
        host=args.host,
        port=port,
        log_level="warning",
        access_log=False,
    )


if __name__ == "__main__":
    main()
