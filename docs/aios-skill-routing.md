# AIOS Skill Routing

AIOS Task 复用 `zstack-workspace` 中已有 AIOS skills，不复制它们的长知识。

| Task Situation | Primary Skill |
|---|---|
| 创建、分析、验证 Bug/TIC，生成 Jira 评论 | `aios-bug` |
| 推理服务连通性、日志采集、现场诊断 | `aios-inference-diagnose` |
| 业务链路、Model Center、virtiofs、代码入口 | `aios-business-overview` |
| Woodpecker、guestos-win、summary.tsv、批量 case | `aios-guestos-woodpecker` |
| 测试计划、覆盖矩阵、自动化建议、Confluence | `aios-write-testplan` |
| 切分支、更新代码、准备本地代码基线 | `aios-switch-branch` |

## Routing Rules

- `bug_analysis` 默认先走 `aios-bug`，需要代码链路时再参考 `aios-business-overview`。
- `bug_verification` 默认先走 `aios-bug` 的验证门禁，涉及推理服务现场证据时联动 `aios-inference-diagnose`。
- `release_regression` 默认看本地代码变更、推理服务更新点和自动化结果，再沉淀到 `aios-write-testplan`。
- `automation_analysis` 涉及 Woodpecker/summary.tsv 时优先走 `aios-guestos-woodpecker`。

## Non Goals

- 不把所有 AIOS skills 合并。
- 不在 AIOS Task 中复制业务地图全文。
- 不让 AIOS Task 绕过现有 skill 的质量门禁。
