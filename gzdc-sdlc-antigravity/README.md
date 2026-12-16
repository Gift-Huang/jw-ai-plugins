# GZDC SDLC — Antigravity 版 (`gzdc-sdlc-antigravity` v2.1.0)

面向 **Antigravity**、走**极致精简路线且原生适配多子项目（Monorepo）与单体项目**的研发全生命周期（SDLC）治理插件。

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

- **Google Antigravity**（`agy` CLI 或 Antigravity App / IDE）
- **Python 3.9+**（Hook 脚本仅依赖 Python 标准库，零第三方包依赖）

## 一键安装（无需手工保留源码）

### 从 GitHub 安装

```bash
agy plugin install https://github.com/jackyaiwu/jw-ai-plugins/tree/main/gzdc-sdlc-antigravity
```

### 从 Gitee 国内镜像安装

```bash
# 公开仓库直链安装
agy plugin install https://gitee.com/jackyaiwu/jw-ai-plugins/raw/main/dist/gzdc-sdlc-antigravity.zip

# 或通过 Git 协议一条命令安装（兼容私有仓权限与 Gitee 外链限制）
git clone --depth 1 https://gitee.com/jackyaiwu/jw-ai-plugins.git /tmp/jw-ai-plugins && agy plugin install /tmp/jw-ai-plugins/gzdc-sdlc-antigravity && rm -rf /tmp/jw-ai-plugins
```

### 日常管理命令

```bash
agy plugin list                             # 查看已安装状态
agy plugin disable gzdc-sdlc-antigravity    # 临时停用
agy plugin enable gzdc-sdlc-antigravity     # 重新启用
agy plugin uninstall gzdc-sdlc-antigravity  # 卸载插件
```

## 常用一键 Prompt

- **初始化 / 老项目接入**：`按 gzdc-sdlc 极简规范初始化或接入当前项目的 _sdlc 目录`
- **本地 Scrum 迁移至 Outline**：`/gzdc-sdlc-migrate-outline`
- **提交前合规自检**：`请使用 gzdc-deliverable-auditor 检查当前任务的 _sdlc 产出物是否已落实`
- **上线三步收口归档**：`当前版本已正式上线，请执行发版收口并由 gzdc-release-gatekeeper 核验`
