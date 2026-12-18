#!/usr/bin/env python3
"""PreToolUse hook for shell command tools: Guard destructive CLI/SQL/Git ops, prd deploy confirmation, role boundaries, and shell bypasses into full/ or frozenPaths."""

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

SAFE_EPHEMERAL_DIRS = frozenset(
    {
        "dist",
        "build",
        "out",
        "target",
        "coverage",
        ".nyc_output",
        ".next",
        ".nuxt",
        ".output",
        ".svelte-kit",
        ".astro",
        ".turbo",
        ".vite",
        ".parcel-cache",
        ".cache",
        ".eslintcache",
        "node_modules",
        "__pycache__",
        ".pytest_cache",
        ".mypy_cache",
        ".ruff_cache",
        ".tox",
        ".nox",
        "htmlcov",
        "test-results",
        "playwright-report",
        ".qa",
        "tmp",
        ".tmp",
        "temp",
        ".temp",
        "logs",
    }
)

SAFE_SYS_TMP_PREFIXES = ("/tmp/", "/private/tmp/", "/var/tmp/", "/var/folders/")

DANGEROUS_PATTERNS = [
    (r"\bhelm\s+uninstall\b", "Helm Release 卸载 (helm uninstall)"),
    (r"\baz\s+[^\n;|&]*\b(delete|purge|remove)\b", "Azure 云资源删除/清除 (az delete/purge)"),
    (
        r"\b(aws|gcloud|terraform)\s+[^\n;|&]*\b(delete|destroy|terminate|purge|rm)\b",
        "云资源销毁/删除命令",
    ),
    (
        r"\bDROP\s+(?:TABLE|DATABASE|SCHEMA)\b",
        "数据库高危 DROP 删库/删表语句",
    ),
    (
        r"\bDROP\s+(?:INDEX|VIEW|MATERIALIZED\s+VIEW|FUNCTION|PROCEDURE|TRIGGER|TYPE)\b(?!\s+IF\s+EXISTS\b)",
        "数据库非幂等 DROP 对象删除语句（缺少 IF EXISTS）",
    ),
    (
        r"(?:\bTRUNCATE\s+TABLE\b|\bTRUNCATE\s+[a-zA-Z0-9_.\"]+\s*(?:;|CASCADE\b|RESTRICT\b|RESTART\s+IDENTITY\b|CONTINUE\s+IDENTITY\b))",
        "数据库高危 TRUNCATE 清表语句",
    ),
    (
        r"(?:\bdocker\s+(?:volume\s+(?:rm|prune)|system\s+prune)\b|\bdocker(?:\s+compose|-compose)\b[^\n;|&]*\bdown\b[^\n;|&]*(?:\s-[a-zA-Z]*v\b|\s--volumes\b))",
        "Docker 数据卷删除或全局清理 (docker volume rm/prune / system prune / compose down -v)",
    ),
]

MSG_FLAG_SINGLE_QUOTE_RE = re.compile(r"((?:^|\s)(?:-m\s*|--message(?:=|\s+)))'[^']*'")
MSG_FLAG_SAFE_DOUBLE_QUOTE_RE = re.compile(
    r'((?:^|\s)(?:-m\s*|--message(?:=|\s+)))"(?:[^"\\$`]|\\[^$`])*"'
)
ECHO_SINGLE_QUOTE_RE = re.compile(r"'[^']*'")
ECHO_SAFE_DOUBLE_QUOTE_RE = re.compile(r'"(?:[^"\\$`]|\\[^$`])*"')

RM_PRECHECK_RE = re.compile(r"(?:^|[;&|(\n`]\s*|\bsudo\s+)rm\b")
KUBECTL_DELETE_RE = re.compile(r"\bkubectl\s+delete\b", re.IGNORECASE)
KUBECTL_SAFE_TEST_POD_DELETE_RE = re.compile(
    r"^\s*(?:sudo\s+)?kubectl\s+delete\s+pods?\b(?=[^\n;|&]*(?:^|\s)(?:-n\s*|--namespace(?:=|\s+))(?:dev|test|testing|uat|local|qa|staging)\b)(?![^\n;|&]*(?:\s-f\b|\s--filename\b|\s-A\b|\s--all-namespaces\b|\s--all\b))",
    re.IGNORECASE,
)

