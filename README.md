# AIOS Task

AIOS Task 是面向 AIOS 测试日常工作的本地工作台。它不是通用测试平台，也不是 Michelle 的延续版，而是一个更轻的任务编排器：

```text
AIOS 测试任务
  -> 读取本地 zstack-workspace 代码
  -> 收集 Jira / TIC / Jenkins / Git / Confluence / 日志证据
  -> 复用 AIOS skills 的规则和质量门禁
  -> 生成分析结论、验证计划、评论草稿和回归点
  -> 人工确认后再写入外部系统
```

## 为什么要新建

Michelle 的原始主线是：

```text
PRD -> Coverage -> TestCase -> Run -> Regression Asset -> Diagnosis
```

这条线更像通用测试设计平台。AIOS 当前真正需要的是问题驱动的工作流：

```text
Jira / TIC / Jenkins / 环境 / 日志 / 本地代码
  -> 分析问题
  -> 验证修复
  -> 发版前回归
  -> 自动化结果复盘
  -> 沉淀回归点
```

两套模型强行融合会变得别扭，所以本项目重新开始，只保留 Michelle 中有价值的底层思路，不继承 PRD、Coverage、TestCase 那套产品主线。

## 定位

AIOS Task 的定位是：

- AIOS 测试工作台。
- 本地代码和外部系统的证据编排器。
- AIOS skills 的可视化/可执行入口。
- Jira/TIC/Jenkins/Git/Confluence 操作前的分析和草稿生成器。

AIOS Task 不追求第一版就自动完成所有事情。它的第一目标是让测试同学在真实 AIOS 工作中少翻代码、少整理日志、少重复写评论，同时让每次分析和验证都能留下可复用的证据。

## 不做什么

第一阶段明确不做：

- 不做通用 AI 测试平台。
- 不做 PRD/Coverage/TestCase 主流程。
- 不做通用 Web 自动化执行器。
- 不做插件市场或独立 skill 分发系统。
- 不做复杂权限、团队空间、看板和报表。
- 不默认写 Jira、改 Confluence、改代码、推送分支或操作环境。

这些事情不是永远不做，而是不作为第一阶段目标。

## 核心原则

### 1. AIOS Task 是唯一主对象

第一版只围绕 `AIOS Task` 展开。每个任务都来自一个真实测试工作场景，而不是来自抽象项目管理流程。

任务类型先保留四类：

| 类型 | 说明 |
|---|---|
| `bug_analysis` | 分析已有 Jira/TIC/日志，解释问题现象、证据和缺口 |
| `bug_verification` | 根据 Jira/TIC 和环境生成验证计划、收集证据、输出验证结论 |
| `release_regression` | 发版前检查更新的推理服务、自动化结果、风险点 |
| `automation_analysis` | 分析 Jenkins/Woodpecker/summary.tsv 结果，归因失败和 rerun 建议 |

后续再考虑 `testplan_update`，用于把回归点沉淀到测试计划或 Confluence。

### 2. 本地代码是一等证据

很多 AIOS 判断必须看本地代码。AIOS Task 每次任务都应该先确认代码上下文，再输出结论。

代码上下文分级：

| 级别 | 什么时候做 | 内容 |
|---|---|---|
| L0 代码基线 | 默认都做 | repo 是否存在、当前分支、commit |
| L1 代码入口 | 大多数任务都做 | 相关模块、关键文件、入口函数 |
| L2 变更分析 | 发版回归、修复验证、MR/Jira 分析 | diff、最近提交、影响范围 |
| L3 根因追代码 | 用户要求定位根因或日志必须结合代码 | 调用链、异常路径、责任层判断 |

### 3. 先证据，后结论

输出结论前必须区分：

- 已确认事实
- 初步判断
- 还缺的信息
- 下一步建议

只拿到日志错误时，只能说直接原因，不能直接写根因。

### 4. 只读默认，写入需确认

默认允许自动执行：

- 读取本地代码
- 查看分支、commit、diff
- 读取 Jira/TIC 内容和评论
- 读取 Jenkins console 和构建结果
- 读取 Confluence 页面
- 读取本地 AIOS skills
- 生成分析、计划、评论草稿

需要人工确认后才能执行：

- 创建 Jira
- 写 Jira 评论
- 更新 Confluence
- 修改代码
- 提交 commit
- push 分支
- 操作环境

高风险动作默认禁止，除非用户明确授权：

- 重启服务
- 删除资源
- 修改数据库
- 修改生产/共享环境配置
- 执行破坏性压测

### 5. 复用现有 AIOS skills，不重新发明规则

AIOS Task 不复制所有 AIOS 业务知识，而是读取和复用 `zstack-workspace` 中已有 skills：

