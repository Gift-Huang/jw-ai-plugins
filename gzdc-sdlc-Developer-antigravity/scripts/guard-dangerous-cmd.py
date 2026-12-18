#!/usr/bin/env python3
"""PreToolUse hook for shell command tools: Guard destructive CLI/SQL/Git ops, role boundaries, and shell bypasses into full/ or frozenPaths."""

import json
import os
import re
import shlex
import sys

from _sdlc_utils import (
    check_role_write_restriction,
    emit_pre_tool_decision,
    extract_tool_invocation,
    find_all_sdlc_roots,
    get_base_dir,
    get_frozen_patterns,
    get_protected_full_patterns,
    has_active_archive_lock,
    load_manifest,
    matches_sdlc_pattern,
    resolve_host,
    resolve_role,
    strip_leading_dot_slash,
    walk_up_for_sdlc,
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

REDIRECT_TARGET_RE = re.compile(r"(?:^|[\s;|&])(?:\d?>>?|&>>?|>\|)\s*(?!&)([^\s;|&'\"`()]+)")
TEE_TARGET_RE = re.compile(r"\|\s*tee\s+(?:-[a-zA-Z]+\s+)*([^\s;|&'\"`()-][^\s;|&'\"`()]*)")
PRD_EXEC_RE = re.compile(
    r"\b(?:kubectl\s+apply|helm\s+(?:install|upgrade)|docker(?:\s+compose|-compose)\s+[^\n;|&]*\bup\b|(?:sh|bash|zsh)\s+)[^\n;|&]*_sdlc/deploy/infra/prd(?:/|\b)",
    re.IGNORECASE,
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

    for m in re.finditer(r">>?\s*(?!&)([^\s;|&'\"`]+)", cmd):
        cleaned.append(m.group(1))
    return cleaned


def extract_explicit_shell_write_targets(cmd: str) -> list[str]:
    """Extract explicit file destinations of shell writes (redirects, tee, sed/perl -i, cp/mv/touch) without flagging 2>&1."""
    targets: list[str] = []

    for m in REDIRECT_TARGET_RE.finditer(cmd):
        dest = m.group(1).strip("'\"")
        if dest and dest != "/dev/null":
            targets.append(dest)

    for m in TEE_TARGET_RE.finditer(cmd):
        dest = m.group(1).strip("'\"")
        if dest and dest != "/dev/null":
            targets.append(dest)

    for seg in re.split(r"[;|&]+", cmd):
        seg_str = seg.strip()
        if not seg_str:
            continue
        try:
            parts = shlex.split(seg_str, posix=True)
        except Exception:
            parts = seg_str.split()
        if not parts:
            continue

        # Strip leading env assignments or sudo
        idx = 0
        while idx < len(parts) and ("=" in parts[idx] or parts[idx] == "sudo"):
            idx += 1
        if idx >= len(parts):
            continue

        verb = os.path.basename(parts[idx])
        rest = [p for p in parts[idx + 1 :] if not p.startswith("-")]

        if verb in ("cp", "mv") and len(rest) >= 2:
            targets.append(rest[-1])
        elif verb in ("touch", "truncate") and rest:
            targets.extend(rest)
        elif verb in ("sed", "perl") and any(
            p == "-i" or p.startswith("-i") for p in parts[idx + 1 :]
        ):
            # Last positional token(s) after script expression are target file(s)
            if len(rest) >= 2:
                targets.extend(rest[1:])

    return targets


def resolve_sdlc_target(roots: list[str], base_dir: str, raw_path: str) -> tuple[str, bool, str]:
    """Resolve raw_path to (matched_sdlc_root, is_inside_an_sdlc_root, rel_posix).

    Also detects sibling worktrees (e.g. ../.WorkTree/<repo>/<TaskID>/...) via walk_up_for_sdlc
    so shell commands launched from the main repo cannot bypass frozenPaths, full/, or role gates inside worktrees.
    """
    if not raw_path or raw_path.startswith(("/dev/", "/tmp/", "/private/tmp/", "/var/folders/")):
        return "", False, ""

    abs_tok = (
        os.path.abspath(raw_path)
        if os.path.isabs(raw_path)
        else (os.path.abspath(os.path.join(base_dir, raw_path)) if base_dir else "")
    )
    abs_posix = abs_tok.replace("\\", "/") if abs_tok else ""

    if abs_posix:
        for r in roots:
            r_norm = r.replace("\\", "/").rstrip("/") + "/"
            if abs_posix.startswith(r_norm):
                return r, True, abs_posix[len(r_norm) :]

        wt_root = walk_up_for_sdlc(abs_tok)
        if wt_root:
            wt_norm = wt_root.replace("\\", "/").rstrip("/") + "/"
            if abs_posix.startswith(wt_norm):
                return wt_root, True, abs_posix[len(wt_norm) :]

    fallback_root = roots[0] if roots else ""
    clean_raw = strip_leading_dot_slash(raw_path)
    if clean_raw.startswith("../"):
        return "", False, ""
    return fallback_root, False, clean_raw


def check_workspace_path_bypasses(payload: dict, roots: list[str], cmd: str, role: str) -> tuple[list[str], list[str]]:
    """Return (hard_deny_reasons, confirmable_reasons)."""
    base_dir = get_base_dir(payload)
    tokens = extract_candidate_tokens(cmd)
    has_write_intent = bool(SHELL_WRITE_VERBS_RE.search(cmd))
    explicit_write_targets = extract_explicit_shell_write_targets(cmd) if role != "solo" else []
    hard_reasons: list[str] = []
    confirm_reasons: list[str] = []
    manifest_cache: dict[str, dict] = {}

    def get_cached_manifest(r: str) -> dict:
        if r not in manifest_cache:
            manifest_cache[r] = load_manifest(r)
        return manifest_cache[r]

    if role in ("developer", "qa-ops") and PRD_EXEC_RE.search(cmd):
        hard_reasons.append(
            f"角色 `{role}` 尝试直接执行生产环境（`_sdlc/deploy/infra/prd`）部署命令（生产发布须经人类 PO 批准）"
        )

    for tok in tokens:
        matched_root, _, rel = resolve_sdlc_target(roots, base_dir, tok)
        if not matched_root or not rel:
            continue

        manifest = get_cached_manifest(matched_root)
        frozen_pats = get_frozen_patterns(manifest)
        full_pats = get_protected_full_patterns(manifest)

        for fp in frozen_pats:
            if matches_sdlc_pattern(rel, fp):
                msg = f"Shell 命令触碰已冻结子项目 (`{fp}`)"
                if role in ("developer", "qa-ops"):
                    hard_reasons.append(msg)
                else:
                    confirm_reasons.append(msg)
                break

        if has_write_intent:
            for pat in full_pats:
                if matches_sdlc_pattern(rel, pat):
                    if role in ("developer", "qa-ops"):
                        hard_reasons.append(f"角色 `{role}` 严禁通过 Shell 写入/修改生产全量基线 (`{rel}`)")
                    elif not has_active_archive_lock(matched_root, manifest):
                        confirm_reasons.append(f"Shell 命令尝试写入/修改生产全量基线 (`{rel}`)")
                    break

    for wtarget in explicit_write_targets:
        matched_root, is_inside, rel_w = resolve_sdlc_target(roots, base_dir, wtarget)
        if not is_inside or not matched_root or not rel_w:
            continue
        role_err = check_role_write_restriction(role, rel_w)
        if role_err:
            hard_reasons.append(f"Shell 写入触犯角色边界（目标 `{rel_w}`：{role_err}）")

    return list(dict.fromkeys(hard_reasons)), list(dict.fromkeys(confirm_reasons))


def main() -> None:
    try:
        payload = json.load(sys.stdin)
    except Exception:
        payload = {}

    host = resolve_host(sys.argv, payload if isinstance(payload, dict) else {})
    role = resolve_role(sys.argv)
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

    confirmable_labels: list[str] = []
    for pattern, label in DANGEROUS_PATTERNS:
        if re.search(pattern, cmd, re.IGNORECASE):
            confirmable_labels.append(label)

    hard_labels, extra_confirm_labels = check_workspace_path_bypasses(payload, roots, cmd, role)
    confirmable_labels.extend(extra_confirm_labels)

    if hard_labels:
        summary = "、".join(dict.fromkeys(hard_labels + confirmable_labels))
        emit_pre_tool_decision(
            host,
            allow=False,
            reason=f"[gzdc-sdlc] 检测到角色边界越权或禁区写入（{summary}），已被硬门禁拦截。",
            hard_deny=True,
        )
    elif confirmable_labels:
        summary = "、".join(dict.fromkeys(confirmable_labels))
        emit_pre_tool_decision(
            host,
            allow=False,
            reason=(
                f"[gzdc-sdlc] 检测到受保护路径操作或高危命令（{summary}）。"
                "按团队流程红线，执行前必须明确告知影响范围并获得用户显式批准。"
            ),
            hard_deny=False,
        )
    else:
        emit_pre_tool_decision(host, allow=True)


if __name__ == "__main__":
    main()
