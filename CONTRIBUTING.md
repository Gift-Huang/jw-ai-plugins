# Contributing to jw-ai-plugins

感谢你对 `jw-ai-plugins` 的关注与贡献！

## 仓库架构说明

本仓库采用 **「单一共享核心 + 多平台构建产物」** 架构：

- **`core/gzdc-sdlc/`**：唯一维护源码（通用 Skills、Rules、多端兼容 Python Hook 脚本、Subagent 定义与设计文档）。
- **`scripts/build_targets.py`**：零依赖构建脚本，负责将 `core/gzdc-sdlc/` 编译为：
  - `gzdc-sdlc-antigravity/`（Antigravity 插件）
  - `gzdc-sdlc-claude/` + `.claude-plugin/marketplace.json`（Claude Code 插件与 Marketplace 索引）
  - `gzdc-sdlc-codex/`（OpenAI Codex 插件与 `install.py` 安装器）

> **重要约定**：请勿直接手工修改 `gzdc-sdlc-antigravity/`、`gzdc-sdlc-claude/` 或 `gzdc-sdlc-codex/` 下的生成文件；所有改动请在 `core/gzdc-sdlc/` 或 `scripts/build_targets.py` 中完成并重新执行构建。

## 提交 Pull Request

1. Fork 本仓库并创建特性分支（如 `feat/xxx` 或 `fix/xxx`）。
2. 修改 `core/gzdc-sdlc/` 或 `scripts/build_targets.py` 后，重新构建三端产物并校验同步状态：
   ```bash
   python3 scripts/build_targets.py
   python3 scripts/build_targets.py --check
   ```
3. 运行全套单元测试（覆盖 Antigravity、Claude Code、Codex 三端 Hook I/O 与安装器），确保全部通过：
   ```bash
   python3 -m unittest discover -s tests -v
   ```
4. 请勿在提交中包含任何私有域名、真实凭据、API Token 或系统临时文件（如 `.DS_Store`）。
5. 提交清晰简洁的 PR 描述，说明改动动机与验证方式。
