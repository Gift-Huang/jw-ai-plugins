# 01 - 四层核心组件逐项详解 (v2.2 · Qwen Code · @Developer 实现与自测版 · developer)

本文档为 `gzdc-sdlc-Developer-qwen` 插件内部 **Rules（8 条铁律 + 角色边界）**、**Skills（按角色裁剪的 SOP 技能）**、**Subagents（专职子智能体）** 和 **Hooks（4 个同步脚本，支持四端协议与四角色门禁）** 的唯一详细参考。

---

## 一、常驻全局铁律层（`rules/AGENTS.md`）

- **按需激活边界**：仅当工作区存在 `_sdlc/` 时 8 条铁律生效；无 `_sdlc/` 时完全静默待命。
- **8 条铁律**：① 极简三域与 `_ref.md` 防脑裂 → ② `_sdlc/README.md` 唯一事实源与 `inactive` 冻结避让 → ③ 按角色分权的 Git 开发分支（`devBranch` / `git.enabled: false` 纯本地降级）、Sprint 纯数字 `{x.y.z}` 版本分支与项目同级 `../.WorkTree` 任务隔离开发合并清理 → ④ Task-First 4 态类型分类、锁死第 8 列「实施详情」与六态流转（纯数字 `{x.y.z}` 十进制进位） → ⑤ `file://` 完整功能基线 HTML 原型（按改动幅度分级确认）与默认免出按需就近挂载流程图 → ⑥ DB/Infra 双轨红线（研发期禁改 `full/`、禁建空文件） → ⑦ 正式上线收口闭环（合流 `full/`、迁出延期任务再归档、建下个迭代、合并 `{x.y.z}` 回 `devBranch` 打 Tag 推送远端并删本地 `{x.y.z}` 分支） → ⑧ 高危操作审批、机密脱敏与 Subagent 把关。

---

## 二、标准作业程序层（`skills/` — 核心 SOP 技能全集，角色版按职责裁剪打包）

| Skill / 命令 | 打包角色 | 核心职责 |
| :--- | :--- | :--- |
| **`gzdc-sdlc-init`** | `solo`, `tech-lead` | 前置只读盘点（含本地 Git 仓库与分支状态）→ 向用户询问确认是否启用 Git 与开发基准分支 `devBranch`、不确定元数据、Scrum 托管方式（本地 vs Outline MCP）及老项目接入模式（`migrate` vs `_ref.md`）→ 落盘或转交 `gzdc-project-onboarder` |
| **`gzdc-sdlc-migrate-outline`** | `solo`, `tech-lead` | `/gzdc-sdlc-migrate-outline`：将本地 `_sdlc/scrum/` 全量页面无损迁入 Outline MCP，核验一致后清理本地旧文件并切换为 `_sdlc/scrum/_ref.md` |
| **`gzdc-sdlc-scrum`** | `solo`, `tech-lead`, `developer` | 本地 `_sdlc/scrum/` 与 Outline MCP 双后端管理；前置锁死第 8 列差异化「实施详情」与六态流转；启用 Git 时从 `devBranch` 切出 `{x.y.z}` 分支，`solo`/`@Developer` 在项目同级 `../.WorkTree` 按 Task 独立开发并合并回 `{x.y.z}` 后删除 worktree |
| **`gzdc-sdlc-design`** | `solo`, `tech-lead` | `_sdlc/design/<subproject>/` 实行「存量完整功能基线先行补齐 + 增量叠加」维护 `file://` 直开 `index.html`，按改动幅度分级确认（既有页明确局部小改静默同步直通，新功能/新页/大幅改版/复杂流程图前置请用户预览确认）；`flow-*.html` 默认免出，必出时在功能局部容器内就近挂载并支持原位回跳 |
| **`gzdc-sdlc-db`** | `solo`, `developer` | `_sdlc/deploy/db/<db_id>/{full,delta/{x.y.z}}` 双轨管理（支持跨环境通用 `02_Seed.sql` 与分环境 `02_Seed_{env}.sql`，无库项目自动跳过） |
| **`gzdc-sdlc-infra`** | `solo`, `developer` | `_sdlc/deploy/infra/{dockerfiles, local, dev, prd}` 基础设施归口，生产环境按需启用 `full/` + `delta/{x.y.z}/` |
| **`gzdc-sdlc-qa`** | `solo`, `qa-ops` | 在待测版本分支 `{x.y.z}` 独立审查 `git diff`（`devBranch...{x.y.z}`）+ 部署测试环境（`dev`/`local`）实测（含 `🛡️ 安全` 条目正负向拦截验证）+ 出具二合一验收报告，将 `🔵 待验收` 推进至 `✅ 已完成`（或原单打回 `🟡 进行中`），严禁建 worktree 或修改业务源码 |
| **`gzdc-sdlc-archive`** | `solo`, `tech-lead` | 正式上线收口闭环：DB 与双轨 Infra 合流 `full/` → 迁出延期任务并归档 `sprint{x.y.z}` → 创建 `sprint{next}` 同步版本号 →（`git.enabled: true` 时）将 `{x.y.z}` 合并回 `devBranch`、打 `{x.y.z}` Tag、推送远端 `devBranch` 并删除本地 `{x.y.z}` 分支 |

