from __future__ import annotations

from backend.app.config import Settings
from backend.app.models.task import AiosTask
from backend.app.services.code_context import render_code_context
from backend.app.services.evidence import collect_input_evidence, render_evidence_markdown
from backend.app.services.skill_registry import load_aios_skills
from backend.app.services.workspace import get_workspace_status
from backend.app.storage.runs import RunsStorage


class TaskEngine:
    def __init__(self, settings: Settings):
        self.settings = settings
        self.storage = RunsStorage(settings.runs_root)

    def create_task(self, task_type: str, raw_input: str, source_id: str | None = None) -> AiosTask:
        return self.storage.create_task(task_type=task_type, raw_input=raw_input, source_id=source_id)

    def collect(self, task_id: str) -> AiosTask:
        task = self.storage.get_task(task_id)
        workspace = get_workspace_status(self.settings)
        skills = load_aios_skills(self.settings)
        evidence = collect_input_evidence(task.raw_input)

        self.storage.write_text(task.task_id, "code-context.md", render_code_context(self.settings, workspace, skills))
        self.storage.write_text(task.task_id, "evidence.md", render_evidence_markdown(evidence))
        return self.storage.update_status(task.task_id, "collected")

    def analyze(self, task_id: str) -> AiosTask:
        task = self.storage.get_task(task_id)
        evidence = self._read_optional(task.task_id, "evidence.md")
        code_context = self._read_optional(task.task_id, "code-context.md")

        self.storage.write_text(task.task_id, "plan.md", _render_plan(task))
        self.storage.write_text(task.task_id, "analysis.md", _render_analysis(task, evidence, code_context))
        self.storage.write_text(task.task_id, "result.md", _render_result(task))
        self.storage.write_text(task.task_id, "jira-comment.md", _render_jira_comment(task))
        self.storage.write_text(task.task_id, "regression-point.md", _render_regression_point(task))
        return self.storage.update_status(task.task_id, "analyzed")

    def _read_optional(self, task_id: str, filename: str) -> str:
        try:
            return self.storage.read_text(task_id, filename)
        except FileNotFoundError:
            return ""


def _render_plan(task: AiosTask) -> str:
    return f"""# Plan

- Task: `{task.task_id}`
- Type: `{task.task_type}`

## Steps

1. 确认输入中的 Jira/TIC/Jenkins/环境/日志证据。
2. 对齐本地代码上下文，至少确认相关 repo、分支和 AIOS skills。
3. 根据任务类型生成分析或验证结论。
4. 写入外部系统前进入人工确认。
"""


def _render_analysis(task: AiosTask, evidence: str, code_context: str) -> str:
    return f"""# Analysis

- Task: `{task.task_id}`
- Type: `{task.task_type}`

## 当前证据

{_section_or_empty(evidence)}

## 代码上下文

{_section_or_empty(code_context)}

## 初步判断

当前已完成文件化证据整理。下一步应结合对应 AIOS skill 输出更细的直接原因、缺失信息和建议动作。
"""


def _render_result(task: AiosTask) -> str:
    return f"""# Result

- Task: `{task.task_id}`
- Type: `{task.task_type}`
- Status: draft

结论仍为草稿，需要人工 review 后再用于 Jira/TIC/Confluence。
"""


def _render_jira_comment(task: AiosTask) -> str:
    return f"""# Jira Comment Draft

任务 `{task.task_id}` 已生成初步分析草稿。

写入 Jira/TIC 前需要人工确认，不能自动回写。
"""


def _render_regression_point(task: AiosTask) -> str:
    return f"""# Regression Point

## 回归点

- 来源任务：`{task.task_id}`
- 任务类型：`{task.task_type}`
- 当前结论：待人工确认后沉淀为手工回归点或自动化候选。
"""


def _section_or_empty(text: str) -> str:
    return text.strip() if text.strip() else "_暂无_"
