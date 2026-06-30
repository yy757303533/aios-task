# Permission Gates

AIOS Task 默认只读。任何会修改外部系统、代码或环境的动作都必须进入人工确认。

## Auto Allowed

- 读取本地代码、分支、commit、diff。
- 读取本地 AIOS skills。
- 读取用户输入中的 Jira/TIC/Jenkins/URL/summary.tsv 线索。
- 生成证据摘要、分析、验证计划、评论草稿。

## Confirmation Required

- 创建 Jira。
- 写 Jira/TIC 评论。
- 更新 Confluence 页面。
- 修改代码。
- 创建 commit。
- push 分支。
- 触发 Jenkins 构建。

## Explicit Authorization Required

- 重启服务。
- 删除资源。
- 修改数据库。
- 改共享环境配置。
- 执行破坏性压测。

## Output Rule

草稿必须写清楚“需要人工确认”。不能把草稿说成已经写入 Jira、Confluence 或环境。
