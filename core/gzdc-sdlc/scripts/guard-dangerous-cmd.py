#!/usr/bin/env python3
"""PreToolUse hook for shell command tools: Guard destructive CLI/SQL/Git ops and shell bypasses into full/ or frozenPaths."""

import json
import os
import re
import shlex
import sys

from _sdlc_utils import (
    emit_pre_tool_decision,
    extract_tool_invocation,
    find_all_sdlc_roots,
    get_base_dir,
    get_frozen_patterns,
    get_protected_full_patterns,
    load_manifest,
    matches_sdlc_pattern,
    resolve_host,
)

DANGEROUS_PATTERNS = [
    (
        r"(?:^|[;&|]\s*|\bsudo\s+)rm(?=(?:\s+[^\n;|&]*)?\s+(?:-[a-zA-Z]*[rf]|--(?:recursive|force)\b))",
        "高危文件递归/强制删除 (rm -rf)",
    ),
    (r"\bkubectl\s+delete\b", "Kubernetes 资源删除 (kubectl delete)"),
    (r"\bhelm\s+uninstall\b", "Helm Release 卸载 (helm uninstall)"),
    (r"\baz\s+[^\n;|&]*\b(delete|purge|remove)\b", "Azure 云资源删除/清除 (az delete/purge)"),
    (
        r"\b(aws|gcloud|terraform)\s+[^\n;|&]*\b(delete|destroy|terminate|purge|rm)\b",
        "云资源销毁/删除命令",
    ),
    (
        r"\bDROP\s+(TABLE|DATABASE|SCHEMA|INDEX|VIEW|MATERIALIZED\s+VIEW|FUNCTION|PROCEDURE|TRIGGER|TYPE)\b",
        "数据库高危 DROP 删除语句",
    ),
    (
        r"(?:\bTRUNCATE\s+TABLE\b|\bTRUNCATE\s+[a-zA-Z0-9_.\"]+\s*(?:;|CASCADE\b|RESTRICT\b|RESTART\s+IDENTITY\b|CONTINUE\s+IDENTITY\b))",
        "数据库高危 TRUNCATE 清表语句",
    ),
    (
        r"\bdocker\s+(rm|rmi|volume\s+rm|system\s+prune|container\s+prune|image\s+prune)\b",
        "Docker 容器/镜像/卷清理删除",
    ),
    (
        r"\bgit\s+(reset\s+--hard\b|clean\s+-[a-zA-Z]*f|push\s+[^\n;|&]*(?:--force(?:-with-lease)?|\s-f\b))",
        "Git 历史/工作区破坏性重写命令 (reset --hard / clean -f / push --force)",
    ),
]

SHELL_WRITE_VERBS_RE = re.compile(
    r"(?:>>?|>\||\|\s*tee\b|\b(?:cp|mv|rm|touch|truncate|dd)\b|\bsed\s+[^\n;|&]*-i\b|\bperl\s+[^\n;|&]*-i\b|open\s*\([^)]*['\"][wa+])"
)


def extract_candidate_tokens(cmd: str) -> list[str]:
    try:
        tokens = shlex.split(cmd, posix=True)
    except Exception:
        tokens = re.split(r"[\s'\"`|;&<>()]+", cmd)

    cleaned: list[str] = []
    for tok in tokens:
        t = tok.strip().lstrip(">").strip("'\"")
        if not t:
            continue
        if not t.startswith("-"):
            cleaned.append(t)
        if "=" in t:
            _, val = t.split("=", 1)
            val = val.strip("'\"")
            if val:
                cleaned.append(val)

    for m in re.finditer(r">>?\s*([^\s;|&'\"`]+)", cmd):
        cleaned.append(m.group(1))
    return cleaned


def check_workspace_path_bypasses(payload: dict, roots: list[str], cmd: str) -> list[str]:
    base_dir = get_base_dir(payload)
    tokens = extract_candidate_tokens(cmd)
    has_write_intent = bool(SHELL_WRITE_VERBS_RE.search(cmd))
    reasons: list[str] = []

    for root in roots:
        manifest = load_manifest(root)
        frozen_pats = get_frozen_patterns(manifest)
        full_pats = get_protected_full_patterns(manifest)
        root_norm = root.replace("\\", "/").rstrip("/") + "/"

        for tok in tokens:
            abs_tok = (
                os.path.abspath(tok)
                if os.path.isabs(tok)
                else (os.path.abspath(os.path.join(base_dir, tok)) if base_dir else "")
            )
            abs_posix = abs_tok.replace("\\", "/") if abs_tok else ""
            if abs_posix and abs_posix.startswith(root_norm):
                rel = abs_posix[len(root_norm) :]
            else:
                rel = tok.replace("\\", "/").lstrip("./")

            for fp in frozen_pats:
                if matches_sdlc_pattern(rel, fp):
                    reasons.append(f"Shell 命令触碰已冻结子项目 (`{fp}`)")
                    break

            if has_write_intent:
                for pat in full_pats:
                    if matches_sdlc_pattern(rel, pat):
                        reasons.append(f"Shell 命令尝试写入/修改生产全量基线 (`{rel}`)")
                        break

    return list(dict.fromkeys(reasons))


def main() -> None:
    try:
        payload = json.load(sys.stdin)
    except Exception:
        payload = {}

    host = resolve_host(sys.argv, payload if isinstance(payload, dict) else {})
    if not isinstance(payload, dict) or not payload:
        emit_pre_tool_decision(host, allow=True)
        return

    # Stay completely silent in workspaces without _sdlc/
    roots = find_all_sdlc_roots(payload)
    if not roots:
        emit_pre_tool_decision(host, allow=True)
        return

    _, args = extract_tool_invocation(payload)
    cmd = args.get("CommandLine") or args.get("command") or args.get("cmd") or ""

    if not isinstance(cmd, str) or not cmd.strip():
        emit_pre_tool_decision(host, allow=True)
        return

    matched_labels: list[str] = []
    for pattern, label in DANGEROUS_PATTERNS:
        if re.search(pattern, cmd, re.IGNORECASE):
            matched_labels.append(label)

    matched_labels.extend(check_workspace_path_bypasses(payload, roots, cmd))

    if matched_labels:
        summary = "、".join(dict.fromkeys(matched_labels))
        emit_pre_tool_decision(
            host,
            allow=False,
            reason=(
                f"[gzdc-sdlc] 检测到受保护路径操作或高危命令（{summary}）。"
                "按团队流程红线，执行前必须明确告知影响范围并获得用户显式批准。"
            ),
        )
    else:
        emit_pre_tool_decision(host, allow=True)


if __name__ == "__main__":
    main()
