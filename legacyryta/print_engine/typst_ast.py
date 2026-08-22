"""
Type-Safe Typst AST Builder Engine
Prevents syntax injection and provides clean, structured document generation.
"""

from typing import List, Optional, Any

def escape_typst_literal(text: str) -> str:
    """Escapes special Typst control characters in text strings."""
    if not text:
        return ""
    # Order matters: backslash first
    replacements = [
        ("\\", "\\\\"),
        ("#", "\\#"),
        ("$", "\\$"),
        ("[", "\\["),
        ("]", "\\]"),
        ('"', '\\"'),
    ]
    res = text
    for old, new in replacements:
        res = res.replace(old, new)
    return res

class TypstNode:
    def render(self) -> str:
        raise NotImplementedError

class TypstRaw(TypstNode):
    def __init__(self, code: str):
        self.code = code

    def render(self) -> str:
        return self.code

class TypstStringLiteral(TypstNode):
    def __init__(self, value: str):
        self.value = value

    def render(self) -> str:
        return f'"{escape_typst_literal(self.value)}"'

class TypstHeading(TypstNode):
    def __init__(self, level: int, text: str, label: Optional[str] = None):
        self.level = level
        self.text = text
        self.label = label

    def render(self) -> str:
        eq = "=" * self.level
        lbl = f" <{self.label}>" if self.label else ""
        return f"{eq} {escape_typst_literal(self.text)}{lbl}"

class TypstPageBreak(TypstNode):
    def __init__(self, weak: bool = True):
        self.weak = weak

    def render(self) -> str:
        return f"#pagebreak(weak: {str(self.weak).lower()})"

class TypstParagraph(TypstNode):
    def __init__(self, text: str):
        self.text = text

    def render(self) -> str:
        return escape_typst_literal(self.text)

class TypstDocument(TypstNode):
    def __init__(self):
        self.nodes: List[TypstNode] = []

    def add(self, node: TypstNode) -> 'TypstDocument':
        self.nodes.append(node)
        return self

    def add_raw(self, code: str) -> 'TypstDocument':
        self.nodes.append(TypstRaw(code))
        return self

    def add_pagebreak(self, weak: bool = True) -> 'TypstDocument':
        self.nodes.append(TypstPageBreak(weak=weak))
        return self

    def add_heading(self, level: int, text: str, label: Optional[str] = None) -> 'TypstDocument':
        self.nodes.append(TypstHeading(level, text, label))
        return self

    def render(self) -> str:
        return "\n\n".join(node.render() for node in self.nodes)
