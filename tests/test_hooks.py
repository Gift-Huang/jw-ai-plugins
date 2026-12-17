"""End-to-end unit tests for multi-host & multi-role gzdc-sdlc targets (Antigravity, Claude Code, Codex, Qwen Code)."""

from __future__ import annotations

import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import unittest

try:
    import tomllib  # Python 3.11+
except ModuleNotFoundError:  # pragma: no cover - Python 3.9/3.10 fallback
    tomllib = None  # type: ignore[assignment]

REPO_ROOT = Path(__file__).resolve().parent.parent
AGY_DIR = REPO_ROOT / "gzdc-sdlc-antigravity"
CLAUDE_DIR = REPO_ROOT / "gzdc-sdlc-claude"
CODEX_DIR = REPO_ROOT / "gzdc-sdlc-codex"
QWEN_DIR = REPO_ROOT / "gzdc-sdlc-qwen"

HOSTS = ("antigravity", "claude", "codex", "qwen")
ROLES_META = (
    ("solo", "", "", 8, 3),
    ("tech-lead", "TechLead-", "techlead-", 5, 3),
    ("developer", "Developer-", "developer-", 3, 1),
    ("qa-ops", "QaOps-", "qaops-", 1, 2),
)

STRICT_KEBAB_RE = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")
UNRESOLVED_TOKEN_RE = re.compile(r"\{\{[A-Z0-9_]+\}\}")


def run_hook(
    plugin_dir: Path,
    script_name: str,
    payload: dict,
    extra_args: list[str] | None = None,
    env_overrides: dict[str, str] | None = None,
) -> dict:
    cmd = [sys.executable, "-B", str(plugin_dir / "scripts" / script_name)]
    if extra_args:
        cmd.extend(extra_args)
    env = os.environ.copy()
    env.pop("GZDC_SDLC_ROLE", None)
    env.pop("GZDC_SDLC_ALLOW_PROTECTED", None)
    if env_overrides:
        env.update(env_overrides)
    proc = subprocess.run(
        cmd,
        input=json.dumps(payload),
        text=True,
        capture_output=True,
        check=True,
        env=env,
    )
    return json.loads(proc.stdout)


