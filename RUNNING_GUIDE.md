# LegacyRyta Studio — Running & Operations Guide

This guide provides instructions on how to configure, run, and verify LegacyRyta from the command line and the Web GUI interface.

---

## 1. System Prerequisites

Ensure you have the following installed on your system:
* **Python 3.10+** (along with `pip` and virtual environment support)
* **Typst CLI**: The document layout compiler. It must be accessible in your system's `PATH`. Install it via your package manager:
  ```bash
  # Linux (Ubuntu/Debian) via Cargo
  cargo install typst-cli
  
  # Or download direct binaries from: https://github.com/typst/typst
  ```
* **Ghostscript** (Optional, required only for `PDF/X-1a` commercial printing exports):
  ```bash
  sudo apt-get install ghostscript
  ```

---

## 2. Setup & Installation

Clone the repository and initialize the Python virtual environment:

```bash
# 1. Create a virtual environment
python3 -m venv .venv

# 2. Activate the virtual environment
source .venv/bin/activate

# 3. Install required package dependencies
pip install -r requirements.txt
```

The standard dependencies installed via `requirements.txt` are:
* `pydantic` (AST data structures serialization)
* `markdown` & `pymdown-extensions` (Markdown compilation and parsing)
* `python-docx` (DOCX import)
* `fastapi` & `uvicorn` (GUI backend server)
* `typst` (Python Typst compiler wrapper)
* `pytest` (Testing suite)

---

## 3. Running the Web GUI Editor

The Web GUI provides a responsive, visual dashboard to manage book properties, upload cover pages, configure styling presets, manage front/back matter pages, write chapters, and export digital assets.

### Command to Start the GUI Server:
```bash
python -m legacyryta.cli gui
```

### Modern Frontend (Vite + Svelte 5) Development:
The GUI is built using high-performance **Svelte 5 + Vite**. If you wish to modify or develop the frontend with instant Hot Module Replacement (HMR):
```bash
# 1. Navigate to the frontend directory
cd legacyryta/gui/frontend

# 2. Run the Vite dev server with backend API proxy
npm run dev

# 3. Build for production (outputs directly to legacyryta/gui/dist)
npm run build
```

FastAPI automatically serves the production bundle from `legacyryta/gui/dist` when starting the server via `python -m legacyryta.cli gui`.

### Advanced GUI Arguments:
* `--host`: Interface to bind the server to (default: `127.0.0.1`).
* `-p` or `--port`: Port number to listen on (default: `8000`).
* `--no-browser`: Prevents the script from automatically opening the browser tab.

**Example Command (custom port and host):**
```bash
python -m legacyryta.cli gui --host 0.0.0.0 --port 8080 --no-browser
```

Once started, open your web browser and navigate to:
**`http://127.0.0.1:8000`**


---

## 4. Running the CLI Compiler

If you prefer to compile documents directly from the terminal without using the GUI, the LegacyRyta CLI provides a fast compiler utility.

### Command Syntax:
```bash
python -m legacyryta.cli compile -i <input_path> -o <output_path> -t <target> [-p <preset>]
```

### Compiler Options:
* `-i`, `--input`: Path to the raw manuscript. Supports Markdown (`.md`) and Word (`.docx`) files.
* `-o`, `--output`: Path to save the compiled file (e.g. `output.pdf` or `book.epub`).
* `-t`, `--target`: Document compilation target:
  * `print`: Generates a standard print PDF using margins, crop marks, and running headers/footers.
  * `ecopy`: Generates a digital interactive PDF optimized for reading on screens (no crop marks, clickable links, etc.).
  * `epub`: Generates a validated `EPUB3` digital book package.
* `-p`, `--preset`: Overrides the theme preset specified in the document front matter. Choices: `classic`, `christian`, `inspirational`, `modern`, `academic`.

### Compilation Examples:

**1. Compile Markdown into Print PDF:**
```bash
python -m legacyryta.cli compile -i agent-files/sample.md -o output_print.pdf -t print
```

**2. Compile DOCX into an E-Book (EPUB3):**
```bash
python -m legacyryta.cli compile -i agent-files/sample.docx -o output_book.epub -t epub
```

**3. Compile Markdown with a specific styling preset:**
```bash
python -m legacyryta.cli compile -i agent-files/sample.md -o output_modern.pdf -t ecopy -p modern
```

---

## 5. Running the Automated Test Suite

LegacyRyta utilizes `pytest` to verify all domain models, parsers, and compilers are stable.

Execute the test suite using:
```bash
pytest
```

To run tests with detailed verbosity:
```bash
pytest -v
```

This runs all 13 pipeline tests, ensuring:
* Markdown and DOCX manuscripts parse correctly into the unified AST.
* Comments are preserved in AST but stripped from output files.
* Table structures are parsed and typeset correctly.
* Page numbering transitions and TOC generation operate deterministically.
* GUI REST endpoints run cleanly.
