import subprocess
import tempfile
import unittest
from pathlib import Path

from backend.app.config import Settings
from backend.app.services.workspace import get_workspace_status


class WorkspaceStatusTests(unittest.TestCase):
    def test_reports_existing_git_repo_from_repo_root_view(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            repo = root / "aios"
            repo.mkdir()
            subprocess.run(["git", "init", "-b", "main"], cwd=repo, check=True, capture_output=True)
            subprocess.run(
                ["git", "remote", "add", "origin", "https://example.test/aios.git"],
                cwd=repo,
                check=True,
                capture_output=True,
            )
            (repo / "README.md").write_text("# test\n", encoding="utf-8")
            subprocess.run(["git", "add", "README.md"], cwd=repo, check=True, capture_output=True)
            subprocess.run(
                ["git", "-c", "user.email=test@example.com", "-c", "user.name=Test", "commit", "-m", "init"],
                cwd=repo,
                check=True,
                capture_output=True,
            )
            (repo / "README.md").write_text("# test\nchanged\n", encoding="utf-8")
            settings = Settings.from_env(
                {
                    "AIOS_WORKSPACE_ROOT": str(root),
                    "AIOS_SKILL_ROOT": str(root / "skills"),
                    "AIOS_REPOS": "aios,missing",
                    "AIOS_RUNS_ROOT": str(root / "runs"),
                }
            )

            status = get_workspace_status(settings)

            self.assertTrue(status.exists)
            self.assertEqual(status.root, root)
            self.assertEqual(len(status.repos), 2)
            self.assertTrue(status.repos[0].exists)
            self.assertTrue(status.repos[0].is_git)
            self.assertEqual(status.repos[0].branch, "main")
            self.assertRegex(status.repos[0].commit, r"^[0-9a-f]{7,40}$")
            self.assertEqual(status.repos[0].git_root, repo.resolve())
            self.assertEqual(status.repos[0].remote_url, "https://example.test/aios.git")
            self.assertTrue(status.repos[0].dirty)
            self.assertFalse(status.repos[1].exists)


if __name__ == "__main__":
    unittest.main()