```text
/Users/yy/code/zstack-workspace/.agents/skills/backend/
  aios-bug/
  aios-inference-diagnose/
  aios-business-overview/
  aios-guestos-woodpecker/
  aios-write-testplan/
  aios-switch-branch/
```

各 skill 的职责保持不变：

| Skill | 作用 |
|---|---|
| `aios-bug` | Bug 创建、分析、验证、TIC 回归、Jira 评论和质量门禁 |
| `aios-inference-diagnose` | 推理服务现场诊断、日志采集、服务验证 |
| `aios-business-overview` | AIOS 业务地图、代码入口、运行链路解释 |
| `aios-guestos-woodpecker` | Woodpecker、guestos-win、summary.tsv、批量 case 分析 |
| `aios-write-testplan` | 测试计划、覆盖矩阵、自动化建议、Confluence 发布 |
| `aios-switch-branch` | 本地代码基线准备、切分支、更新代码 |

AIOS Task 负责把它们串起来。

## 第一版输入

AIOS Task 接受这些输入：

| 输入 | 示例 |
|---|---|
| Jira | `ZSTAC-84946`、`http://jira.zstack.io/browse/ZSTAC-84946` |
| TIC | 客户问题编号、TIC 链接、问题描述 |
| Jenkins | job URL、build URL、consoleText |
| 环境 | MN IP、推理服务 URL、Model Center、K8s、Woodpecker 节点 |
| 日志 | 本地日志文件、远端日志路径、附件 |
| 自动化结果 | `summary.tsv`、Woodpecker run 目录 |
| 版本信息 | 发版版本、分支、MR、commit |

## 第一版输出

每个任务输出结构化结果：

| 输出 | 说明 |
|---|---|
| 代码上下文 | 相关 repo、分支、commit、入口文件、关键逻辑 |
| 证据摘要 | Jira/TIC/日志/Jenkins/Git/Confluence/summary.tsv 中的关键事实 |
| 分析结论 | 问题是什么、影响范围、可能责任层、缺失信息 |
| 验证计划 | 原始问题复现、修复点验证、影响范围回归、证据清单 |
| 验证结果 | 通过/不通过/阻塞，以及对应证据 |
| Jira 评论草稿 | 可人工确认后写入 Jira/TIC |
| 回归点 | 后续手工回归、自动化候选或测试计划补充点 |

## 推荐任务产物

第一阶段可以先用文件保存任务结果，避免过早引入复杂数据库。

```text
runs/
  ZSTAC-84946/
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

没有 Jira 编号时使用时间和任务类型：

```text
runs/2026-06-30-release-regression-vllm/
```

后续如果需要搜索、筛选、统计，再把这些文件结果同步到 SQLite 或 PostgreSQL。

## 配置

第一版通过环境变量指向真实工作区：

```bash
AIOS_WORKSPACE_ROOT=/Users/yy/code/zstack-workspace
AIOS_SKILL_ROOT=/Users/yy/code/zstack-workspace/.agents/skills/backend
AIOS_REPOS=aios,zstack,zstack-ui-next,zstack-woodpecker
```

外部系统连接可以先复用 `zstack-workspace` 里的 MCP/Jira 配置，不在本项目中保存真实密码。

## 最小实现形态

第一版先做本地后端、CLI、HTTP API、静态前端和文件化任务，不做复杂 Web 平台。

推荐技术取舍：

| 部分 | 第一版做法 |
|---|---|
| 后端 | Python 标准库核心逻辑和标准库 HTTP API |
| 数据存储 | 文件优先，`runs/<task-id>/` 保存任务产物 |
| 数据库 | 暂不引入；需要列表、筛选、统计后再加 SQLite |
| 前端 | 零依赖静态页面，由后端服务直接托管 |
| LLM | 先抽 Michelle 的 gateway 思路，做简化版 provider 调用 |
| 外部系统 | 先只读，写入动作进入待确认队列 |

核心模块可以这样拆：

```text
backend/app/
  app.py             # 标准库应用门面
  cli.py             # 本地命令入口
  server.py          # HTTP 服务启动入口
  http_api.py        # API 和静态前端托管
  config.py
  models/
    task.py
    evidence.py
    action.py
  services/
    workspace.py        # zstack-workspace 状态、repo、分支、commit
    skill_registry.py   # 读取 AIOS skills
    code_context.py     # 生成 code-context.md
    evidence.py         # 统一证据模型
    task_engine.py      # AIOS Task 编排
    action_gate.py      # 写 Jira/Confluence/代码前的确认门禁
  connectors/
    jira.py
    jenkins.py
    git.py
    confluence.py
  llm/
    gateway.py
    prompts/
  storage/
    runs.py
