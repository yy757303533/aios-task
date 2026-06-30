import tempfile
import unittest
from pathlib import Path

from backend.app.app import AiosTaskApp
from backend.app.config import Settings
from backend.app.services.action_gate import ActionGate


class ActionGateAndAppTests(unittest.TestCase):
    def test_action_gate_creates_pending_action_and_requires_confirmation(self):
        gate = ActionGate()

        action = gate.propose("jira_comment", "写入 Jira 评论")

        self.assertTrue(action.requires_confirmation)
        self.assertEqual(action.action_type, "jira_comment")
        self.assertIn(action.action_id, gate.pending_ids())
        self.assertEqual(gate.confirm(action.action_id).action_id, action.action_id)
        self.assertNotIn(action.action_id, gate.pending_ids())

    def test_app_exposes_health_workspace_and_task_flow(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            settings = Settings.from_env(
                {
                    "AIOS_WORKSPACE_ROOT": str(root),
                    "AIOS_SKILL_ROOT": str(root / "skills"),
                    "AIOS_REPOS": "aios",
                    "AIOS_RUNS_ROOT": str(root / "runs"),
                }
            )
            app = AiosTaskApp(settings)

            self.assertEqual(app.health()["status"], "ok")
            workspace = app.workspace_status()
            self.assertTrue(workspace["exists"])
            self.assertFalse(workspace["repos"][0]["exists"])
            task = app.create_task(
                task_type="automation_analysis",
                raw_input="看 /tmp/summary.tsv",
            )
            app.collect_task(task.task_id)
            app.analyze_task(task.task_id)
            detail = app.get_task(task.task_id)

            self.assertEqual(detail["task"]["status"], "analyzed")
            self.assertIn("evidence.md", detail["artifacts"])
            self.assertIn("analysis.md", detail["artifacts"])


if __name__ == "__main__":
    unittest.main()
