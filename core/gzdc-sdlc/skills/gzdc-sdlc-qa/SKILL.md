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
> 1. 验收期间**严禁直接修改任何业务源码、单元测试、`_sdlc/design/` 原型或 `_sdlc/deploy/` 脚本**（切勿替开发者顺手改 Bug）；发现任何缺陷必须记录复现步骤与代码定位，打回给开发角色修复。
> 2. **严禁触碰 `prd` 生产环境**或执行未获批的高危破坏性命令。

---

## 第 1 步：拉取最新代码与锁定验收契约（必做 `git pull`）

1. 先执行 `git pull`（及 `git status` / `git log -n 5`）确保本地处于待测分支最新提交。
2. 读取 `_sdlc/README.md` 与 `_sdlc/manifest.json`，确认活跃子项目、测试环境入口（`_sdlc/deploy/infra/dev/` 或 `local/`）及数据库实例。
3. 读取当前活跃 `sprint{x.y.z}`（本地 `_sdlc/scrum/sprint{x.y.z}.md` 或通过 `outline` MCP 读取 `_sdlc/scrum/_ref.md` 指向的远端页面），锁定待验收任务（`🔵 待验收`）的第 7 列**「实施详情」**及关联的 `_sdlc/design/<subproject>/` HTML 原型与流程图。

---

## 第 2 步：独立代码审查与合规审计（Code Review）

1. 调用只读审计子智能体 **`gzdc-deliverable-auditor`**（若为版本整包发版前验收，同步调用 **`gzdc-release-gatekeeper`** `pre-release` 模式），核查 `_sdlc/` 三域产出物完整性、冻结端隔离、`full/` 基线零触碰与机密脱敏。
2. 以全新独立挑刺视角审查 `git diff`：
   - **契约一致性**：表结构/增量 SQL、接口请求响应字段、状态机流转及 UI 交互是否与「实施详情」和已确认的 HTML 原型 100% 一致；
   - **健壮性与安全性**：空值/越界/并发/幂等异常边界、权限校验、SQL 注入/XSS/硬编码密钥风险；
   - **测试有效性**：新增/修改的单元测试是否真实覆盖核心正常流与异常边界（而非空壳断言）。

---

## 第 3 步：测试环境部署与真实实测（Test Env Ops & Live QA）

1. **增量数据演练** *(当数据库不为 `none` 且本版本 `deploy/db/<db_id>/delta/{x.y.z}/` 存在增量脚本时)*：在测试环境数据库执行 `01_DDL` / `02_Seed` / `03_Data` 增量脚本，校验语法、幂等性与执行结果。
2. **部署测试环境**：按 `_sdlc/deploy/infra/dev/`（无独立 `dev` 测试服时使用 `local/`）构建并启动最新待测分支服务。
3. **执行真实功能 / 接口 / 回归验证**：
   - 运行自动化测试套件（编译、Lint、单测/集成测试）；
   - 针对本次任务执行真实 HTTP/RPC 接口调用、页面交互或核心链路回归测试，收集真实响应状态码、关键日志与实测证据。

---

## 第 4 步：更新验收状态、`git push` 接力与出具「二合一验收报告」

1. **流转任务状态并同步远端**：
   - **全部通过（`PASS`）**：将本次验收通过的任务状态由 `🔵 待验收` 更新为 **`✅ 已完成`**；
   - **发现缺陷或合规阻断（`REJECTED`）**：将未通过的任务状态由 `🔵 待验收` 退回 **`🟡 进行中`**；
   - **远端同步**：若 Scrum 为本地文件模式，仅提交 `_sdlc/scrum/sprint{x.y.z}.md` 状态变更并执行 **`git commit` + `git push`**；若为 Outline 云端模式，通过 `outline` MCP 更新对应行状态。
2. **输出结构化「二合一验收报告」**（直接输出至对话 / 飞书群消息，不在 `_sdlc/` 内新建多余报告目录）：
   - **总判定**：`✅ 验收通过 (PASS)` 或 `❌ 验收打回 (REJECTED)`（附分支名、Commit SHA、涉及任务 ID 清单）
   - **Part 1 · 独立 Code Review 与合规审计结论**：契约对齐度、`_sdlc/` 审计结果、代码质量与潜在风险点（精确到 `文件路径:行号`）
   - **Part 2 · 测试环境部署与实测记录**：增量 SQL 演练结果、测试服部署状态、接口/功能/回归实测用例与真实结果摘要
   - **下一步流转指令**：若 `PASS`，提请 `@Tech-Lead` 汇总或人类 PO 终验批准合入主干/上线；若 `REJECTED`，列出必修项清单并 `@Developer` `git pull` 后修复重提。
