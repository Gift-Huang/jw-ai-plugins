# GZDC SDLC — 全局极简研发流程铁律

本插件专注极简、多子项目（Monorepo）与单体通用的 SDLC 治理，不干涉编程语言规范，**不强制编写架构图、部署文档或报告文档**。

> **按需激活边界**：**仅当当前工作区已存在 `_sdlc/` 目录时，以下 7 条铁律才生效**。若无 `_sdlc/`，插件完全静默待命（正常执行常规开发，严禁擅自创建 `_sdlc/`）；仅在用户明确要求启用/接入时调用 `gzdc-sdlc-init`。

## 7 条核心铁律

1. **极简三域与 `_ref.md` 防脑裂 (`_sdlc/`)**：根目录 `_sdlc/` 仅维护 `README.md`、4 字段 `manifest.json` 及 **`scrum/`、`design/`、`deploy/`** 三大目录（不建多余目录）。凡采用 `outline` 或 `external_ref` 的节点，本地仅放唯一一个 `_ref.md` 指针，**严禁双写实体文件或建空壳子目录**。
2. **唯一事实源与冻结子项目避让**：查子项目边界（单体源码在根目录记 `path: "."`）、环境域名、DB 实例或 `_ref.md` 路径必先读 `_sdlc/README.md`（与 `manifest.json` 保持同步）。状态为 `inactive` 的冻结子项目**全局严禁读取、检索或修改**（除非用户当轮显式解冻）。
3. **Task-First、锁死「实施详情」与整 Sprint 连续开发**（详见 `gzdc-sdlc-scrum`）：
   - 改码前必确保当前活跃 `sprint{x.y.z}`（本地 `sprint{x.y.z}.md` 或经 `_sdlc/scrum/_ref.md` 指向的 `outline` MCP 页面）存在对应 Task，且第 7 列「实施详情」具体无歧义（有不确定项必先问清拍板）。
   - 启动整 Sprint 开发时，先全量预检所有待办 Task 的「实施详情」，缺失项逐个向用户补齐锁死（含 UI 原型确认）；敲定后按依赖一气呵成完成整 Sprint 代码与测试，途中零追问并实时推进状态。
   - 版本号统一纯数字 `{x.y.z}`（默认 `0.1.0`，未指定下版时十进制逢 9 进 1）；Task ID 排入 Sprint 后终身锁定不变。
4. **纯 HTML 原型与双向内链流程图先行**（详见 `gzdc-sdlc-design`）：`has_ui: true` 子项目改界面/交互前，先在 `_sdlc/design/<subproject>/`（或 `_ref.md` 原路径）产出 100% 兼容 `file://` 离线双击直开的单文件 `index.html`；复杂流程做 `flow-<topic>.html` 并实现双向相对路径跳转；获确认后将路径回填至 `sprint{x.y.z}`「实施详情」再写代码。
5. **数据与分环境 Infra 双轨红线**（详见 `gzdc-sdlc-db` / `gzdc-sdlc-infra`）：`_sdlc/deploy/` 仅分 `db/<db_id>/`（无库为 `none`）与 `infra/{dockerfiles,local,dev,prd}/`。**研发测试期严禁修改任何内外部 `deploy/**/full/` 基线**；无变更不建空 `.sql`/`.yaml` 文件。
6. **正式上线三步收口**（详见 `gzdc-sdlc-archive`）：版本部署验证并经用户确认正式上线后，立即执行：① DB 与双轨 Infra 的 `delta/{x.y.z}/` 合流回 `full/`；② 先迁出未上线延期任务，再将 `sprint{x.y.z}` 归档至 `completed`；③ 自动创建下一版本 `sprint{next}` 及空 `delta/{next}/` 并同步版本号。
7. **高危审批、机密脱敏与 Subagent 把关**：云/K8s/DB/Git 破坏性操作必先获批；严禁在入库文件写入明文生产密码/私钥/Token（Outline Token 仅存于 git-ignored `.agents/mcp_config.json`）。关键节点唤起专职 Subagent：老项目盘点/接入调 **`gzdc-project-onboarder`**；提交前调 **`gzdc-deliverable-auditor`**；发版前与上线收口后调 **`gzdc-release-gatekeeper`**。