---

## 三、专职子智能体层（`agents/` — 3 个独立角色）

| 子智能体名称 | 角色定位 | 工具权限 | 核心职责 |
| :--- | :--- | :--- | :--- |
| **`gzdc-project-onboarder`** | 已有项目两阶段接入管家 | `read_file`, `write_file`, `edit`, `glob`, `grep_search`, `run_shell_command` 及 `outline` MCP | `discover` 只读盘点子项目/存量资产与引用链路；获用户确认后 `apply` 执行标准物理迁移（含全仓路径同步）或 `_ref.md` 原位引用，并支持本地/Outline Scrum 落地 |
| **`gzdc-deliverable-auditor`** | 交付物只读审计员 | `read_file`, `glob`, `grep_search`, `run_shell_command` 及 `outline` MCP（通过 `disallowedTools` 禁用写文件工具） | 只读核验 `README.md` ↔ `manifest.json` 一致性、冻结端隔离、Task-First Scrum（本地或 Outline MCP 只读 `fetch`）、`file://` HTML 原型基线完整性与流程图拓扑准入/局部容器就近挂载双向合规、DB/Infra 双轨（`databases=none` 自动免检 DB） |
| **`gzdc-release-gatekeeper`** | 发版双模式只读守门官 | `read_file`, `glob`, `grep_search`, `run_shell_command` 及 `outline` MCP（通过 `disallowedTools` 禁用写文件工具） | `pre-release`（`GO/NO-GO`）+ `post-release`（`ARCHIVE PASS/INCOMPLETE`，验证合流、归档无残留延期任务、本地或 Outline 归档与下一版本双源同步） |

---

## 四、同步硬门禁与会话感知层（Hooks + `scripts/`，统一 `python3 -B` 零字节码污染）

