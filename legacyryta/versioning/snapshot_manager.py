"""Manuscript Versioning & Snapshot Manager Module.

Provides automatic and manual versioning snapshots and diff generation.
"""
import os
import json
import difflib
import uuid
from datetime import datetime
from typing import Dict, Any, List, Optional
from legacyryta.models.ast import BookAST

SNAPSHOTS_FILE = "snapshots.json"

class SnapshotManager:
    def __init__(self, storage_file: str = SNAPSHOTS_FILE):
        self.storage_file = storage_file

    def _load_snapshots(self) -> List[Dict[str, Any]]:
        if os.path.exists(self.storage_file):
            try:
                with open(self.storage_file, "r", encoding="utf-8") as f:
                    return json.load(f)
            except Exception:
                pass
        return []

    def _save_snapshots(self, snapshots: List[Dict[str, Any]]):
        with open(self.storage_file, "w", encoding="utf-8") as f:
            json.dump(snapshots, f, indent=2)

    def create_snapshot(self, ast: BookAST, label: Optional[str] = None) -> Dict[str, Any]:
        """Creates a snapshot restore point of the current BookAST."""
        snapshots = self._load_snapshots()
        timestamp = datetime.now().isoformat()
        snap_id = f"snap_{uuid.uuid4().hex[:12]}"
        
        snapshot_entry = {
            "id": snap_id,
            "timestamp": timestamp,
            "label": label or f"Snapshot {len(snapshots) + 1}",
            "title": ast.metadata.title,
            "chapter_count": len(ast.chapters),
            "word_count": sum(len(b.text.split()) for ch in ast.chapters for b in ch.blocks if hasattr(b, 'text')),
            "ast": ast.model_dump()
        }
        
        snapshots.insert(0, snapshot_entry) # newest first
        # Keep maximum 30 snapshots
        if len(snapshots) > 30:
            snapshots = snapshots[:30]
            
        self._save_snapshots(snapshots)
        return {
            "id": snap_id,
            "timestamp": timestamp,
            "label": snapshot_entry["label"],
            "chapter_count": snapshot_entry["chapter_count"],
            "word_count": snapshot_entry["word_count"]
        }

    def list_snapshots(self) -> List[Dict[str, Any]]:
        """Returns metadata list of all available snapshots."""
        snapshots = self._load_snapshots()
        return [
            {
                "id": s["id"],
                "timestamp": s["timestamp"],
                "label": s["label"],
                "title": s.get("title", "Untitled"),
                "chapter_count": s.get("chapter_count", 0),
                "word_count": s.get("word_count", 0)
            }
            for s in snapshots
        ]

    def get_snapshot(self, snap_id: str) -> Optional[Dict[str, Any]]:
        """Retrieves full snapshot data by ID."""
        snapshots = self._load_snapshots()
        for s in snapshots:
            if s["id"] == snap_id:
                return s
        return None

    def delete_snapshot(self, snap_id: str) -> bool:
        """Deletes a snapshot by ID."""
        snapshots = self._load_snapshots()
        filtered = [s for s in snapshots if s["id"] != snap_id]
        if len(filtered) < len(snapshots):
            self._save_snapshots(filtered)
            return True
        return False

    def compare_snapshots(self, snap_id_a: str, snap_id_b: str) -> Dict[str, Any]:
        """Generates a text diff between two snapshot versions."""
        snap_a = self.get_snapshot(snap_id_a)
        snap_b = self.get_snapshot(snap_id_b)

        if not snap_a or not snap_b:
            raise ValueError("One or both snapshot IDs were not found.")

        ast_a = snap_a["ast"]
        ast_b = snap_b["ast"]

        text_a = []
        for ch in ast_a.get("chapters", []):
            text_a.append(f"# {ch.get('title', '')}")
            for b in ch.get("blocks", []):
                if "text" in b:
                    text_a.append(b["text"])

        text_b = []
        for ch in ast_b.get("chapters", []):
            text_b.append(f"# {ch.get('title', '')}")
            for b in ch.get("blocks", []):
                if "text" in b:
                    text_b.append(b["text"])

        diff = list(difflib.unified_diff(
            text_a,
            text_b,
            fromfile=f"Snapshot {snap_a['label']}",
            tofile=f"Snapshot {snap_b['label']}",
            lineterm=""
        ))

        return {
            "snapshot_a": {"id": snap_id_a, "label": snap_a["label"], "timestamp": snap_a["timestamp"]},
            "snapshot_b": {"id": snap_id_b, "label": snap_b["label"], "timestamp": snap_b["timestamp"]},
            "diff": "\n".join(diff)
        }

snapshot_manager = SnapshotManager()
