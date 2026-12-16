# GZDC SDLC — OpenAI Codex 版 (`gzdc-sdlc-codex` v2.1.0)

面向 **OpenAI Codex** 的极简研发全生命周期治理（SDLC）插件，为 AI 辅助开发统一 **产品原型、迭代管理、部署管理** 三大标准。

---

## 一、这个插件主要做什么？

- **统一迭代管理标准（Task-First）**：改码前先在 `sprint{x.y.z}`（支持本地 Markdown 或 Outline MCP 云端双后端）落盘任务并敲定无歧义的「实施详情」，支持整 Sprint 连续自治编码、途中零追问。
- **统一产品原型标准（纯 HTML 离线直开）**：改界面或复杂业务流前，先产出 100% 兼容 `file://` 本地双击直开的 `index.html` 交互原型与双向内链 `flow-*.html` 流程图，确认后再写业务代码。
- **统一部署管理标准（DB + Infra 双轨基线）**：数据库脚本与容器/K8s 部署配置按环境规范管理 `full/`（生产基线）与 `delta/{x.y.z}/`（版本增量），上线后一键合流归档。
- **内置硬门禁且普通项目零干扰**：无 `_sdlc/` 目录的普通项目自动静默待命；已启用项目自动拦截冻结子项目读写、`full/` 基线误改、`_ref.md` 双写及 `rm -rf` / `DROP` / `TRUNCATE` / `git push --force` 等高危命令。

---

## 二、具体会在项目中发生什么？（`_sdlc/` 目录结构）

启用插件后（支持全新项目初始化，或存量老项目选择物理迁移 `migrate` / 原位引用 `_ref.md`），项目根目录仅维护以下极简三域结构：

```text
<project-root>/
└── _sdlc/
    ├── README.md                            # 唯一详细事实源：项目画像、子项目矩阵(active/inactive)、环境表、托管模式
    ├── manifest.json                        # 4 字段极简机器配置（currentVersion / activeSubprojects / protectedFullPaths / frozenPaths）
    ├── scrum/                               # 1. 敏捷计划（本地模式如下；Outline 模式仅放唯一一个 _ref.md）
    │   ├── README.md                        # 迭代路线图总表（对应 Outline「迭代管理」）
    │   ├── backlog.md                       # 统一需求池 ({CODE}-BL-0001)
    │   ├── sprint0.1.0.md                   # 当前活跃迭代（纯数字 {x.y.z}，固定 7 列）
    │   └── completed/                       # 已上线历史迭代归档
    ├── design/                              # 2. 原型与流程图（纯 HTML 兼容 file:// 双击直开）
    │   └── <subproject>/
    │       ├── index.html                   # 静态交互原型（链接 -> ./flow-*.html）
    │       └── flow-refund.html             # （按需）流程图 HTML（链接 -> ← 返回 ./index.html）
    └── deploy/                              # 3. 部署脚本（仅分 db 数据 + infra 基础设施两块）
        ├── db/<db_id>/                      # 默认 main/（无库项目不建）：full/ + delta/{x.y.z}/
        └── infra/
            ├── dockerfiles/                 # 跨环境共用镜像构建：<subproject>.Dockerfile
            ├── local/                       # 本地环境编排
            ├── dev/                         # 测试环境脚本
            └── prd/                         # 生产环境脚本（按需配 full/ + delta/{x.y.z}/）
```

> 完整的四层组件参考（7 条铁律 · 7 个 Skills · 3 个 Subagents · 4 个 Hook 脚本）与端到端实战指南请见 **[`_doc/README.md`](./_doc/README.md)**。

---

## 三、具体怎样用？（常用指令与命令）

| 研发阶段 | 直接对 AI 发送的指令 / 命令 |
| :--- | :--- |
| **1. 初始化 / 老项目接入** | `按 gzdc-sdlc 极简规范初始化或接入当前项目的 _sdlc 目录` |
| **2. 整 Sprint 连续开发** | `开始开发当前 sprint 的所有待办任务` |
| **3. 本地 Scrum 迁移至 Outline** | `$gzdc-sdlc-migrate-outline` |
| **4. 提交前交付物合规自检** | `请使用 gzdc-deliverable-auditor 检查当前任务的 _sdlc 产出物是否已落实` |
| **5. 发版把关与上线三步收口** | `当前版本已正式上线，请执行发版收口并由 gzdc-release-gatekeeper 核验` |

---

## 四、怎样安装？

## 前置要求

- **OpenAI Codex CLI / Codex Desktop**
- **Python 3.9+**（Hook 脚本仅依赖 Python 标准库，零第三方包依赖）

## 一键安装（无需 `git clone`）

### 从 GitHub 安装

```bash
codex plugin marketplace add jackyaiwu/jw-ai-plugins && codex plugin add gzdc-sdlc-codex@jw-ai-plugins
```

### 从 Gitee 国内镜像安装

```bash
codex plugin marketplace add https://gitee.com/jackyaiwu/jw-ai-plugins.git && codex plugin add gzdc-sdlc-codex@jw-ai-plugins
```

### 日常管理命令

```bash
codex plugin list                                  # 查看已安装插件
codex plugin marketplace upgrade                   # 拉取插件最新版本
codex plugin remove gzdc-sdlc-codex@jw-ai-plugins  # 卸载插件
```

- **可选增强（安装 3 个独立 `.toml` 自定义 Subagents 至本地 `~/.codex/agents`）**：如需在 Codex CLI 中额外挂载 `agents/*.toml` 独立子智能体，可在克隆仓库后运行 `python3 gzdc-sdlc-codex/install.py --global`。
- **上线合流放行说明**：Codex `PreToolUse` 对受保护 `full/` 基线与高危命令默认执行严格 `deny` 拦截；正式上线执行 `gzdc-sdlc-archive` 合流 `full/` 时，可由用户在终端以 `GZDC_SDLC_ALLOW_PROTECTED=1 codex` 启动会话（或通过 `/hooks` 临时放行）。
