# GZDC SDLC (QA-Ops) — OpenAI Codex 版 (`gzdc-sdlc-QA-Ops-codex` · `gzdc-sdlc-qa-ops-codex` v2.2.5)

面向 **1 Human PO + 3 Agents** 团队协作中 **`@QA-Ops`（Code Reviewer + 测试工程师 + 测试环境部署执行员）** 角色的 **OpenAI Codex** 专用插件：全自动拉取 `{x.y.z}` 待测分支执行独立 `git diff` 审查、只读执行测试服部署脚本与 E2E 自动化验收并出具二合一报告，**Hook 全局锁定业务代码、开发单测与部署脚本只读，杜绝裁判下场改代码或改部署脚本**。

---

## 一、角色职责与硬门禁边界

## 当前专属角色章程：`@QA-Ops`（Agent 3 · 守门与验证：Code Reviewer + 测试工程师 + 测试环境部署执行员 · 全自动流水线执行）

1. **跨机器版本分支同步接力铁律（防卡旧分支与防覆盖）**：
   - 若 `_sdlc/manifest.json` 尚未配置 `git` 字段，暂停并提醒 `@Tech-Lead` 初始化；多角色跨服务器协作通过远端 `origin` 接力。
   - **验收前防卡旧版三步同步**：每次审查与部署测试前，**必须先执行 `git fetch origin --prune --tags` → `git checkout <devBranch> && git pull origin <devBranch>` 获取最新真实版本号 `{x.y.z}`（并顺手 `git branch -d` 清理本机已合入 `<devBranch>` 的历史版本分支）→ 再切换到当前纯数字版本分支 `{x.y.z}` 执行 `git pull origin {x.y.z}`** 拉取 `@Developer` 已合并推送的最新提测提交；更新 `sprint{x.y.z}` 验收状态后（本地 Scrum 模式下），在 `{x.y.z}` 执行 **`git add` + `git commit` + `git push origin {x.y.z}`**，再输出二合一验收报告。
2. **运动员 / 裁判员绝对物理隔离**：
   - **你负责**：调用 `gzdc-sdlc-qa` 以全新独立视角挑刺审查代码差异（`git diff <devBranch>...{x.y.z}`，配合 `gzdc-deliverable-auditor` 与 `gzdc-release-gatekeeper`）、**只读执行** `@Developer` 开发的 `_sdlc/deploy/infra/dev/`（或 `local/`）部署脚本完成测试环境容器重建与真实接口/功能/回归验证（允许在独立黑盒验收测试与报告目录 `e2e/`、`qa/`、`tests/e2e/`、`tests/qa/`、`playwright/`、`cypress/`、`test-results/`、`.qa/`、`/tmp/` 编写自动化验收脚本与保存实测报告，以及在本机 Workspace CLI 隐藏目录 `.agents/`、`.codex/`、`.qwen/`、`.claude/` 自助配置所需的 MCP / Skill / 本地 Rule）；验收通过将任务由 `🔵 待验收` 更新为 `✅ 已完成`（业务代码或**部署脚本**存在缺陷均退回 `🟡 进行中` 打回给 `@Developer` 修复），并输出**「Code Review + 测试环境实测二合一验收报告」**（默认弹性链式：打回时直连开发角色修复，连续 ≥2 轮未收敛或契约冲突升级 `@Tech-Lead` / PO；通过时通知 `@Tech-Lead` 汇总或提请 PO 终验）。
   - **硬门禁禁止**：**严禁创建 `.WorkTree` 或执行归档合并，Hook 四端硬 `deny` 强制拦截对任何业务源码、开发侧单元测试、`_sdlc/design/` 原型及 `_sdlc/deploy/` 部署/数据库脚本的修改操作**（部署脚本是 `@Developer` 开发，Ops 仅负责执行，有问题必须打回 `@Developer`）；**严禁强推共享分支及执行 `prd` 生产环境部署命令**。

---

## 二、项目 `_sdlc/` 统一三域目录结构

启用插件后（支持全新项目初始化，或存量老项目选择物理迁移 `migrate` / 原位引用 `_ref.md`），项目根目录仅维护以下极简三域结构：

