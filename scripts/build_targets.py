#!/usr/bin/env python3
"""Zero-dependency multi-target builder for gzdc-sdlc plugins.

Compiles `core/gzdc-sdlc/` into three standalone, ready-to-install plugin directories:
  - gzdc-sdlc-antigravity/
  - gzdc-sdlc-claude/   (+ .claude-plugin/marketplace.json at repo root)
  - gzdc-sdlc-codex/    (+ zero-dependency install.py for ~/.codex or <project>/.codex)

Usage:
  python3 scripts/build_targets.py          # Rebuild all targets in-place
  python3 scripts/build_targets.py --check  # Verify targets match core/gzdc-sdlc/ (for CI)
"""

from __future__ import annotations

import argparse
import filecmp
import json
import os
from pathlib import Path
import re
import shutil
import sys
import tempfile

REPO_ROOT = Path(__file__).resolve().parent.parent
CORE_DIR = REPO_ROOT / "core" / "gzdc-sdlc"

PLUGIN_VERSION = "2.1.0"
REPO_URL = "https://github.com/jackyaiwu/jw-ai-plugins"
UNRESOLVED_TOKEN_RE = re.compile(r"\{\{[A-Z0-9_]+\}\}")

COMMON_DESCRIPTION_TEMPLATE = (
    "Ultra-lean multi-subproject SDLC workflow plugin governing _sdlc/README.md and 3 core folders: "
    "scrum/ (7-column Task-First sprints via local markdown or Outline MCP, plus {migrate_cmd}), "
    "design/ (pure HTML prototypes with linked flow-*.html), and deploy/ (db/ + infra/ by environment "
    "with full/delta baselines and _ref.md external references)."
)

