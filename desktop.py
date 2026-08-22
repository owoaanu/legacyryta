import sys
import os
import socket
import threading
import uvicorn
import webbrowser
import time

def find_free_port() -> int:
    """Finds a free port on localhost to run the API backend."""
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    s.bind(('127.0.0.1', 0))
    port = s.getsockname()[1]
    s.close()
    return port

def start_backend(port: int):
    """Runs uvicorn FastAPI backend on the specified port."""
    from legacyryta.gui.server import app
    # Run with log_level="warning" to keep standard output clean
    uvicorn.run(app, host="127.0.0.1", port=port, log_level="warning")

def main():
    port = find_free_port()
    
    # 1. Start the uvicorn backend in a background daemon thread
    t = threading.Thread(target=start_backend, args=(port,), daemon=True)
    t.start()
    
    # 2. Wait briefly to let the uvicorn server boot up
    time.sleep(0.8)
    
    # 3. Open the GUI in the default system web browser
    url = f"http://127.0.0.1:{port}"
    print("=" * 60)
    print(f"LegacyRyta Studio is running at: {url}")
    print("Press Ctrl+C in this terminal window to shut down the application.")
    print("=" * 60)
    
    webbrowser.open(url)
    
    # 4. Keep main thread alive to serve requests
    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        print("\nShutting down LegacyRyta Studio...")
        sys.exit(0)

if __name__ == "__main__":
    main()
