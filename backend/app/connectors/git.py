from __future__ import annotations

import subprocess
from pathlib import Path


def collect_repo_diff_summary(repo_path: Path) -> str:
    result = subprocess.run(
        ["git", "diff", "--stat"],
        cwd=repo_path,
        check=False,
        capture_output=True,
        text=True,
        timeout=10,
    )
    if result.returncode != 0:
        return result.stderr.strip()
    return result.stdout.strip()
