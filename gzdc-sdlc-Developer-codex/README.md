# GZDC SDLC (Developer) — OpenAI Codex 版 (`gzdc-sdlc-Developer-codex` · `gzdc-sdlc-developer-codex` v2.2.1)

面向 **1 Human PO + 3 Agents** 团队协作中 **`@Developer`（全栈程序员 + 单元测试编写者）** 角色的 **OpenAI Codex** 专用插件：严格按已锁定契约编码与本地自测，提测推进至 `🔵 待验收`，**Hook 硬门禁禁止篡改原型、项目基线与生产环境**。

---

## 一、角色职责与硬门禁边界

## 当前专属角色章程：`@Developer`（Agent 2 · 实现与自测：全栈程序员 + 单元测试编写者）

1. **串行 Git 接力铁律（防覆盖）**：每次领单编码或修复打回缺陷前，**必须先执行 `git pull`** 拉取 `@Tech-Lead` 最新契约或 `@QA-Ops` 验收状态；本地编译/Lint/单测全绿并更新状态后，**必须执行 `git add` + `git commit` + `git push`**，再通知 `@QA-Ops` 验收。
2. **职责边界与提测红线**：
   - **你负责**：严格依据活跃 `sprint{x.y.z}` 已锁定的第 7 列「实施详情」与 `_sdlc/design/` HTML 原型，在工作分支编写业务源码、单元测试、`_sdlc/deploy/db/**/delta/{x.y.z}/` 增量 SQL 及 `_sdlc/deploy/infra/{dockerfiles,local,dev}/` 配置；开工置为 `🟡 进行中`，自测全绿并调用 `gzdc-deliverable-auditor` 自检 `PASS` 后，**将任务状态置为 `🔵 待验收`**。
   - **硬门禁禁止**：若发现「实施详情」存在歧义或与代码现状冲突，**严禁自行猜测或篡改契约**，立即暂停并在群内反馈 `@Tech-Lead`；**Hook 全局禁止你篡改 `_sdlc/README.md`、`_sdlc/manifest.json`、`_sdlc/design/` 原型、`full/` 生产基线及 `prd` 生产部署**；**严禁越权将任务直接标为 `✅ 已完成` 或 `🟢 已上线`**。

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
| **领单编码自测与提测** | `$gzdc-sdlc-scrum` | `先 git pull，按当前 sprint 已锁定的实施详情完成开发自测并置为 🔵 待验收后 git push` | 读取锁定契约编写业务代码与单测，自测全绿后将任务状态更新为 `🔵 待验收` 并推送提测。 |
| **数据库与部署配置变更** | `$gzdc-sdlc-db`<br/>`$gzdc-sdlc-infra` | `给订单表加退款状态字段，并更新本地/测试 docker-compose` | 严格保护 `full/` 生产基线，在 `delta/{x.y.z}/` 与对应环境目录下规范维护增量脚本。 |
| **提交/提测前交付物自检** | `委派 subagent `gzdc-deliverable-auditor`` | `提交前帮我检查当前任务的 _sdlc 产出物是否已落实` | 只读核查双源版本、冻结端隔离、Sprint 6 态同步、离线 HTML 原型与 `full/` 基线安全。 |

---

## 四、怎样安装？

## 前置要求

- **OpenAI Codex CLI / Codex Desktop**
- **Python 3.9+**（Hook 脚本仅依赖 Python 标准库，零第三方包依赖）

> **重要提示**：同一个 CLI 实例内请**仅启用一个角色版本**（单兵开发装全能版 `gzdc-sdlc-<cli>`；多 Agent 协作时为不同飞书机器人实例分别安装对应的 `TechLead` / `Developer` / `QaOps` 版本，避免多角色门禁同时叠加）。

## 一键安装（无需手工保留源码）

### 从 GitHub 安装

```bash
codex plugin marketplace add jackyaiwu/jw-ai-plugins && codex plugin add gzdc-sdlc-developer-codex@jw-ai-plugins
```

### 从 Gitee 国内镜像安装

```bash
codex plugin marketplace add https://gitee.com/jackyaiwu/jw-ai-plugins.git && codex plugin add gzdc-sdlc-developer-codex@jw-ai-plugins
```

### 日常管理命令

```bash
codex plugin list                                       # 查看已安装插件
codex plugin marketplace upgrade                        # 拉取插件最新版本
codex plugin remove gzdc-sdlc-developer-codex@jw-ai-plugins       # 卸载插件
```

- **可选增强（安装独立 `.toml` 自定义 Subagents 至本地 `~/.codex/agents`）**：如需额外挂载 `agents/*.toml`，可在克隆仓库后运行 `python3 gzdc-sdlc-Developer-codex/install.py --global`。
- **受保护操作放行说明**：Codex `PreToolUse` 对受保护 `full/` 基线与角色越界默认执行严格 `deny` 拦截；正式上线获批合流 `full/` 时，可在终端以 `GZDC_SDLC_ALLOW_PROTECTED=1 codex` 启动会话。
