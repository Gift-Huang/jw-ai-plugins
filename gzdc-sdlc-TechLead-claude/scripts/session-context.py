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
    inspect_git_repo,
    load_manifest,
    recommend_dev_branch,
    resolve_host,
    resolve_role,
)

VALID_SPRINT_RE = re.compile(r"^sprint\d+\.\d+\.\d+\.md$")

ROLE_BANNERS = {
    "solo": "当前角色模式：单兵全栈（`solo` · 桌面 IDE 交互版）。",
    "tech-lead": (
        "当前角色模式：`@Tech-Lead`（总控与架构 · 与人类 PO 深度交互把关）—— 负责向 PO 推荐并确认 Git 开发基准分支 `devBranch` 与原型预览 Web Server（`designPreview`，未配置时开始即询问）；"
        "启用 Git 时先 `git pull` 并从 `devBranch` 切出/同步版本分支 `{x.y.z}`，产出 `_sdlc/design/` 离线 HTML 原型并覆盖同步至 Web Server"
        "（原功能调整或原功能内新增常规增删改查 CRUD：做完原型告知用户预览地址后直接继续往下；**新页面**、颠覆性大改版或复杂 `flow-*.html`：必须等用户确认）；"
        "**拟定技术方案与实施方案后必须先呈请 PO 确认**，获认后在 `sprint{x.y.z}` 锁死第 8 列「实施详情」（置为 `⚪ 待开始`）并 `git push` `{x.y.z}` 派单给 `@Developer`（可同步维护 `doc/` 架构文档）；"
        "经 PO 终验确认正式上线后切至 `{x.y.z}` `git pull`，调用 `gzdc-sdlc-archive` 收口合流回 `devBranch`、打 `{x.y.z}` Tag、推送远端（无 remote 时自动完成本地归档）后删本地 `{x.y.z}` 分支；"
        "硬门禁全局 `deny` 直接编写业务源码与单元测试。"
    ),
    "developer": (
        "当前角色模式：`@Developer`（实现与自测 · 全自动流水线执行）—— 开工前必先 `git fetch origin --prune --tags` 并同步 `devBranch` 获取最新基准版本 `{x.y.z}`（顺手 `git branch -d` 清理本机已合入 `devBranch` 的旧版本分支），再检出并拉取 `origin/{x.y.z}`；"
        "严格按 `sprint{x.y.z}` 已经 PO 确认锁定的「实施详情」与 HTML 原型，在本机项目同级 `../.WorkTree` 为各 Task 建 worktree 连续自主完成业务源码、单元测试、`deploy/db/**/delta/` 增量 SQL 及 **`deploy/infra/` 部署脚本**开发（编码期零无谓停顿），"
        "完成后先拉取最新 `origin/{x.y.z}` 再合并 worktree 分支并删除本机对应 worktree；编译/Lint/单测全绿并调 `gzdc-deliverable-auditor` 自检（确认本机无未合并 worktree）后，"
        "将任务置为 `🔵 待验收`（严禁自评 `✅ 已完成`）并 `git push origin {x.y.z}`，自动链式转交 `@QA-Ops` 验收（仅遇上游契约自相矛盾无法实现时才反馈 `@Tech-Lead`）。"
    ),
    "qa-ops": (
        "当前角色模式：`@QA-Ops`（守门与验证裁判 · 全自动审查与测试服实测）—— 验收前必先 `git fetch origin --prune --tags` 并同步 `devBranch` 获取最新基准版本 `{x.y.z}`（顺手 `git branch -d` 清理本机已合入 `devBranch` 的旧版本分支），再检出并拉取最新 `origin/{x.y.z}`；"
        "以独立视角审查 `git diff`（对比 `devBranch...{x.y.z}`）并**只读执行** `@Developer` 编写的 `deploy/infra/dev/`（或 `local/`）部署脚本完成测试环境实测"
        "（允许在独立黑盒测试/报告目录 `e2e/`、`qa/`、`tests/e2e/`、`tests/qa/`、`playwright/`、`test-results/`、`.qa/`、`/tmp/` 编写自动化验收脚本与落盘结果，以及在本机 `.agents/`、`.codex/`、`.qwen/`、`.claude/` 配置 MCP/Skill/本地 Rule；"
        "硬门禁全局 `deny` 建 `.WorkTree`、修改任何业务代码/开发单测/原型/**部署脚本**及触碰 `prd` 生产部署——若部署脚本有问题一并打回 `@Developer` 修复）；"
        "验收通过将 `🔵 待验收` 更新为 `✅ 已完成`（未通过退回 `🟡 进行中` 直连打回 `@Developer`），同步 `git push origin {x.y.z}`（或更新 Outline）并输出二合一验收报告。"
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


def summarize_git_state(root: str, manifest: dict, role: str) -> str:
    git_cfg = manifest.get("git")
    cur_ver = manifest.get("currentVersion")
    ver_hint = cur_ver.strip() if isinstance(cur_ver, str) and cur_ver.strip() else "{x.y.z}"

    if isinstance(git_cfg, dict) and isinstance(git_cfg.get("enabled"), bool):
        if not git_cfg["enabled"]:
            return "Git 工作流：已禁用（纯本地文件修改模式，跳过分支/worktree/tag/push 操作）。"
        dev_branch = str(git_cfg.get("devBranch") or "").strip()
        wt_root = str(git_cfg.get("worktreeRoot") or "../.WorkTree").strip() or "../.WorkTree"
        if dev_branch:
            info = inspect_git_repo(root)
            cur_br_note = f"，当前分支：`{info['current_branch']}`" if info.get("current_branch") else ""
            header = f"Git 工作流：已启用（开发基准分支：`{dev_branch}`，Worktree 根目录：`{wt_root}`{cur_br_note}）。"
            if role == "tech-lead":
                return (
                    f"{header}"
                    f"`@Tech-Lead` 职责：新 Sprint 从 `{dev_branch}` 切出 `{ver_hint}` 分支锁死契约与原型后推送派单（不建 worktree 改源码）；"
                    f"上线归档时拉取最新 `{ver_hint}`，收口后合并回 `{dev_branch}`、打 `{ver_hint}` tag、推送远端 `{dev_branch}` 并删本地 `{ver_hint}` 分支。"
                )
            if role == "developer":
                return (
                    f"{header}"
                    f"`@Developer` 跨机职责：先 `git fetch origin --prune` 并同步 `{dev_branch}` 获取最新版本号（防止本机停留在旧版本分支，并 `git branch -d` 清理已归档旧分支），"
                    f"再检出 `{ver_hint}`，各 Task 在本机 `{wt_root}` 建 worktree 独立开发并合并回本机 `{ver_hint}` 后删 worktree，"
                    f"确认本机无残留未合并 worktree、置为 `🔵 待验收` 后推送 `origin/{ver_hint}`（不执行归档合入 `{dev_branch}` 或打 tag）。"
                )
            if role == "qa-ops":
                return (
                    f"{header}"
                    f"`@QA-Ops` 跨机职责：先 `git fetch origin --prune` 并同步 `{dev_branch}` 获取最新版本号（防止停留在旧版本分支，并 `git branch -d` 清理已归档旧分支），"
                    f"再检出 `{ver_hint}` 拉取最新提测提交，对比 `{dev_branch}...{ver_hint}` 独立审查并部署测试服实测，"
                    f"仅更新验收状态后推送 `origin/{ver_hint}`（不建 worktree、不改业务源码、不执行归档合并）。"
                )
            return (
                f"{header}"
                f"新 Sprint 从 `{dev_branch}` 切出 `{ver_hint}` 分支，各 Task 在 `{wt_root}` 建 worktree 开发并合并回本地 `{ver_hint}` 后删 worktree；"
                f"归档时合并回 `{dev_branch}`、打 `{ver_hint}` tag、推送远端 `{dev_branch}` 后删本地 `{ver_hint}` 分支。"
            )

    if role in ("developer", "qa-ops"):
        return (
            f"Git 状态（待 `@Tech-Lead` 初始化）：`_sdlc/manifest.json` 尚未配置 `git` 字段。"
            f"当前角色 `{role}` 受门禁保护无权修改 `manifest.json` / `_sdlc/README.md`，"
            "开工前请先暂停并通知 `@Tech-Lead` 与人类 PO 确认是否启用 Git 及选定开发基准分支 `devBranch`。"
        )

    info = inspect_git_repo(root)
    if not info["is_repo"]:
        return (
            "Git 状态（待确认）：当前工作区未初始化 Git。"
            "开工前请先询问用户是否需要 `git init` 以及是否切出分支作为开发基准分支；"
            "若用户不需要启用 Git，请将 `_sdlc/manifest.json` 记为 `git.enabled: false`（仅本地文件修改）。"
        )

    branches = info["branches"]
    cur_br = info["current_branch"]
    rec_br = recommend_dev_branch(branches, cur_br)
    if len(branches) <= 1:
        only_br = branches[0] if branches else (cur_br or "main")
        return (
            f"Git 状态（待确认）：当前仅有 1 个本地分支 `{only_br}`（建议直接使用 `{only_br}` 或切出新分支 `dev` 作为开发基准分支）。"
            f"开工前请先给出该建议并向用户确认是直接用 `{only_br}` 还是切出新分支，"
            "确认后写入 `_sdlc/manifest.json`（`git.enabled` / `git.devBranch`）与 `_sdlc/README.md`。"
        )

    br_list = ", ".join(f"`{b}`" for b in branches)
    cur_note = f"（当前位于 `{cur_br}`）" if cur_br else ""
    return (
        f"Git 状态（待确认）：检测到多个本地分支 {br_list}{cur_note}（推荐优先使用 `{rec_br}` 作为开发基准分支）。"
        "开工前请附带该推荐分支向用户确认指定哪个分支作为开发基准分支，"
        "确认后写入 `_sdlc/manifest.json`（`git.enabled` / `git.devBranch`）与 `_sdlc/README.md`。"
    )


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

    parts.append(summarize_git_state(root, manifest, role))

    if role in ("solo", "tech-lead") and not isinstance(manifest.get("designPreview"), dict):
        parts.append(
            "原型预览配置（待确认）：`_sdlc/manifest.json` 尚未配置 `designPreview`（Web Server 预览目录）。"
            "开始规划或涉及界面工作前请尽早向用户询问确认（远程 IP+目录、本机目录或 `none`）并持久化，确保用户能直接查看 HTML 原型。"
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
