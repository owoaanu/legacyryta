import os
import json
import zipfile
import io
import tempfile
import glob
import urllib.request
from datetime import datetime
from typing import Dict, Any, List, Optional

from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.responses import HTMLResponse, FileResponse, StreamingResponse
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

from legacyryta.models.ast import BookAST, Chapter, Metadata, StyleConfig, TOCItem, Footnote, CodeBlock, PageBreak
from legacyryta.parser.md_parser import parse_markdown_to_ast
from legacyryta.parser.docx_parser import parse_docx_to_ast
from legacyryta.print_engine.typst_builder import compile_pdf
from legacyryta.epub_engine.epub_builder import compile_epub
from legacyryta.styles.presets import PRESETS, get_preset

from legacyryta.paths import get_fonts_dir, get_presets_path, get_autosave_path

app = FastAPI(title="LegacyRyta Publications Engine API")

# Mount dist files directory if built by Vite
dist_dir = os.path.join(os.path.dirname(__file__), "dist")
dist_assets = os.path.join(dist_dir, "assets")
if os.path.exists(dist_assets):
    app.mount("/assets", StaticFiles(directory=dist_assets), name="assets")

# Mount persistent fonts directory before static files directory
fonts_dir = get_fonts_dir()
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


@app.post("/api/parse")
async def parse_manuscript(file: UploadFile = File(...)):
    """Uploads and parses a manuscript (.md or .docx) to return a unified BookAST."""
    filename = file.filename.lower()
    content = await file.read()
    
    with tempfile.NamedTemporaryFile(delete=False, suffix=os.path.splitext(filename)[1]) as tmp:
        tmp.write(content)
        tmp_path = tmp.name
        
    try:
        if filename.endswith(".docx"):
            ast = parse_docx_to_ast(tmp_path)
        elif filename.endswith((".md", ".markdown")):
            ast = parse_markdown_to_ast(content.decode("utf-8", errors="ignore"))
        else:
            raise HTTPException(status_code=400, detail="Unsupported file format. Please upload .md or .docx")
            
        return ast.model_dump()
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to parse manuscript: {str(e)}")
    finally:
        if os.path.exists(tmp_path):
            os.remove(tmp_path)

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
    """Compiles a BookAST JSON payload into a PDF (print/ecopy) or EPUB file."""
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
            os.remove(tmp_path)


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

def regenerate_fonts_css(fonts_dir: str):
    """Dynamically scans all custom fonts in the directory and writes fonts.css."""
    css_path = os.path.join(fonts_dir, "fonts.css")
    font_files = glob.glob(os.path.join(fonts_dir, "*.ttf")) + glob.glob(os.path.join(fonts_dir, "*.otf"))
    
    css_rules = []
    for path in font_files:
        filename = os.path.basename(path)
        base, _ = os.path.splitext(filename)
        weight = "normal"
        style = "normal"
        family = base
        
        if "-" in base:
            family, variant = base.split("-", 1)
            variant = variant.lower()
            if "bold" in variant:
                weight = "bold"
            if "italic" in variant:
                style = "italic"
        
        css_rules.append(f"""@font-face {{
  font-family: '{family}';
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
        base, _ = os.path.splitext(filename)
        if "-" in base:
            family, _ = base.split("-", 1)
            families.add(family)
        else:
            families.add(base)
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


# Phase 6 Extensions: POD Pre-flight, Versioning Snapshots, AI Assistant
from legacyryta.preflight.pod_validator import validate_ast_preflight
from legacyryta.versioning.snapshot_manager import snapshot_manager
from legacyryta.ai.gemini_assistant import process_ai_assistance

@app.post("/api/preflight")
def run_preflight_endpoint(ast_data: BookAST):
    """Runs Print-on-Demand (POD) pre-flight compliance audit."""
    return validate_ast_preflight(ast_data)

class SnapshotRequest(BaseModel):
    ast: BookAST
    label: Optional[str] = None

@app.get("/api/versioning/snapshots")
def list_snapshots_endpoint():
    """Lists all saved manuscript snapshots."""
    return {"snapshots": snapshot_manager.list_snapshots()}

@app.post("/api/versioning/snapshots")
def create_snapshot_endpoint(req: SnapshotRequest):
    """Creates a new manuscript snapshot restore point."""
    return snapshot_manager.create_snapshot(req.ast, req.label)

@app.delete("/api/versioning/snapshots/{snap_id}")
def delete_snapshot_endpoint(snap_id: str):
    """Deletes a manuscript snapshot."""
    success = snapshot_manager.delete_snapshot(snap_id)
    if not success:
        raise HTTPException(status_code=404, detail="Snapshot not found")
    return {"status": "success"}

class CompareRequest(BaseModel):
    snap_id_a: str
    snap_id_b: str

@app.post("/api/versioning/compare")
def compare_snapshots_endpoint(req: CompareRequest):
    """Generates a text diff between two manuscript snapshots."""
    try:
        return snapshot_manager.compare_snapshots(req.snap_id_a, req.snap_id_b)
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

class AIActionRequest(BaseModel):
    action: str # polish, summarize, tone, pacing
    text: str
    option: Optional[str] = ""

@app.post("/api/ai/assist")
def ai_assist_endpoint(req: AIActionRequest):
    """Processes AI manuscript assistance actions."""
    return process_ai_assistance(req.action, req.text, req.option)

