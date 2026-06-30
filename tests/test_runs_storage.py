import json
import tempfile
import unittest
from pathlib import Path

from backend.app.config import Settings
from backend.app.storage.runs import RunsStorage


class RunsStorageTests(unittest.TestCase):
    def test_creates_task_files_with_sanitized_task_id(self):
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
            storage = RunsStorage(settings.runs_root)

            task = storage.create_task(
                task_type="bug_analysis",
                raw_input="http://jira.zstack.io/browse/ZSTAC-84946",
                source_id="ZSTAC-84946",
            )

            task_dir = root / "runs" / "ZSTAC-84946"
            self.assertEqual(task.task_id, "ZSTAC-84946")
            self.assertTrue((task_dir / "task.json").exists())
            self.assertEqual((task_dir / "input.md").read_text(encoding="utf-8"), "http://jira.zstack.io/browse/ZSTAC-84946\n")
            payload = json.loads((task_dir / "task.json").read_text(encoding="utf-8"))
            self.assertEqual(payload["task_type"], "bug_analysis")
            self.assertEqual(payload["status"], "created")

    def test_does_not_overwrite_existing_task_directory(self):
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
            storage = RunsStorage(settings.runs_root)

            first = storage.create_task("bug_analysis", "first", "ZSTAC-84946")
            second = storage.create_task("bug_analysis", "second", "ZSTAC-84946")

            self.assertEqual(first.task_id, "ZSTAC-84946")
            self.assertEqual(second.task_id, "ZSTAC-84946-2")
            self.assertEqual((root / "runs" / "ZSTAC-84946" / "input.md").read_text(encoding="utf-8"), "first\n")
            self.assertEqual((root / "runs" / "ZSTAC-84946-2" / "input.md").read_text(encoding="utf-8"), "second\n")


if __name__ == "__main__":
    unittest.main()
