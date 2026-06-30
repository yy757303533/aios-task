# AIOS Task Contract

AIOS Task 是第一版唯一核心对象。它表示一次真实的 AIOS 测试工作，而不是一个通用项目管理任务。

## Task Types

| Type | Use When | Default Outputs |
|---|---|---|
| `bug_analysis` | 用户给 Jira/TIC/日志，需要先看懂问题 | `analysis.md`、`evidence.md`、`regression-point.md` |
| `bug_verification` | 用户给 Jira/TIC + 环境，需要验证修复 | `plan.md`、`result.md`、`jira-comment.md` |
| `release_regression` | 发版前检查更新的推理服务和风险 | `plan.md`、`result.md`、`regression-point.md` |
| `automation_analysis` | 分析 Jenkins/Woodpecker/summary.tsv | `evidence.md`、`analysis.md`、`regression-point.md` |

## Required Files

每个任务目录至少包含：

```text
task.json
input.md
code-context.md
evidence.md
plan.md
analysis.md
result.md
jira-comment.md
regression-point.md
```

`task.json` 是机器可读状态，其他文件是人可读证据和结论。

## Status

| Status | Meaning |
|---|---|
| `created` | 已保存原始输入 |
| `collected` | 已生成代码上下文和证据摘要 |
| `analyzed` | 已生成计划、分析、结果和评论草稿 |

后续可扩展 `waiting_confirmation`、`written_back`、`blocked`，但第一版先不引入复杂状态机。
