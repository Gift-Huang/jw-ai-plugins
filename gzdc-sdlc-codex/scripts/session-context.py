#!/usr/bin/env python3
"""SessionStart hook: Inject lightweight _sdlc/ context and role boundaries across Antigravity, Claude Code, Codex, and Qwen Code."""

import json
import os
import re
import sys

from _sdlc_utils import (
    emit_session_context,
    find_all_sdlc_roots,
    get_frozen_patterns,
    load_manifest,
    resolve_host,
    resolve_role,
)

VALID_SPRINT_RE = re.compile(r"^sprint\d+\.\d+\.\d+\.md$")

ROLE_BANNERS = {
    "solo": "当前角色模式：单兵全栈（`solo`）。",
    "tech-lead": (
        "当前角色模式：`@Tech-Lead`（总控与架构）—— 动作前必先 `git pull`；负责对接人类 PO 澄清需求、"
        "产出 `_sdlc/design/` 离线 HTML 原型、在 `sprint{x.y.z}` 锁死第 7 列「实施详情」（置为 `⚪ 待开始`）并 `git push` 派单给 `@Developer`，"
        "以及经 PO 批准正式上线后执行 `gzdc-sdlc-archive` 收口并 `git push`；严禁直接编写业务源码或单元测试。"
    ),
    "developer": (
        "当前角色模式：`@Developer`（实现与自测）—— 开工前必先 `git pull`；严格按 `sprint{x.y.z}` 已锁定的「实施详情」与 HTML 原型"
        "编写业务源码、单元测试及 `deploy/**/delta/` 增量脚本（需求契约有疑问须反馈 `@Tech-Lead`，严禁擅改原型或基线）；"
        "确保本地编译/Lint/单测全绿并调 `gzdc-deliverable-auditor` 自检后，将任务状态置为 `🔵 待验收`（严禁越权标为 `✅ 已完成`），"
        "`git commit & git push` 后通知 `@QA-Ops`。"
    ),
    "qa-ops": (
        "当前角色模式：`@QA-Ops`（守门与验证裁判）—— 验收前必先 `git pull`；以独立视角审查 `git diff` 并按 `deploy/infra/dev/`（或 `local/`）"
        "部署测试环境执行真实功能/接口/回归实测（严禁直接修改任何业务代码、单测、原型或部署脚本，严禁触碰 `prd` 生产环境）；"
        "验收通过将 `🔵 待验收` 更新为 `✅ 已完成`（未通过退回 `🟡 进行中`），同步 `git push`（或更新 Outline）并输出二合一验收报告。"
    ),
}


def load_bundled_rules() -> str:
    """Load ../rules/AGENTS.md for hosts (Claude Code, Codex, Qwen Code) that do not auto-mount plugin rules."""
    rules_path = os.path.normpath(
        os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "rules", "AGENTS.md")
    )
    if not os.path.isfile(rules_path):
        return ""
    try:
        with open(rules_path, "r", encoding="utf-8") as rf:
            return rf.read().strip()
    except Exception:
        return ""


def summarize_root(root: str, multi: bool, role: str) -> str:
    sdlc_dir = os.path.join(root, "_sdlc")
    readme_exists = os.path.isfile(os.path.join(sdlc_dir, "README.md"))
    manifest = load_manifest(root)

    scrum_dir = os.path.join(sdlc_dir, "scrum")
    scrum_ref_path = os.path.join(scrum_dir, "_ref.md")
    has_scrum_ref = os.path.isfile(scrum_ref_path)
    is_outline_scrum = False
    if has_scrum_ref:
        try:
            with open(scrum_ref_path, "r", encoding="utf-8") as rf:
                is_outline_scrum = "outline" in rf.read().lower()
        except Exception:
            is_outline_scrum = False

    valid_sprints = []
    invalid_sprints = []
    if os.path.isdir(scrum_dir):
        for fname in sorted(os.listdir(scrum_dir)):
            if fname.startswith("sprint") and fname.endswith(".md"):
                if VALID_SPRINT_RE.match(fname):
                    valid_sprints.append(fname)
                else:
                    invalid_sprints.append(fname)

    label = f"[{os.path.basename(root)}] " if multi else ""
    parts = [
        f"[gzdc-sdlc] {label}已启用 `_sdlc/` 极简研发工作流（scrum / design / deploy）。",
        ROLE_BANNERS.get(role, ROLE_BANNERS["solo"]),
    ]
    if readme_exists:
        parts.append("查子项目边界、环境配置或 `_ref.md` 外部路径请先读 `_sdlc/README.md`。")
    else:
        parts.append("警告：缺少总指引 `_sdlc/README.md`，请尽快补建。")

    cur_ver = manifest.get("currentVersion")
    if isinstance(cur_ver, str) and cur_ver.strip():
        parts.append(f"当前基准版本：{cur_ver.strip()}。")

    active_subs = manifest.get("activeSubprojects") or []
    if isinstance(active_subs, list) and active_subs:
        parts.append(f"活跃子项目：{', '.join(str(s) for s in active_subs)}。")

    frozen = get_frozen_patterns(manifest)
    if frozen:
        parts.append(f"已冻结路径（全局严禁读取、搜索或修改）：{', '.join(frozen)}。")

    if has_scrum_ref:
        if is_outline_scrum:
            parts.append(
                "Scrum 托管于 Outline（详见 `_sdlc/scrum/_ref.md`，须通过 `outline` MCP 核查/更新活跃 `sprint{x.y.z}`，严禁在本地 `_sdlc/scrum/` 新建实体文件）。"
            )
        else:
            parts.append("Scrum 为外部引用模式（详见 `_sdlc/scrum/_ref.md`，严禁在本地 `_sdlc/scrum/` 新建实体文件）。")
        if valid_sprints or invalid_sprints:
            parts.append("双源告警：`_sdlc/scrum/` 已存在 `_ref.md`，请清理残留的本地 `sprint*.md` 防止双写分裂。")
    else:
        if valid_sprints:
            parts.append(f"当前本地活跃迭代：{', '.join(valid_sprints)}。")
        else:
            parts.append("当前 `_sdlc/scrum/` 下无活跃 `sprint{x.y.z}.md`，改码前请先确认或按十进制进位补建迭代文件。")

        if invalid_sprints:
            parts.append(
                f"命名告警：检测到不符合纯数字 `{{x.y.z}}` 规范的迭代文件 `{', '.join(invalid_sprints)}`，请重命名为 `sprint{{x.y.z}}.md`。"
            )

    return " ".join(parts)


def main() -> None:
    try:
        payload = json.load(sys.stdin)
    except Exception:
        payload = None

    if not isinstance(payload, dict):
        print(json.dumps({}))
        return

    host = resolve_host(sys.argv, payload)
    role = resolve_role(sys.argv)
    roots = find_all_sdlc_roots(payload)
    if not roots:
        role_note = f"（当前插件角色：`{role}`）" if role != "solo" else ""
        msg = (
            f"[gzdc-sdlc] 当前工作区未启用 `_sdlc/`{role_note}（插件处于待命状态，常规开发请求请正常执行；"
            "仅当用户明确要求初始化或接入 gzdc-sdlc 时，才调用 `gzdc-sdlc-init` 或 `gzdc-project-onboarder`）。"
        )
    else:
        multi = len(roots) > 1
        msg = "\n".join(summarize_root(r, multi, role) for r in roots)
        if host in ("claude", "codex", "qwen"):
            rules_text = load_bundled_rules()
            if rules_text:
                msg = f"{msg}\n\n{rules_text}"

    emit_session_context(host, msg)


if __name__ == "__main__":
    main()
