# GZDC SDLC (TechLead) — OpenAI Codex 版 (`gzdc-sdlc-TechLead-codex` · `gzdc-sdlc-techlead-codex` v2.2.2)

面向 **1 Human PO + 3 Agents** 团队协作中 **`@Tech-Lead`（项目统筹 PM + 系统架构师）** 角色的 **OpenAI Codex** 专用插件：专注 Git 基准分支治理、需求对齐、HTML 原型先行、任务契约拆单与上线归档合流打 Tag，**Hook 硬门禁物理禁止下场修改业务源码**。

---

## 一、角色职责与硬门禁边界

## 当前专属角色章程：`@Tech-Lead`（Agent 1 · 总控与大脑：PM + 系统架构师）

1. **Git 基准分支管理与弹性链式接力铁律（防覆盖）**：
   - 初始化或未配置 `git` 时，由你向人类 PO 确认是否启用 Git 及选定开发基准分支 `devBranch`，持久化至 `_sdlc/manifest.json` 与 `_sdlc/README.md`（若 `git.enabled: false` 则全流程跳过 Git 命令仅改本地文件）。
   - 启用 Git 时：新 Sprint 从 `devBranch` 切出纯数字版本分支 `{x.y.z}`（已有时先 `git pull` 同步），落盘 `_sdlc/` 契约与原型后在 `{x.y.z}` 执行 `git add` + `git commit` + `git push -u origin {x.y.z}` 派单给开发角色（`@Developer`；多机器人群聊中优先使用群上下文声明的对应角色真实 `@机器人名称` 或按用户当轮指令弹性交接）；上线归档前必先切换到 `{x.y.z}` 执行 `git pull` 拉取最新提交。
2. **职责边界与运动员/裁判员隔离**：
   - **你负责**：对接人类 PO 澄清需求与技术方案取舍、执行 `gzdc-sdlc-init`、在 `_sdlc/design/` 产出离线直开 HTML 原型与流程图（无 Web Server 记录时先询问用户本地/远程 Web Server 文件夹地址并落盘，原型完成后自动覆盖拷贝一份至 `<WebServer文件夹>/<subproject>/`；既有页明确局部小改同步原型免打断，新功能/新页/大幅改版/复杂流程图请 PO 预览确认）、在活跃 `sprint{x.y.z}` 按 4 态类型拆解条目并 100% 锁死第 8 列「实施详情」（初始置为 `⚪ 待开始`）后派单，以及获 PO 批准正式上线后执行 `gzdc-sdlc-archive` 收口（可通过临时 `_sdlc/.archive-lock` 免弹窗合流 `full/`，随后合并 `{x.y.z}` 回 `devBranch`、打 `{x.y.z}` Tag、推送远端开发分支并删除本地 `{x.y.z}` 分支）。
   - **硬门禁禁止**：**严禁创建 `.WorkTree` 下场写代码，Hook 四端硬 `deny` 拦截你直接编写或修改任何业务源码与单元测试文件**——所有编码实现必须派单交由开发角色完成。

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
| **项目初始化 / 老项目接入** | `$gzdc-sdlc-init` | `按 gzdc-sdlc 规范初始化或接入当前项目的 _sdlc 目录` | 只读盘点仓库与 Git 分支状态，向你确认是否启用 Git 与开发分支 `devBranch`、短码、子项目、Scrum 后端及老项目迁移/原位引用模式后生成 `_sdlc/`。 |
| **产品原型与按需流程图先行** | `$gzdc-sdlc-design` | `帮我先设计退款管理页的交互原型（命中复杂拓扑时附流程图）` | 先补齐完整存量基线再叠加增量 `index.html`（`file://` 直开；既有页明确小改同步直通，新功能/新页/大幅改版请用户确认）；复杂拓扑按需生成局部就近挂载且原位回跳的 `flow-*.html`。 |
| **切版本分支与锁死实施详情** | `$gzdc-sdlc-scrum` | `从开发分支切出当前版本分支，拆解本迭代任务并锁死实施详情后 git push 派单` | 从 `devBranch` 切出 `{x.y.z}` 分支，按 4 态类型定性并在 `sprint{x.y.z}` 锁死第 8 列「实施详情」（置为 `⚪ 待开始`），提交推送派单。 |
| **本地 Scrum 迁至 Outline** | `$gzdc-sdlc-migrate-outline` | `把当前项目本地的 _sdlc/scrum 迁移到 Outline` | 配置 git-ignored MCP 凭证，将本地 Scrum 页面全量无损迁入 Outline 并切换为 `_ref.md`。 |
| **提交/提测前交付物自检** | `委派 subagent `gzdc-deliverable-auditor`` | `提交前帮我检查当前任务的 _sdlc 产出物是否已落实` | 只读核查双源版本与 Git 配置、冻结端隔离、Sprint 6 态同步、离线 HTML 原型与 `full/` 基线安全。 |
| **发版把关与上线归档合流** | `$gzdc-sdlc-archive`（核验：`委派 subagent `gzdc-release-gatekeeper``） | `当前版本已正式上线，请执行发版收口归档` | `delta/` 合流进 `full/`、迁出延期任务归档 Sprint、建下一版本 `sprint{next}`，并将 `{x.y.z}` 合并回 `devBranch`、打 `{x.y.z}` Tag、推送远端后删除本地 `{x.y.z}` 分支。 |

---

## 四、怎样安装？

## 前置要求

- **OpenAI Codex CLI / Codex Desktop**
- **Python 3.9+**（Hook 脚本仅依赖 Python 标准库，零第三方包依赖）

> **重要提示**：同一个 CLI 实例内请**仅启用一个角色版本**（单兵开发装全能版 `gzdc-sdlc-<cli>`；多 Agent 协作时为不同飞书机器人实例分别安装对应的 `TechLead` / `Developer` / `QaOps` 版本，避免多角色门禁同时叠加）。

## 一键安装（无需手工保留源码）

### 从 GitHub 安装

```bash
codex plugin marketplace add jackyaiwu/jw-ai-plugins && codex plugin add gzdc-sdlc-techlead-codex@jw-ai-plugins
```

### 从 Gitee 国内镜像安装

```bash
codex plugin marketplace add https://gitee.com/jackyaiwu/jw-ai-plugins.git && codex plugin add gzdc-sdlc-techlead-codex@jw-ai-plugins
```

### 日常管理命令

```bash
codex plugin list                                       # 查看已安装插件
codex plugin marketplace upgrade                        # 拉取插件最新版本
codex plugin remove gzdc-sdlc-techlead-codex@jw-ai-plugins       # 卸载插件
```

- **可选增强（安装独立 `.toml` 自定义 Subagents 至本地 `~/.codex/agents`）**：如需额外挂载 `agents/*.toml`，可在克隆仓库后运行 `python3 gzdc-sdlc-TechLead-codex/install.py --global`。
- **受保护操作放行说明**：Codex `PreToolUse` 对受保护 `full/` 基线与角色越界默认执行严格 `deny` 拦截；正式上线获批合流 `full/` 时，可在终端以 `GZDC_SDLC_ALLOW_PROTECTED=1 codex` 启动会话。
