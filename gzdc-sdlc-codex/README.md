# GZDC SDLC — OpenAI Codex 版 (`gzdc-sdlc-codex` v2.1.0)

面向 **OpenAI Codex**、走**极致精简路线且原生适配多子项目（Monorepo）与单体项目**的研发全生命周期（SDLC）治理插件。

- **非启用仓库静默待命**：无 `_sdlc/` 目录的普通项目下，规则与所有 Hook 自动静默，零干扰。
- **零形式主义文档**：不干涉编程语言规范，不强制写架构图、部署文档或报告文档，只管最核心三件事——**`scrum/`**（本地或 Outline MCP）、**`design/`**（`file://` 离线纯 HTML 原型与双向内链流程图）、**`deploy/`**（`db/` + `infra/` 双轨保护）。
- **先问清再落盘**：初始化先只读盘点并向用户确认不确定参数；老项目支持选择**标准迁移（`migrate`）**或 **`_ref.md` 原位引用（`external_ref`）**。

---

## 目标项目极简 `_sdlc/` 目录结构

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

## 常用一键 Prompt

- **初始化 / 老项目接入**：`按 gzdc-sdlc 极简规范初始化或接入当前项目的 _sdlc 目录`
- **本地 Scrum 迁移至 Outline**：`$gzdc-sdlc-migrate-outline`
- **提交前合规自检**：`请使用 gzdc-deliverable-auditor 检查当前任务的 _sdlc 产出物是否已落实`
- **上线三步收口归档**：`当前版本已正式上线，请执行发版收口并由 gzdc-release-gatekeeper 核验`