SHELL_SEGMENT_SPLIT_RE = re.compile(r"(?:&&|\|\||[;|\n]|\$\(|`)")

SHELL_WRITE_VERBS_RE = re.compile(
    r"(?:>>?|>\||\|\s*tee\b|\b(?:cp|mv|rm|unlink|mkdir|rmdir|touch|truncate|dd)\b|\bsed\s+[^\n;|&]*-i\b|\bperl\s+[^\n;|&]*-i\b|open\s*\([^)]*['\"][wa+])"
)

REDIRECT_TARGET_RE = re.compile(r"(?:^|[\s;|&])(?:\d?>>?|&>>?|>\|)\s*(?!&)([^\s;|&'\"`()]+)")
TEE_TARGET_RE = re.compile(r"\|\s*tee\s+(?:-[a-zA-Z]+\s+)*([^\s;|&'\"`()-][^\s;|&'\"`()]*)")
PRD_EXEC_RE = re.compile(
    r"(?:"
    r"\b(?:kubectl\s+(?:apply|replace|patch|rollout)|helm\s+(?:install|upgrade)|(?:sh|bash|zsh)\s+)[^\n;|&]*_sdlc/deploy/infra/prd(?:/|\b)"
    r"|\bdocker(?:\s+compose|-compose)\b(?=[^\n;|&]*\bup\b)[^\n;|&]*_sdlc/deploy/infra/prd(?:/|\b)"
    r"|(?:^|[;&|]\s*)(?:\./)?_sdlc/deploy/infra/prd/\S+"
    r")",
    re.IGNORECASE,
)


def sanitize_cmd_for_pattern_scan(cmd: str) -> str:
    """Strip non-executable literal message strings (-m '...', standalone echo '...') to prevent keyword false positives."""
    out = MSG_FLAG_SINGLE_QUOTE_RE.sub(r"\1''", cmd)
    out = MSG_FLAG_SAFE_DOUBLE_QUOTE_RE.sub(r'\1""', out)

    # Only sanitize echo/printf segments that are NOT piped into another command (so `echo 'DROP TABLE x' | psql` is still caught)
    rebuilt: list[str] = []
    parts = re.split(r"(;|&&|\|\||\n)", out)
    for part in parts:
        if part in (";", "&&", "||", "\n") or "|" in part:
            rebuilt.append(part)
            continue
        stripped = part.lstrip()
        if re.match(r"^(?:echo|printf)\b", stripped):
            cleaned_seg = ECHO_SINGLE_QUOTE_RE.sub("''", part)
            cleaned_seg = ECHO_SAFE_DOUBLE_QUOTE_RE.sub('""', cleaned_seg)
            rebuilt.append(cleaned_seg)
        else:
            rebuilt.append(part)
    return "".join(rebuilt)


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
    """Extract explicit file destinations of shell writes/deletes without flagging 2>&1."""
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

        if verb == "cp" and len(rest) >= 2:
            targets.append(rest[-1])
        elif verb == "mv" and len(rest) >= 2:
            targets.extend(rest)
        elif verb in ("touch", "truncate", "rm", "unlink", "mkdir", "rmdir") and rest:
            targets.extend(rest)
        elif verb in ("sed", "perl") and any(
            p == "-i" or p.startswith("-i") for p in parts[idx + 1 :]
        ):
            if len(rest) >= 2:
                targets.extend(rest[1:])

    return targets


def resolve_sdlc_target(roots: list[str], base_dir: str, raw_path: str) -> tuple[str, bool, str]:
    """Resolve raw_path to (matched_sdlc_root, is_inside_an_sdlc_root, rel_posix).

    Also detects sibling worktrees (e.g. ../.WorkTree/<repo>/<TaskID>/...) via walk_up_for_sdlc
    so shell commands launched from the main repo cannot bypass frozenPaths, full/, or role gates inside worktrees.
    """
    if not raw_path or raw_path.startswith("/dev/"):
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

    if raw_path.startswith(SAFE_SYS_TMP_PREFIXES):
        return "", False, ""

    fallback_root = roots[0] if roots else ""
    clean_raw = strip_leading_dot_slash(raw_path)
    if clean_raw.startswith("../"):
        return "", False, ""
    return fallback_root, False, clean_raw


