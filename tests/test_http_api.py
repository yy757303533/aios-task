import json
import tempfile
import threading
import unittest
import urllib.error
import urllib.request
from pathlib import Path

from backend.app.config import Settings
from backend.app.http_api import make_http_server


class HttpApiTests(unittest.TestCase):
    def test_task_flow_over_http(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            settings = Settings.from_env(
                {
                    "AIOS_WORKSPACE_ROOT": str(root),
                    "AIOS_SKILL_ROOT": str(root / "skills"),
                    "AIOS_REPOS": "",
                    "AIOS_RUNS_ROOT": str(root / "runs"),
                }
            )
            server = make_http_server(settings, host="127.0.0.1", port=0)
            thread = threading.Thread(target=server.serve_forever, daemon=True)
            thread.start()
            base_url = f"http://127.0.0.1:{server.server_port}"
            try:
                health = _get_json(f"{base_url}/healthz")
                self.assertEqual(health["status"], "ok")

                html = _get_text(f"{base_url}/")
                self.assertIn("AIOS Task", html)
                self.assertIn("/src/app.js", html)

                created = _post_json(
                    f"{base_url}/api/tasks",
                    {"raw_input": "分析 ZSTAC-84946"},
                )
                self.assertEqual(created["task_type"], "bug_analysis")
                task_id = created["task_id"]

                collected = _post_json(f"{base_url}/api/tasks/{task_id}/collect", {})
                self.assertEqual(collected["status"], "collected")

                analyzed = _post_json(f"{base_url}/api/tasks/{task_id}/analyze", {})
                self.assertEqual(analyzed["status"], "analyzed")

                detail = _get_json(f"{base_url}/api/tasks/{task_id}")
                self.assertEqual(detail["task"]["status"], "analyzed")
                self.assertIn("analysis.md", detail["artifacts"])

                artifact = _get_text(f"{base_url}/api/tasks/{task_id}/artifacts/analysis.md")
                self.assertIn("# Analysis", artifact)
            finally:
                server.shutdown()
                server.server_close()

    def test_unknown_route_returns_json_404(self):
        with tempfile.TemporaryDirectory() as tmp:
            settings = Settings.from_env(
                {
                    "AIOS_WORKSPACE_ROOT": tmp,
                    "AIOS_SKILL_ROOT": str(Path(tmp) / "skills"),
                    "AIOS_REPOS": "",
                    "AIOS_RUNS_ROOT": str(Path(tmp) / "runs"),
                }
            )
            server = make_http_server(settings, host="127.0.0.1", port=0)
            thread = threading.Thread(target=server.serve_forever, daemon=True)
            thread.start()
            try:
                with self.assertRaises(urllib.error.HTTPError) as ctx:
                    _get_json(f"http://127.0.0.1:{server.server_port}/missing")
                self.assertEqual(ctx.exception.code, 404)
                payload = json.loads(ctx.exception.read().decode("utf-8"))
                ctx.exception.close()
                self.assertEqual(payload["error"], "not_found")
            finally:
                server.shutdown()
                server.server_close()


def _get_json(url: str) -> dict:
    with urllib.request.urlopen(url, timeout=5) as response:
        return json.loads(response.read().decode("utf-8"))


def _get_text(url: str) -> str:
    with urllib.request.urlopen(url, timeout=5) as response:
        return response.read().decode("utf-8")


def _post_json(url: str, payload: dict) -> dict:
    request = urllib.request.Request(
        url,
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    with urllib.request.urlopen(request, timeout=5) as response:
        return json.loads(response.read().decode("utf-8"))


if __name__ == "__main__":
    unittest.main()
