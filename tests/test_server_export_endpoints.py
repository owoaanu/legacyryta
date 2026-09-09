import os
import pytest
from fastapi.testclient import TestClient
from legacyryta.gui.server import app
from legacyryta.models.ast import BookAST

client = TestClient(app)

def test_api_fonts():
    response = client.get("/api/fonts")
    assert response.status_code == 200
    data = response.json()
    assert "fonts" in data
    assert isinstance(data["fonts"], list)
    # Check that Inter or Cinzel or EB Garamond are discovered
    assert any("inter" in f.lower() or "garamond" in f.lower() or "cinzel" in f.lower() for f in data["fonts"])

def test_api_compile_save_ecopy(tmp_path):
    ast_dict = {
        "metadata": {
            "title": "Test Ecopy Publication",
            "author": "Test Author",
            "trim_size": "6x9",
        },
        "chapters": [
            {
                "id": "chap-1",
                "title": "Chapter One",
                "blocks": [
                    {
                        "type": "paragraph",
                        "text": "This is a test paragraph for the save and compile endpoint."
                    }
                ]
            }
        ]
    }
    response = client.post(
        f"/api/compile/save?target=ecopy&dest_dir={tmp_path}",
        json=ast_dict
    )
    assert response.status_code == 200
    res = response.json()
    assert res["status"] == "success"
    assert res["filename"].endswith(".pdf")
    assert os.path.exists(res["filepath"])
    assert res["size_bytes"] > 0

def test_api_compile_save_epub(tmp_path):
    ast_dict = {
        "metadata": {
            "title": "Test EPUB Publication",
            "author": "Test Author",
            "trim_size": "6x9",
        },
        "chapters": [
            {
                "id": "chap-1",
                "title": "Chapter One",
                "blocks": [
                    {
                        "type": "paragraph",
                        "text": "This is a test paragraph for EPUB compilation."
                    }
                ]
            }
        ]
    }
    response = client.post(
        f"/api/compile/save?target=epub&dest_dir={tmp_path}",
        json=ast_dict
    )
    assert response.status_code == 200
    res = response.json()
    assert res["status"] == "success"
    assert res["filename"].endswith(".epub")
    assert os.path.exists(res["filepath"])
    assert res["size_bytes"] > 0

def test_api_system_file_validation():
    # Attempting to open nonexistent file should return 404
    res = client.post("/api/system/open-file", json={"filepath": "/nonexistent_dir_abc/nonexistent_file.pdf"})
    assert res.status_code == 404

    res = client.post("/api/system/show-in-folder", json={"filepath": "/nonexistent_dir_abc/nonexistent_file.pdf"})
    assert res.status_code == 404

def test_api_parse_md():
    content = b"# Chapter 1\n\nThis is a test manuscript.\n"
    response = client.post(
        "/api/parse",
        files={"file": ("test.md", content, "text/markdown")}
    )
    assert response.status_code == 200
    ast_data = response.json()
    assert "metadata" in ast_data
    assert "chapters" in ast_data
    assert len(ast_data["chapters"]) >= 1
    assert "story_bible" in ast_data
    assert "toc" in ast_data
