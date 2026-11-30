"""Scripted demo mode. Replies are canned samples, flagged demo=True, never live AI."""
import json
from pathlib import Path

_DATA = json.loads((Path(__file__).parent / "scenarios.json").read_text(encoding="utf-8"))


def suggestions():
    return _DATA["suggestions"]


def _match(text):
    t = text.lower()
    for sc in _DATA["scenarios"]:
        if any(k.lower() in t for k in sc["keywords"]):
            return sc
    return None


def respond(messages, language="en"):
    users = [m["content"] for m in messages if m["role"] == "user"]
    lang = "te" if language == "te" else "en"
    for i, text in enumerate(users):
        sc = _match(text)
        if sc:
            step = min(len(users) - 1 - i, len(sc["steps"][lang]) - 1)
            return {"reply": sc["steps"][lang][step], "demo": True, "scenario": sc["id"],
                    "step": step, "sources": [], "flags": []}
    return {"reply": _DATA["default"][lang][0], "demo": True, "scenario": "default",
            "step": 0, "sources": [], "flags": []}
