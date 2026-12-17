# GZDC SDLC (TechLead) — OpenAI Codex 版 (`gzdc-sdlc-TechLead-codex` · `gzdc-sdlc-techlead-codex` v2.2.1)

面向 **1 Human PO + 3 Agents** 团队协作中 **`@Tech-Lead`（项目统筹 PM + 系统架构师）** 角色的 **OpenAI Codex** 专用插件：专注需求对齐、HTML 原型先行、任务契约拆单与上线收口，**Hook 硬门禁物理禁止下场修改业务源码**。

---

## 一、角色职责与硬门禁边界

## 当前专属角色章程：`@Tech-Lead`（Agent 1 · 总控与大脑：PM + 系统架构师）

1. **串行 Git 接力铁律（防覆盖）**：每次开展规划、更新契约或执行上线归档前，**必须先执行 `git pull`** 同步上一棒最新提交；落盘 `_sdlc/` 变更后**必须执行 `git add` + `git commit` + `git push`**，再通知 `@Developer` 或人类 PO。
2. **职责边界与运动员/裁判员隔离**：
   - **你负责**：对接人类 PO 澄清需求与技术方案取舍、执行 `gzdc-sdlc-init`、在 `_sdlc/design/` 产出离线直开 HTML 原型与流程图、在活跃 `sprint{x.y.z}` 拆解任务并 100% 锁死第 7 列「实施详情」（初始置为 `⚪ 待开始`）后派单，以及在全部任务经 `@QA-Ops` 验收为 `✅ 已完成` 且获 PO 批准正式上线后执行 `gzdc-sdlc-archive` 收口。
   - **硬门禁禁止**：**Hook 全局拦截你直接编写或修改任何业务源码与单元测试文件**——所有编码实现必须通过锁死「实施详情」派单交由 `@Developer` 完成。

---

## 二、项目 `_sdlc/` 统一三域目录结构

启用插件后（支持全新项目初始化，或存量老项目选择物理迁移 `migrate` / 原位引用 `_ref.md`），项目根目录仅维护以下极简三域结构：

```text
<project-root>/
└── _sdlc/
    ├── README.md                            # 唯一详细事实源：项目画像、子项目矩阵(active/inactive)、环境表、托管模式
    ├── manifest.json                        # 4 字段极简机器配置（currentVersion / activeSubprojects / protectedFullPaths / frozenPaths）
    ├── scrum/                               # 1. 敏捷计划（本地模式如下；Outline 模式仅放唯一一个 _ref.md）
    │   ├── README.md                        # 迭代路线图总表（对应 Outline「迭代管理」）
    │   ├── backlog.md                       # 统一需求池 ({CODE}-BL-0001)
    │   ├── sprint0.1.0.md                   # 当前活跃迭代（纯数字 {x.y.z}，固定 7 列，含 🔵 待验收 6 态）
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
| **项目初始化 / 老项目接入** | `$gzdc-sdlc-init` | `按 gzdc-sdlc 规范初始化或接入当前项目的 _sdlc 目录` | 只读盘点仓库，向你确认短码、子项目、Scrum 后端及老项目迁移/原位引用模式后生成 `_sdlc/`。 |
| **产品原型与按需流程图先行** | `$gzdc-sdlc-design` | `帮我先设计退款管理页的交互原型（命中复杂拓扑时附流程图）` | 先补齐所属功能的完整存量基线再叠加增量 `index.html`（`file://` 直开）；高复杂拓扑按需生成在功能容器内就近挂载且原位回跳的 `flow-*.html`。 |
| **需求拆单与锁死实施详情** | `$gzdc-sdlc-scrum` | `先 git pull，拆解本迭代任务并锁死实施详情后 git push 派单` | 对接 PO 澄清细节并在 `sprint{x.y.z}` 锁死第 7 列「实施详情」（置为 `⚪ 待开始`），推送远端派单。 |
| **本地 Scrum 迁至 Outline** | `$gzdc-sdlc-migrate-outline` | `把当前项目本地的 _sdlc/scrum 迁移到 Outline` | 配置 git-ignored MCP 凭证，将本地 Scrum 页面全量无损迁入 Outline 并切换为 `_ref.md`。 |
| **提交/提测前交付物自检** | `委派 subagent `gzdc-deliverable-auditor`` | `提交前帮我检查当前任务的 _sdlc 产出物是否已落实` | 只读核查双源版本、冻结端隔离、Sprint 6 态同步、离线 HTML 原型与 `full/` 基线安全。 |
| **发版把关与上线三步收口** | `$gzdc-sdlc-archive`（核验：`委派 subagent `gzdc-release-gatekeeper``） | `当前版本已正式上线，请执行发版收口归档` | `delta/` 合流进 `full/`、迁出延期任务归档当前 Sprint、自动创建下一版本 `sprint{next}` 并终审。 |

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
