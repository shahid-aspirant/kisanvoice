"""Trusted-content module: load, retrieve, and cite agricultural notes.

Add content by editing/adding JSON files in this folder (same schema as rice_ap.json).
Only mark `verified: true` after expert review - verification logic relies on it.
"""
import json
from pathlib import Path

_DIR = Path(__file__).parent


def load_entries():
    entries = []
    for f in sorted(_DIR.glob("*.json")):
        entries.extend(json.loads(f.read_text(encoding="utf-8")).get("entries", []))
    return entries


def retrieve(messages, language="en", limit=3):
    """Keyword retrieval over the user turns. Returns top entries (score > 0)."""
    text = " ".join(m["content"] for m in messages if m["role"] == "user")[-1500:].lower()
    scored = []
    for e in load_entries():
        score = sum(1 for k in e["keywords"] if k.lower() in text)
        if score:
            scored.append((score, e))
    scored.sort(key=lambda x: -x[0])
    return [e for _, e in scored[:limit]]


def entry_text(entry, language):
    return entry.get("text_te" if language == "te" else "text_en") or entry.get("text_en", "")


def citation(entry):
    return {"id": entry["id"], "title": entry["title"], "source": entry["source"],
            "verified": bool(entry.get("verified"))}
