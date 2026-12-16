#!/usr/bin/env python3
"""Shared workspace discovery, manifest loading, glob matching, and multi-host Hook I/O helpers."""

from functools import lru_cache
import json
import os
import re
import sys
from typing import Optional

SUPPORTED_HOSTS = ("antigravity", "claude", "codex")


def resolve_host(argv: list[str], payload: dict) -> str:
    """Determine target agent host from CLI '--host <name>' flag or stdin payload shape."""
    if "--host" in argv:
        idx = argv.index("--host")
        if idx + 1 < len(argv):
            candidate = argv[idx + 1].strip().lower()
            if candidate in SUPPORTED_HOSTS:
                return candidate

    if isinstance(payload, dict):
        if "toolCall" in payload:
            return "antigravity"
        if "tool_name" in payload or "hook_event_name" in payload:
            return "claude"
    return "antigravity"


def extract_tool_invocation(payload: dict) -> tuple[str, dict]:
    """Normalize tool name and input arguments across Antigravity, Claude Code, and Codex."""
    if not isinstance(payload, dict):
        return "", {}

    tool_call = payload.get("toolCall")
    if isinstance(tool_call, dict):
        name = str(tool_call.get("name") or "")
        args = tool_call.get("args")
        return name, args if isinstance(args, dict) else {}

    name = str(payload.get("tool_name") or "")
    tool_input = payload.get("tool_input")
    return name, tool_input if isinstance(tool_input, dict) else {}


def emit_pre_tool_decision(host: str, allow: bool, reason: str = "") -> None:
    """Emit PreToolUse permission response matching the target host's wire protocol."""
    if not allow and host == "codex" and os.environ.get("GZDC_SDLC_ALLOW_PROTECTED") == "1":
        allow = True

    if host == "claude":
        if allow:
            out = {
                "hookSpecificOutput": {
                    "hookEventName": "PreToolUse",
                    "permissionDecision": "allow",
                }
            }
        else:
            out = {
                "hookSpecificOutput": {
                    "hookEventName": "PreToolUse",
                    "permissionDecision": "ask",
                    "permissionDecisionReason": reason,
                }
            }
        print(json.dumps(out, ensure_ascii=False))
        return

    if host == "codex":
        if allow:
            print(json.dumps({}))
        else:
            codex_reason = (
                f"{reason}"
                "（Codex 下如需执行已获用户明确批准的上线合流或受保护操作，"
                "请由用户在终端以环境变量 GZDC_SDLC_ALLOW_PROTECTED=1 启动 Codex 会话或通过 /hooks 临时放行。）"
            )
            out = {
                "hookSpecificOutput": {
                    "hookEventName": "PreToolUse",
                    "permissionDecision": "deny",
                    "permissionDecisionReason": codex_reason,
                }
            }
            print(json.dumps(out, ensure_ascii=False))
        return

    # Default: Antigravity
    if allow:
        print(json.dumps({"decision": "allow"}))
    else:
        print(json.dumps({"decision": "force_ask", "reason": reason}, ensure_ascii=False))


def emit_session_context(host: str, message: str) -> None:
    """Emit SessionStart context injection matching the target host's wire protocol."""
    if host in ("claude", "codex"):
        out = {
            "hookSpecificOutput": {
                "hookEventName": "SessionStart",
                "additionalContext": message,
            }
        }
        print(json.dumps(out, ensure_ascii=False))
        return

    out = {
        "injectSteps": [
            {
                "systemMessage": {
                    "systemMessage": message,
                }
            }
        ]
    }
    print(json.dumps(out, ensure_ascii=False))


def walk_up_for_sdlc(start_path: str) -> str:
    """Walk up from a file or directory path (even if not yet created) to find the nearest ancestor containing _sdlc/."""
    if not start_path:
        return ""
    cur = os.path.abspath(start_path)
    while cur:
        if os.path.isdir(os.path.join(cur, "_sdlc")):
            return cur
        parent = os.path.dirname(cur)
        if parent == cur:
            break
        cur = parent
    return ""


