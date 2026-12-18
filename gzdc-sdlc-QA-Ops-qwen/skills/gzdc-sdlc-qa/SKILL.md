---
name: gzdc-sdlc-qa
description: >-
  Independent Code Review, test-environment deployment verification, and 2-in-1 Acceptance Report
  workflow for tasks in '🔵 待验收' (or pre-release review). Reviews git diff against locked '实施详情'
  and HTML prototypes, invokes gzdc-deliverable-auditor / gzdc-release-gatekeeper, deploys to test
  environment (dev/local, never prd) for real functional/API/regression testing, transitions task status
  to '✅ 已完成' (or rolls back to '🟡 进行中' on failure), syncs via git push / Outline MCP, and outputs
  a structured 2-in-1 Acceptance Report without directly modifying business code.
---

# 独立代码审查、测试服实测与二合一验收 (`gzdc-sdlc-qa`)

本技能用于对已完成编码自测（状态为 `🔵 待验收` 或待发版审查）的任务执行**「独立 `git diff` 审查 + 测试环境真实部署实测」**，出具结构化**二合一验收报告**并流转任务状态。

> **运动员 / 裁判员绝对隔离红线**：
> 1. 验收期间**严禁修改任何业务源码、开发侧单元测试、`_sdlc/design/` 原型或 `_sdlc/deploy/` 部署/数据库脚本**（部署脚本由 `@Developer` 开发，`@QA-Ops` 仅只读执行；无论业务代码还是部署脚本有问题，一律记录复现步骤与定位打回给 `@Developer` 修复，绝不替开发顺手改代码或改部署脚本）。
> 2. **独立自动化验收测试目录与本机 CLI 配置**：如需编写/沉淀黑盒接口测试、E2E 回归脚本或落盘实测报告，仅允许写入独立 QA 目录（`e2e/`、`qa/`、`tests/e2e/`、`tests/qa/`、`playwright/`、`cypress/`、`test-results/`、`.qa/` 或系统 `/tmp/`）；同时支持在本机 Workspace CLI 隐藏目录（`.agents/`、`.codex/`、`.qwen/`、`.claude/`）自助配置 MCP / Skill / 本地 Rule（严禁修改门禁 `hooks.json` 与插件脚本自身）。
> 3. **严禁触碰 `prd` 生产环境部署**（生产部署必须经用户显式确认，且对 `@QA-Ops` 硬门禁拦截）或执行删库/删持久化数据卷等破坏性命令。

---

## 第 1 步：同步待测版本分支与锁定验收契约

1. 先读取 `_sdlc/manifest.json` 确认 `git` 配置（`enabled` / `devBranch`）：
   - **当 `git.enabled: true`**：
     - **跨机器/跨服务器防卡旧分支同步（多角色 `@QA-Ops` 必做）**：若有远端 `origin`，严禁直接按本机旧工作区残留的 `currentVersion` 盲目 `git pull`！必须先执行 `git fetch origin --prune --tags` → `git checkout <devBranch> && git pull origin <devBranch>`（从最新 `<devBranch>` 读取当前真实活跃版本 `{x.y.z}`，若本机仍留有已合入 `<devBranch>` 的历史旧版本分支顺手 `git branch -d` 清理）→ 再切换到当前待测版本分支 `git checkout "{x.y.z}" && git pull origin "{x.y.z}"`（首次检出用 `git checkout -b "{x.y.z}" --track "origin/{x.y.z}"`），确保本机处于 `{x.y.z}` 待测分支最新提交（`@QA-Ops` 严禁创建 `.WorkTree` 或执行归档合流）。
     - 若 `manifest.json` 尚未配置 `git` 字段，暂停并提醒 `@Tech-Lead` 先完成 Git 基准分支初始化。
   - **当 `git.enabled: false`**（仅单机 `solo` 模式）：跳过 `git pull` 等 Git 命令，直接核查本地工作区文件。
   - 重新读取最新 `_sdlc/README.md` 与 `_sdlc/manifest.json`，确认当前纯数字版本号 `{x.y.z}`、活跃子项目、测试环境入口（`_sdlc/deploy/infra/dev/` 或 `local/`）及数据库实例。
2. 读取当前活跃 `sprint{x.y.z}`（本地 `_sdlc/scrum/sprint{x.y.z}.md` 或通过 `outline` MCP 读取 `_sdlc/scrum/_ref.md` 指向的远端页面），锁定待验收条目（`🔵 待验收`）的第 2 列**「类型」**（`✨ 需求` / `🐛 缺陷` / `🔧 优化` / `🛡️ 安全`）、第 8 列**「实施详情」**及关联的 `_sdlc/design/<subproject>/` HTML 原型与流程图。

---

## 第 2 步：独立代码审查与合规审计（Code Review）

