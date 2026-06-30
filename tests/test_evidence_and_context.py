import tempfile
import unittest
from pathlib import Path

from backend.app.config import Settings
from backend.app.services.code_context import render_code_context
from backend.app.services.evidence import collect_input_evidence, render_evidence_markdown
from backend.app.services.skill_registry import SkillInfo
from backend.app.services.workspace import RepoStatus, WorkspaceStatus


class EvidenceAndContextTests(unittest.TestCase):
    def test_collects_structured_evidence_from_free_text(self):
        text = """
        请分析 http://jira.zstack.io/browse/ZSTAC-84946
        Jenkins: https://jenkins.example/job/aios/123/console
        环境 172.20.1.159，结果在 /tmp/summary.tsv
        推理服务 http://172.20.10.243:3000/v1/models
        """

        evidence = collect_input_evidence(text)

        self.assertIn(("jira", "ZSTAC-84946"), [(item.kind, item.value) for item in evidence])
        self.assertIn(("jenkins", "https://jenkins.example/job/aios/123/console"), [(item.kind, item.value) for item in evidence])
        self.assertIn(("summary_tsv", "/tmp/summary.tsv"), [(item.kind, item.value) for item in evidence])
        self.assertIn(("ip", "172.20.1.159"), [(item.kind, item.value) for item in evidence])
        self.assertIn(("url", "http://172.20.10.243:3000/v1/models"), [(item.kind, item.value) for item in evidence])

    def test_renders_evidence_markdown(self):
        markdown = render_evidence_markdown(collect_input_evidence("ZSTAC-84946 /tmp/summary.tsv"))

        self.assertIn("# Evidence", markdown)
        self.assertIn("| jira | ZSTAC-84946 |", markdown)
        self.assertIn("| summary_tsv | /tmp/summary.tsv |", markdown)

    def test_renders_code_context_markdown(self):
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
            workspace = WorkspaceStatus(
                root=root,
                exists=True,
                repos=(
                    RepoStatus(
                        name="aios",
                        path=root / "aios",
                        exists=True,
                        is_git=True,
                        git_root=root / "aios",
                        branch="main",
                        commit="abc1234",
                        remote_url="https://example.test/aios.git",
                        dirty=True,
                        detail="ok",
                    ),
                ),
            )
            skills = (
                SkillInfo(
                    name="aios-bug",
                    path=root / "skills" / "aios-bug" / "SKILL.md",
                    exists=True,
                    description="bug flow",
                    tags=("aios", "bug"),
                ),
            )

            markdown = render_code_context(settings, workspace, skills)

            self.assertIn("# Code Context", markdown)
            self.assertIn(str(root), markdown)
            self.assertIn("| aios |", markdown)
            self.assertIn("| yes | yes | main | abc1234 | yes | https://example.test/aios.git | ok |", markdown)
            self.assertIn("| aios-bug | yes | bug flow |", markdown)


if __name__ == "__main__":
    unittest.main()