def is_task_worktree_dir(abs_posix: str) -> bool:
    """Return True if abs_posix points to an isolated task worktree `<parent>/.WorkTree/<repo>/<task>[/...]`."""
    if "/.WorkTree/" not in abs_posix:
        return False
    after_wt = abs_posix.split("/.WorkTree/", 1)[1].strip("/")
    wt_parts = [p for p in after_wt.split("/") if p]
    if len(wt_parts) < 2:
        return False
    return not any(any(ch in p for ch in "*?[") for p in wt_parts[:2])


def check_dangerous_rm(sanitized_cmd: str, roots: list[str], base_dir: str) -> bool:
    """Allow safe single-file `rm -f`, `/tmp/...`, `.WorkTree/<repo>/<task>`, and ephemeral build/cache dirs; gate dangerous `rm -rf`."""
    if not RM_PRECHECK_RE.search(sanitized_cmd):
        return False

    for raw_seg in SHELL_SEGMENT_SPLIT_RE.split(sanitized_cmd):
        seg = raw_seg.strip().rstrip(")")
        if not seg:
            continue
        try:
            parts = shlex.split(seg, posix=True)
        except Exception:
            if re.search(r"\brm\b", seg) and re.search(
                r"(?:\s-[a-zA-Z]*[rfR]|\s--(?:recursive|force)\b)", seg
            ):
                return True
            continue
        if not parts:
            continue

        idx = 0
        while idx < len(parts) and ("=" in parts[idx] or parts[idx] == "sudo"):
            idx += 1
        if idx >= len(parts) or os.path.basename(parts[idx]) != "rm":
            continue

        has_recursive = False
        has_force = False
        targets: list[str] = []
        after_double_dash = False
        for tok in parts[idx + 1 :]:
            if after_double_dash:
                targets.append(tok)
                continue
            if tok == "--":
                after_double_dash = True
                continue
            if tok.startswith("--"):
                if tok == "--recursive":
                    has_recursive = True
                elif tok == "--force":
                    has_force = True
                continue
            if tok.startswith("-") and len(tok) > 1:
                flags = tok[1:]
                if "r" in flags or "R" in flags:
                    has_recursive = True
                if "f" in flags:
                    has_force = True
                continue
            targets.append(tok)

        if not (has_recursive or has_force) or not targets:
            continue

        for raw_t in targets:
            t = raw_t.strip()
            if not t or "$" in t or "`" in t:
                return True

            t_stripped = t.rstrip("/") or "/"
            if t_stripped in ("/", "~", ".", "..", "*", ".*", "_sdlc", ".git") or t.startswith(
                ("~/", "/*", "./*", "../*")
            ):
                return True

            abs_t = (
                os.path.abspath(t)
                if os.path.isabs(t)
                else (os.path.abspath(os.path.join(base_dir, t)) if base_dir else "")
            )
            abs_posix = abs_t.replace("\\", "/") if abs_t else ""

            norm_roots = [r.replace("\\", "/").rstrip("/") for r in roots]
            overlaps_workspace = bool(
                abs_posix
                and any(
                    abs_posix == nr
                    or abs_posix.startswith(nr + "/")
                    or nr.startswith(abs_posix + "/")
                    for nr in norm_roots
                )
            )
            is_safe_sys_tmp = (
                os.path.isabs(t)
                and not overlaps_workspace
                and any(
                    t.startswith(p) and len(t.rstrip("/")) > len(p.rstrip("/"))
                    for p in SAFE_SYS_TMP_PREFIXES
                )
                and not t.endswith("/*")
            )
            if is_safe_sys_tmp:
                continue

            if abs_posix and is_task_worktree_dir(abs_posix):
                if has_recursive and any(ch in t for ch in "*?["):
                    return True
                continue

            matched_root, is_inside, rel = resolve_sdlc_target(roots, base_dir, t)
            if not is_inside and roots and not os.path.isabs(t) and not t.startswith(".."):
                is_inside = True
                rel = strip_leading_dot_slash(t)

            if not is_inside or not rel or rel in (".", "..") or rel.startswith("../"):
                return True

            # Block deleting the workspace root itself
            if abs_posix and any(abs_posix == r.replace("\\", "/").rstrip("/") for r in roots):
                return True

            rel_parts = [p for p in rel.split("/") if p]
            if not rel_parts or ".git" in rel_parts:
                return True

            if rel_parts[0] == "_sdlc":
                if not has_recursive and rel == "_sdlc/.archive-lock":
                    continue
                return True

            if not has_recursive:
                # Non-recursive `rm -f <file>` is safe unless using broad directory wildcards
                if rel == "*" or rel.endswith("/*"):
                    return True
                continue

            # Recursive `rm -r` / `rm -rf` inside workspace: forbid globs and require a safe ephemeral/build directory
            if any(ch in rel for ch in "*?["):
                return True
            if any(seg in SAFE_EPHEMERAL_DIRS for seg in rel_parts):
                continue
            return True

    return False