def get_base_dir(payload: dict) -> str:
    """Return the best working directory from hook payload (cwd first, then first valid workspacePath)."""
    cwd = payload.get("cwd") or ""
    if isinstance(cwd, str) and os.path.isdir(cwd):
        return os.path.abspath(cwd)
    ws_paths = payload.get("workspacePaths") or []
    if isinstance(ws_paths, list):
        for p in ws_paths:
            if isinstance(p, str) and os.path.isdir(p):
                return os.path.abspath(p)
    return ""


def find_all_sdlc_roots(payload: dict) -> list[str]:
    """Return all unique project roots containing _sdlc/ across workspacePaths and cwd."""
    candidates: list[str] = []
    ws_paths = payload.get("workspacePaths") or []
    if isinstance(ws_paths, list):
        candidates.extend(p.strip() for p in ws_paths if isinstance(p, str) and p.strip())
    cwd = payload.get("cwd") or ""
    if isinstance(cwd, str) and cwd.strip():
        candidates.append(cwd.strip())

    roots: list[str] = []
    for cand in candidates:
        found = walk_up_for_sdlc(cand)
        if found and found not in roots:
            roots.append(found)
    return roots


def resolve_target_root_and_rel(payload: dict, target_path: str) -> tuple[str, str, str]:
    """Resolve target_path into (sdlc_root, rel_posix, abs_target)."""
    base_dir = get_base_dir(payload)
    if os.path.isabs(target_path):
        abs_target = os.path.abspath(target_path)
    elif base_dir:
        abs_target = os.path.abspath(os.path.join(base_dir, target_path))
    else:
        abs_target = os.path.abspath(target_path)

    root = walk_up_for_sdlc(abs_target)
    if root:
        rel_posix = os.path.relpath(abs_target, root).replace("\\", "/")
    else:
        rel_posix = target_path.replace("\\", "/").lstrip("./")

    return root, rel_posix, abs_target


def load_manifest(root: str) -> dict:
    if not root:
        return {}
    manifest_path = os.path.join(root, "_sdlc", "manifest.json")
    if not os.path.isfile(manifest_path):
        return {}
    try:
        with open(manifest_path, "r", encoding="utf-8") as f:
            data = json.load(f)
            return data if isinstance(data, dict) else {}
    except Exception:
        return {}


def get_frozen_patterns(manifest: dict) -> list[str]:
    raw = manifest.get("frozenPaths") or []
    if not isinstance(raw, list):
        return []
    return list(dict.fromkeys(p.strip() for p in raw if isinstance(p, str) and p.strip()))


def get_protected_full_patterns(manifest: dict) -> list[str]:
    patterns = ["_sdlc/deploy/**/full/"]
    extra = manifest.get("protectedFullPaths") or []
    if isinstance(extra, list):
        patterns.extend(p.strip() for p in extra if isinstance(p, str) and p.strip())
    return list(dict.fromkeys(patterns))


@lru_cache(maxsize=128)
def glob_to_regex(pattern: str) -> Optional[re.Pattern]:
    """Convert POSIX path glob (supporting **/, /**/, *, ?) into a regex matching the dir or anything inside it."""
    pat = pattern.strip().replace("\\", "/").lstrip("./").rstrip("/")
    if not pat:
        return None

    i = 0
    n = len(pat)
    out: list[str] = ["^"]
    while i < n:
        if pat.startswith("/**/", i):
            out.append(r"(?:/|/.+/)")
            i += 4
        elif i == 0 and pat.startswith("**/", i):
            out.append(r"(?:.+/)?")
            i += 3
        elif pat.startswith("/**", i) and i + 3 == n:
            out.append(r"(?:/.*)?")
            i += 3
        elif pat[i] == "*":
            out.append(r"[^/]*")
            i += 1
        elif pat[i] == "?":
            out.append(r"[^/]")
            i += 1
        else:
            out.append(re.escape(pat[i]))
            i += 1
    out.append(r"(?:/.*)?$")
    return re.compile("".join(out))


def matches_sdlc_pattern(rel_posix: str, pattern: str) -> bool:
    clean_rel = rel_posix.strip().replace("\\", "/").lstrip("./").rstrip("/")
    if not clean_rel or clean_rel == ".":
        return False
    rx = glob_to_regex(pattern)
    return bool(rx and rx.match(clean_rel))
