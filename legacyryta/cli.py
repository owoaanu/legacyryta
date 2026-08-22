import argparse
import sys
import os
from legacyryta.parser.md_parser import parse_markdown_to_ast
from legacyryta.print_engine.typst_builder import compile_pdf
from legacyryta.styles.presets import get_preset

def main():
    parser = argparse.ArgumentParser(description="LegacyRyta Publications Engine CLI")
    subparsers = parser.add_subparsers(dest="command", help="Available subcommands")
    
    # compile subcommand
    compile_parser = subparsers.add_parser("compile", help="Compile a manuscript into a document")
    compile_parser.add_argument("-i", "--input", required=True, help="Path to raw Markdown manuscript (.md)")
    compile_parser.add_argument("-o", "--output", required=True, help="Path to output file (.pdf or .epub)")
    compile_parser.add_argument("-p", "--preset", default=None, help="Style preset to use (classic, christian, inspirational, modern, academic). Overrides front matter metadata.")
    compile_parser.add_argument("-t", "--target", choices=["print", "ecopy", "epub"], default="print", help="Build target: print (PDF/X-1a), ecopy (interactive digital PDF), or epub (EPUB3 book)")
    
    # gui subcommand
    gui_parser = subparsers.add_parser("gui", help="Launch the local Web GUI editor")
    gui_parser.add_argument("--host", default="127.0.0.1", help="Host interface to bind to")
    gui_parser.add_argument("-p", "--port", type=int, default=8000, help="Port to listen on")
    gui_parser.add_argument("--no-browser", action="store_true", help="Do not automatically open the browser")
    
    args = parser.parse_args()
    
    if args.command == "compile":
        if not os.path.exists(args.input):
            print(f"Error: Input file '{args.input}' does not exist.", file=sys.stderr)
            sys.exit(1)
            
        try:
            print(f"Ingesting manuscript: {args.input}...")
            if args.input.lower().endswith(".docx"):
                from legacyryta.parser.docx_parser import parse_docx_to_ast
                ast = parse_docx_to_ast(args.input)
            else:
                with open(args.input, "r", encoding="utf-8") as f:
                    content = f.read()
                ast = parse_markdown_to_ast(content)
            
            # Apply command line preset if provided, otherwise preserve AST metadata-based styling
            if args.preset:
                preset_config = get_preset(args.preset)
                ast.styling = preset_config
                
            if args.target == "epub":
                print(f"Compiling document using preset '{ast.styling.preset}' and target 'epub'...")
                from legacyryta.epub_engine.epub_builder import compile_epub
                from legacyryta.epub_engine.epub_validator import validate_epub
                
                compile_epub(ast, args.output)
                is_valid, errors = validate_epub(args.output)
                if not is_valid:
                    print(f"Warning: EPUB compiled, but validation failed with the following errors:", file=sys.stderr)
                    for err in errors:
                        print(f" - {err}", file=sys.stderr)
                else:
                    print(f"Success! EPUB compiled and validated successfully: {args.output}")
            else:
                print(f"Compiling document using preset '{ast.styling.preset}' and target '{args.target}'...")
                compile_pdf(ast, args.output, target=args.target)
                print(f"Success! PDF compiled to: {args.output}")
            
        except Exception as e:
            print(f"Error compilation failed: {e}", file=sys.stderr)
            sys.exit(1)
            
    elif args.command == "gui":
        import uvicorn
        import webbrowser
        from threading import Timer
        
        url = f"http://{args.host}:{args.port}"
        print(f"Starting LegacyRyta GUI on {url}...")
        
        if not args.no_browser:
            Timer(1.0, lambda: webbrowser.open(url)).start()
            
        uvicorn.run("legacyryta.gui.server:app", host=args.host, port=args.port, log_level="info")
        
    else:
        parser.print_help()
        sys.exit(1)

if __name__ == "__main__":
    main()
