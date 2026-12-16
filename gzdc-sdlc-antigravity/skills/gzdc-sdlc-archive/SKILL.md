---
name: gzdc-sdlc-archive
description: >-
  Execute the mandatory post-release closure workflow once version {x.y.z} is confirmed live:
  (1) merge DB (including universal 02_Seed.sql and per-env 02_Seed_{env}.sql) and dual-track Infra delta/{x.y.z}/ into full/,
  (2) migrate any deferred unfinished tasks out before archiving sprint{x.y.z} into completed (in local _sdlc/scrum/completed/ or Outline MCP completed page),
  (3) auto-create next sprint{next} and sync _sdlc/README.md, manifest.json (and _sdlc/scrum/_ref.md if Outline),
  and (4) verify with gzdc-release-gatekeeper.
---

# 发版上线与三步收口归档闭环 (`gzdc-sdlc-archive`)

> **触发前提**：仅在版本 `{x.y.z}`（统一纯数字格式）已完成目标环境部署验证并**经用户明确确认正式上线**后执行。未上线前严禁提前合流 `full/` 或归档 Sprint。

---

## 阶段 A：发版前把关（Pre-Release）

正式发布前，调用 **`gzdc-release-gatekeeper`**（模式：`pre-release`）核验：
- 当前活跃 `sprint{x.y.z}`（本地 `_sdlc/scrum/sprint{x.y.z}.md` 或 `_sdlc/scrum/_ref.md` 指向的 Outline 页面）中计划本版本发布的任务均已 `✅ 已完成`（若有延期任务已确认迁出方案）；
- 目标环境在 `_sdlc/deploy/infra/<env>/`（或 `_ref.md` 原路径）下的部署脚本齐备；
- （若启用数据库）`deploy/db/` 与启用了双轨的 `deploy/infra/` 下的 `delta/{x.y.z}/` 脚本完整、无空文件且无明文密钥。

---

## 阶段 B：确认上线后三步收口（Post-Release）

### 第 1 步：DB 与双轨 Infra 的 Delta 合流至 Full
遍历已启用的数据库实例（若 `数据库实例: none` 则跳过 DB 合流）与启用了 `full/delta` 双轨的 Infra 目录（若存在 `_ref.md`，在其指向的原物理路径执行合流）：
1. **数据脚本合流 (`deploy/db/<db_id>/`)**：
   - 若 `delta/{x.y.z}/{x.y.z}_01_DDL.sql` 存在：合流更新至 `full/full_01_DDL.sql`；
   - 若跨环境通用 `{x.y.z}_02_Seed.sql` 存在：**同步合流至 `full/` 下所有已登记环境的 `full_02_Seed_{env}.sql`**；
   - 若分环境 `{x.y.z}_02_Seed_{env}.sql` 存在：分别合流至对应环境的 `full/full_02_Seed_{env}.sql`；
   - `{x.y.z}_03_Data*.sql` 为存量迁移脚本，**保留在 `delta/{x.y.z}/` 留档，不合流进 `full_02_Seed`**。
2. **基础设施基线合流 (`deploy/infra/**/`)**：
   - 若某环境（如 `prd` K8s）启用了 `full/` + `delta/{x.y.z}/` 且本版本有变更 YAML，将其最新配置合流更新回对应 `full/`。

> 注：写入内外部 `full/` 时会触发 `guard-sdlc-paths.py` Hook 弹窗确认，向用户说明正在执行正式上线合流并获放行即可。

### 第 2 步：延期任务迁出与 Sprint 归档（区分本地模式与 Outline 模式）
1. **先迁出未上线延期任务（防埋没丢失）**：检查活跃 `sprint{x.y.z}` 中是否存在未随本次版本上线的延期条目（如 `⚪ 待开始` / `🟡 进行中` / `🔵 待验收`）；若有，**必须先将其移入下一版本 `sprint{next}`（或退回 `Backlog` 并置为 `📥 待排期`，严格保持其已锁定的任务 ID 不变）**。
2. 将 `sprint{x.y.z}` 中所有本次实际发布条目的「状态」改为 `🟢 已上线`（**严格保持原「优先级」不变**）。
3. **归档移动**：
   - **本地模式（无 `_sdlc/scrum/_ref.md`）**：将 `sprint{x.y.z}.md` 移入 `_sdlc/scrum/completed/sprint{x.y.z}.md`，并更新 `_sdlc/scrum/README.md` 状态（`🟢 已上线`）、上线日期与归档链接。
   - **Outline 模式（存在 `_sdlc/scrum/_ref.md`）**：通过 `outline` MCP 调用 `move_document` 将 `sprint{x.y.z}` 移动至 `completed` 父文档下，调用 `update_document` 将页面图标由 `🚀` 改为 `🏁`，并更新 `迭代管理` 总览页的路线图状态（`🟢 已上线`）与上线日期。

### 第 3 步：自动开启下一迭代并同步版本号
1. 按十进制逢 9 进 1 计算纯数字下一版本号 `{next}`（如 `1.2.9` -> `1.3.0`）：
   - **本地模式**：若 `_sdlc/scrum/` 下尚无 `sprint{next}.md`，创建 `_sdlc/scrum/sprint{next}.md` 并在 `_sdlc/scrum/README.md` 登记；
   - **Outline 模式**：若 `迭代管理` 下尚无 `sprint{next}`，调用 `outline` MCP `create_document`（`title: "sprint{next}"`, `icon: "🚀"`, `fullWidth: true`, `parentDocumentId: <迭代管理ID>`，正文不带 H1）创建下一迭代页面，在 `迭代管理` 总览表登记，**并同步更新本地 `_sdlc/scrum/_ref.md` 中「当前活跃迭代」的页面标题、Document ID 与 URL**。
2. 在已启用的数据库与双轨 Infra 目录下创建空目录 `delta/{next}/`（不建空 `.sql` / `.yaml`）；
3. 同步更新 **`_sdlc/README.md`** 与 **`_sdlc/manifest.json`** 的当前基准版本（`currentVersion`）为 `{next}`。

---

## 阶段 C：归档后守门终审

调用 **`gzdc-release-gatekeeper`**（模式：`post-release`）复核全部 3 步无遗漏，拿到 `ARCHIVE PASS` 方可结束。
