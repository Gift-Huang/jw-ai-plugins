# jw-ai-plugins

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](./LICENSE)
[![Python 3.9+](https://img.shields.io/badge/Python-3.9%2B-3776AB.svg)](https://www.python.org/)

面向 **Google Antigravity**、**Claude Code** 与 **OpenAI Codex** 的开箱即用 AI Agent 插件源——同时支持 **GitHub** 与 **Gitee（国内镜像自动同步）**，**一条命令即可将插件安装进你的 AI 编程工具**。

> **唯一环境依赖**：本机已安装 **Python 3.9+**（安全门禁 Hook 仅使用 Python 标准库，无需安装任何第三方包）。

---

## 一条命令安装（支持 GitHub 与 Gitee 双源）

根据你正在使用的 AI 工具和网络环境，复制对应的一条终端命令执行即可完成全局安装：

### 1. Google Antigravity

- **从 GitHub 安装**：
  ```bash
  agy plugin install https://github.com/jackyaiwu/jw-ai-plugins/tree/main/gzdc-sdlc-antigravity
  ```
- **从 Gitee（国内镜像）安装**：
  ```bash
  # 方式 A：公开仓库直链安装（基于内置 zip 分发包）
  agy plugin install https://gitee.com/jackyaiwu/jw-ai-plugins/raw/main/dist/gzdc-sdlc-antigravity.zip

  # 方式 B：Git 协议一条命令安装（私有仓权限或 Gitee 外链风控时推荐）
  git clone --depth 1 https://gitee.com/jackyaiwu/jw-ai-plugins.git /tmp/jw-ai-plugins && agy plugin install /tmp/jw-ai-plugins/gzdc-sdlc-antigravity && rm -rf /tmp/jw-ai-plugins
  ```
- **查看 / 卸载**：`agy plugin list` · `agy plugin uninstall gzdc-sdlc-antigravity`

---

### 2. Claude Code

- **从 GitHub 安装**：
  ```bash
  claude plugin marketplace add jackyaiwu/jw-ai-plugins && claude plugin install gzdc-sdlc-claude@jw-ai-plugins
  ```
- **从 Gitee（国内镜像）安装**：
  ```bash
  claude plugin marketplace add https://gitee.com/jackyaiwu/jw-ai-plugins.git && claude plugin install gzdc-sdlc-claude@jw-ai-plugins
  ```
  *(若已在 Claude Code 对话界面内，也可直接依次输入 `/plugin marketplace add <上方源地址>` 和 `/plugin install gzdc-sdlc-claude@jw-ai-plugins`。)*
- **查看 / 卸载**：`claude plugin list` · `claude plugin uninstall gzdc-sdlc-claude`

---

### 3. OpenAI Codex

- **从 GitHub 安装**：
  ```bash
  codex plugin marketplace add jackyaiwu/jw-ai-plugins && codex plugin add gzdc-sdlc-codex@jw-ai-plugins
  ```
- **从 Gitee（国内镜像）安装**：
  ```bash
  codex plugin marketplace add https://gitee.com/jackyaiwu/jw-ai-plugins.git && codex plugin add gzdc-sdlc-codex@jw-ai-plugins
  ```
- **查看 / 更新 / 卸载**：`codex plugin list` · `codex plugin marketplace upgrade` · `codex plugin remove gzdc-sdlc-codex@jw-ai-plugins`

---

## 已提供插件：`GZDC SDLC` (v2.1.0)

走**极致精简路线、原生适配多子项目（Monorepo）与单体项目**的研发全生命周期治理（SDLC）与安全门禁插件：

- **普通项目零打扰**：全局安装后，在未启用 `_sdlc/` 的普通仓库中自动静默待命，绝不干扰日常对话与编码。
- **只管核心三件事（零形式主义文档）**：
  1. **`_sdlc/scrum/`**：7 列 Task-First 敏捷迭代管理（支持本地 Markdown 或 [Outline](https://github.com/outline/outline) MCP 云端协作，写代码前先敲定「实施详情」，支持整 Sprint 连续自治编码）。
  2. **`_sdlc/design/`**：100% 兼容 `file://` 双击离线直开的纯 HTML 交互原型（`index.html`）与双向内链流程图（`flow-*.html`）。
  3. **`_sdlc/deploy/`**：数据库（`db/`）与分环境基础设施（`infra/`）`full/delta` 双轨基线管理。
- **硬门禁防误操作**：自动拦截对冻结子项目（`inactive`）的读写检索、防止 `_ref.md` 外部引用目录双写、保护生产 `full/` 全量基线，并拦截 `rm -rf` / `DROP` / `TRUNCATE` / `kubectl delete` / `git push --force` 等高危命令。

### 安装后如何开始使用？

打开任意新项目或存量老项目，直接对你的 AI 工具发送以下任一常用指令：

| 场景 | 直接发送给 AI 的对话指令 |
| :--- | :--- |
| **新项目初始化 / 老项目接入** | `按 gzdc-sdlc 极简规范初始化或接入当前项目的 _sdlc 目录` |
| **将本地 Scrum 一键迁移至 Outline** | Antigravity: `/gzdc-sdlc-migrate-outline`<br/>Claude Code: `/gzdc-sdlc-claude:gzdc-sdlc-migrate-outline`<br/>Codex: `$gzdc-sdlc-migrate-outline` |
| **提交代码前交付物合规自检** | `请使用 gzdc-deliverable-auditor 检查当前任务的 _sdlc 产出物是否已落实` |
| **版本正式上线后三步收口归档** | `当前版本已正式上线，请执行发版收口并由 gzdc-release-gatekeeper 核验` |

### 各平台插件详细文档

- **Antigravity 版**：[`gzdc-sdlc-antigravity` 说明](./gzdc-sdlc-antigravity/README.md) · [全景架构文档](./gzdc-sdlc-antigravity/_doc/README.md)
- **Claude Code 版**：[`gzdc-sdlc-claude` 说明](./gzdc-sdlc-claude/README.md) · [全景架构文档](./gzdc-sdlc-claude/_doc/README.md)
- **OpenAI Codex 版**：[`gzdc-sdlc-codex` 说明](./gzdc-sdlc-codex/README.md) · [全景架构文档](./gzdc-sdlc-codex/_doc/README.md)

---

## 开源协议与维护者指引

- 本项目基于 [MIT License](./LICENSE) 开源。
- 如需参与插件开发、构建三端产物或运行单元测试，请查阅 [CONTRIBUTING.md](./CONTRIBUTING.md)。
