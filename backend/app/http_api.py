from __future__ import annotations

import json
import mimetypes
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import unquote, urlparse

from backend.app.app import AiosTaskApp
from backend.app.config import Settings


def make_http_server(
    settings: Settings | None = None,
    *,
    host: str = "127.0.0.1",
    port: int = 8000,
) -> ThreadingHTTPServer:
    app = AiosTaskApp(settings)

    class Handler(AiosTaskRequestHandler):
        task_app = app

    return ThreadingHTTPServer((host, port), Handler)


class AiosTaskRequestHandler(BaseHTTPRequestHandler):
    task_app: AiosTaskApp

    def do_GET(self) -> None:
        path = _path(self.path)
        if path == "/healthz":
            self._json(HTTPStatus.OK, self.task_app.health())
            return
        if path == "/" or path.startswith("/src/"):
            self._static(path)
            return
        if path == "/api/workspace/status":
            self._json(HTTPStatus.OK, self.task_app.workspace_status())
            return

        parts = _parts(path)
        if len(parts) == 3 and parts[:2] == ["api", "tasks"]:
            self._json(HTTPStatus.OK, self.task_app.get_task(parts[2]))
            return
        if len(parts) == 5 and parts[:2] == ["api", "tasks"] and parts[3] == "artifacts":
            self._artifact(parts[2], parts[4])
            return

        self._json(HTTPStatus.NOT_FOUND, {"error": "not_found"})

    def _static(self, path: str) -> None:
        frontend_root = self.task_app.settings.project_root / "frontend"
        relative = "index.html" if path == "/" else path.lstrip("/")
        target = (frontend_root / relative).resolve()
        try:
            target.relative_to(frontend_root.resolve())
        except ValueError:
            self._json(HTTPStatus.BAD_REQUEST, {"error": "invalid_path"})
            return
        if not target.exists() or not target.is_file():
            self._json(HTTPStatus.NOT_FOUND, {"error": "not_found"})
            return
        content = target.read_bytes()
        content_type = mimetypes.guess_type(str(target))[0] or "application/octet-stream"
        if target.suffix == ".mjs":
            content_type = "text/javascript"
        self.send_response(HTTPStatus.OK)
        self.send_header("Content-Type", f"{content_type}; charset=utf-8")
        self.send_header("Content-Length", str(len(content)))
        self.end_headers()
        self.wfile.write(content)

    def do_POST(self) -> None:
        path = _path(self.path)
        payload = self._read_json()
        if path == "/api/tasks":
            raw_input = str(payload.get("raw_input") or payload.get("input") or "")
            task_type = payload.get("task_type")
            source_id = payload.get("source_id")
            if not raw_input.strip():
                self._json(HTTPStatus.BAD_REQUEST, {"error": "raw_input_required"})
                return
            if task_type:
                task = self.task_app.create_task(str(task_type), raw_input, _optional_str(source_id))
            else:
                task = self.task_app.create_task_from_input(raw_input, _optional_str(source_id))
            self._json(HTTPStatus.CREATED, task.to_dict())
            return

        parts = _parts(path)
        if len(parts) == 4 and parts[:2] == ["api", "tasks"] and parts[3] == "collect":
            self._json(HTTPStatus.OK, self.task_app.collect_task(parts[2]).to_dict())
            return
        if len(parts) == 4 and parts[:2] == ["api", "tasks"] and parts[3] == "analyze":
            self._json(HTTPStatus.OK, self.task_app.analyze_task(parts[2]).to_dict())
            return

        self._json(HTTPStatus.NOT_FOUND, {"error": "not_found"})

    def _artifact(self, task_id: str, filename: str) -> None:
        if Path(filename).name != filename:
            self._json(HTTPStatus.BAD_REQUEST, {"error": "invalid_artifact"})
            return
        try:
            text = self.task_app.engine.storage.read_text(task_id, filename)
        except FileNotFoundError:
            self._json(HTTPStatus.NOT_FOUND, {"error": "not_found"})
            return
        encoded = text.encode("utf-8")
        self.send_response(HTTPStatus.OK)
        self.send_header("Content-Type", "text/plain; charset=utf-8")
        self.send_header("Content-Length", str(len(encoded)))
        self.end_headers()
        self.wfile.write(encoded)

    def _read_json(self) -> dict[str, object]:
        length = int(self.headers.get("Content-Length") or "0")
        if length <= 0:
            return {}
        raw = self.rfile.read(length).decode("utf-8")
        try:
            payload = json.loads(raw)
        except json.JSONDecodeError:
            return {}
        return payload if isinstance(payload, dict) else {}

    def _json(self, status: HTTPStatus, payload: dict[str, object]) -> None:
        encoded = json.dumps(payload, ensure_ascii=False, indent=2).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(encoded)))
        self.end_headers()
        self.wfile.write(encoded)

    def log_message(self, format: str, *args: object) -> None:
        return


def _path(raw_path: str) -> str:
    return urlparse(raw_path).path


def _parts(path: str) -> list[str]:
    return [unquote(part) for part in path.strip("/").split("/") if part]


def _optional_str(value: object) -> str | None:
    if value is None:
        return None
    text = str(value)
    return text if text else None