```

### 启动服务

后端 API 和前端页面用同一个命令启动：

```bash
python3 -m backend.app.server --host 127.0.0.1 --port 8000
```

打开：

```text
http://127.0.0.1:8000/
```

### CLI

CLI 命令和 HTTP API 保持一一对应：

```bash
python3 -m backend.app.cli health
python3 -m backend.app.cli workspace
python3 -m backend.app.cli create --input "分析 ZSTAC-84946"
python3 -m backend.app.cli collect ZSTAC-84946
python3 -m backend.app.cli analyze ZSTAC-84946
python3 -m backend.app.cli show ZSTAC-84946
```

### HTTP API

第一批 HTTP API 只保留流程必需项：

| API | 作用 |
|---|---|
| `GET /healthz` | 服务健康检查 |
| `GET /workspace/status` | 检查 `zstack-workspace`、repo、skills |
| `POST /tasks` | 创建 AIOS Task |
| `GET /tasks/{task_id}` | 查看任务产物 |
| `POST /tasks/{task_id}/collect` | 收集代码和外部证据 |
| `POST /tasks/{task_id}/analyze` | 生成分析、计划、结果草稿 |
| `POST /actions/{action_id}/confirm` | 人工确认后执行写入动作 |

这套结构的重点是先把真实任务跑通。复杂 UI、数据库、统计报表都等流程稳定后再补。

## 底层能力来源

可以从 Michelle 借这些能力或设计：

| Michelle 能力 | 处理方式 |
|---|---|
| LLM gateway | 可以迁移或重写一个简化版 |
| prompt registry | 可以保留版本化 prompt 思路 |
| artifact/run 记录 | 保留任务产物和证据目录思路 |
| dev context / workspace search | 保留本地代码搜索和证据打包思路 |
| diagnosis 结构 | 改造成 AIOS 问题分析结构 |

不迁移：

| Michelle 能力 | 原因 |
|---|---|
| PRD/Coverage/TestCase | 和 AIOS 当前问题驱动工作流不匹配 |
| 通用 Web agent runner | 第一版不做通用 Web 自动化 |
| replay asset | 后续可借鉴，但第一版不作为核心 |
| 大 Dashboard | 容易重新平台化 |

## 实现阶段

### Phase 0：文档和任务协议

目标：把 AIOS Task 的对象、输入、输出和质量门禁定下来。

交付：

- `README.md`
- `docs/task-contract.md`
- `docs/permission-gates.md`
- `docs/aios-skill-routing.md`

### Phase 1：本地代码和 skill 读取

目标：证明项目能稳定读取 `zstack-workspace`。

交付：

- Workspace status
- repo 分支/commit 检查
- AIOS skill 列表和内容读取
- 代码搜索能力
- `code-context.md` 生成

### Phase 2：AIOS Task 文件化闭环

目标：不接数据库，先把真实任务跑成文件产物。

交付：

- 创建任务
- 保存输入
- 生成 evidence
- 生成 plan/analysis/result/comment/regression point
- 支持四类任务：bug 分析、bug 验证、发版回归、自动化结果分析

### Phase 3：外部系统只读连接

目标：让 AIOS Task 能自动收集证据。

交付：

- Jira/TIC 读取
- Jenkins console 读取
- Git diff/commit/MR 读取
- Confluence 读取
- 证据脱敏和摘要

### Phase 4：人工确认后的写入动作

目标：只在人确认后写外部系统。

交付：

- 写 Jira 评论
- 创建 Jira bug
- 更新 Confluence 草稿或页面
- 生成 patch 或 commit 建议

### Phase 5：轻量 UI

目标：只展示真实工作流，不做大平台。

页面先保留三个：

| 页面 | 作用 |
|---|---|
| Workspace 状态 | zstack-workspace、repo、skills、外部连接状态 |
| AIOS Task 入口 | 粘贴 Jira/TIC/Jenkins/环境/summary.tsv，创建任务 |
| Task 详情 | 展示证据、结论、评论草稿和待确认动作 |

## 第一版验收标准

第一版不以页面好不好看为标准，而以能不能服务真实工作为标准：

- 能分析一个已有 AIOS Jira/TIC，并输出可信证据和缺失信息。
- 能为一个 bug 生成验证计划和 Jira 评论草稿。
- 能做一次发版前推理服务回归摘要。
- 能分析一次 Jenkins/Woodpecker/summary.tsv 自动化结果。
- 每次任务都能说明看了哪些本地代码、哪些日志、哪些外部证据。
- 写入 Jira/Confluence 前必须有人确认。

## 当前结论

AIOS Task 应该是一套新的轻量代码，而不是继续改 Michelle。

Michelle 保留为原型和零件库；AIOS Task 专门服务 AIOS 测试日常。第一阶段只把一条真实工作流跑顺，不提前做成通用平台。
