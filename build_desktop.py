import os
import sys
import PyInstaller.__main__

def build_app():
    print("Building LegacyRyta Studio standalone application...")
    
    # Define absolute paths
    base_dir = os.path.dirname(os.path.abspath(__file__))
    static_dir = os.path.join(base_dir, "legacyryta", "gui", "static")
    
    if not os.path.exists(static_dir):
        print(f"Error: Static directory not found at {static_dir}")
        sys.exit(1)
        
    # PyInstaller arguments
    args = [
        'desktop.py',                   # Entrypoint script
        '--name=LegacyRytaStudio',      # Executable name
        '--onefile',                    # Package into a single file
        '--clean',                      # Clean cache before build
        # Add static resources path mapping (src:dest)
        f'--add-data={static_dir}{os.pathsep}legacyryta/gui/static',
    ]
    
    # Run PyInstaller
    PyInstaller.__main__.run(args)
    print("\nBuild completed successfully! Executable can be found in the 'dist/' directory.")

if __name__ == "__main__":
    build_app()
