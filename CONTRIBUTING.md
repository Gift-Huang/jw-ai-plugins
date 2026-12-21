# Contributing to jw-ai-plugins

感谢你对 `jw-ai-plugins` 的关注与贡献！

## 仓库架构说明

本仓库采用 **「单一共享核心 + 四平台 × 五角色矩阵构建产物」** 架构：

- **`core/gzdc-sdlc/`**：唯一维护源码（通用 Skills、Rules、多端与多角色兼容 Python Hook 脚本、Subagent 定义与设计文档）。
- **`scripts/build_targets.py`**：零依赖构建脚本，负责将 `core/gzdc-sdlc/` 编译为 **5 种角色 × 4 大平台 = 20 个独立插件目录**：
  - **单兵全栈版 (`solo`)**：`gzdc-sdlc-{antigravity,claude,codex,qwen}/`
  - **技术 Leader 版 (`tech-lead`)**：`gzdc-sdlc-TechLead-{antigravity,claude,codex,qwen}/`
  - **实现与自测版 (`developer`)**：`gzdc-sdlc-Developer-{antigravity,claude,codex,qwen}/`
  - **部署与存量核查版 (`ops`)**：`gzdc-sdlc-Ops-{antigravity,claude,codex,qwen}/`
  - **独立审查与测试版 (`qa`)**：`gzdc-sdlc-QA-{antigravity,claude,codex,qwen}/`
  - 以及多插件索引 `.claude-plugin/marketplace.json`（Claude Code）与 `.agents/plugins/marketplace.json`（OpenAI Codex）。

> **重要约定**：请勿直接手工修改任何 `gzdc-sdlc-*` 生成目录下的文件；所有改动请在 `core/gzdc-sdlc/` 或 `scripts/build_targets.py` 中完成并重新执行构建。

## 提交 Pull Request

1. Fork 本仓库并创建特性分支（如 `feat/xxx` 或 `fix/xxx`）。
2. 修改 `core/gzdc-sdlc/` 或 `scripts/build_targets.py` 后，重新构建全部 20 个目标产物并校验同步状态：
   ```bash
   python3 scripts/build_targets.py
   python3 scripts/build_targets.py --check
   ```
3. 运行全套单元测试（覆盖 Antigravity、Claude Code、Codex、Qwen Code 四端协议及五角色读写/Shell 边界门禁），确保全部通过：
   ```bash
   python3 -m unittest discover -s tests -v
   ```
4. 请勿在提交中包含任何私有域名、真实凭据、API Token 或系统临时文件（如 `.DS_Store`）。
5. 提交清晰简洁的 PR 描述，说明改动动机与验证方式。
