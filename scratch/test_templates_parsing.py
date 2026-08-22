import sys
from legacyryta.parser.md_parser import parse_markdown_to_ast
from legacyryta.parser.docx_parser import parse_docx_to_ast

def test_parsing():
    try:
        # Test MD
        with open("legacyryta/gui/static/templates/sample_template.md", "r", encoding="utf-8") as f:
            md_content = f.read()
        ast_md = parse_markdown_to_ast(md_content)
        print("MD AST parsing: SUCCESS")
        print(f"  Title: {ast_md.metadata.title}")
        print(f"  Author: {ast_md.metadata.author}")
        print(f"  Chapters: {[c.title for c in ast_md.chapters]}")
        print(f"  TOC size: {len(ast_md.toc)}")
        
        # Test DOCX
        ast_docx = parse_docx_to_ast("legacyryta/gui/static/templates/sample_template.docx")
        print("DOCX AST parsing: SUCCESS")
        print(f"  Title: {ast_docx.metadata.title}")
        print(f"  Author: {ast_docx.metadata.author}")
        print(f"  Chapters: {[c.title for c in ast_docx.chapters]}")
        print(f"  TOC size: {len(ast_docx.toc)}")
        
        # Basic validation
        assert len(ast_md.chapters) == 2, "MD chapters mismatch"
        assert len(ast_docx.chapters) == 2, "DOCX chapters mismatch"
        assert ast_md.metadata.title == "The Chronicles of LegacyRyta", "MD title mismatch"
        assert ast_docx.metadata.title == "The Chronicles of LegacyRyta", "DOCX title mismatch"
        print("Validation assertions passed successfully!")
    except Exception as e:
        print(f"Parsing check failed with error: {e}")
        sys.exit(1)

if __name__ == "__main__":
    test_parsing()
