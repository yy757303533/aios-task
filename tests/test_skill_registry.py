import tempfile
import unittest
from pathlib import Path

from backend.app.config import Settings
from backend.app.services.skill_registry import load_aios_skills


class SkillRegistryTests(unittest.TestCase):
    def test_loads_skill_frontmatter_without_full_body_dependency(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            skill_dir = root / "skills" / "aios-bug"
            skill_dir.mkdir(parents=True)
            (skill_dir / "SKILL.md").write_text(
                """---
name: aios-bug
description: >
  AIOS Bug 全流程入口。
tags: [aios, bug, jira]
---

# Body
""",
                encoding="utf-8",
            )
            settings = Settings.from_env(
                {
                    "AIOS_WORKSPACE_ROOT": str(root),
                    "AIOS_SKILL_ROOT": str(root / "skills"),
                    "AIOS_REPOS": "",
                    "AIOS_RUNS_ROOT": str(root / "runs"),
                }
            )

            skills = load_aios_skills(settings, names=("aios-bug", "aios-missing"))

            self.assertEqual(skills[0].name, "aios-bug")
            self.assertTrue(skills[0].exists)
            self.assertIn("AIOS Bug", skills[0].description)
            self.assertEqual(skills[0].tags, ("aios", "bug", "jira"))
            self.assertFalse(skills[1].exists)


if __name__ == "__main__":
    unittest.main()
