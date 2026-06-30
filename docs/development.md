# Development

## Run Tests

```bash
python3 -m unittest discover -s tests
```

当前测试只依赖 Python 标准库，不要求先安装 FastAPI、pytest 或数据库。

## Run Service

启动后端 API 和静态前端：

```bash
python3 -m backend.app.server --host 127.0.0.1 --port 8000
```

浏览器打开：

```text
http://127.0.0.1:8000/
```

这个服务同时提供：

- 前端页面：`/`
- Workspace 状态：`/api/workspace/status`
- 任务 API：`/api/tasks`
- 任务产物：`/api/tasks/{task_id}/artifacts/{filename}`

## Local CLI

```bash
python3 -m backend.app.cli health
python3 -m backend.app.cli workspace
python3 -m backend.app.cli create --input "分析 ZSTAC-84946"
python3 -m backend.app.cli collect ZSTAC-84946
python3 -m backend.app.cli analyze ZSTAC-84946
python3 -m backend.app.cli show ZSTAC-84946
```

如果重复创建同一个 Jira 任务，目录会自动加后缀，例如 `ZSTAC-84946-2`，避免覆盖旧证据。

## Environment

默认会把当前项目的上级目录当作 `zstack-workspace`。也可以显式配置：

```bash
export AIOS_WORKSPACE_ROOT=/Users/yy/code/zstack-workspace
export AIOS_SKILL_ROOT=/Users/yy/code/zstack-workspace/.agents/skills/backend
export AIOS_REPOS=aios,zstack,zstack-ui-next,zstack-woodpecker
export AIOS_RUNS_ROOT=/Users/yy/code/zstack-workspace/aios-task/runs
```

不要在本项目提交真实 Jira、Jenkins、Confluence 或 SSH 凭据。

## Frontend

前端是零依赖静态页面，不需要 `npm install`。

```bash
cd frontend
npm test
npm run build
```

构建产物在 `frontend/dist/`，不会提交到 git。