def create_sdlc_repo(
    root: Path,
    manifest: dict | None = None,
    with_readme: bool = True,
) -> Path:
    sdlc_dir = root / "_sdlc"
    sdlc_dir.mkdir(parents=True, exist_ok=True)
    if with_readme:
        (sdlc_dir / "README.md").write_text("# SDLC\n", encoding="utf-8")
    if manifest is not None:
        (sdlc_dir / "manifest.json").write_text(
            json.dumps(manifest, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )
    return root


class TestBuildAndManifests(unittest.TestCase):
    def test_build_targets_in_sync_with_core(self) -> None:
        proc = subprocess.run(
            [sys.executable, "-B", str(REPO_ROOT / "scripts" / "build_targets.py"), "--check"],
            text=True,
            capture_output=True,
        )
        self.assertEqual(proc.returncode, 0, msg=proc.stderr or proc.stdout)

    def test_all_16_targets_exist_with_no_unresolved_tokens_and_role_subsets(self) -> None:
        for role, dir_infix, manifest_infix, expected_skills, expected_agents in ROLES_META:
            for host in HOSTS:
                dir_name = f"gzdc-sdlc-{dir_infix}{host}"
                manifest_name = f"gzdc-sdlc-{manifest_infix}{host}"
                target_dir = REPO_ROOT / dir_name
                self.assertTrue(target_dir.is_dir(), f"Missing target directory: {target_dir}")
                self.assertIsNotNone(
                    STRICT_KEBAB_RE.match(manifest_name),
                    f"Manifest name not strict kebab-case: {manifest_name}",
                )

                # Verify exact skill and agent subsetting per role
                skills = [p for p in (target_dir / "skills").iterdir() if p.is_dir()]
                self.assertEqual(
                    len(skills),
                    expected_skills,
                    f"{dir_name}: expected {expected_skills} skills, got {len(skills)}",
                )
                agent_ext = "*.toml" if host == "codex" else "*.md"
                agents = list((target_dir / "agents").glob(agent_ext))
                self.assertEqual(
                    len(agents),
                    expected_agents,
                    f"{dir_name}: expected {expected_agents} agents, got {len(agents)}",
                )

                # Verify zero unresolved placeholders
                for path in target_dir.rglob("*"):
                    if path.is_file() and path.suffix in (".md", ".json", ".toml", ".tpl"):
                        text = path.read_text(encoding="utf-8")
                        self.assertIsNone(
                            UNRESOLVED_TOKEN_RE.search(text),
                            f"Unresolved placeholder found in {path}",
                        )

    def test_design_baseline_and_flowchart_governance_rules_propagated(self) -> None:
        for role, dir_infix, _, _, _ in ROLES_META:
            for host in HOSTS:
                target_dir = REPO_ROOT / f"gzdc-sdlc-{dir_infix}{host}"

                # Core rule #4 must propagate to every role x host target
                rules_md = (target_dir / "rules" / "AGENTS.md").read_text(encoding="utf-8")
                self.assertIn("完整存量基线原型", rules_md)
                self.assertIn("默认免出", rules_md)
                self.assertIn("就近挂载于对应业务功能局部容器内", rules_md)

                # Auditor must enforce baseline completeness, default-exempt topological gating, and contextual link co-location
                auditor_path = (
                    target_dir / "agents" / "gzdc-deliverable-auditor.toml"
                    if host == "codex"
                    else target_dir / "agents" / "gzdc-deliverable-auditor.md"
                )
                auditor_text = auditor_path.read_text(encoding="utf-8")
                self.assertIn("完整存量页面骨架", auditor_text)
                self.assertIn("单向线性序列", auditor_text)
                self.assertIn("浅层确定性分流", auditor_text)
                self.assertIn("深层嵌套决策拓扑", auditor_text)
                self.assertIn("内聚挂载于目标业务功能单元的局部视图容器内", auditor_text)

                # Design skill (packaged in solo and tech-lead)
                if role in ("solo", "tech-lead"):
                    design_md = (
                        target_dir / "skills" / "gzdc-sdlc-design" / "SKILL.md"
                    ).read_text(encoding="utf-8")
                    self.assertIn("1:1 逆向还原补齐", design_md)
                    self.assertIn("默认免出（Default Exempt）", design_md)
                    self.assertIn("单向线性序列", design_md)
                    self.assertIn("浅层确定性分流", design_md)
                    self.assertIn("同步请求-响应闭环", design_md)
                    self.assertIn("深层嵌套决策拓扑", design_md)
                    self.assertIn("含逆向环路的非线性状态机", design_md)
                    self.assertIn("功能单元就近内聚", design_md)
                    self.assertIn("全局壳层严格隔离", design_md)
                    self.assertIn("状态保持的原位双向回跳", design_md)

                # Scrum skill (packaged in solo, tech-lead, developer)
                if role in ("solo", "tech-lead", "developer"):
                    scrum_md = (
                        target_dir / "skills" / "gzdc-sdlc-scrum" / "SKILL.md"
                    ).read_text(encoding="utf-8")
                    self.assertIn("存量功能基线补齐 + 增量叠加", scrum_md)
                    self.assertIn("免出 flow", scrum_md)

    def test_antigravity_manifests_all_roles(self) -> None:
        for role, dir_infix, manifest_infix, _, _ in ROLES_META:
            tdir = REPO_ROOT / f"gzdc-sdlc-{dir_infix}antigravity"
            pjson = json.loads((tdir / "plugin.json").read_text(encoding="utf-8"))
            self.assertEqual(pjson["name"], f"gzdc-sdlc-{manifest_infix}antigravity")
            self.assertTrue((tdir / pjson["logo"]).is_file())
            hjson = json.loads((tdir / "hooks.json").read_text(encoding="utf-8"))
            self.assertIn("sdlc-session-context", hjson)
            self.assertIn("guard-sdlc-paths", hjson)
            self.assertIn("guard-dangerous-cmd", hjson)
            self.assertIn(f"--role {role}", json.dumps(hjson))

    def test_claude_manifests_and_marketplace_all_roles(self) -> None:
        mjson = json.loads((REPO_ROOT / ".claude-plugin" / "marketplace.json").read_text(encoding="utf-8"))
        self.assertEqual(len(mjson["plugins"]), 4)
        by_name = {entry["name"]: entry for entry in mjson["plugins"]}

        for role, dir_infix, manifest_infix, _, _ in ROLES_META:
            dir_name = f"gzdc-sdlc-{dir_infix}claude"
            manifest_name = f"gzdc-sdlc-{manifest_infix}claude"
            tdir = REPO_ROOT / dir_name
            pjson = json.loads((tdir / ".claude-plugin" / "plugin.json").read_text(encoding="utf-8"))
            self.assertEqual(pjson["name"], manifest_name)
            self.assertNotIn("hooks", pjson, "Claude plugin.json must not duplicate hooks/hooks.json")

            hjson = json.loads((tdir / "hooks" / "hooks.json").read_text(encoding="utf-8"))
            self.assertIn("hooks", hjson)
            self.assertIn("SessionStart", hjson["hooks"])
            self.assertIn("PreToolUse", hjson["hooks"])
            self.assertIn(f"--role {role}", json.dumps(hjson))

            self.assertIn(manifest_name, by_name)
            self.assertEqual(by_name[manifest_name]["source"], f"./{dir_name}")

    def test_qwen_manifests_and_agents_all_roles(self) -> None:
        for role, dir_infix, manifest_infix, _, expected_agents in ROLES_META:
            dir_name = f"gzdc-sdlc-{dir_infix}qwen"
            manifest_name = f"gzdc-sdlc-{manifest_infix}qwen"
            tdir = REPO_ROOT / dir_name
            qjson = json.loads((tdir / "qwen-extension.json").read_text(encoding="utf-8"))
            self.assertEqual(qjson["name"], manifest_name)
            self.assertIn("hooks", qjson)
            self.assertIn("SessionStart", qjson["hooks"])
            self.assertIn("PreToolUse", qjson["hooks"])
            hooks_str = json.dumps(qjson["hooks"])
            self.assertIn("${extensionPath}/scripts/", hooks_str)
            self.assertIn(f"--host qwen --role {role}", hooks_str)

            md_agents = sorted((tdir / "agents").glob("*.md"))
            self.assertEqual(len(md_agents), expected_agents)
            auditor = (tdir / "agents" / "gzdc-deliverable-auditor.md").read_text(encoding="utf-8")
            self.assertIn("disallowedTools:", auditor)
            self.assertIn("- write_file", auditor)
            self.assertIn("- edit", auditor)

    def test_codex_manifests_toml_agents_and_installer(self) -> None:
        mjson = json.loads((REPO_ROOT / ".agents" / "plugins" / "marketplace.json").read_text(encoding="utf-8"))
        self.assertEqual(mjson["name"], "jw-ai-plugins")
        self.assertEqual(len(mjson["plugins"]), 4)
        by_name = {entry["name"]: entry for entry in mjson["plugins"]}

        for role, dir_infix, manifest_infix, expected_skills, expected_agents in ROLES_META:
            dir_name = f"gzdc-sdlc-{dir_infix}codex"
            manifest_name = f"gzdc-sdlc-{manifest_infix}codex"
            tdir = REPO_ROOT / dir_name
            pjson = json.loads((tdir / ".codex-plugin" / "plugin.json").read_text(encoding="utf-8"))
            self.assertEqual(pjson["name"], manifest_name)
            self.assertEqual(pjson["skills"], "./skills/")
            self.assertEqual(pjson["hooks"], "./hooks.json")
            self.assertIn("interface", pjson)
            self.assertIn(manifest_name, by_name)
            self.assertEqual(by_name[manifest_name]["source"]["path"], f"./{dir_name}")

            toml_files = sorted((tdir / "agents").glob("*.toml"))
            self.assertEqual(len(toml_files), expected_agents)
            for tf in toml_files:
                raw = tf.read_text(encoding="utf-8")
                self.assertIn("developer_instructions =", raw)
                if tomllib is not None:
                    parsed = tomllib.loads(raw)
                    self.assertTrue(parsed["name"])
                    self.assertTrue(parsed["description"])
                    self.assertTrue(parsed["developer_instructions"])

            with tempfile.TemporaryDirectory() as tmp:
                proj = Path(tmp)
                codex_cfg = proj / ".codex"
                codex_cfg.mkdir()
                (codex_cfg / "hooks.json").write_text(
                    json.dumps(
                        {
                            "SessionStart": [
                                {
                                    "matcher": "startup",
                                    "hooks": [{"type": "command", "command": "echo custom"}],
                                }
                            ]
                        }
                    ),
                    encoding="utf-8",
                )

                subprocess.run(
                    [sys.executable, "-B", str(tdir / "install.py"), "--project", str(proj)],
                    check=True,
                    capture_output=True,
                    text=True,
                )
                self.assertEqual(len(list((codex_cfg / "skills").glob("gzdc-sdlc-*"))), expected_skills)
                self.assertEqual(len(list((codex_cfg / "agents").glob("gzdc-*.toml"))), expected_agents)
                merged_hooks = json.loads((codex_cfg / "hooks.json").read_text(encoding="utf-8"))
                self.assertEqual(len(merged_hooks["SessionStart"]), 2)
                self.assertIn("PreToolUse", merged_hooks)

                subprocess.run(
                    [
                        sys.executable,
                        "-B",
                        str(tdir / "install.py"),
                        "--project",
                        str(proj),
                        "--uninstall",
                    ],
                    check=True,
                    capture_output=True,
                    text=True,
                )
                self.assertEqual(len(list((codex_cfg / "skills").glob("gzdc-sdlc-*"))), 0)
                self.assertEqual(len(list((codex_cfg / "agents").glob("gzdc-*.toml"))), 0)
                after_hooks = json.loads((codex_cfg / "hooks.json").read_text(encoding="utf-8"))
                self.assertEqual(len(after_hooks["SessionStart"]), 1)
                self.assertNotIn("PreToolUse", after_hooks)


class TestSessionContextHook(unittest.TestCase):
    def test_non_sdlc_repo_stays_standby_across_all_4_hosts(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            res_agy = run_hook(AGY_DIR, "session-context.py", {"cwd": tmp}, ["--host", "antigravity"])
            msg_agy = res_agy["injectSteps"][0]["systemMessage"]["systemMessage"]
            self.assertIn("待命状态", msg_agy)

            for host, pdir in (("claude", CLAUDE_DIR), ("codex", CODEX_DIR), ("qwen", QWEN_DIR)):
                res = run_hook(pdir, "session-context.py", {"cwd": tmp}, ["--host", host])
                msg = res["hookSpecificOutput"]["additionalContext"]
                self.assertIn("待命状态", msg)
                self.assertNotIn("7 条核心铁律", msg)

    def test_sdlc_repo_injects_context_rules_and_roles_per_host(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = create_sdlc_repo(
                Path(tmp),
                manifest={
                    "currentVersion": "1.2.0",
                    "activeSubprojects": ["server", "web"],
                    "protectedFullPaths": ["_sdlc/deploy/**/full/"],
                    "frozenPaths": ["legacy/"],
                },
            )
            scrum = root / "_sdlc" / "scrum"
            scrum.mkdir(parents=True)
            (scrum / "sprint1.2.0.md").write_text("# Sprint 1.2.0\n", encoding="utf-8")
            (scrum / "sprint-bad.md").write_text("# Bad\n", encoding="utf-8")

            res_agy = run_hook(
                REPO_ROOT / "gzdc-sdlc-TechLead-antigravity",
                "session-context.py",
                {"cwd": str(root)},
                ["--host", "antigravity", "--role", "tech-lead"],
            )
            msg_agy = res_agy["injectSteps"][0]["systemMessage"]["systemMessage"]
            self.assertIn("1.2.0", msg_agy)
            self.assertIn("@Tech-Lead", msg_agy)
            self.assertIn("git pull", msg_agy)
            self.assertIn("server, web", msg_agy)
            self.assertIn("legacy/", msg_agy)
            self.assertIn("sprint1.2.0.md", msg_agy)
            self.assertIn("命名告警", msg_agy)

            for host, pdir, expected_mcp in (
                ("claude", CLAUDE_DIR, ".mcp.json"),
                ("codex", CODEX_DIR, ".codex/config.toml"),
                ("qwen", QWEN_DIR, ".qwen/settings.json"),
            ):
                res = run_hook(pdir, "session-context.py", {"cwd": str(root)}, ["--host", host])
                ctx = res["hookSpecificOutput"]["additionalContext"]
                self.assertIn("1.2.0", ctx)
                self.assertIn("7 条核心铁律", ctx)
                self.assertIn("🔵 待验收", ctx)
                self.assertIn(expected_mcp, ctx)

    def test_outline_ref_and_split_brain_warning(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = create_sdlc_repo(Path(tmp), manifest={"currentVersion": "0.1.0"})
            scrum = root / "_sdlc" / "scrum"
            scrum.mkdir(parents=True)
            (scrum / "_ref.md").write_text("Outline MCP: https://outline.example.com\n", encoding="utf-8")
            (scrum / "sprint0.1.0.md").write_text("# Residual\n", encoding="utf-8")

            res = run_hook(QWEN_DIR, "session-context.py", {"cwd": str(root)}, ["--host", "qwen"])
            msg = res["hookSpecificOutput"]["additionalContext"]
            self.assertIn("Outline", msg)
            self.assertIn("双源告警", msg)


class TestGuardSdlcPathsAndRoleIsolation(unittest.TestCase):
    def setUp(self) -> None:
        self.tmpdir = tempfile.TemporaryDirectory()
        self.root = create_sdlc_repo(
            Path(self.tmpdir.name),
            manifest={
                "currentVersion": "1.0.0",
                "activeSubprojects": ["server", "web"],
                "protectedFullPaths": ["_sdlc/deploy/**/full/"],
                "frozenPaths": ["legacy-app/"],
            },
        )

    def tearDown(self) -> None:
        self.tmpdir.cleanup()

    def test_non_sdlc_repo_allowed_even_under_strict_qa_role(self) -> None:
        with tempfile.TemporaryDirectory() as plain:
            payload = {
                "cwd": plain,
                "toolCall": {"name": "write_file", "args": {"Path": os.path.join(plain, "a.py")}},
            }
            res = run_hook(
                REPO_ROOT / "gzdc-sdlc-QaOps-antigravity",
                "guard-sdlc-paths.py",
                payload,
                ["--host", "antigravity", "--role", "qa-ops", "--mode", "write"],
            )
            self.assertEqual(res["decision"], "allow")

    def test_qwen_read_and_write_tool_keys(self) -> None:
        # Qwen read_file / list_directory using absolute_path or dir_path on frozen subproject -> ask
        frozen_target = str(self.root / "legacy-app" / "index.js")
        res_read = run_hook(
            QWEN_DIR,
            "guard-sdlc-paths.py",
            {"cwd": str(self.root), "tool_name": "read_file", "tool_input": {"absolute_path": frozen_target}},
            ["--host", "qwen", "--mode", "read"],
        )
        self.assertEqual(res_read["hookSpecificOutput"]["permissionDecision"], "ask")

        res_dir = run_hook(
            QWEN_DIR,
            "guard-sdlc-paths.py",
            {"cwd": str(self.root), "tool_name": "list_directory", "tool_input": {"dir_path": "legacy-app"}},
            ["--host", "qwen", "--mode", "read"],
        )
        self.assertEqual(res_dir["hookSpecificOutput"]["permissionDecision"], "ask")

        # Qwen edit on full/ baseline -> ask
        full_sql = str(self.root / "_sdlc" / "deploy" / "db" / "main" / "full" / "full_01_DDL.sql")
        res_edit = run_hook(
            QWEN_DIR,
            "guard-sdlc-paths.py",
            {"cwd": str(self.root), "tool_name": "edit", "tool_input": {"file_path": full_sql}},
            ["--host", "qwen", "--mode", "write"],
        )
        self.assertEqual(res_edit["hookSpecificOutput"]["permissionDecision"], "ask")

    def test_tech_lead_role_write_boundaries(self) -> None:
        tl_dir = REPO_ROOT / "gzdc-sdlc-TechLead-antigravity"
        # Allowed: _sdlc/design/, _sdlc/scrum/, _sdlc/manifest.json, .gitignore, .qwen/settings.json
        for allowed_rel in (
            "_sdlc/manifest.json",
            "_sdlc/scrum/sprint1.0.0.md",
            "_sdlc/design/web/index.html",
            ".gitignore",
            ".qwen/settings.json",
        ):
            res = run_hook(
                tl_dir,
                "guard-sdlc-paths.py",
                {
                    "cwd": str(self.root),
                    "toolCall": {"name": "write_file", "args": {"Path": str(self.root / allowed_rel)}},
                },
                ["--host", "antigravity", "--role", "tech-lead", "--mode", "write"],
            )
            self.assertEqual(res["decision"], "allow", f"TechLead should allow {allowed_rel}")

        # Blocked: business source code & unit tests
        for blocked_rel in ("server/order_service.py", "web/src/App.tsx", "tests/test_order.py"):
            res = run_hook(
                tl_dir,
                "guard-sdlc-paths.py",
                {
                    "cwd": str(self.root),
                    "toolCall": {"name": "edit_file", "args": {"Path": str(self.root / blocked_rel)}},
                },
                ["--host", "antigravity", "--role", "tech-lead", "--mode", "write"],
            )
            self.assertEqual(res["decision"], "force_ask", f"TechLead must block {blocked_rel}")
            self.assertIn("TechLead 角色门禁", res["reason"])

    def test_developer_role_write_boundaries(self) -> None:
        dev_dir = REPO_ROOT / "gzdc-sdlc-Developer-codex"
        # Allowed: business source, tests, delta SQL, local/dev infra, active sprint status update
        for allowed_rel in (
            "server/api.py",
            "server/tests/test_api.py",
            "_sdlc/deploy/db/main/delta/1.0.0/1.0.0_01_DDL.sql",
            "_sdlc/deploy/infra/local/docker-compose.yml",
            "_sdlc/scrum/sprint1.0.0.md",
        ):
            patch = f"*** Begin Patch\n*** Update File: {allowed_rel}\n@@\n+ok\n*** End Patch\n"
            res = run_hook(
                dev_dir,
                "guard-sdlc-paths.py",
                {"cwd": str(self.root), "tool_name": "apply_patch", "tool_input": {"command": patch}},
                ["--host", "codex", "--role", "developer", "--mode", "write"],
            )
            self.assertEqual(res, {}, f"Developer should allow {allowed_rel}")

        # Blocked: design prototypes, manifest.json, _sdlc/README.md, completed sprint archives
        for blocked_rel in (
            "_sdlc/design/web/index.html",
            "_sdlc/manifest.json",
            "_sdlc/README.md",
            "_sdlc/scrum/completed/sprint0.9.0.md",
            "_sdlc/scrum/backlog.md",
        ):
            patch = f"*** Begin Patch\n*** Update File: {blocked_rel}\n@@\n+tamper\n*** End Patch\n"
            res = run_hook(
                dev_dir,
                "guard-sdlc-paths.py",
                {"cwd": str(self.root), "tool_name": "apply_patch", "tool_input": {"command": patch}},
                ["--host", "codex", "--role", "developer", "--mode", "write"],
            )
            self.assertEqual(
                res["hookSpecificOutput"]["permissionDecision"],
                "deny",
                f"Developer must block {blocked_rel}",
            )
            self.assertIn("Developer 角色门禁", res["hookSpecificOutput"]["permissionDecisionReason"])

    def test_qa_ops_role_strict_readonly_except_active_sprint_and_tmp(self) -> None:
        qa_dir = REPO_ROOT / "gzdc-sdlc-QaOps-codex"
        # Allowed: updating active sprint1.0.0.md acceptance status & writing /tmp test scratch file
        sprint_patch = "*** Begin Patch\n*** Update File: _sdlc/scrum/sprint1.0.0.md\n@@\n+| ✅ 已完成 |\n*** End Patch\n"
        res_sprint = run_hook(
            qa_dir,
            "guard-sdlc-paths.py",
            {"cwd": str(self.root), "tool_name": "apply_patch", "tool_input": {"command": sprint_patch}},
            ["--host", "codex", "--role", "qa-ops", "--mode", "write"],
        )
        self.assertEqual(res_sprint, {})

        res_tmp = run_hook(
            qa_dir,
            "guard-sdlc-paths.py",
            {"cwd": str(self.root), "tool_name": "Write", "tool_input": {"file_path": "/tmp/qa_api_probe.json"}},
            ["--host", "codex", "--role", "qa-ops", "--mode", "write"],
        )
        self.assertEqual(res_tmp, {})

        # Blocked: ANY business code, unit test, design HTML, or deploy delta/infra script
        for blocked_rel in (
            "server/order.py",
            "tests/test_order.py",
            "_sdlc/design/web/index.html",
            "_sdlc/deploy/db/main/delta/1.0.0/1.0.0_01_DDL.sql",
            "_sdlc/deploy/infra/dev/docker-compose.yml",
            "_sdlc/manifest.json",
        ):
            patch = f"*** Begin Patch\n*** Update File: {blocked_rel}\n@@\n+fix\n*** End Patch\n"
            res = run_hook(
                qa_dir,
                "guard-sdlc-paths.py",
                {"cwd": str(self.root), "tool_name": "apply_patch", "tool_input": {"command": patch}},
                ["--host", "codex", "--role", "qa-ops", "--mode", "write"],
            )
            self.assertEqual(
                res["hookSpecificOutput"]["permissionDecision"],
                "deny",
                f"QaOps must block {blocked_rel}",
            )
            self.assertIn("QaOps 角色门禁", res["hookSpecificOutput"]["permissionDecisionReason"])

    def test_env_var_role_override_works_on_solo_package(self) -> None:
        # Solo package overridden at runtime via GZDC_SDLC_ROLE=qa-ops blocks business code edits
        res = run_hook(
            AGY_DIR,
            "guard-sdlc-paths.py",
            {
                "cwd": str(self.root),
                "toolCall": {"name": "edit_file", "args": {"Path": str(self.root / "server" / "main.py")}},
            },
            ["--host", "antigravity", "--role", "solo", "--mode", "write"],
            env_overrides={"GZDC_SDLC_ROLE": "qa-ops"},
        )
        self.assertEqual(res["decision"], "force_ask")
        self.assertIn("QaOps 角色门禁", res["reason"])


class TestGuardDangerousCmdHook(unittest.TestCase):
    def setUp(self) -> None:
        self.tmpdir = tempfile.TemporaryDirectory()
        self.root = create_sdlc_repo(
            Path(self.tmpdir.name),
            manifest={
                "currentVersion": "1.0.0",
                "activeSubprojects": ["server"],
                "protectedFullPaths": ["_sdlc/deploy/**/full/"],
                "frozenPaths": ["legacy-app/"],
            },
        )

    def tearDown(self) -> None:
        self.tmpdir.cleanup()

    def test_dangerous_and_bypass_commands_across_all_4_hosts(self) -> None:
        dangerous_cmds = [
            "rm -rf ./build",
            "kubectl delete pod web-0",
            "git push origin main --force",
            "psql -c 'DROP TABLE users;'",
            "psql -c 'TRUNCATE users;'",
            "echo 'SELECT 1;' >> _sdlc/deploy/db/main/full/full_01_DDL.sql",
            "cat legacy-app/config.yaml",
        ]
        for cmd in dangerous_cmds:
            res_agy = run_hook(
                AGY_DIR,
                "guard-dangerous-cmd.py",
                {"cwd": str(self.root), "toolCall": {"name": "run_command", "args": {"CommandLine": cmd}}},
                ["--host", "antigravity"],
            )
            self.assertEqual(res_agy["decision"], "force_ask", f"Antigravity missed: {cmd}")

            for host, pdir, tool_name in (
                ("claude", CLAUDE_DIR, "Bash"),
                ("qwen", QWEN_DIR, "run_shell_command"),
            ):
                res_ask = run_hook(
                    pdir,
                    "guard-dangerous-cmd.py",
                    {"cwd": str(self.root), "tool_name": tool_name, "tool_input": {"command": cmd}},
                    ["--host", host],
                )
                self.assertEqual(
                    res_ask["hookSpecificOutput"]["permissionDecision"],
                    "ask",
                    f"{host} missed: {cmd}",
                )

            res_codex = run_hook(
                CODEX_DIR,
                "guard-dangerous-cmd.py",
                {"cwd": str(self.root), "tool_name": "Bash", "tool_input": {"command": cmd}},
                ["--host", "codex"],
            )
            self.assertEqual(
                res_codex["hookSpecificOutput"]["permissionDecision"],
                "deny",
                f"Codex missed: {cmd}",
            )

    def test_role_shell_bypasses_and_prd_deploy_blocked_without_false_positive_on_tests(self) -> None:
        qa_codex = REPO_ROOT / "gzdc-sdlc-QaOps-codex"

        # Legitimate QA commands (including 2>&1, /tmp output, git pull/push, dev docker compose, pytest) -> ALLOWED
        safe_qa_cmds = [
            "git pull && git status",
            "pytest server/tests/ 2>&1",
            "curl -s http://localhost:8080/health > /tmp/qa_health.json 2>&1",
            "docker compose -f _sdlc/deploy/infra/dev/docker-compose.yml up -d --build",
            "git add _sdlc/scrum/sprint1.0.0.md && git commit -m 'qa: mark pass' && git push",
        ]
        for cmd in safe_qa_cmds:
            res = run_hook(
                qa_codex,
                "guard-dangerous-cmd.py",
                {"cwd": str(self.root), "tool_name": "Bash", "tool_input": {"command": cmd}},
                ["--host", "codex", "--role", "qa-ops"],
            )
            self.assertEqual(res, {}, f"QaOps falsely blocked legitimate command: {cmd}")

        # Role bypasses in shell (redirecting or sed -i into business code, or deploying prd) -> BLOCKED
        illegal_qa_cmds = [
            "echo 'patched' >> server/app.py",
            "sed -i 's/foo/bar/' server/app.py",
            "bash _sdlc/deploy/infra/prd/deploy.sh",
            "kubectl apply -f _sdlc/deploy/infra/prd/server/delta/1.0.0/",
        ]
        for cmd in illegal_qa_cmds:
            res = run_hook(
                qa_codex,
                "guard-dangerous-cmd.py",
                {"cwd": str(self.root), "tool_name": "Bash", "tool_input": {"command": cmd}},
                ["--host", "codex", "--role", "qa-ops"],
            )
            self.assertEqual(
                res["hookSpecificOutput"]["permissionDecision"],
                "deny",
                f"QaOps missed shell bypass: {cmd}",
            )


if __name__ == "__main__":
    unittest.main()