HOST_CONFIGS: dict[str, dict[str, str]] = {
    "antigravity": {
        "PLUGIN_ID": "gzdc-sdlc-antigravity",
        "HOST_DISPLAY_NAME": "Antigravity",
        "ASK_TOOL_HINT": "优先调用 `ask_question` 工具或输出清晰编号清单",
        "MCP_CONFIG_PATH": ".agents/mcp_config.json",
        "MIGRATE_SLASH_CMD": "/gzdc-sdlc-migrate-outline",
        "MCP_RELOAD_HINT": "提示用户在 `... > MCP Servers` 刷新启用 `outline` 后回复“继续”",
        "AGENT_TOOLS_READWRITE": "`read_file`, `write_file`, `edit_file`, `run_command`, `call_mcp_tool`",
        "AGENT_TOOLS_READONLY": "`read_file`, `run_command`, `call_mcp_tool`",
        "SHELL_TOOL_NAME": "run_command",
        "MCP_INIT_SETUP_SECTION": """1. **配置 `.agents/mcp_config.json`（如尚未配置）**：
   - 将用户提供的 Outline URL 去掉末尾 `/` 并补齐 `/mcp`（如 `https://outline.example.com/mcp`），在项目根目录 `.agents/mcp_config.json` 中合并写入（保留已有其他 `mcpServers`）：
     ```json
     {
       "mcpServers": {
         "outline": {
           "url": "https://<outline-domain>/mcp",
           "headers": {
             "Authorization": "Bearer <OUTLINE_API_TOKEN>"
           }
         }
       }
     }
     ```
   - **机密隔离硬红线**：检查项目根目录 `.gitignore`，若未忽略 `.agents/` 或 `.agents/mcp_config.json`，**自动追加 `.agents/mcp_config.json` 至 `.gitignore`**；严禁将 Token 写入 `_sdlc/` 下任何文件！
   - *(若本次是新写入 `.agents/mcp_config.json` 且当前会话尚未加载 `outline` MCP 工具，提示用户在界面 `... > MCP Servers` 刷新/启用 `outline` 后回复“继续”，再执行下方云端建树。)*""",
        "PLUGIN_LAYOUT_TREE": """gzdc-sdlc-antigravity/
├── plugin.json                         # Antigravity 插件清单（v2.1.0）
├── README.md                           # 插件快速说明与安装方式
├── assets/
│   └── logo.svg                        # 插件图标
├── rules/
│   └── AGENTS.md                       # 常驻全局规则：按需激活边界 + 7 条极简研发流程铁律
├── hooks.json                          # Hook 绑定配置（SessionStart + PreToolUse 读写/命令三路门禁）
├── scripts/                            # 零依赖多端兼容 Python 3.9+ Hook 脚本
├── skills/                             # 7 个核心 SOP 技能 / 命令
├── agents/                             # 3 个 Antigravity Markdown 专职子智能体
└── _doc/                               # 插件内部设计文档（运行时不加载，零上下文开销）""",
    },
    "claude": {
        "PLUGIN_ID": "gzdc-sdlc-claude",
        "HOST_DISPLAY_NAME": "Claude Code",
        "ASK_TOOL_HINT": "优先调用 `AskUserQuestion` 工具或输出清晰编号清单",
        "MCP_CONFIG_PATH": ".mcp.json",
        "MIGRATE_SLASH_CMD": "/gzdc-sdlc-claude:gzdc-sdlc-migrate-outline",
        "MCP_RELOAD_HINT": "提示用户在 Claude Code 中执行 `/mcp` 刷新连接 `outline` 后回复“继续”",
        "AGENT_TOOLS_READWRITE": "`Read`, `Write`, `Edit`, `MultiEdit`, `Grep`, `Glob`, `Bash`, `mcp__outline__*`",
        "AGENT_TOOLS_READONLY": "`Read`, `Grep`, `Glob`, `Bash`, `mcp__outline__*`（禁用一切写文件工具）",
        "SHELL_TOOL_NAME": "Bash",
        "MCP_INIT_SETUP_SECTION": """1. **配置项目根目录 `.mcp.json`（如尚未配置）**：
   - 将用户提供的 Outline URL 去掉末尾 `/` 并补齐 `/mcp`（如 `https://outline.example.com/mcp`），在项目根目录 `.mcp.json` 中合并写入（保留已有其他 `mcpServers`）：
     ```json
     {
       "mcpServers": {
         "outline": {
           "type": "http",
           "url": "https://<outline-domain>/mcp",
           "headers": {
             "Authorization": "Bearer <OUTLINE_API_TOKEN>"
           }
         }
       }
     }
     ```
   - **机密隔离硬红线**：检查项目根目录 `.gitignore`，若未忽略 `.mcp.json`，**自动追加 `.mcp.json` 至 `.gitignore`**（或引导用户通过 `claude mcp add --transport http outline ... -s local` 存入本地私有作用域）；严禁将 Token 写入 `_sdlc/` 下任何文件！
   - *(若本次是新写入 `.mcp.json` 且当前会话尚未加载 `outline` MCP 工具，提示用户在 Claude Code 输入 `/mcp` 确认连接 `outline` 后回复“继续”，再执行下方云端建树。)*""",
        "PLUGIN_LAYOUT_TREE": """gzdc-sdlc-claude/
├── .claude-plugin/
│   └── plugin.json                     # Claude Code 插件清单（v2.1.0）
├── README.md                           # 插件快速说明与安装方式
├── assets/
│   └── logo.svg                        # 插件图标
├── rules/
│   └── AGENTS.md                       # 7 条核心铁律（由 SessionStart Hook 在含 _sdlc/ 仓库自动按需注入）
├── hooks/
│   └── hooks.json                      # Claude Code Hook 配置（基于 ${CLAUDE_PLUGIN_ROOT}）
├── scripts/                            # 零依赖多端兼容 Python 3.9+ Hook 脚本
├── skills/                             # 7 个核心 SOP 技能 / Slash 命令
├── agents/                             # 3 个 Claude Code Subagents（含只读工具隔离）
└── _doc/                               # 插件内部设计文档（运行时不加载，零上下文开销）""",
    },
    "codex": {
        "PLUGIN_ID": "gzdc-sdlc-codex",
        "HOST_DISPLAY_NAME": "OpenAI Codex",
        "ASK_TOOL_HINT": "输出清晰编号清单集中向用户提问确认",
        "MCP_CONFIG_PATH": ".codex/config.toml",
        "MIGRATE_SLASH_CMD": "$gzdc-sdlc-migrate-outline",
        "MCP_RELOAD_HINT": "提示用户重启或刷新当前 Codex 会话以加载 `outline` MCP 后回复“继续”",
        "AGENT_TOOLS_READWRITE": "Codex Subagent (`.codex/agents/gzdc-project-onboarder.toml`)",
        "AGENT_TOOLS_READONLY": "Codex Read-Only Subagent (`.codex/agents/*.toml`)",
        "SHELL_TOOL_NAME": "Bash",
        "MCP_INIT_SETUP_SECTION": """1. **配置 `.codex/config.toml`（如尚未配置）**：
   - 将用户提供的 Outline URL 去掉末尾 `/` 并补齐 `/mcp`（如 `https://outline.example.com/mcp`），在项目根目录 `.codex/config.toml` 中合并追加（保留已有配置）：
     ```toml
     [mcp_servers.outline]
     url = "https://<outline-domain>/mcp"
     http_headers = { Authorization = "Bearer <OUTLINE_API_TOKEN>" }
     ```
   - **机密隔离硬红线**：检查项目根目录 `.gitignore`，若未忽略 `.codex/` 或 `.codex/config.toml`，**自动追加 `.codex/config.toml` 至 `.gitignore`**（或使用 `bearer_token_env_var = "OUTLINE_API_TOKEN"` 从环境变量读取）；严禁将 Token 写入 `_sdlc/` 下任何文件！
   - *(若本次是新写入 `.codex/config.toml` 且当前会话尚未挂载 `outline` MCP 工具，提示用户重开/刷新 Codex 会话使 MCP 生效后回复“继续”，再执行下方云端建树。)*""",
        "PLUGIN_LAYOUT_TREE": """gzdc-sdlc-codex/
├── .codex-plugin/
│   └── plugin.json                     # OpenAI Codex 插件清单（v2.1.0）
├── install.py                          # 一键安装/卸载脚本（自动链接 skills/agents 并合并 hooks.json）
├── README.md                           # 插件快速说明与安装方式
├── assets/
│   └── logo.svg                        # 插件图标
├── rules/
│   └── AGENTS.md                       # 7 条核心铁律（由 SessionStart Hook 在含 _sdlc/ 仓库按需注入）
├── hooks.json                          # Codex 插件 Hook 配置（拦截 apply_patch / Bash / 只读越界）
├── scripts/                            # 零依赖多端兼容 Python 3.9+ Hook 脚本
├── skills/                             # 7 个核心 Agent Skills（支持 $gzdc-sdlc-* 调用）
├── agents/                             # 3 个 Codex 原生 TOML 自定义 Subagents
└── _doc/                               # 插件内部设计文档""",
    },
}


