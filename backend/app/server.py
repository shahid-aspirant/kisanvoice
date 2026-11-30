"""Dependency-free HTTP server (Python stdlib only)."""
import json
import mimetypes
import os
import sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlparse

from . import config, demo
from .chat import ValidationError, process_chat
from .providers.base import ProviderError

MAX_BODY = 64 * 1024


def config_payload():
    s = config.get_settings()
    return {"configured": config.is_configured(s), "default_mode": config.default_mode(s),
            "provider": s["provider"], "model": s["model"], "suggestions": demo.suggestions()}


def err(code, message):
    return {"error": {"code": code, "message": message}}


class Handler(BaseHTTPRequestHandler):
    server_version = "KisanVoice/0.1"

    def _json(self, status, obj):
        body = json.dumps(obj, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        path = urlparse(self.path).path
        if path == "/api/health":
            return self._json(200, {"status": "ok"})
        if path == "/api/config":
            return self._json(200, config_payload())
        if path.startswith("/api/"):
            return self._json(404, err("not_found", "Unknown endpoint."))
        self._static(path)

    def do_POST(self):
        if urlparse(self.path).path != "/api/chat":
            return self._json(404, err("not_found", "Unknown endpoint."))
        try:
            length = int(self.headers.get("Content-Length", "0"))
        except ValueError:
            length = -1
        if length <= 0 or length > MAX_BODY:
            return self._json(400, err("invalid_request", "Request body missing or too large."))
        try:
            payload = json.loads(self.rfile.read(length).decode("utf-8"))
            status, body = process_chat(payload)
            self._json(status, body)
        except (ValueError, UnicodeDecodeError):
            self._json(400, err("invalid_request", "Request body is not valid JSON."))
        except ValidationError as e:
            self._json(400, err("invalid_request", str(e)))
        except ProviderError as e:
            self._json(502, err("provider_error", e.user_message))
        except Exception as e:  # never crash the server
            sys.stderr.write("Unhandled error: %r\n" % (e,))
            self._json(500, err("server_error", "Something went wrong on the server. Please try again."))

    def _static(self, path):
        root = os.getenv("FRONTEND_DIR")
        if not root:
            return self._json(404, err("not_found", "Frontend is served separately."))
        root = Path(root).resolve()
        target = (root / path.lstrip("/")).resolve()
        if path in ("", "/") or not target.is_file():
            target = root / "index.html"
        if root not in target.parents and target != root / "index.html":
            return self._json(404, err("not_found", "Not found."))
        data = target.read_bytes()
        ctype = mimetypes.guess_type(str(target))[0] or "application/octet-stream"
        self.send_response(200)
        self.send_header("Content-Type", ctype + ("; charset=utf-8" if ctype.startswith("text/") or "javascript" in ctype else ""))
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)


def main():
    host, port = os.getenv("HOST", "0.0.0.0"), int(os.getenv("PORT", "8000"))
    s = config.get_settings()
    print("KisanVoice backend on %s:%d | AI configured: %s | default mode: %s"
          % (host, port, config.is_configured(s), config.default_mode(s)), flush=True)
    ThreadingHTTPServer((host, port), Handler).serve_forever()


if __name__ == "__main__":
    main()