1. 调用只读审计子智能体 **`gzdc-deliverable-auditor`**（若为版本整包发版前验收，同步调用 **`gzdc-release-gatekeeper`** `pre-release` 模式），核查 `_sdlc/` 三域产出物完整性、冻结端隔离、`full/` 基线零触碰与机密脱敏。
2. 以全新独立挑刺视角审查代码变更（`git.enabled: true` 时对比 `git diff <devBranch>...{x.y.z}` 及对应任务提交；`git.enabled: false` 时直接审查目标模块文件）：
   - **契约一致性**：表结构/增量 SQL、接口请求响应字段、状态机流转及 UI 交互是否与第 8 列「实施详情」和已同步的 HTML 原型 100% 一致；
   - **健壮性与安全性**：空值/越界/并发/幂等异常边界、权限校验、SQL 注入/XSS/硬编码密钥及敏感日志脱敏风险（对 `🛡️ 安全` 类型条目须重点核验最小权限边界与威胁加固落点）；
   - **测试有效性**：新增/修改的单元测试是否真实覆盖核心正常流与异常边界（而非空壳断言）。

---

## 第 3 步：测试环境部署与真实实测（Test Env Ops & Live QA）

1. **增量数据演练** *(当数据库不为 `none` 且本版本 `deploy/db/<db_id>/delta/{x.y.z}/` 存在增量脚本时)*：在测试环境数据库执行 `01_DDL` / `02_Seed` / `03_Data` 增量脚本，校验语法、幂等性与执行结果。
2. **只读执行测试环境部署脚本**：按 `@Developer` 提供的 `_sdlc/deploy/infra/dev/`（无独立 `dev` 测试服时使用 `local/`）构建并启动最新待测分支服务（常规容器重建如 `docker rm -f` / `docker compose up -d --build` 可全自动无感执行；若部署脚本本身报错或配置缺失，严禁自行修改部署脚本，直接记录原因在下一步打回 `@Developer` 修复）。
3. **执行真实功能 / 接口 / 回归验证**：
   - 运行自动化测试套件（编译、Lint、单测/集成测试）；
   - 针对本次条目类型执行真实 HTTP/RPC 接口调用、页面交互或核心链路回归测试，收集真实响应状态码、关键日志与实测证据：
     - `🐛 缺陷`：必测原复现路径已修复，且关联回归用例无副作用；
     - `🛡️ 安全`：**必须同时执行正向验证（合法业务正常通行）与负向验证（模拟原越权/异常载荷/风控绕过路径确已被阻断，且响应与日志无敏感信息泄露）**。

---

## 第 4 步：更新验收状态、`git push` 接力与出具「二合一验收报告」

1. **流转任务状态并同步远端**：
   - **全部通过（`PASS`）**：将本次验收通过的任务状态由 `🔵 待验收` 更新为 **`✅ 已完成`**；
   - **发现缺陷或合规阻断（`REJECTED`）**：将未通过的当前迭代条目状态由 `🔵 待验收` 退回 **`🟡 进行中`**（**注意边界**：本条目自身未过验收直接原单打回，不重复新建 `🐛 缺陷` 条目；若巡检/回归中额外发现与本条目无关的存量历史功能故障或存量网络安全/业务安全隐患，则在报告中明确列出，交由 `@Tech-Lead` 或单兵主流程新建独立的 `🐛 缺陷` 或 `🛡️ 安全` 条目排期）；
   - **状态同步**：若 Scrum 为本地文件模式，保存 `_sdlc/scrum/sprint{x.y.z}.md` 状态变更（当 `git.enabled: true` 时在 `{x.y.z}` 分支执行 **`git commit` + `git push origin {x.y.z}`**；`git.enabled: false` 时仅更新本地文件）；若为 Outline 云端模式，通过 `outline` MCP 更新对应行状态。
2. **输出结构化「二合一验收报告」**（直接输出至对话 / 飞书群消息，不在 `_sdlc/` 内新建多余报告目录）：
   - **总判定**：`✅ 验收通过 (PASS)` 或 `❌ 验收打回 (REJECTED)`（附分支名、Commit SHA、涉及任务 ID 清单）
   - **Part 1 · 独立 Code Review 与合规审计结论**：契约对齐度、`_sdlc/` 审计结果、代码质量与潜在风险点（精确到 `文件路径:行号`）
   - **Part 2 · 测试环境部署与实测记录**：增量 SQL 演练结果、测试服部署状态、接口/功能/回归实测用例与真实结果摘要
   - **下一步流转指令（默认链式，保持弹性）**：
     - 若 `PASS`：按团队/群内协作约定通知 `@Tech-Lead` 汇总或直接提请人类 PO 终验批准合入主干/上线；
     - 若 `REJECTED`：列出必修项清单，默认链式直接通知开发角色（`@Developer`）`git pull` 后修复重提；**若同一任务连续打回 ≥ 2 轮仍未收敛，或判定为上游需求/契约设计本身存在冲突**，则弹性升级转交 `@Tech-Lead` 统筹或提请人类 PO 裁决；
     - *(群聊弹性点名规则：若当前运行在注入了角色名录的多机器人群聊网关中，优先使用群上下文里对应角色机器人的真实 `@名称`，或遵照用户当轮显式指定的交接对象，不死板硬编码名字。)*