def render_placeholders(text: str, host: str) -> str:
    cfg = HOST_CONFIGS[host]
    rendered = text
    for key, val in cfg.items():
        rendered = rendered.replace(f"{{{{{key}}}}}", val)
    unresolved = UNRESOLVED_TOKEN_RE.findall(rendered)
    if unresolved:
        raise ValueError(f"Unresolved template tokens for host={host}: {unresolved}")
    return rendered


def parse_core_agent(md_path: Path) -> tuple[str, str, str, str]:
    """Parse core agent markdown into (name, description, access, body)."""
    raw = md_path.read_text(encoding="utf-8")
    if not raw.startswith("---\n"):
        raise ValueError(f"Missing frontmatter in {md_path}")
    _, rest = raw.split("---\n", 1)
    fm_raw, body = rest.split("\n---\n", 1)

    name = ""
    access = "readonly"
    desc_lines: list[str] = []
    in_desc = False

    for line in fm_raw.splitlines():
        if line.startswith("name:"):
            name = line.split(":", 1)[1].strip()
            in_desc = False
        elif line.startswith("access:"):
            access = line.split(":", 1)[1].strip()
            in_desc = False
        elif line.startswith("description:"):
            after = line.split(":", 1)[1].strip()
            in_desc = True
            if after and after not in (">-", ">", "|", "|-"):
                desc_lines.append(after)
        elif in_desc and (line.startswith("  ") or not line.strip()):
            if line.strip():
                desc_lines.append(line.strip())
        else:
            in_desc = False

    description = " ".join(desc_lines).strip()
    if not name or not description:
        raise ValueError(f"Failed to parse name/description in {md_path}")
    return name, description, access, body.strip()


def format_yaml_folded_desc(description: str) -> str:
    words = description.split()
    lines: list[str] = []
    cur: list[str] = []
    cur_len = 0
    for w in words:
        if cur and cur_len + 1 + len(w) > 96:
            lines.append("  " + " ".join(cur))
            cur = [w]
            cur_len = len(w)
        else:
            cur.append(w)
            cur_len += (1 if cur_len else 0) + len(w)
    if cur:
        lines.append("  " + " ".join(cur))
    return "description: >-\n" + "\n".join(lines)


def build_agent_file(target_dir: Path, host: str, md_path: Path) -> None:
    name, description, access, body = parse_core_agent(md_path)
    rendered_body = render_placeholders(body, host)
    agents_dir = target_dir / "agents"
    agents_dir.mkdir(parents=True, exist_ok=True)

    if host == "antigravity":
        tools = (
            "[read_file, write_file, edit_file, run_command, call_mcp_tool]"
            if access == "readwrite"
            else "[read_file, run_command, call_mcp_tool]"
        )
        content = (
            f"---\n"
            f"name: {name}\n"
            f"{format_yaml_folded_desc(description)}\n"
            f"subagent: true\n"
            f"mainAgent: false\n"
            f"tools: {tools}\n"
            f"---\n\n"
            f"{rendered_body}\n"
        )
        (agents_dir / f"{name}.md").write_text(content, encoding="utf-8")
        return

    if host == "claude":
        if access == "readwrite":
            tools_block = (
                "tools:\n"
                "  - Read\n"
                "  - Write\n"
                "  - Edit\n"
                "  - MultiEdit\n"
                "  - Grep\n"
                "  - Glob\n"
                "  - Bash\n"
                "  - mcp__outline__*"
            )
        else:
            tools_block = (
                "tools:\n"
                "  - Read\n"
                "  - Grep\n"
                "  - Glob\n"
                "  - Bash\n"
                "  - mcp__outline__*\n"
                "disallowedTools:\n"
                "  - Write\n"
                "  - Edit\n"
                "  - MultiEdit\n"
                "  - NotebookEdit"
            )
        content = (
            f"---\n"
            f"name: {name}\n"
            f"{format_yaml_folded_desc(description)}\n"
            f"{tools_block}\n"
            f"---\n\n"
            f"{rendered_body}\n"
        )
        (agents_dir / f"{name}.md").write_text(content, encoding="utf-8")
        return

    if host == "codex":
        escaped_desc = json.dumps(description, ensure_ascii=False)
        if "'''" not in rendered_body:
            toml_content = (
                f"name = {json.dumps(name)}\n"
                f"description = {escaped_desc}\n"
                f"developer_instructions = '''\n"
                f"{rendered_body}\n"
                f"'''\n"
            )
        else:
            toml_content = (
                f"name = {json.dumps(name)}\n"
                f"description = {escaped_desc}\n"
                f"developer_instructions = {json.dumps(rendered_body, ensure_ascii=False)}\n"
            )
        (agents_dir / f"{name}.toml").write_text(toml_content, encoding="utf-8")
        return


def copy_and_render_tree(src_dir: Path, dst_dir: Path, host: str) -> None:
    for root, dirs, files in os.walk(src_dir):
        dirs[:] = sorted(d for d in dirs if d != "__pycache__")
        rel_root = Path(root).relative_to(src_dir)
        target_root = dst_dir / rel_root
        target_root.mkdir(parents=True, exist_ok=True)
        for fname in sorted(files):
            if fname.endswith((".pyc", ".DS_Store")):
                continue
            src_file = Path(root) / fname
            dst_file = target_root / fname
            if src_file.suffix in (".md", ".tpl", ".json", ".toml"):
                raw = src_file.read_text(encoding="utf-8")
                dst_file.write_text(render_placeholders(raw, host), encoding="utf-8")
            else:
                shutil.copy2(src_file, dst_file)