def check_dangerous_kubectl_delete(sanitized_cmd: str) -> bool:
    """Allow `kubectl delete pod -n <dev|test|uat|local|qa|staging>`; gate all other `kubectl delete` invocations."""
    if not KUBECTL_DELETE_RE.search(sanitized_cmd):
        return False
    for raw_seg in SHELL_SEGMENT_SPLIT_RE.split(sanitized_cmd):
        seg = raw_seg.strip()
        if not seg or not KUBECTL_DELETE_RE.search(seg):
            continue
        if KUBECTL_SAFE_TEST_POD_DELETE_RE.match(seg):
            continue
        return True
    return False


def check_git_destructive(sanitized_cmd: str, base_dir: str, role: str) -> tuple[list[str], list[str]]:
    """Classify destructive Git commands, exempting `.WorkTree/<repo>/<task>` clean/reset and `task/*` force-with-lease."""
    hard_reasons: list[str] = []
    confirm_reasons: list[str] = []

    if not re.search(r"\bgit\b", sanitized_cmd):
        return hard_reasons, confirm_reasons

    effective_cwd = base_dir
    for raw_seg in SHELL_SEGMENT_SPLIT_RE.split(sanitized_cmd):
        seg = raw_seg.strip()
        if not seg:
            continue
        try:
            parts = shlex.split(seg, posix=True)
        except Exception:
            parts = seg.split()
        if not parts:
            continue

        idx = 0
        while idx < len(parts) and ("=" in parts[idx] or parts[idx] == "sudo"):
            idx += 1
        if idx >= len(parts):
            continue

        verb = os.path.basename(parts[idx])
        if verb == "cd" and idx + 1 < len(parts):
            cand_dir = parts[idx + 1]
            effective_cwd = (
                os.path.abspath(cand_dir)
                if os.path.isabs(cand_dir)
                else (os.path.abspath(os.path.join(effective_cwd, cand_dir)) if effective_cwd else "")
            )
            continue

        if verb != "git":
            continue

        git_dir = effective_cwd
        g_idx = idx + 1
        while g_idx < len(parts):
            tok = parts[g_idx]
            if tok == "-C" and g_idx + 1 < len(parts):
                c_arg = parts[g_idx + 1]
                git_dir = (
                    os.path.abspath(c_arg)
                    if os.path.isabs(c_arg)
                    else (os.path.abspath(os.path.join(git_dir, c_arg)) if git_dir else "")
                )
                g_idx += 2
                continue
            if tok in ("-c", "--git-dir", "--work-tree") and g_idx + 1 < len(parts):
                g_idx += 2
                continue
            if tok.startswith("-"):
                g_idx += 1
                continue
            break

        if g_idx >= len(parts):
            continue

        subcmd = parts[g_idx]
        sub_args = parts[g_idx + 1 :]
        in_worktree = bool(git_dir and is_task_worktree_dir(git_dir.replace("\\", "/")))

        if subcmd == "reset" and "--hard" in sub_args:
            if not in_worktree:
                confirm_reasons.append("Git 主工作区破坏性重置 (git reset --hard)")
        elif subcmd == "clean" and any(
            a == "--force" or (a.startswith("-") and not a.startswith("--") and "f" in a[1:])
            for a in sub_args
        ):
            if not in_worktree:
                confirm_reasons.append("Git 主工作区强制清理未跟踪文件 (git clean -f)")
        elif subcmd == "push":
            has_raw_force = any(
                a == "--force" or (a.startswith("-") and not a.startswith("--") and "f" in a[1:])
                for a in sub_args
            )
            has_lease = any(a.startswith("--force-with-lease") for a in sub_args)
            if has_raw_force or has_lease:
                ref_args = [a for a in sub_args if not a.startswith("-")]
                is_safe_task_lease = (
                    has_lease
                    and not has_raw_force
                    and len(ref_args) >= 2
                    and all(r.split(":")[-1].startswith("task/") for r in ref_args[1:])
                )
                if not is_safe_task_lease:
                    if role in ("developer", "qa-ops"):
                        hard_reasons.append(
                            f"角色 `{role}` 严禁对共享或主干分支执行强制推送 (git push --force)"
                        )
                    else:
                        confirm_reasons.append("Git 远端分支强制推送 (git push --force)")

    return hard_reasons, confirm_reasons


