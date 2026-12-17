# 01 - 四层核心组件逐项详解 (v2.2 · Qwen Code · @Developer 实现与自测版 · developer)

本文档为 `gzdc-sdlc-Developer-qwen` 插件内部 **Rules（7 条铁律 + 角色边界）**、**Skills（按角色裁剪的 SOP 技能）**、**Subagents（专职子智能体）** 和 **Hooks（4 个同步脚本，支持四端协议与四角色门禁）** 的唯一详细参考。

---

## 一、常驻全局铁律层（`rules/AGENTS.md`）

- **按需激活边界**：仅当工作区存在 `_sdlc/` 时 7 条铁律生效；无 `_sdlc/` 时完全静默待命。
- **7 条铁律**：① 极简三域与 `_ref.md` 防脑裂 → ② `_sdlc/README.md` 唯一事实源与 `inactive` 冻结避让 → ③ Task-First 锁死「实施详情」与整 Sprint 连续自治开发（纯数字 `{x.y.z}` 十进制进位） → ④ `file://` 完整功能基线 HTML 原型与默认免出按需就近挂载流程图先行 → ⑤ DB/Infra 双轨红线（研发期禁改 `full/`、禁建空文件） → ⑥ 正式上线三步收口（合流 `full/`、迁出延期任务再归档、自动建下个迭代） → ⑦ 高危操作审批、机密脱敏与 Subagent 把关。

---

## 二、标准作业程序层（`skills/` — 核心 SOP 技能全集，角色版按职责裁剪打包）

| Skill / 命令 | 打包角色 | 核心职责 |
| :--- | :--- | :--- |
| **`gzdc-sdlc-init`** | `solo`, `tech-lead` | 前置只读盘点 → 向用户询问确认不确定元数据、Scrum 托管方式（本地 vs Outline MCP）及老项目接入模式（`migrate` vs `_ref.md`）→ 落盘或转交 `gzdc-project-onboarder` |
| **`gzdc-sdlc-migrate-outline`** | `solo`, `tech-lead` | `/gzdc-sdlc-migrate-outline`：将本地 `_sdlc/scrum/` 全量页面无损迁入 Outline MCP，核验一致后清理本地旧文件并切换为 `_sdlc/scrum/_ref.md` |
| **`gzdc-sdlc-scrum`** | `solo`, `tech-lead`, `developer` | 本地 `_sdlc/scrum/` 与 Outline MCP 双后端管理；前置锁死第 7 列「实施详情」与六态流转（固定 7 列、含 `🔵 待验收` 6 态 Emoji、3 档优先级、纯数字十进制进位） |
| **`gzdc-sdlc-design`** | `solo`, `tech-lead` | `_sdlc/design/<subproject>/` 实行「存量完整功能基线先行补齐 + 增量叠加」维护 `file://` 直开 `index.html`；`flow-*.html` 按通用拓扑复杂度实行默认免出，必出时在功能局部容器内就近挂载并支持带路由/锚点原位回跳 |
| **`gzdc-sdlc-db`** | `solo`, `developer` | `_sdlc/deploy/db/<db_id>/{full,delta/{x.y.z}}` 双轨管理（支持跨环境通用 `02_Seed.sql` 与分环境 `02_Seed_{env}.sql`，无库项目自动跳过） |
| **`gzdc-sdlc-infra`** | `solo`, `developer` | `_sdlc/deploy/infra/{dockerfiles, local, dev, prd}` 基础设施归口，生产环境按需启用 `full/` + `delta/{x.y.z}/` |
| **`gzdc-sdlc-qa`** | `solo`, `qa-ops` | 独立审查 `git diff` + 部署测试环境（`dev`/`local`）实测 + 出具二合一验收报告，将 `🔵 待验收` 推进至 `✅ 已完成`（或打回 `🟡 进行中`），严禁直接修改业务源码 |
| **`gzdc-sdlc-archive`** | `solo`, `tech-lead` | 正式上线三步收口：DB（含通用 Seed 多环境同步）与双轨 Infra 合流 `full/` → 迁出延期任务并归档 `sprint{x.y.z}`（本地或 Outline `completed`）→ 创建 `sprint{next}` 并同步 `README.md` / `manifest.json` / `_ref.md` |

