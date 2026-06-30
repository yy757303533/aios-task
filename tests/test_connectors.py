import subprocess
import tempfile
import unittest
from pathlib import Path

from backend.app.connectors.git import collect_repo_diff_summary
from backend.app.connectors.jenkins import console_text_url
from backend.app.connectors.jira import issue_key_from_text, issue_url


class ConnectorTests(unittest.TestCase):
    def test_jira_issue_key_and_url(self):
        self.assertEqual(issue_key_from_text("http://jira.zstack.io/browse/ZSTAC-84946"), "ZSTAC-84946")
        self.assertEqual(issue_url("http://jira.zstack.io", "ZSTAC-84946"), "http://jira.zstack.io/browse/ZSTAC-84946")

    def test_jenkins_console_text_url(self):
        self.assertEqual(
            console_text_url("https://jenkins.example/job/a/12/"),
            "https://jenkins.example/job/a/12/consoleText",
        )
        self.assertEqual(
            console_text_url("https://jenkins.example/job/a/12/console"),
            "https://jenkins.example/job/a/12/consoleText",
        )

    def test_collect_repo_diff_summary(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            subprocess.run(["git", "init", "-b", "main"], cwd=repo, check=True, capture_output=True)
            (repo / "README.md").write_text("one\n", encoding="utf-8")
            subprocess.run(["git", "add", "README.md"], cwd=repo, check=True, capture_output=True)
            subprocess.run(
                ["git", "-c", "user.email=test@example.com", "-c", "user.name=Test", "commit", "-m", "init"],
                cwd=repo,
                check=True,
                capture_output=True,
            )
            (repo / "README.md").write_text("one\ntwo\n", encoding="utf-8")

            summary = collect_repo_diff_summary(repo)

            self.assertIn("README.md", summary)
            self.assertIn("1 file changed", summary)


if __name__ == "__main__":
    unittest.main()
