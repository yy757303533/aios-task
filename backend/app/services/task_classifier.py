from __future__ import annotations

import re
from dataclasses import dataclass


@dataclass(frozen=True)
class TaskClassification:
    task_type: str
    confidence: str
    reason: str


def classify_task(text: str) -> TaskClassification:
    lowered = text.lower()

    if _has_any(text, ("验证", "看这个修复", "修复没", "回归")) and _has_issue_key_or_tic(text):
        return TaskClassification("bug_verification", "high", "issue verification wording")

    if _has_any(text, ("发版", "版本前", "release")) and _has_any(text, ("推理服务", "回归", "vllm", "sglang", "mindie")):
        return TaskClassification("release_regression", "high", "release regression wording")

    if _has_any(text, ("summary.tsv", "jenkins", "woodpecker", "自动化", "consoletext")):
        return TaskClassification("automation_analysis", "high", "automation evidence wording")

    if _has_issue_key_or_tic(text) or "jira" in lowered:
        return TaskClassification("bug_analysis", "medium", "issue reference")

    return TaskClassification("bug_analysis", "low", "default to analysis")


def _has_any(text: str, needles: tuple[str, ...]) -> bool:
    lowered = text.lower()
    return any(needle.lower() in lowered for needle in needles)


def _has_issue_key_or_tic(text: str) -> bool:
    return bool(re.search(r"\b[A-Z]+-\d+\b", text, flags=re.IGNORECASE)) or "tic" in text.lower()