def check_workspace_path_bypasses(
    payload: dict, roots: list[str], sanitized_cmd: str, role: str
) -> tuple[list[str], list[str]]:
    """Return (hard_deny_reasons, confirmable_reasons)."""
    base_dir = get_base_dir(payload)
    tokens = extract_candidate_tokens(sanitized_cmd)
    has_write_intent = bool(SHELL_WRITE_VERBS_RE.search(sanitized_cmd))
    explicit_write_targets = extract_explicit_shell_write_targets(sanitized_cmd) if role != "solo" else []
    hard_reasons: list[str] = []
    confirm_reasons: list[str] = []
    manifest_cache: dict[str, dict] = {}

    def get_cached_manifest(r: str) -> dict:
        if r not in manifest_cache:
            manifest_cache[r] = load_manifest(r)
        return manifest_cache[r]

    if PRD_EXEC_RE.search(sanitized_cmd):
        if role in ("developer", "qa-ops"):
            hard_reasons.append(
                f"角色 `{role}` 严禁直接执行生产环境（`_sdlc/deploy/infra/prd`）部署命令（生产发布须经人类 PO 批准）"
            )
        else:
            confirm_reasons.append("生产环境部署执行 (_sdlc/deploy/infra/prd)")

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

    base_dir = get_base_dir(payload)
    sanitized_cmd = sanitize_cmd_for_pattern_scan(cmd)

    hard_labels: list[str] = []
    confirmable_labels: list[str] = []

    if check_dangerous_rm(sanitized_cmd, roots, base_dir):
        confirmable_labels.append("高危文件递归/强制删除 (rm -rf)")

    if check_dangerous_kubectl_delete(sanitized_cmd):
        confirmable_labels.append("Kubernetes 资源删除 (kubectl delete)")

    for pattern, label in DANGEROUS_PATTERNS:
        if re.search(pattern, sanitized_cmd, re.IGNORECASE):
            confirmable_labels.append(label)

    git_hard, git_confirm = check_git_destructive(sanitized_cmd, base_dir, role)
    hard_labels.extend(git_hard)
    confirmable_labels.extend(git_confirm)

    path_hard, path_confirm = check_workspace_path_bypasses(payload, roots, sanitized_cmd, role)
    hard_labels.extend(path_hard)
    confirmable_labels.extend(path_confirm)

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
                f"[gzdc-sdlc] 检测到受保护路径操作、生产部署或高危命令（{summary}）。"
                "按团队流程红线，执行前必须明确告知影响范围并获得用户显式批准。"
            ),
            hard_deny=False,
        )
    else:
        emit_pre_tool_decision(host, allow=True)


if __name__ == "__main__":
    main()
