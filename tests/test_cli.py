import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


class CliTests(unittest.TestCase):
    def test_health_outputs_json(self):
        with tempfile.TemporaryDirectory() as tmp:
            result = subprocess.run(
                [
                    sys.executable,
                    "-m",
                    "backend.app.cli",
                    "health",
                ],
                cwd=Path(__file__).resolve().parents[1],
                env={
                    "AIOS_WORKSPACE_ROOT": tmp,
                    "AIOS_SKILL_ROOT": str(Path(tmp) / "skills"),
                    "AIOS_REPOS": "",
                    "AIOS_RUNS_ROOT": str(Path(tmp) / "runs"),
                },
                check=True,
                capture_output=True,
                text=True,
            )

            payload = json.loads(result.stdout)
            self.assertEqual(payload["status"], "ok")

    def test_create_collect_analyze_show_flow(self):
        with tempfile.TemporaryDirectory() as tmp:
            env = {
                "AIOS_WORKSPACE_ROOT": tmp,
                "AIOS_SKILL_ROOT": str(Path(tmp) / "skills"),
                "AIOS_REPOS": "",
                "AIOS_RUNS_ROOT": str(Path(tmp) / "runs"),
            }
            root = Path(__file__).resolve().parents[1]

            create = subprocess.run(
                [
                    sys.executable,
                    "-m",
                    "backend.app.cli",
                    "create",
                    "--input",
                    "分析 ZSTAC-84946",
                ],
                cwd=root,
                env=env,
                check=True,
                capture_output=True,
                text=True,
            )
            task_id = json.loads(create.stdout)["task_id"]
            subprocess.run(
                [sys.executable, "-m", "backend.app.cli", "collect", task_id],
                cwd=root,
                env=env,
                check=True,
                capture_output=True,
                text=True,
            )
            subprocess.run(
                [sys.executable, "-m", "backend.app.cli", "analyze", task_id],
                cwd=root,
                env=env,
                check=True,
                capture_output=True,
                text=True,
            )
            show = subprocess.run(
                [sys.executable, "-m", "backend.app.cli", "show", task_id],
                cwd=root,
                env=env,
                check=True,
                capture_output=True,
                text=True,
            )

            detail = json.loads(show.stdout)
            self.assertEqual(detail["task"]["status"], "analyzed")
            self.assertIn("jira-comment.md", detail["artifacts"])


if __name__ == "__main__":
    unittest.main()