- **`_sdlc_utils.py`**：多工作区遍历、向上回溯定位 `_sdlc/`（原生兼容项目同级 `../.WorkTree/<repo>/<TaskID>` 工作树）、极简 `manifest.json` 加载、只读 Git 仓库/分支检测（`inspect_git_repo`）、带缓存通配符正则匹配，以及多平台 Hook I/O 协议适配。
- **`session-context.py` (`SessionStart`)**：无 `_sdlc/` 时提示静默待命；有 `_sdlc/` 时注入当前基准版本、活跃/冻结子项目、活跃迭代状态及**按角色分权的 Git/Worktree 状态引导**（未配置 `git` 时仅引导 `solo`/`@Tech-Lead` 询问用户并落盘，对 `@Developer`/`@QA-Ops` 提示等待 `@Tech-Lead` 初始化，避免触犯角色写门禁）。
- **`guard-sdlc-paths.py` (`PreToolUse` — 读写、补丁与搜索工具)**：
  - `--mode read`：拦截对 `frozenPaths` 冻结子项目的读取与检索（主工作区与 `../.WorkTree` 内同等生效）；
  - `--mode write`：拦截写入冻结子项目、拦截在含 `_ref.md`（`external_ref` 或 `outline`）目录内双写实体文件、保护内外部已存在的 `deploy/**/full/`（`solo`/`tech-lead` 首次新建尚不存在的 `full/` 基线文件或仅含注释头的占位文件自动免弹窗放行）；
  - **四角色写隔离（`--role` / `GZDC_SDLC_ROLE`）**：`tech-lead` 允许维护 `_sdlc/`、`doc/`、`README*.md` 与 MCP 配置，禁止写业务源码/单测；`developer` 禁止篡改 `_sdlc/{README.md,manifest.json,design/**}` 及归档/路线图；`qa-ops` 业务源码、开发单测、`design/`、`deploy/` 部署脚本全局强制只读（仅允许更新 `sprint*.md` 验收状态、在 `e2e/`、`qa/`、`tests/{e2e,qa}/`、`playwright/`、`test-results/`、`.qa/` 写独立验收测试与报告，以及在 `.agents/`、`.codex/`、`.qwen/`、`.claude/` 配置本机 MCP/Skill/Rule）；所有非 `solo` 角色严禁篡改 `.role.*.md` 角色锚点、`hooks.json` 与 `gzdc-sdlc*` 门禁脚本自身。
- **`guard-dangerous-cmd.py` (`PreToolUse` — `run_shell_command`)**：
  - **仅在已启用 `_sdlc/` 的工作区激活**（非 `_sdlc/` 仓库完全静默放行）；
  - **精准命令分级（免误伤自动化）**：自动剥离 `git commit -m`、单纯 `echo` 及非管道 `cat/tee <<EOF` 写文件文本防撞词，豁免 `rg/grep/git log/git diff` 等纯代码检索；放行常规构建与环境缓存清理（`rm -rf dist/*/.venv/build/.next/node_modules/...`、`rm -f`、`../.WorkTree/<repo>[/<task>]` 及 `solo` 模式下的活跃业务子目录重构删除）、本地/测试编排卷重建（`local/dev` 的 `docker compose down -v`）与容器清理（`docker rm -f / rmi`）、测试命名空间（`-n *dev/*test/*staging/...`）常规 K8s 资源重建、明确指向本机（`localhost/127.0.0.1`/本地 SQLite/非生产容器 `docker exec`）开发测试库的 `DROP TABLE / TRUNCATE`、幂等非表对象删除（`DROP INDEX/VIEW/... IF EXISTS`）、`prd` 脚本 `bash -n` 语法检查与 `--dry-run` 校验，以及 `.WorkTree` 内 `git clean -fd / reset --hard`；对删根/删子项目根/删 `_sdlc` 与 `.git` 的 `rm -rf`、非测试编排删数据卷 `docker volume rm / compose down -v`、远端或未指明本机的 `DROP TABLE/DATABASE/SCHEMA` 与 `TRUNCATE`（以及任何环境的 `DROP DATABASE/SCHEMA`）、主工作区 `git reset --hard / clean -f` 及 **`_sdlc/deploy/infra/prd` 生产部署真实执行** 严格拦截（`developer`/`qa-ops` 强推共享分支或执行 `prd` 部署直接硬 `deny`，`solo`/`tech-lead` 强制请用户确认）；
  - **防主仓与同级 `.WorkTree` Shell 绕过（精准写目标识别）**：结合 `cwd`、`cd` 目录追踪与 `walk_up_for_sdlc` 检测 Shell 命令是否触碰 `frozenPaths`，并仅针对真实写入目标（重定向 `>`、`tee`、`cp`/`mv`、`rm`、`dd of=`、`sed -i` 等，杜绝 `2>&1` 或只读读取/执行 `full/` 误报）拦截写入 `full/` 基线或越过当前角色写边界。