def write_json(path: Path, data: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def write_host_manifests_and_hooks(target_dir: Path, host: str) -> None:
    cfg = HOST_CONFIGS[host]
    desc = COMMON_DESCRIPTION_TEMPLATE.format(migrate_cmd=cfg["MIGRATE_SLASH_CMD"])

    if host == "antigravity":
        write_json(
            target_dir / "plugin.json",
            {
                "name": "gzdc-sdlc-antigravity",
                "displayName": "GZDC SDLC",
                "version": PLUGIN_VERSION,
                "description": desc,
                "author": {
                    "name": "jackyaiwu",
                    "url": "https://github.com/jackyaiwu",
                },
                "logo": "assets/logo.svg",
                "repository": REPO_URL,
                "suggestedPrompts": [
                    "按 gzdc-sdlc 极简规范初始化或接入当前项目的 _sdlc 目录",
                    "请使用 gzdc-deliverable-auditor 检查当前任务的 _sdlc 产出物（scrum / design / deploy）是否已落实",
                    "当前版本已正式上线，请执行发版收口（full 合流、Sprint 归档、创建下个迭代）并由 gzdc-release-gatekeeper 核验",
                ],
            },
        )
        write_json(
            target_dir / "hooks.json",
            {
                "sdlc-session-context": {
                    "SessionStart": [
                        {
                            "type": "command",
                            "command": "python3 -B ./scripts/session-context.py --host antigravity",
                            "timeout": 5,
                        }
                    ]
                },
                "guard-sdlc-paths": {
                    "PreToolUse": [
                        {
                            "matcher": "edit_file|write_file|replace_file_content|multi_replace_file_content|write_to_file",
                            "hooks": [
                                {
                                    "type": "command",
                                    "command": "python3 -B ./scripts/guard-sdlc-paths.py --host antigravity --mode write",
                                    "timeout": 5,
                                }
                            ],
                        },
                        {
                            "matcher": "read_file|view_file|view_file_outline|view_code_item|grep_search|find_by_name|list_dir",
                            "hooks": [
                                {
                                    "type": "command",
                                    "command": "python3 -B ./scripts/guard-sdlc-paths.py --host antigravity --mode read",
                                    "timeout": 5,
                                }
                            ],
                        },
                    ]
                },
                "guard-dangerous-cmd": {
                    "PreToolUse": [
                        {
                            "matcher": "run_command",
                            "hooks": [
                                {
                                    "type": "command",
                                    "command": "python3 -B ./scripts/guard-dangerous-cmd.py --host antigravity",
                                    "timeout": 5,
                                }
                            ],
                        }
                    ]
                },
            },
        )
        return

    if host == "claude":
        write_json(
            target_dir / ".claude-plugin" / "plugin.json",
            {
                "name": "gzdc-sdlc-claude",
                "version": PLUGIN_VERSION,
                "description": desc,
                "author": {"name": "jackyaiwu"},
                "repository": REPO_URL,
                "license": "MIT",
            },
        )
        write_json(
            target_dir / "hooks" / "hooks.json",
            {
                "hooks": {
                    "SessionStart": [
                        {
                            "matcher": "startup|resume|clear|compact",
                            "hooks": [
                                {
                                    "type": "command",
                                    "command": 'python3 -B "${CLAUDE_PLUGIN_ROOT}/scripts/session-context.py" --host claude',
                                    "timeout": 5,
                                }
                            ],
                        }
                    ],
                    "PreToolUse": [
                        {
                            "matcher": "Edit|MultiEdit|Write",
                            "hooks": [
                                {
                                    "type": "command",
                                    "command": 'python3 -B "${CLAUDE_PLUGIN_ROOT}/scripts/guard-sdlc-paths.py" --host claude --mode write',
                                    "timeout": 5,
                                }
                            ],
                        },
                        {
                            "matcher": "Read|Glob|Grep",
                            "hooks": [
                                {
                                    "type": "command",
                                    "command": 'python3 -B "${CLAUDE_PLUGIN_ROOT}/scripts/guard-sdlc-paths.py" --host claude --mode read',
                                    "timeout": 5,
                                }
                            ],
                        },
                        {
                            "matcher": "Bash",
                            "hooks": [
                                {
                                    "type": "command",
                                    "command": 'python3 -B "${CLAUDE_PLUGIN_ROOT}/scripts/guard-dangerous-cmd.py" --host claude',
                                    "timeout": 5,
                                }
                            ],
                        },
                    ],
                }
            },
        )
        return

    if host == "codex":
        write_json(
            target_dir / ".codex-plugin" / "plugin.json",
            {
                "name": "gzdc-sdlc-codex",
                "version": PLUGIN_VERSION,
                "description": desc,
                "author": {
                    "name": "jackyaiwu",
                    "url": "https://github.com/jackyaiwu",
                },
                "homepage": REPO_URL,
                "repository": REPO_URL,
                "license": "MIT",
                "keywords": [
                    "sdlc",
                    "scrum",
                    "monorepo",
                    "prototype",
                    "database",
                    "deployment",
                    "gatekeeper",
                    "outline",
                ],
                "skills": "./skills/",
                "hooks": "./hooks.json",
                "interface": {
                    "displayName": "GZDC SDLC",
                    "shortDescription": "Ultra-lean 3-domain SDLC workflow & safety hooks",
                    "longDescription": desc,
                    "developerName": "jackyaiwu",
                    "category": "Developer Tools",
                    "capabilities": ["Interactive", "Read", "Write"],
                    "websiteURL": REPO_URL,
                    "privacyPolicyURL": f"{REPO_URL}/blob/main/LICENSE",
                    "termsOfServiceURL": f"{REPO_URL}/blob/main/LICENSE",
                    "defaultPrompt": [
                        "按 gzdc-sdlc 极简规范初始化或接入当前项目的 _sdlc 目录",
                        "检查当前任务的 _sdlc 产出物（scrum / design / deploy）是否已落实",
                        "当前版本已正式上线，请执行发版收口归档",
                    ],
                    "brandColor": "#0F766E",
                    "composerIcon": "./assets/logo.svg",
                    "logo": "./assets/logo.svg",
                    "screenshots": [],
                },
            },
        )
        write_json(
            target_dir / "hooks.json",
            {
                "hooks": {
                    "SessionStart": [
                        {
                            "matcher": "startup|resume",
                            "hooks": [
                                {
                                    "type": "command",
                                    "command": 'python3 -B "./scripts/session-context.py" --host codex',
                                    "timeout": 5,
                                }
                            ],
                        }
                    ],
                    "PreToolUse": [
                        {
                            "matcher": "apply_patch|Edit|Write",
                            "hooks": [
                                {
                                    "type": "command",
                                    "command": 'python3 -B "./scripts/guard-sdlc-paths.py" --host codex --mode write',
                                    "timeout": 5,
                                }
                            ],
                        },
                        {
                            "matcher": "Read|Glob|Grep",
                            "hooks": [
                                {
                                    "type": "command",
                                    "command": 'python3 -B "./scripts/guard-sdlc-paths.py" --host codex --mode read',
                                    "timeout": 5,
                                }
                            ],
                        },
                        {
                            "matcher": "Bash",
                            "hooks": [
                                {
                                    "type": "command",
                                    "command": 'python3 -B "./scripts/guard-dangerous-cmd.py" --host codex',
                                    "timeout": 5,
                                }
                            ],
                        },
                    ],
                }
            },
        )
        write_codex_installer(target_dir / "install.py")
        return


def write_codex_installer(path: Path) -> None:
    script = '''#!/usr/bin/env python3
"""Zero-dependency installer/uninstaller for gzdc-sdlc-codex (OpenAI Codex CLI & Desktop).

Installs (via symlinks, falling back to copy on Windows) into ~/.codex or <project>/.codex:
  - skills/gzdc-sdlc-*
  - agents/gzdc-*.toml
  - merges lifecycle hooks with resolved absolute script paths into hooks.json
"""

from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
import shutil

PLUGIN_ROOT = Path(__file__).resolve().parent
SCRIPTS_DIR = PLUGIN_ROOT / "scripts"
MARKER_SUBSTR = "gzdc-sdlc-codex"


def link_or_copy(src: Path, dst: Path) -> None:
    if dst.is_symlink() or dst.exists():
        if dst.is_dir() and not dst.is_symlink():
            shutil.rmtree(dst)
        else:
            dst.unlink()
    dst.parent.mkdir(parents=True, exist_ok=True)
    try:
        os.symlink(src, dst, target_is_directory=src.is_dir())
    except OSError:
        if src.is_dir():
            shutil.copytree(src, dst)
        else:
            shutil.copy2(src, dst)


def remove_path(dst: Path) -> None:
    if dst.is_symlink() or dst.is_file():
        dst.unlink()
    elif dst.is_dir():
        shutil.rmtree(dst)


def strip_our_hooks(hooks_data: dict) -> dict:
    cleaned: dict = {}
    for event_name, groups in hooks_data.items():
        if not isinstance(groups, list):
            cleaned[event_name] = groups
            continue
        kept_groups = []
        for grp in groups:
            if not isinstance(grp, dict):
                kept_groups.append(grp)
                continue
            inner = grp.get("hooks")
            if isinstance(inner, list):
                kept_inner = [
                    h
                    for h in inner
                    if not (
                        isinstance(h, dict)
                        and (
                            MARKER_SUBSTR in str(h.get("command", ""))
                            or str(SCRIPTS_DIR) in str(h.get("command", ""))
                        )
                    )
                ]
                if kept_inner:
                    new_grp = dict(grp)
                    new_grp["hooks"] = kept_inner
                    kept_groups.append(new_grp)
            else:
                kept_groups.append(grp)
        if kept_groups:
            cleaned[event_name] = kept_groups
    return cleaned


def merge_hooks(codex_dir: Path, uninstall: bool) -> Path:
    hooks_file = codex_dir / "hooks.json"
    existing: dict = {}
    if hooks_file.is_file():
        try:
            loaded = json.loads(hooks_file.read_text(encoding="utf-8"))
            if isinstance(loaded, dict):
                existing = loaded
        except Exception:
            existing = {}

    cleaned = strip_our_hooks(existing)
    if uninstall:
        hooks_file.parent.mkdir(parents=True, exist_ok=True)
        hooks_file.write_text(json.dumps(cleaned, ensure_ascii=False, indent=2) + "\\n", encoding="utf-8")
        return hooks_file

    tpl_raw = (PLUGIN_ROOT / "hooks.json").read_text(encoding="utf-8")
    rendered = json.loads(
        tpl_raw.replace("./scripts/", str(SCRIPTS_DIR).replace("\\\\", "/") + "/")
    )
    events_map = rendered.get("hooks", rendered) if isinstance(rendered, dict) else {}
    for event_name, groups in events_map.items():
        cleaned.setdefault(event_name, []).extend(groups)

    hooks_file.parent.mkdir(parents=True, exist_ok=True)
    hooks_file.write_text(json.dumps(cleaned, ensure_ascii=False, indent=2) + "\\n", encoding="utf-8")
    return hooks_file


def main() -> None:
    parser = argparse.ArgumentParser(description="Install or uninstall gzdc-sdlc-codex into Codex.")
    scope = parser.add_mutually_exclusive_group()
    scope.add_argument("--global", dest="is_global", action="store_true", help="Install into ~/.codex (default)")
    scope.add_argument("--project", type=Path, help="Install into <project>/.codex")
    parser.add_argument("--uninstall", action="store_true", help="Remove gzdc-sdlc-codex skills, agents, and hooks")
    args = parser.parse_args()

    codex_dir = (args.project.resolve() / ".codex") if args.project else (Path.home() / ".codex")

    skill_dirs = sorted(p for p in (PLUGIN_ROOT / "skills").iterdir() if p.is_dir())
    agent_files = sorted((PLUGIN_ROOT / "agents").glob("*.toml"))

    if args.uninstall:
        for sdir in skill_dirs:
            remove_path(codex_dir / "skills" / sdir.name)
        for afile in agent_files:
            remove_path(codex_dir / "agents" / afile.name)
        hooks_file = merge_hooks(codex_dir, uninstall=True)
        print(f"[gzdc-sdlc-codex] Uninstalled skills, agents, and hooks from {codex_dir} ({hooks_file}).")
        return

    for sdir in skill_dirs:
        link_or_copy(sdir, codex_dir / "skills" / sdir.name)
    for afile in agent_files:
        link_or_copy(afile, codex_dir / "agents" / afile.name)
    hooks_file = merge_hooks(codex_dir, uninstall=False)

    print(f"[gzdc-sdlc-codex] Installed into {codex_dir}:")
    print(f"  - {len(skill_dirs)} skills  -> {codex_dir / 'skills'}")
    print(f"  - {len(agent_files)} agents  -> {codex_dir / 'agents'}")
    print(f"  - hooks     -> {hooks_file}")
    print("Tip: Run `/hooks` once inside Codex CLI to review and trust the newly registered local hooks.")


if __name__ == "__main__":
    main()
'''
    path.write_text(script, encoding="utf-8")
    path.chmod(0o755)


def build_host_readme(target_dir: Path, host: str) -> None:
    cfg = HOST_CONFIGS[host]
    common_tree = """```text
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
```"""

    if host == "antigravity":
        install_section = """## 前置要求

- **Google Antigravity**（`agy` CLI 或 Antigravity App / IDE）
- **Python 3.9+**（Hook 脚本仅依赖 Python 标准库，零第三方包依赖）

## 一键安装（无需手工保留源码）

### 从 GitHub 安装

```bash
agy plugin install https://github.com/jackyaiwu/jw-ai-plugins/tree/main/gzdc-sdlc-antigravity
```

### 从 Gitee 国内镜像安装

> 注：`agy plugin install <URL>` 目前官方 CLI 仅支持 `github.com` 域名，从 Gitee 安装请执行以下一条命令（`agy` 会将插件完整安装至全局配置目录，自动清理临时目录不影响使用）：

```bash
git clone --depth 1 https://gitee.com/jackyaiwu/jw-ai-plugins.git /tmp/jw-ai-plugins && agy plugin install /tmp/jw-ai-plugins/gzdc-sdlc-antigravity && rm -rf /tmp/jw-ai-plugins
```

### 日常管理命令

```bash
agy plugin list                             # 查看已安装状态
agy plugin disable gzdc-sdlc-antigravity    # 临时停用
agy plugin enable gzdc-sdlc-antigravity     # 重新启用
agy plugin uninstall gzdc-sdlc-antigravity  # 卸载插件
```"""
    elif host == "claude":
        install_section = """## 前置要求

- **Claude Code**
- **Python 3.9+**（Hook 脚本仅依赖 Python 标准库，零第三方包依赖）

## 一键安装（无需 `git clone`）

### 从 GitHub 安装

```bash
claude plugin marketplace add jackyaiwu/jw-ai-plugins && claude plugin install gzdc-sdlc-claude@jw-ai-plugins
```

### 从 Gitee 国内镜像安装

```bash
claude plugin marketplace add https://gitee.com/jackyaiwu/jw-ai-plugins.git && claude plugin install gzdc-sdlc-claude@jw-ai-plugins
```

*(若已在 Claude Code 交互会话中，也可直接输入 `/plugin marketplace add https://gitee.com/jackyaiwu/jw-ai-plugins.git` 与 `/plugin install gzdc-sdlc-claude@jw-ai-plugins`。)*

### 日常管理命令

```bash
claude plugin list                          # 查看已安装插件
claude plugin uninstall gzdc-sdlc-claude    # 卸载插件
```"""
    else:
        install_section = """## 前置要求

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
- **上线合流放行说明**：Codex `PreToolUse` 对受保护 `full/` 基线与高危命令默认执行严格 `deny` 拦截；正式上线执行 `gzdc-sdlc-archive` 合流 `full/` 时，可由用户在终端以 `GZDC_SDLC_ALLOW_PROTECTED=1 codex` 启动会话（或通过 `/hooks` 临时放行）。"""

    cmd_prefix = (
        "/"
        if host == "antigravity"
        else ("/gzdc-sdlc-claude:" if host == "claude" else "$")
    )
    agent_audit_cmd = (
        "@gzdc-deliverable-auditor"
        if host in ("antigravity", "claude")
        else "委派 subagent `gzdc-deliverable-auditor`"
    )
    agent_gate_cmd = (
        "@gzdc-release-gatekeeper"
        if host in ("antigravity", "claude")
        else "委派 subagent `gzdc-release-gatekeeper`"
    )

    readme = f"""# GZDC SDLC — {cfg["HOST_DISPLAY_NAME"]} 版 (`{cfg["PLUGIN_ID"]}` v{PLUGIN_VERSION})

面向 **{cfg["HOST_DISPLAY_NAME"]}** 的极简研发全生命周期治理（SDLC）插件，为 AI 辅助开发统一 **产品原型、迭代管理、部署管理** 三大标准。

---

## 一、这个插件主要做什么？

- **统一迭代管理标准（Task-First）**：改码前先在 `sprint{{x.y.z}}`（支持本地 Markdown 或 Outline MCP 云端双后端）落盘任务并敲定无歧义的「实施详情」，支持整 Sprint 连续自治编码、途中零追问。
- **统一产品原型标准（纯 HTML 离线直开）**：改界面或复杂业务流前，先产出 100% 兼容 `file://` 本地双击直开的 `index.html` 交互原型与双向内链 `flow-*.html` 流程图，确认后再写业务代码。
- **统一部署管理标准（DB + Infra 双轨基线）**：数据库脚本与容器/K8s 部署配置按环境规范管理 `full/`（生产基线）与 `delta/{{x.y.z}}/`（版本增量），上线后一键合流归档。
- **内置硬门禁且普通项目零干扰**：无 `_sdlc/` 目录的普通项目自动静默待命；已启用项目自动拦截冻结子项目读写、`full/` 基线误改、`_ref.md` 双写及 `rm -rf` / `DROP` / `TRUNCATE` / `git push --force` 等高危命令。

---

## 二、具体会在项目中发生什么？（`_sdlc/` 目录结构）

启用插件后（支持全新项目初始化，或存量老项目选择物理迁移 `migrate` / 原位引用 `_ref.md`），项目根目录仅维护以下极简三域结构：

{common_tree}

> 完整的四层组件参考（7 条铁律 · 7 个 Skills · 3 个 Subagents · 4 个 Hook 脚本）与端到端实战指南请见 **[`_doc/README.md`](./_doc/README.md)**。

---

## 三、具体怎样用？（支持「使用命令」与「AI 聊天」两种方式）

| 研发阶段 | 使用命令（显式调用） | AI 聊天（自然语言对话示例） | AI 会自动执行什么？ |
| :--- | :--- | :--- | :--- |
| **1. 初始化 / 老项目接入** | `{cmd_prefix}gzdc-sdlc-init` | `按 gzdc-sdlc 规范初始化或接入当前项目的 _sdlc 目录` | 只读盘点仓库，向你确认短码、子项目、Scrum 后端及老项目迁移/原位引用模式后生成 `_sdlc/`。 |
| **2. 产品原型与流程图** | `{cmd_prefix}gzdc-sdlc-design` | `帮我先设计退款管理页的交互原型和审批流程图` | 生成 `file://` 本地双击直开的 `index.html` 与双向跳转 `flow-*.html`，确认后回填至任务。 |
| **3. 录入需求与单任务开发** | `{cmd_prefix}gzdc-sdlc-scrum` | `帮我添加并实现一个按手机号导出订单的功能` | 先在活跃 `sprint{{x.y.z}}` 登记任务并问清细节锁死「实施详情」，再完成编码与验证。 |
| **4. 整 Sprint 连续开发** | `{cmd_prefix}gzdc-sdlc-scrum 开始当前 sprint` | `开始把当前 sprint 里的所有待办任务开发完` | 全量预检补齐所有未决项后，按依赖一气呵成完成整 Sprint 代码并实时更新状态。 |
| **5. 数据库与部署变更** | `{cmd_prefix}gzdc-sdlc-db`<br/>`{cmd_prefix}gzdc-sdlc-infra` | `给订单表加退款状态字段，并更新本地 docker-compose` | 保护 `full/` 生产基线，在 `delta/{{x.y.z}}/` 与对应环境目录下规范维护增量脚本。 |
| **6. 本地 Scrum 迁至 Outline** | `{cfg["MIGRATE_SLASH_CMD"]}` | `把当前项目本地的 _sdlc/scrum 迁移到 Outline` | 配置 git-ignored MCP 凭证，将本地 Scrum 页面全量无损迁入 Outline 并切换为 `_ref.md`。 |
| **7. 提交前交付物自检** | `{agent_audit_cmd}` | `提交前帮我检查当前任务的 _sdlc 产出物是否已落实` | 只读核查双源版本、冻结端隔离、Sprint 同步、离线 HTML 原型与 `full/` 基线安全。 |
| **8. 发版把关与上线收口** | `{cmd_prefix}gzdc-sdlc-archive`（核验：`{agent_gate_cmd}`） | `当前版本已正式上线，请执行发版收口归档` | `delta/` 合流进 `full/`、迁出延期任务归档当前 Sprint、自动创建下一版本 `sprint{{next}}` 并终审。 |

---

## 四、怎样安装？

{install_section}
"""
    (target_dir / "README.md").write_text(readme, encoding="utf-8")


def build_marketplaces(root_dir: Path) -> None:
    claude_desc = COMMON_DESCRIPTION_TEMPLATE.format(
        migrate_cmd=HOST_CONFIGS["claude"]["MIGRATE_SLASH_CMD"]
    )
    write_json(
        root_dir / ".claude-plugin" / "marketplace.json",
        {
            "$schema": "https://json.schemastore.org/claude-code-marketplace.json",
            "name": "jw-ai-plugins",
            "version": PLUGIN_VERSION,
            "description": "Multi-subproject SDLC governance and safety gatekeeper plugins for Claude Code.",
            "owner": {
                "name": "jackyaiwu",
            },
            "plugins": [
                {
                    "name": "gzdc-sdlc-claude",
                    "version": PLUGIN_VERSION,
                    "description": claude_desc,
                    "source": "./gzdc-sdlc-claude",
                }
            ],
        },
    )

    write_json(
        root_dir / ".agents" / "plugins" / "marketplace.json",
        {
            "name": "jw-ai-plugins",
            "interface": {
                "displayName": "JW AI Plugins",
            },
            "plugins": [
                {
                    "name": "gzdc-sdlc-codex",
                    "source": {
                        "source": "local",
                        "path": "./gzdc-sdlc-codex",
                    },
                    "policy": {
                        "installation": "AVAILABLE",
                        "authentication": "ON_INSTALL",
                    },
                    "category": "Developer Tools",
                }
            ],
        },
    )


def generate_into(output_root: Path) -> None:
    for host, cfg in HOST_CONFIGS.items():
        target_dir = output_root / cfg["PLUGIN_ID"]
        if target_dir.exists():
            shutil.rmtree(target_dir)
        target_dir.mkdir(parents=True, exist_ok=True)

        # Copy and render shared trees
        for subdir in ("assets", "rules", "scripts", "skills", "_doc"):
            copy_and_render_tree(CORE_DIR / subdir, target_dir / subdir, host)

        # Compile host-specific subagents
        for agent_md in sorted((CORE_DIR / "agents").glob("*.md")):
            build_agent_file(target_dir, host, agent_md)

        # Write host manifests, hooks, installer, and README
        write_host_manifests_and_hooks(target_dir, host)
        build_host_readme(target_dir, host)

    build_marketplaces(output_root)


def dirs_match(dir_a: Path, dir_b: Path) -> list[str]:
    diffs: list[str] = []
    if not dir_a.exists() or not dir_b.exists():
        return [f"Missing directory: {dir_a} or {dir_b}"]

    cmp = filecmp.dircmp(dir_a, dir_b, ignore=["__pycache__", ".DS_Store"])
    for name in cmp.left_only:
        diffs.append(f"Extra in repo: {dir_a / name}")
    for name in cmp.right_only:
        diffs.append(f"Missing in repo: {dir_a / name}")
    for name in cmp.diff_files:
        diffs.append(f"Out of sync: {dir_a / name}")
    for sub in cmp.common_dirs:
        diffs.extend(dirs_match(dir_a / sub, dir_b / sub))
    return diffs


def check_targets() -> int:
    with tempfile.TemporaryDirectory() as tmp:
        tmp_root = Path(tmp)
        generate_into(tmp_root)
        all_diffs: list[str] = []
        for cfg in HOST_CONFIGS.values():
            pid = cfg["PLUGIN_ID"]
            all_diffs.extend(dirs_match(REPO_ROOT / pid, tmp_root / pid))
        all_diffs.extend(
            dirs_match(REPO_ROOT / ".claude-plugin", tmp_root / ".claude-plugin")
        )
        all_diffs.extend(
            dirs_match(REPO_ROOT / ".agents" / "plugins", tmp_root / ".agents" / "plugins")
        )
        if all_diffs:
            print("Target directories are out of sync with core/gzdc-sdlc/:", file=sys.stderr)
            for d in all_diffs:
                print(f"  - {d}", file=sys.stderr)
            print("Run `python3 scripts/build_targets.py` to regenerate.", file=sys.stderr)
            return 1
    print("OK: All target directories match core/gzdc-sdlc/.")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="Build multi-host gzdc-sdlc plugin targets.")
    parser.add_argument(
        "--check",
        action="store_true",
        help="Verify generated directories are up-to-date without modifying the workspace.",
    )
    args = parser.parse_args()

    if args.check:
        return check_targets()

    generate_into(REPO_ROOT)
    for host, cfg in HOST_CONFIGS.items():
        print(f"Generated [{host}] -> {cfg['PLUGIN_ID']}/")
    print("Generated [claude marketplace] -> .claude-plugin/marketplace.json")
    print("Generated [codex marketplace]  -> .agents/plugins/marketplace.json")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
