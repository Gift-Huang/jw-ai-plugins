# External Scrum Reference: Outline (`_sdlc/scrum/_ref.md`)

- **托管模式**: `outline`（Outline MCP 云端唯一事实源；严禁在此写入任何 API Token）
- **Outline 实例**: `<OUTLINE_BASE_URL>`（MCP 凭证仅存于本地 git-ignored `.agents/mcp_config.json`）
- **唯一事实源铁律**: 本项目所有需求池（`Backlog`）、活跃迭代（`sprint{x.y.z}`）与历史归档（`completed`）均**必须通过 `outline` MCP 工具在远端读写**；严禁在本地 `_sdlc/scrum/` 目录内新建 `README.md`、`backlog.md`、`sprint*.md` 或 `completed/` 实体文件，防止双源分裂。

| 标准逻辑节点 | Outline 页面标题 | Document ID | 页面 URL |
| :--- | :--- | :--- | :--- |
| **迭代管理总览** | `迭代管理` | `<ROOT_DOC_ID>` | `<ROOT_DOC_URL>` |
| **未排期需求池** | `Backlog` | `<BACKLOG_DOC_ID>` | `<BACKLOG_DOC_URL>` |
| **当前活跃迭代** | `sprint0.1.0` | `<ACTIVE_SPRINT_DOC_ID>` | `<ACTIVE_SPRINT_DOC_URL>` |
| **历史归档目录** | `completed` | `<COMPLETED_DOC_ID>` | `<COMPLETED_DOC_URL>` |
