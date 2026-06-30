import tempfile
import unittest
from pathlib import Path

from backend.app.config import Settings
from backend.app.services.task_engine import TaskEngine


class TaskEngineTests(unittest.TestCase):
    def test_create_collect_and_analyze_task(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / ".agents" / "skills" / "backend" / "aios-bug").mkdir(parents=True)
            (root / ".agents" / "skills" / "backend" / "aios-bug" / "SKILL.md").write_text(
                """---
name: aios-bug
description: AIOS Bug flow
tags: [aios, bug]
---
""",
                encoding="utf-8",
            )
            settings = Settings.from_env(
                {
                    "AIOS_WORKSPACE_ROOT": str(root),
                    "AIOS_SKILL_ROOT": str(root / ".agents" / "skills" / "backend"),
                    "AIOS_REPOS": "aios",
                    "AIOS_RUNS_ROOT": str(root / "runs"),
                }
            )
            engine = TaskEngine(settings)

            task = engine.create_task(
                task_type="bug_analysis",
                raw_input="分析 ZSTAC-84946，Jenkins https://jenkins.example/job/1/console",
                source_id="ZSTAC-84946",
            )
            collected = engine.collect(task.task_id)
            analyzed = engine.analyze(task.task_id)

            task_dir = root / "runs" / "ZSTAC-84946"
            self.assertEqual(collected.status, "collected")
            self.assertEqual(analyzed.status, "analyzed")
            self.assertIn("| jira | ZSTAC-84946 |", (task_dir / "evidence.md").read_text(encoding="utf-8"))
            self.assertIn("# Code Context", (task_dir / "code-context.md").read_text(encoding="utf-8"))
            self.assertIn("bug_analysis", (task_dir / "analysis.md").read_text(encoding="utf-8"))
            self.assertIn("人工确认", (task_dir / "jira-comment.md").read_text(encoding="utf-8"))
            self.assertIn("回归点", (task_dir / "regression-point.md").read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