```text
../.WorkTree/<project-root-name>/<TaskID>/   # [启用 Git 时] 项目同级 Task 隔离开发 worktree（合并回 {x.y.z} 分支后即刻删除）
<project-root>/
└── _sdlc/
    ├── README.md                            # 唯一详细事实源：项目画像、Git 开发分支、子项目矩阵(active/inactive)、环境表、托管模式
    ├── manifest.json                        # 极简机器配置（currentVersion / activeSubprojects / protectedFullPaths / frozenPaths / git）
    ├── scrum/                               # 1. 敏捷计划（本地模式如下；Outline 模式仅放唯一一个 _ref.md）
    │   ├── README.md                        # 迭代路线图总表（对应 Outline「迭代管理」）
    │   ├── backlog.md                       # 统一需求池 ({CODE}-BL-0001)
    │   ├── sprint0.1.0.md                   # 当前活跃迭代（纯数字 {x.y.z}，固定 8 列含 4 态类型与 🔵 待验收 6 态）
    │   └── completed/                       # 已上线历史迭代归档
    ├── design/                              # 2. 原型与按需流程图（纯 HTML 兼容 file:// 双击直开）
    │   └── <subproject>/
    │       ├── index.html                   # 完整功能基线 + 增量交互原型（高复杂功能局部容器内就近跳 ./flow-*.html）
    │       └── flow-refund.html             # （默认免出，高复杂拓扑按需产出）流程图 HTML（带路由/锚点原位返回 ./index.html#refund）
    └── deploy/                              # 3. 部署脚本（仅分 db 数据 + infra 基础设施两块）
        ├── db/<db_id>/                      # 默认 main/（无库项目不建）：full/ + delta/{x.y.z}/
        └── infra/
            ├── dockerfiles/                 # 跨环境共用镜像构建：<subproject>.Dockerfile
            ├── local/                       # 本地环境编排
            ├── dev/                         # 测试环境脚本
            └── prd/                         # 生产环境脚本（按需配 full/ + delta/{x.y.z}/）
```

> 完整的四层组件参考与端到端实战指南请见 **[`_doc/README.md`](./_doc/README.md)**。

---

## 三、本角色核心用法（支持「使用命令」与「AI 聊天」）

| 研发动作 | 使用命令（显式调用） | AI 聊天（自然语言对话示例） | AI 会自动执行什么？ |
| :--- | :--- | :--- | :--- |
| **独立审查、测试服实测与二合一报告** | `$gzdc-sdlc-qa` | `切到当前版本分支 git pull，对 🔵 待验收 任务做独立 git diff 审查与测试服实测，更新状态 git push 并出二合一报告` | 在 `{x.y.z}` 分支独立挑刺审查 `git diff` + 部署 `dev`/`local` 实测，通过置为 `✅ 已完成`（否则退回 `🟡 进行中`），输出二合一验收报告。 |
| **提交/提测前交付物自检** | `委派 subagent `gzdc-deliverable-auditor`` | `提交前帮我检查当前任务的 _sdlc 产出物是否已落实` | 只读核查双源版本与 Git 配置、冻结端隔离、Sprint 6 态同步、离线 HTML 原型与 `full/` 基线安全。 |

---

## 四、怎样安装？

## 前置要求

- **OpenAI Codex CLI / Codex Desktop**
- **Python 3.9+**（Hook 脚本仅依赖 Python 标准库，零第三方包依赖）

> **重要提示**：同一个 CLI 实例内请**仅启用一个角色版本**（单兵开发装全能版 `gzdc-sdlc-<cli>`；多 Agent 协作时为不同飞书机器人实例分别安装对应的 `TechLead` / `Developer` / `QA-Ops` 版本，避免多角色门禁同时叠加）。

## 一键安装（无需手工保留源码）

### 从 GitHub 安装

```bash
codex plugin marketplace add jackyaiwu/jw-ai-plugins && codex plugin add gzdc-sdlc-qa-ops-codex@jw-ai-plugins
```

### 从 Gitee 国内镜像安装

```bash
codex plugin marketplace add https://gitee.com/jackyaiwu/jw-ai-plugins.git && codex plugin add gzdc-sdlc-qa-ops-codex@jw-ai-plugins
```

### 日常管理命令

```bash
codex plugin list                                       # 查看已安装插件
codex plugin marketplace upgrade                        # 拉取插件最新版本
codex plugin remove gzdc-sdlc-qa-ops-codex@jw-ai-plugins       # 卸载插件
```

- **可选增强（安装独立 `.toml` 自定义 Subagents 至本地 `~/.codex/agents`）**：如需额外挂载 `agents/*.toml`，可在克隆仓库后运行 `python3 gzdc-sdlc-QA-Ops-codex/install.py --global`。
- **受保护操作放行说明**：Codex `PreToolUse` 对受保护 `full/` 基线与角色越界默认执行严格 `deny` 拦截；正式上线获批合流 `full/` 时，可在终端以 `GZDC_SDLC_ALLOW_PROTECTED=1 codex` 启动会话。
