import os
import sys
import re
import subprocess
import shutil
import json
import zipfile
import io
import tempfile
import glob
import urllib.request
from datetime import datetime
from typing import Dict, Any, List, Optional

from fastapi import FastAPI, UploadFile, File, HTTPException, WebSocket, WebSocketDisconnect
from fastapi.responses import HTMLResponse, FileResponse, StreamingResponse
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

from legacyryta.models.ast import BookAST, Chapter, Metadata, StyleConfig, TOCItem, Footnote, CodeBlock, PageBreak, StoryBible
from legacyryta.parser.md_parser import parse_markdown_to_ast
from legacyryta.parser.docx_parser import parse_docx_to_ast
from legacyryta.print_engine.typst_builder import compile_pdf
from legacyryta.epub_engine.epub_builder import compile_epub
from legacyryta.styles.presets import PRESETS, get_preset
from legacyryta.parser.typography import polish_ast_typography

from legacyryta.paths import get_fonts_dir, get_presets_path, get_autosave_path, get_downloads_dir, get_build_dir, get_static_fonts_dir

app = FastAPI(title="LegacyRyta Publications Engine API")

# Mount dist files directory if built by Vite
dist_dir = os.path.join(os.path.dirname(__file__), "dist")
dist_assets = os.path.join(dist_dir, "assets")
if os.path.exists(dist_assets):
    app.mount("/assets", StaticFiles(directory=dist_assets), name="assets")

# Synchronize bundled static fonts into persistent fonts_dir
fonts_dir = get_fonts_dir()
static_fonts_dir = get_static_fonts_dir()
if os.path.exists(static_fonts_dir):
    for font_file in glob.glob(os.path.join(static_fonts_dir, "*.*")):
        dest_file = os.path.join(fonts_dir, os.path.basename(font_file))
        if not os.path.exists(dest_file):
            try:
                shutil.copy2(font_file, dest_file)
            except Exception:
                pass

# Mount persistent fonts directory before static files directory
app.mount("/static/fonts", StaticFiles(directory=fonts_dir), name="fonts")

# Mount static files directory
static_dir = os.path.join(os.path.dirname(__file__), "static")
os.makedirs(static_dir, exist_ok=True)
app.mount("/static", StaticFiles(directory=static_dir), name="static")

PRESETS_FILE = get_presets_path()
AUTOSAVE_FILE = get_autosave_path()

# Enable CORS for local dev
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

def atomic_write_file(filepath: str, content: str):
    """Writes content to a temporary file and atomically renames to target filepath."""
    dir_name = os.path.dirname(filepath)
    os.makedirs(dir_name, exist_ok=True)
    tmp_file = f"{filepath}.tmp"
    with open(tmp_file, "w", encoding="utf-8") as f:
        f.write(content)
    os.replace(tmp_file, filepath)