---

## 三、专职子智能体层（`agents/` — 3 个独立角色）

| 子智能体名称 | 角色定位 | 工具权限 | 核心职责 |
| :--- | :--- | :--- | :--- |
| **`gzdc-project-onboarder`** | 已有项目两阶段接入管家 | `read_file`, `write_file`, `edit`, `glob`, `grep_search`, `run_shell_command` 及 `outline` MCP | `discover` 只读盘点子项目/存量资产与引用链路；获用户确认后 `apply` 执行标准物理迁移（含全仓路径同步）或 `_ref.md` 原位引用，并支持本地/Outline Scrum 落地 |
| **`gzdc-deliverable-auditor`** | 交付物只读审计员 | `read_file`, `glob`, `grep_search`, `run_shell_command` 及 `outline` MCP（通过 `disallowedTools` 禁用写文件工具） | 只读核验 `README.md` ↔ `manifest.json` 一致性、冻结端隔离、Task-First Scrum（本地或 Outline MCP 只读 `fetch`）、`file://` HTML 原型基线完整性与流程图拓扑准入/局部容器就近挂载双向合规、DB/Infra 双轨（`databases=none` 自动免检 DB） |
| **`gzdc-release-gatekeeper`** | 发版双模式只读守门官 | `read_file`, `glob`, `grep_search`, `run_shell_command` 及 `outline` MCP（通过 `disallowedTools` 禁用写文件工具） | `pre-release`（`GO/NO-GO`）+ `post-release`（`ARCHIVE PASS/INCOMPLETE`，验证合流、归档无残留延期任务、本地或 Outline 归档与下一版本双源同步） |

---

## 四、同步硬门禁与会话感知层（Hooks + `scripts/`，统一 `python3 -B` 零字节码污染）

- **`_sdlc_utils.py`**：多工作区遍历、向上回溯定位 `_sdlc/`（支持尚未创建的深层新目录）、4 字段 `manifest.json` 加载、基于 `cwd` 的相对路径解析、带缓存的 `**` / `*` 通配符正则匹配，以及多平台 Hook I/O 协议适配。
- **`session-context.py` (`SessionStart`)**：无 `_sdlc/` 时提示静默待命；有 `_sdlc/` 时注入当前基准版本、活跃/冻结子项目、活跃迭代状态（自动区分本地 `sprint{x.y.z}.md` 与 Outline `_ref.md`，并告警非纯数字命名或 `_ref.md` 下的双源残留）。
- **`guard-sdlc-paths.py` (`PreToolUse` — 读写、补丁与搜索工具)**：
  - `--mode read`：拦截对 `frozenPaths` 冻结子项目的读取与检索；
  - `--mode write`：拦截写入冻结子项目、拦截在含 `_ref.md`（`external_ref` 或 `outline`）目录内双写实体文件、保护内外部 `deploy/**/full/`（首次初始化仅含注释头的占位文件自动免弹窗放行）；
  - **四角色写隔离（`--role` / `GZDC_SDLC_ROLE`）**：`tech-lead` 禁止写业务源码/单测；`developer` 禁止篡改 `_sdlc/{README.md,manifest.json,design/**}` 及归档/路线图；`qa-ops` 业务源码、`design/`、`deploy/` 全局强制只读（仅允许更新 `sprint*.md` 验收状态）。
- **`guard-dangerous-cmd.py` (`PreToolUse` — `run_shell_command`)**：
  - **仅在已启用 `_sdlc/` 的工作区激活**（非 `_sdlc/` 仓库完全静默放行）；
  - 拦截 9 类高危命令（`rm -rf`、`kubectl delete`、`helm uninstall`、云资源删除、`DROP`、含免 `TABLE` 的 `TRUNCATE`、Docker 清理、`git reset --hard` / `clean -f` / `push --force`）；
  - **防 Shell 绕过**：结合 `cwd` 与 `manifest.json` 检测 Shell 命令（含重定向 `>`、`tee`、`cp`/`mv`、`dd of=`、`sed -i`）是否触碰 `frozenPaths` 或写入内外部 `full/` 基线。
