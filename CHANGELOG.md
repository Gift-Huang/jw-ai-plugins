# Changelog

All notable changes to this repository will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [2.2.0] - 2026-12-16

### Added
- **新增 Qwen Code 平台原生支持**：`scripts/build_targets.py` 与 Python Hooks 新增 `--host qwen` 支持，输出带 `qwen-extension.json`（含 `${extensionPath}` 生命周期 Hooks）、只读工具隔离 Subagents 与 `.qwen/settings.json` Outline MCP 指引的 `gzdc-sdlc-qwen` 扩展包。
- **新增 1 Human PO + 3 Agents 团队角色隔离插件矩阵（共 4 角色 × 4 平台 = 16 个构建包）**：
  - `gzdc-sdlc-TechLead-{antigravity,claude,codex,qwen}`：`@Tech-Lead`（PM + 架构师）专用，Hook 硬门禁禁止直接修改业务源码与单测。
  - `gzdc-sdlc-Developer-{antigravity,claude,codex,qwen}`：`@Developer`（开发 + 自测）专用，Hook 禁止篡改 `_sdlc/design/` 原型、项目基线及 `prd` 生产部署，提测推进至 `🔵 待验收`。
  - `gzdc-sdlc-QaOps-{antigravity,claude,codex,qwen}`：`@QA-Ops`（独立审查 + 测试服实测）专用，Hook 全局锁定业务代码、原型与部署脚本只读（仅允许更新 `sprint{x.y.z}.md` 验收状态），彻底落实运动员/裁判员物理隔离。
  - 所有角色内置串行 `git pull -> 执行职责 -> git commit & git push` 接力规范，并支持 `GZDC_SDLC_ROLE` 环境变量动态覆盖。
- **Scrum 六态流转与 `gzdc-sdlc-qa` 验收技能**：Sprint 任务状态新增 `🔵 待验收` 提测交接态；新增 `gzdc-sdlc-qa` 独立 `git diff` 审查、测试服部署实测与「二合一验收报告」标准作业流程。
- 更新 `.claude-plugin/marketplace.json`、`.agents/plugins/marketplace.json` 与根目录 `README.md` 四端四角色双源安装指南。

## [2.1.0] - 2026-12-16

### Added
- **原生多平台三端支持**：新增共享核心 `core/gzdc-sdlc/` 与零依赖构建器 `scripts/build_targets.py`，统一输出三个独立目标插件目录：
  - `gzdc-sdlc-antigravity`：面向 Antigravity 的完整插件包。
  - `gzdc-sdlc-claude`：面向 Claude Code 的标准插件包（含根目录 `.claude-plugin/marketplace.json` 支持 `/plugin marketplace add` 一键安装、`hooks/hooks.json` 与只读工具隔离 Subagents）。
  - `gzdc-sdlc-codex`：面向 OpenAI Codex CLI / Desktop 的插件包（含 `.codex-plugin/plugin.json`、原生 `.toml` 自定义 Subagents、`apply_patch` 补丁路径解析保护及一键安装/卸载脚本 `install.py`）。
- **多端协议自适应 Python Hooks**：`session-context.py`、`guard-sdlc-paths.py`、`guard-dangerous-cmd.py` 现支持 `--host antigravity|claude|codex`，并在 Claude Code 与 Codex 的含 `_sdlc/` 工作区启动时按需动态注入 7 条核心铁律（非 `_sdlc/` 项目零规则冗余）。
- 扩充 `tests/test_hooks.py` 与 GitHub Actions CI，覆盖三端 Hook 协议、构建同步检查（`--check`）、TOML 语法校验及 Codex 安装器无损合并测试。

### Removed
- 移除旧版单平台 `gzdc-sdlc/` 目录，统一由 `gzdc-sdlc-antigravity/`、`gzdc-sdlc-claude/`、`gzdc-sdlc-codex/` 替代。

## [2.0.0] - 2026-12-16

### Added
- 开源发布 `jw-ai-plugins` 仓库与 `gzdc-sdlc` v2.0.0 插件（四层协同架构、Scrum 本地/Outline 双后端、存量老项目双模接入与零依赖 Python Hook 安全门禁）。
