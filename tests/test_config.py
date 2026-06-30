import os
import tempfile
import unittest
from pathlib import Path

from backend.app.config import Settings


class SettingsTests(unittest.TestCase):
    def test_loads_defaults_from_project_location(self):
        settings = Settings.from_env({})

        self.assertEqual(settings.project_root.name, "aios-task")
        self.assertEqual(settings.workspace_root, settings.project_root.parent)
        self.assertEqual(
            settings.skill_root,
            settings.workspace_root / ".agents" / "skills" / "backend",
        )
        self.assertEqual(settings.repos, ("aios", "zstack", "zstack-ui-next", "zstack-woodpecker"))
        self.assertEqual(settings.runs_root, settings.project_root / "runs")

    def test_env_overrides_paths_and_repos(self):
        with tempfile.TemporaryDirectory() as tmp:
            env = {
                "AIOS_WORKSPACE_ROOT": tmp,
                "AIOS_SKILL_ROOT": str(Path(tmp) / "skills"),
                "AIOS_REPOS": "aios, zstack ,",
                "AIOS_RUNS_ROOT": str(Path(tmp) / "custom-runs"),
            }

            settings = Settings.from_env(env)

            self.assertEqual(settings.workspace_root, Path(tmp))
            self.assertEqual(settings.skill_root, Path(tmp) / "skills")
            self.assertEqual(settings.repos, ("aios", "zstack"))
            self.assertEqual(settings.runs_root, Path(tmp) / "custom-runs")


if __name__ == "__main__":
    unittest.main()