def load_custom_presets() -> Dict[str, Any]:
    if os.path.exists(PRESETS_FILE):
        try:
            with open(PRESETS_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            pass
    return {}

def save_custom_presets(custom_presets: Dict[str, Any]):
    atomic_write_file(PRESETS_FILE, json.dumps(custom_presets, indent=2))

@app.get("/", response_class=HTMLResponse)
def read_index():
    """Serves the main GUI dashboard (Vite + Svelte 5 bundle with fallback to legacy static)."""
    dist_html = os.path.join(dist_dir, "index.html")
    if os.path.exists(dist_html):
        with open(dist_html, "r", encoding="utf-8") as f:
            return f.read()

    static_html = os.path.join(static_dir, "index.html")
    if os.path.exists(static_html):
        with open(static_html, "r", encoding="utf-8") as f:
            return f.read()

    raise HTTPException(status_code=404, detail="GUI index.html not found")


def sanitize_filename(name: str) -> str:
    """Sanitizes document title for safe filename generation across OS platforms."""
    cleaned = re.sub(r'[<>:"/\\|?*\x00-\x1f]', '', name).strip()
    cleaned = re.sub(r'\s+', '_', cleaned)
    return cleaned or "manuscript"

class SaveBuildRequest(BaseModel):
    ast_data: BookAST
    target: str = "print"
    output_dir: Optional[str] = None
    custom_filename: Optional[str] = None

class SystemPathRequest(BaseModel):
    filepath: Optional[str] = None
    path: Optional[str] = None

    def get_path(self) -> str:
        return (self.filepath or self.path or "").strip()

@app.post("/api/parse")
async def parse_manuscript(file: UploadFile = File(...)):
    """Uploads and parses a manuscript (.md, .docx, or .txt) to return a unified BookAST."""
    raw_name = file.filename or "manuscript.md"
    filename = raw_name.lower()
    content = await file.read()
    
    ext = os.path.splitext(filename)[1]
    if not ext:
        ext = ".docx" if filename.endswith(".docx") else ".md"
        
    with tempfile.NamedTemporaryFile(delete=False, suffix=ext) as tmp:
        tmp.write(content)
        tmp_path = tmp.name
        
    try:
        if filename.endswith(".docx"):
            ast = parse_docx_to_ast(tmp_path)
        elif filename.endswith((".md", ".markdown", ".txt")):
            ast = parse_markdown_to_ast(content.decode("utf-8", errors="ignore"))
        else:
            raise HTTPException(status_code=400, detail="Unsupported file format. Please upload .md, .docx, or .txt")
            
        data = ast.model_dump()
        # Guarantee top-level fields for reactive Svelte 5 frontend
        if not data.get("story_bible"):
            data["story_bible"] = {"characters": [], "locations": [], "plot_threads": [], "scratchpad": ""}
        if not data.get("toc"):
            data["toc"] = []
        return data
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to parse manuscript: {str(e)}")
    finally:
        if os.path.exists(tmp_path):
            try:
                os.remove(tmp_path)
            except OSError:
                pass

from legacyryta.print_engine.typst_builder import compile_pdf, compile_pdf_async, compile_typst_svg

@app.post("/api/preview/typst")
def preview_typst_endpoint(ast_data: BookAST, target: str = "ecopy"):
    """Compiles BookAST to authentic vector SVG pages using Typst compiler."""
    try:
        pages = compile_typst_svg(ast_data, target=target)
        return {"pages": pages, "total": len(pages)}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Typst preview error: {str(e)}")

@app.post("/api/compile")
async def compile_book(ast_data: BookAST, target: str = "print"):
    """Compiles a BookAST JSON payload into a PDF (print/ecopy) or EPUB file streaming response."""
    if target not in ("print", "ecopy", "epub"):
        raise HTTPException(status_code=400, detail="Invalid target. Must be 'print', 'ecopy', or 'epub'.")
        
    suffix = ".epub" if target == "epub" else ".pdf"
    
    with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
        tmp_path = tmp.name
        
    try:
        if target == "epub":
            compile_epub(ast_data, tmp_path)
            media_type = "application/epub+zip"
            filename = "output.epub"
        else:
            await compile_pdf_async(ast_data, tmp_path, target=target)
            media_type = "application/pdf"
            filename = f"output_{target}.pdf"
            
        with open(tmp_path, "rb") as f:
            file_bytes = f.read()
            
        return StreamingResponse(
            io.BytesIO(file_bytes),
            media_type=media_type,
            headers={"Content-Disposition": f"attachment; filename={filename}"}
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Compilation error: {str(e)}")
    finally:
        if os.path.exists(tmp_path):
            try:
                os.remove(tmp_path)
            except OSError:
                pass

@app.post("/api/compile/save")
async def compile_and_save_book(
    ast_data: BookAST,
    target: str = "print",
    filename: Optional[str] = None,
    dest_dir: Optional[str] = None,
):
    """Compiles BookAST and saves the output directly to disk, returning absolute path & stats."""
    if target not in ("print", "ecopy", "epub"):
        raise HTTPException(status_code=400, detail="Invalid target. Must be 'print', 'ecopy', or 'epub'.")
        
    ext = "epub" if target == "epub" else "pdf"
    save_dir = dest_dir if dest_dir and os.path.exists(dest_dir) else get_downloads_dir()
    
    title_sanitized = sanitize_filename(ast_data.metadata.title or "Book")
    if filename:
        save_filename = filename
        if not save_filename.endswith(f".{ext}"):
            save_filename = f"{save_filename}.{ext}"
    else:
        save_filename = f"{title_sanitized}_{target}.{ext}"
        
    dest_path = os.path.join(save_dir, save_filename)
    
    try:
        if target == "epub":
            compile_epub(ast_data, dest_path)
        else:
            await compile_pdf_async(ast_data, dest_path, target=target)
            
        size_bytes = os.path.getsize(dest_path) if os.path.exists(dest_path) else 0
        return {
            "status": "success",
            "filename": save_filename,
            "filepath": dest_path,
            "size_bytes": size_bytes,
            "target": target,
            "dest_dir": save_dir
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Compilation and save failed: {str(e)}")

@app.post("/api/system/open-file")
def open_system_file(req: SystemPathRequest):
    """Opens a file using the OS default application."""
    target_path = req.get_path()
    if not target_path or not os.path.exists(target_path):
        raise HTTPException(status_code=404, detail=f"File not found: {target_path}")
    try:
        if sys.platform == "win32":
            os.startfile(target_path)
        elif sys.platform == "darwin":
            subprocess.Popen(["open", target_path])
        else:
            subprocess.Popen(["xdg-open", target_path])
        return {"status": "success", "opened": target_path}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Could not open file: {str(e)}")

@app.post("/api/system/show-in-folder")
def show_in_folder(req: SystemPathRequest):
    """Reveals a file or directory in the system file manager."""
    target = req.get_path()
    if not target or not os.path.exists(target):
        parent = os.path.dirname(target) if target else ""
        if parent and os.path.exists(parent):
            target = parent
        else:
            raise HTTPException(status_code=404, detail=f"Path not found: {target}")
    try:
        if sys.platform == "win32":
            if os.path.isfile(target):
                subprocess.Popen(["explorer.exe", f"/select,{os.path.normpath(target)}"])
            else:
                subprocess.Popen(["explorer.exe", os.path.normpath(target)])
        elif sys.platform == "darwin":
            if os.path.isfile(target):
                subprocess.Popen(["open", "-R", target])
            else:
                subprocess.Popen(["open", target])
        else:
            folder = target if os.path.isdir(target) else os.path.dirname(target)
            subprocess.Popen(["xdg-open", folder])
        return {"status": "success", "revealed": target}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Could not show in folder: {str(e)}")


@app.get("/api/presets")
def get_presets_endpoint():
    """Lists all available styling presets (default + custom)."""
    merged = {name: config.model_dump() for name, config in PRESETS.items()}
    custom = load_custom_presets()
    merged.update(custom)
    return merged

@app.post("/api/presets")
def save_preset_endpoint(preset_data: Dict[str, Any]):
    """Saves or updates a custom preset."""
    name = preset_data.get("preset", "").lower().strip()
    if not name:
        raise HTTPException(status_code=400, detail="Preset name is required.")
    
    custom = load_custom_presets()
    custom[name] = preset_data
    save_custom_presets(custom)
    return {"status": "success", "presets": get_presets_endpoint()}

@app.delete("/api/presets/{name}")
def delete_preset_endpoint(name: str):
    """Deletes a custom preset or custom override of default preset."""
    name = name.lower().strip()
    custom = load_custom_presets()
    if name in custom:
        del custom[name]
        save_custom_presets(custom)
        return {"status": "success", "presets": get_presets_endpoint()}
    if name in ("classic", "christian", "inspirational", "modern", "academic"):
        raise HTTPException(status_code=400, detail="Cannot delete base system default presets, only custom modifications.")
    raise HTTPException(status_code=404, detail="Preset not found.")


# Google Fonts Downloader & Offline Installer Helpers
def download_google_font_files(family_name: str, dest_dir: str):
    """Downloads zip from Google Fonts via google-webfonts-helper API, extracts TTF/OTF files."""
    family_id = family_name.strip().lower().replace(" ", "-")
    url = f"https://gwfh.mranftl.com/api/fonts/{family_id}?download=zip&formats=ttf"
    
    req = urllib.request.Request(
        url, 
        headers={'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'}
    )
    
    os.makedirs(dest_dir, exist_ok=True)
    
    with urllib.request.urlopen(req) as response:
        zip_data = response.read()
        
    with zipfile.ZipFile(io.BytesIO(zip_data)) as zip_ref:
        for file_info in zip_ref.infolist():
            if file_info.filename.endswith(('.ttf', '.otf')):
                filename = os.path.basename(file_info.filename)
                target_path = os.path.join(dest_dir, filename)
                with open(target_path, "wb") as f:
                    f.write(zip_ref.read(file_info.filename))

def parse_font_filename(filename: str) -> tuple[str, str, str]:
    """
    Extracts (family, weight, style) from a font filename.
    Handles google-webfonts-helper formats like:
    eb-garamond-v33-latin-regular.ttf
    eb-garamond-v33-latin-700italic.ttf
    inter-v20-latin-600.ttf
    cinzel-v26-latin-regular.ttf
    or traditional font names like Roboto-Bold.ttf
    """
    base, _ = os.path.splitext(filename)
    
    # Check for google webfonts helper pattern: <slug>-v\d+-latin-<variant>
    m = re.match(r"^([a-z0-9-]+?)(?:-v\d+)?(?:-[a-z0-9_]+)?-(regular|\d{3}(?:italic)?|bold(?:italic)?|italic|light|medium|semibold)$", base, re.IGNORECASE)
    if m:
        family_slug = m.group(1)
        variant = m.group(2).lower()
    else:
        if "-" in base:
            family_slug, variant = base.rsplit("-", 1)
            variant = variant.lower()
        else:
            family_slug = base
            variant = "regular"

    known_families = {
        "eb-garamond": "EB Garamond",
        "inter": "Inter",
        "cinzel": "Cinzel",
        "cormorant-garamond": "Cormorant Garamond",
        "jetbrains-mono": "JetBrains Mono",
        "plus-jakarta-sans": "Plus Jakarta Sans",
        "space-grotesk": "Space Grotesk",
        "playfair-display": "Playfair Display",
    }
    family_slug_clean = family_slug.lower()
    family_name = known_families.get(family_slug_clean, family_slug.replace("-", " ").title())

    style = "italic" if "italic" in variant else "normal"
    weight = "400"
    num_match = re.search(r"(\d{3})", variant)
    if num_match:
        weight = num_match.group(1)
    elif "black" in variant or "900" in variant:
        weight = "900"
    elif "extrabold" in variant or "800" in variant:
        weight = "800"
    elif "bold" in variant or "700" in variant:
        weight = "700"
    elif "semibold" in variant or "600" in variant:
        weight = "600"
    elif "medium" in variant or "500" in variant:
        weight = "500"
    elif "light" in variant or "300" in variant:
        weight = "300"
    elif "thin" in variant or "100" in variant:
        weight = "100"
    elif "regular" in variant:
        weight = "400"

    return family_name, weight, style

def regenerate_fonts_css(fonts_dir: str):
    """Dynamically scans all custom fonts in the directory and writes fonts.css."""
    css_path = os.path.join(fonts_dir, "fonts.css")
    font_files = glob.glob(os.path.join(fonts_dir, "*.ttf")) + glob.glob(os.path.join(fonts_dir, "*.otf"))
    
    css_rules = []
    for path in font_files:
        filename = os.path.basename(path)
        family, weight, style = parse_font_filename(filename)
        slug = family.lower().replace(" ", "-")
        
        # Primary font-face for display family name
        css_rules.append(f"""@font-face {{
  font-family: '{family}';
  src: url('/static/fonts/{filename}') format('truetype');
  font-weight: {weight};
  font-style: {style};
}}""")
        # Fallback alias for lowercase slug if different
        if slug != family.lower():
            css_rules.append(f"""@font-face {{
  font-family: '{slug}';
  src: url('/static/fonts/{filename}') format('truetype');
  font-weight: {weight};
  font-style: {style};
}}""")
        
    with open(css_path, "w", encoding="utf-8") as f:
        f.write("\n\n".join(css_rules))

def get_installed_fonts_list():
    """Groups installed font files by font family name."""
    fonts_dir = get_fonts_dir()
    if not os.path.exists(fonts_dir):
        return []
    font_files = glob.glob(os.path.join(fonts_dir, "*.ttf")) + glob.glob(os.path.join(fonts_dir, "*.otf"))
    families = set()
    for path in font_files:
        filename = os.path.basename(path)
        family, _, _ = parse_font_filename(filename)
        families.add(family)
    return sorted(list(families))


@app.get("/api/fonts")
def get_fonts():
    """Lists all custom installed fonts."""
    return {"fonts": get_installed_fonts_list()}

class FontAddRequest(BaseModel):
    family: str

@app.post("/api/fonts/add")
def add_font(req: FontAddRequest):
    """Downloads a Google Font family and installs it."""
    family = req.family.strip()
    if not family:
        raise HTTPException(status_code=400, detail="Font family is required.")
    fonts_dir = get_fonts_dir()
    try:
        download_google_font_files(family, fonts_dir)
        regenerate_fonts_css(fonts_dir)
        return {"status": "success", "fonts": get_installed_fonts_list()}
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Failed to install font '{family}': {str(e)}")

class FontDeleteRequest(BaseModel):
    family: str

@app.post("/api/fonts/delete")
def delete_font(req: FontDeleteRequest):
    """Deletes all files associated with a custom installed font."""
    family = req.family.strip().lower()
    if not family:
        raise HTTPException(status_code=400, detail="Font family name is required.")
    fonts_dir = get_fonts_dir()
    if not os.path.exists(fonts_dir):
        raise HTTPException(status_code=404, detail="No custom fonts installed.")
        
    font_files = glob.glob(os.path.join(fonts_dir, "*.ttf")) + glob.glob(os.path.join(fonts_dir, "*.otf"))
    deleted_any = False
    for path in font_files:
        filename = os.path.basename(path)
        base, _ = os.path.splitext(filename)
        file_family = base.split("-")[0].lower() if "-" in base else base.lower()
        if file_family == family:
            try:
                os.remove(path)
                deleted_any = True
            except OSError:
                pass
                
    if deleted_any:
        regenerate_fonts_css(fonts_dir)
        return {"status": "success", "fonts": get_installed_fonts_list()}
    raise HTTPException(status_code=404, detail=f"Font '{req.family}' not found or could not be deleted.")


@app.post("/api/project/autosave")
def save_autosave(ast_data: BookAST):
    """Saves the current AST to a local autosave file atomically."""
    try:
        atomic_write_file(AUTOSAVE_FILE, ast_data.model_dump_json(indent=2))
        return {"status": "success"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to auto-save: {str(e)}")

@app.get("/api/project/autosave")
def get_autosave():
    """Retrieves the autosave if present."""
    if os.path.exists(AUTOSAVE_FILE):
        try:
            with open(AUTOSAVE_FILE, "r", encoding="utf-8") as f:
                return {"autosave": True, "ast": json.load(f)}
        except Exception:
            pass
    return {"autosave": False, "ast": None}

@app.delete("/api/project/autosave")
def delete_autosave():
    """Deletes the autosave file."""
    if os.path.exists(AUTOSAVE_FILE):
        try:
            os.remove(AUTOSAVE_FILE)
            return {"status": "success"}
        except Exception:
            pass
    return {"status": "not_found"}
 
@app.post("/api/ast/polish-typography")
def polish_typography_endpoint(ast_data: BookAST):
    """Polishes typography (smart quotes, em-dashes, ellipses) across the manuscript."""
    try:
        polished = polish_ast_typography(ast_data)
        return {"status": "success", "ast": polished}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to polish typography: {str(e)}")

@app.post("/api/project/export")
async def export_project(ast_data: BookAST):
    """Exports the current AST, presets, and custom fonts into a zipped .lrproj file package."""
    zip_buffer = io.BytesIO()
    
    try:
        with zipfile.ZipFile(zip_buffer, "w", zipfile.ZIP_DEFLATED) as zf:
            # 1. Write the main BookAST serialization
            ast_json = ast_data.model_dump_json(indent=2)
            zf.writestr("ast.json", ast_json)
            
            # 2. Write metadata/manifest
            manifest = {
                "generator": "LegacyRyta",
                "version": "1.0",
                "exported_at": datetime.now().isoformat(),
                "title": ast_data.metadata.title
            }
            zf.writestr("manifest.json", json.dumps(manifest, indent=2))
            
            fonts_dir = get_fonts_dir()
            if os.path.exists(fonts_dir):
                for f_name in os.listdir(fonts_dir):
                    if f_name.endswith((".ttf", ".otf")) or f_name == "fonts.json" or f_name == "fonts.css":
                        f_path = os.path.join(fonts_dir, f_name)
                        zf.write(f_path, arcname=f"fonts/{f_name}")
            
        zip_buffer.seek(0)
        return StreamingResponse(
            zip_buffer,
            media_type="application/zip",
            headers={"Content-Disposition": "attachment; filename=project.lrproj"}
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to export project: {str(e)}")

@app.post("/api/project/import")
async def import_project(file: UploadFile = File(...)):
    """Imports a .lrproj zip file package, extracts fonts, and returns its parsed BookAST."""
    content = await file.read()
    zip_buffer = io.BytesIO(content)
    
    try:
        with zipfile.ZipFile(zip_buffer, "r") as zf:
            if "ast.json" not in zf.namelist():
                raise HTTPException(status_code=400, detail="Invalid project file. Missing ast.json")
                
            ast_content = zf.read("ast.json").decode("utf-8")
            ast_dict = json.loads(ast_content)
            
            # If zip has fonts, extract them safely with Zip Slip protection
            fonts_dir = get_fonts_dir()
            os.makedirs(fonts_dir, exist_ok=True)
            abs_fonts_dir = os.path.abspath(fonts_dir)
            
            for f_name in zf.namelist():
                if f_name.startswith("fonts/") and len(f_name) > 6:
                    extracted_name = os.path.basename(f_name[6:])
                    if not extracted_name:
                        continue
                    dest_path = os.path.abspath(os.path.join(fonts_dir, extracted_name))
                    if not dest_path.startswith(abs_fonts_dir):
                        raise HTTPException(status_code=400, detail="Path traversal attempt detected in project archive.")
                    with open(dest_path, "wb") as out_f:
                        out_f.write(zf.read(f_name))
            
            # Regenerate fonts.css if any custom fonts were extracted
            regenerate_fonts_css(fonts_dir)
            
            # Validate with Pydantic
            ast_data = BookAST.model_validate(ast_dict)
            return ast_data.model_dump()
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Failed to import project: {str(e)}")


# Phase 6 Extensions: POD Pre-flight, Versioning Snapshots, AI Assistant & Print Economics
from legacyryta.preflight.pod_validator import validate_ast_preflight
from legacyryta.versioning.snapshot_manager import snapshot_manager
from legacyryta.ai.gemini_assistant import process_ai_assistance, generate_chapter_outline
from legacyryta.calculator.print_cost import estimate_book_print_economics

@app.post("/api/preflight")
def run_preflight_endpoint(ast_data: BookAST):
    """Runs Print-on-Demand (POD) pre-flight compliance audit."""
    return validate_ast_preflight(ast_data)

class SnapshotRequest(BaseModel):
    ast: BookAST
    label: Optional[str] = None

@app.post("/api/snapshots")
def create_snapshot_endpoint(req: SnapshotRequest):
    """Saves a manuscript snapshot for version history."""
    try:
        return snapshot_manager.create_snapshot(req.ast, req.label)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/snapshots")
def list_snapshots_endpoint():
    """Lists all saved snapshots for the active manuscript."""
    return snapshot_manager.list_snapshots()

@app.get("/api/snapshots/{snap_id}")
def get_snapshot_endpoint(snap_id: str):
    """Retrieves full BookAST for a specific snapshot."""
    snap = snapshot_manager.get_snapshot(snap_id)
    if not snap:
        raise HTTPException(status_code=404, detail="Snapshot not found")
    return snap

class CompareSnapshotsRequest(BaseModel):
    snap_id_a: str
    snap_id_b: str

@app.post("/api/snapshots/compare")
def compare_snapshots_endpoint(req: CompareSnapshotsRequest):
    """Generates a text diff between two manuscript snapshots."""
    try:
        return snapshot_manager.compare_snapshots(req.snap_id_a, req.snap_id_b)
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

class AIActionRequest(BaseModel):
    action: str # polish, summarize, tone, pacing, expand, condense, rewrite, continue, chapter_hook, dialogue_check
    text: str
    option: Optional[str] = ""
    story_bible: Optional[Dict[str, Any]] = None

@app.post("/api/ai/assist")
def ai_assist_endpoint(req: AIActionRequest):
    """Processes in-editor AI manuscript assistance actions."""
    return process_ai_assistance(req.action, req.text, req.option, req.story_bible)

class AIOutlineRequest(BaseModel):
    premise: str
    genre: Optional[str] = "Fiction"
    chapter_count: Optional[int] = 5
    story_bible: Optional[Dict[str, Any]] = None

@app.post("/api/ai/outline")
def ai_outline_endpoint(req: AIOutlineRequest):
    """Generates a structured chapter outline with Story Bible awareness."""
    return generate_chapter_outline(req.premise, req.genre, req.chapter_count, req.story_bible)

class PrintCostRequest(BaseModel):
    page_count: int
    retail_price: Optional[float] = None
    paper_type: Optional[str] = "white"
    binding: Optional[str] = "paperback"
    interior_type: Optional[str] = "black_white"
    currency: Optional[str] = "USD"

@app.post("/api/calculator/print-cost")
def print_cost_endpoint(req: PrintCostRequest):
    """Calculates POD manufacturing costs and spine width for KDP & IngramSpark."""
    return estimate_book_print_economics(
        page_count=req.page_count,
        retail_price=req.retail_price,
        paper_type=req.paper_type,
        binding=req.binding,
        interior_type=req.interior_type,
        currency=req.currency
    )

# Phase 3 Extensions: House Style Auditor, Preset Sharing, Series Bible
from legacyryta.preflight.style_checker import audit_house_style, unify_house_style_term

@app.post("/api/preflight/house-style")
def house_style_audit_endpoint(ast_data: BookAST):
    """Audits manuscript for proper noun spelling variations and compound inconsistencies."""
    return audit_house_style(ast_data)

class UnifyHouseStyleRequest(BaseModel):
    ast: BookAST
    target_term: str
    replacement_term: str

@app.post("/api/preflight/house-style/unify")
def house_style_unify_endpoint(req: UnifyHouseStyleRequest):
    """Replaces a target spelling variation across the entire manuscript."""
    updated_ast, count = unify_house_style_term(req.ast, req.target_term, req.replacement_term)
    return {"ast": updated_ast.model_dump(), "count": count}

@app.get("/api/presets/export/{name}")
def export_preset_endpoint(name: str):
    """Exports a style preset configuration as JSON."""
    name_clean = name.lower().strip()
    preset_obj = PRESETS.get(name_clean)
    if not preset_obj:
        raise HTTPException(status_code=404, detail=f"Preset '{name}' not found")
    return preset_obj.model_dump()

class ImportPresetRequest(BaseModel):
    preset_name: str
    style: StyleConfig

@app.post("/api/presets/import")
def import_preset_endpoint(req: ImportPresetRequest):
    """Imports or updates a style preset configuration."""
    name_clean = req.preset_name.lower().strip()
    PRESETS[name_clean] = req.style
    return {"status": "success", "preset_name": name_clean, "style": req.style.model_dump()}

@app.post("/api/series/export-bible")
def export_series_bible_endpoint(ast_data: BookAST):
    """Exports the Story Bible for cross-book series synchronization."""
    return {
        "series_name": ast_data.metadata.series_name,
        "story_bible": ast_data.story_bible.model_dump()
    }

class ImportSeriesBibleRequest(BaseModel):
    ast: BookAST
    story_bible_data: Dict[str, Any]

@app.post("/api/series/import-bible")
def import_series_bible_endpoint(req: ImportSeriesBibleRequest):
    """Merges a shared Series Bible into the current manuscript."""
    try:
        new_bible = StoryBible.model_validate(req.story_bible_data)
        req.ast.story_bible = new_bible
        return {"status": "success", "ast": req.ast.model_dump()}
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Invalid Series Bible: {str(e)}")

# Phase 4 Extensions: Reading Statistics & Analytics Dashboard
from legacyryta.analytics.reading_stats import analyze_manuscript_reading_stats

@app.post("/api/analytics/reading-stats")
def reading_stats_endpoint(ast_data: BookAST):
    """Computes comprehensive reading statistics, readability scores, and dialogue ratio."""
    return analyze_manuscript_reading_stats(ast_data)

# Phase 5 Extensions: Wrap Cover Studio, POD Submission Packager, Real-time Collaboration Hub
import uuid
from legacyryta.cover.cover_generator import (
    calculate_cover_dimensions,
    generate_isbn13_barcode_svg,
    compile_wrap_cover_pdf,
)
from legacyryta.distribution.kdp_packager import (
    audit_submission_readiness,
    build_distribution_package,
)
from legacyryta.collaboration.session_hub import session_hub

class CoverDimensionRequest(BaseModel):
    trim_size: str = "6x9"
    page_count: int = 250
    paper_type: str = "cream_55"
    binding: str = "paperback"
    bleed: float = 0.125

@app.post("/api/cover/calculate-dimensions")
def cover_dimensions_endpoint(req: CoverDimensionRequest):
    """Calculates POD wrap cover geometry, spine width, and safety guides."""
    return calculate_cover_dimensions(
        trim_size=req.trim_size,
        page_count=req.page_count,
        paper_type=req.paper_type,
        binding=req.binding,
        bleed=req.bleed,
    )

class BarcodeRequest(BaseModel):
    isbn: str = "9781234567897"
    price_code: Optional[str] = None
    width_in: float = 2.0
    height_in: float = 1.2

@app.post("/api/cover/generate-barcode")
def generate_barcode_endpoint(req: BarcodeRequest):
    """Generates a crisp, vector SVG EAN-13 / ISBN-13 barcode with human-readable text."""
    svg = generate_isbn13_barcode_svg(
        isbn=req.isbn,
        price_code=req.price_code,
        width_in=req.width_in,
        height_in=req.height_in,
    )
    return {"svg": svg, "isbn": req.isbn}

class CoverCompileRequest(BaseModel):
    title: str = "Untitled Book"
    subtitle: Optional[str] = ""
    author: str = "Author Name"
    blurb: Optional[str] = ""
    author_bio: Optional[str] = ""
    publisher: Optional[str] = ""
    isbn: Optional[str] = "9781234567897"
    trim_size: str = "6x9"
    page_count: int = 250
    paper_type: str = "cream_55"
    binding: str = "paperback"
    background_color: str = "#111827"
    spine_color: Optional[str] = None
    show_guides: bool = False

@app.post("/api/cover/compile-wrap")
def compile_wrap_endpoint(req: CoverCompileRequest):
    """Compiles a print-ready full wrap-around cover PDF with Typst."""
    dims = calculate_cover_dimensions(
        trim_size=req.trim_size,
        page_count=req.page_count,
        paper_type=req.paper_type,
        binding=req.binding,
    )
    cover_dict = {
        "title": req.title,
        "subtitle": req.subtitle or "",
        "author": req.author,
        "blurb": req.blurb or "",
        "author_bio": req.author_bio or "",
        "publisher": req.publisher or "",
        "isbn": req.isbn or "9781234567897",
        "background_color": req.background_color,
        "spine_color": req.spine_color or req.background_color,
    }
    with tempfile.NamedTemporaryFile(suffix=".pdf", delete=False) as tmp_pdf:
        pdf_path = tmp_pdf.name

    try:
        compile_wrap_cover_pdf(cover_dict, dims, pdf_path, show_guides=req.show_guides)
        with open(pdf_path, "rb") as f:
            pdf_bytes = f.read()
        return StreamingResponse(
            io.BytesIO(pdf_bytes),
            media_type="application/pdf",
            headers={"Content-Disposition": 'attachment; filename="wrap_cover.pdf"'},
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Cover compilation failed: {str(e)}")
    finally:
        if os.path.exists(pdf_path):
            try:
                os.remove(pdf_path)
            except Exception:
                pass

class DistributionAuditRequest(BaseModel):
    ast: BookAST
    target_platform: str = "kdp"

@app.post("/api/distribution/audit")
def distribution_audit_endpoint(req: DistributionAuditRequest):
    """Executes a 7-point commercial preflight audit for Amazon KDP & IngramSpark."""
    report = audit_submission_readiness(req.ast, target_platform=req.target_platform)
    return report

class DistributionPackageRequest(BaseModel):
    ast: BookAST
    target_platform: str = "kdp"
    cover_config: Optional[Dict[str, Any]] = None

@app.post("/api/distribution/package")
def distribution_package_endpoint(req: DistributionPackageRequest):
    """Compiles interior PDF, wrap cover PDF, EPUB, metadata JSON, and report HTML into a ZIP."""
    try:
        zip_bytes = build_distribution_package(
            ast=req.ast,
            cover_config=req.cover_config,
            target_platform=req.target_platform,
        )
        safe_title = "".join(c for c in req.ast.metadata.title if c.isalnum() or c in (" ", "_", "-")).strip().replace(" ", "_")
        filename = f"{safe_title or 'Manuscript'}_POD_Distribution_Package.zip"
        return StreamingResponse(
            io.BytesIO(zip_bytes),
            media_type="application/zip",
            headers={"Content-Disposition": f'attachment; filename="{filename}"'},
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Package assembly failed: {str(e)}")

@app.websocket("/ws/session/{project_id}")
async def websocket_session_endpoint(
    websocket: WebSocket,
    project_id: str,
    peer_id: Optional[str] = None,
    name: Optional[str] = None,
    role: Optional[str] = None,
    color: Optional[str] = None,
):
    """Real-time collaborative editing presence and advisory locking hub."""
    effective_peer_id = peer_id or f"peer_{uuid.uuid4().hex[:8]}"
    effective_name = name or "Collaborator"
    effective_role = role or "Author"
    effective_color = color or "#6366f1"

    peer = await session_hub.connect(
        websocket=websocket,
        project_id=project_id,
        peer_id=effective_peer_id,
        name=effective_name,
        role=effective_role,
        color=effective_color,
    )
    try:
        while True:
            data = await websocket.receive_json()
            await session_hub.handle_message(project_id, effective_peer_id, data)
    except WebSocketDisconnect:
        await session_hub.disconnect(project_id, effective_peer_id)
    except Exception as exc:
        await session_hub.disconnect(project_id, effective_peer_id)



