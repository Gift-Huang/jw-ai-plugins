"""End-to-end unit tests for multi-host gzdc-sdlc targets (Antigravity, Claude Code, Codex)."""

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

    def test_no_unresolved_template_tokens_in_targets(self) -> None:
        for target_dir in (AGY_DIR, CLAUDE_DIR, CODEX_DIR):
            for path in target_dir.rglob("*"):
                if path.is_file() and path.suffix in (".md", ".json", ".toml", ".tpl"):
                    text = path.read_text(encoding="utf-8")
                    self.assertIsNone(
                        UNRESOLVED_TOKEN_RE.search(text),
                        f"Unresolved placeholder found in {path}",
                    )

    def test_antigravity_manifests(self) -> None:
        pjson = json.loads((AGY_DIR / "plugin.json").read_text(encoding="utf-8"))
        self.assertEqual(pjson["name"], "gzdc-sdlc-antigravity")
        self.assertTrue((AGY_DIR / pjson["logo"]).is_file())
        hjson = json.loads((AGY_DIR / "hooks.json").read_text(encoding="utf-8"))
        self.assertIn("sdlc-session-context", hjson)
        self.assertIn("guard-sdlc-paths", hjson)
        self.assertIn("guard-dangerous-cmd", hjson)

    def test_claude_manifests_and_marketplace(self) -> None:
        pjson = json.loads((CLAUDE_DIR / ".claude-plugin" / "plugin.json").read_text(encoding="utf-8"))
        self.assertEqual(pjson["name"], "gzdc-sdlc-claude")
        self.assertNotIn("hooks", pjson, "Claude plugin.json must not duplicate hooks/hooks.json")

        hjson = json.loads((CLAUDE_DIR / "hooks" / "hooks.json").read_text(encoding="utf-8"))
        self.assertIn("hooks", hjson)
        self.assertIn("SessionStart", hjson["hooks"])
        self.assertIn("PreToolUse", hjson["hooks"])

        mjson = json.loads((REPO_ROOT / ".claude-plugin" / "marketplace.json").read_text(encoding="utf-8"))
        self.assertEqual(mjson["plugins"][0]["name"], "gzdc-sdlc-claude")
        self.assertEqual(mjson["plugins"][0]["source"], "./gzdc-sdlc-claude")

    def test_codex_manifests_toml_agents_and_installer(self) -> None:
        pjson = json.loads((CODEX_DIR / ".codex-plugin" / "plugin.json").read_text(encoding="utf-8"))
        self.assertEqual(pjson["name"], "gzdc-sdlc-codex")
        self.assertEqual(pjson["skills"], "./skills/")
        self.assertEqual(pjson["hooks"], "./hooks.json")
        self.assertIn("interface", pjson)
        self.assertIn("author", pjson)

        hjson = json.loads((CODEX_DIR / "hooks.json").read_text(encoding="utf-8"))
        self.assertIn("hooks", hjson)

        mjson = json.loads((REPO_ROOT / ".agents" / "plugins" / "marketplace.json").read_text(encoding="utf-8"))
        self.assertEqual(mjson["name"], "jw-ai-plugins")
        self.assertEqual(mjson["plugins"][0]["name"], "gzdc-sdlc-codex")
        self.assertEqual(mjson["plugins"][0]["source"]["path"], "./gzdc-sdlc-codex")

        toml_files = sorted((CODEX_DIR / "agents").glob("*.toml"))
        self.assertEqual(len(toml_files), 3)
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
            # Pre-populate a custom user hook to verify non-destructive merge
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
                [sys.executable, "-B", str(CODEX_DIR / "install.py"), "--project", str(proj)],
                check=True,
                capture_output=True,
                text=True,
            )
            self.assertEqual(len(list((codex_cfg / "skills").glob("gzdc-sdlc-*"))), 7)
            self.assertEqual(len(list((codex_cfg / "agents").glob("gzdc-*.toml"))), 3)
            merged_hooks = json.loads((codex_cfg / "hooks.json").read_text(encoding="utf-8"))
            self.assertEqual(len(merged_hooks["SessionStart"]), 2)
            self.assertIn("PreToolUse", merged_hooks)

            subprocess.run(
                [
                    sys.executable,
                    "-B",
                    str(CODEX_DIR / "install.py"),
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
    def test_non_sdlc_repo_stays_standby_across_all_hosts(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            res_agy = run_hook(AGY_DIR, "session-context.py", {"cwd": tmp}, ["--host", "antigravity"])
            msg_agy = res_agy["injectSteps"][0]["systemMessage"]["systemMessage"]
            self.assertIn("待命状态", msg_agy)

            for host, pdir in (("claude", CLAUDE_DIR), ("codex", CODEX_DIR)):
                res = run_hook(pdir, "session-context.py", {"cwd": tmp}, ["--host", host])
                msg = res["hookSpecificOutput"]["additionalContext"]
                self.assertIn("待命状态", msg)
                self.assertNotIn("7 条核心铁律", msg)

    def test_sdlc_repo_injects_context_and_rules_per_host(self) -> None:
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

            res_agy = run_hook(AGY_DIR, "session-context.py", {"cwd": str(root)}, ["--host", "antigravity"])
            msg_agy = res_agy["injectSteps"][0]["systemMessage"]["systemMessage"]
            self.assertIn("1.2.0", msg_agy)
            self.assertIn("server, web", msg_agy)
            self.assertIn("legacy/", msg_agy)
            self.assertIn("sprint1.2.0.md", msg_agy)
            self.assertIn("命名告警", msg_agy)

            for host, pdir, expected_mcp in (
                ("claude", CLAUDE_DIR, ".mcp.json"),
                ("codex", CODEX_DIR, ".codex/config.toml"),
            ):
                res = run_hook(pdir, "session-context.py", {"cwd": str(root)}, ["--host", host])
                ctx = res["hookSpecificOutput"]["additionalContext"]
                self.assertIn("1.2.0", ctx)
                self.assertIn("7 条核心铁律", ctx)
                self.assertIn(expected_mcp, ctx)

    def test_outline_ref_and_split_brain_warning(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = create_sdlc_repo(Path(tmp), manifest={"currentVersion": "0.1.0"})
            scrum = root / "_sdlc" / "scrum"
            scrum.mkdir(parents=True)
            (scrum / "_ref.md").write_text("Outline MCP: https://outline.example.com\n", encoding="utf-8")
            (scrum / "sprint0.1.0.md").write_text("# Residual\n", encoding="utf-8")

            res = run_hook(AGY_DIR, "session-context.py", {"cwd": str(root)}, ["--host", "antigravity"])
            msg = res["injectSteps"][0]["systemMessage"]["systemMessage"]
            self.assertIn("Outline", msg)
            self.assertIn("双源告警", msg)


class TestGuardSdlcPathsHook(unittest.TestCase):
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

    def test_non_sdlc_repo_allowed(self) -> None:
        with tempfile.TemporaryDirectory() as plain:
            payload = {
                "cwd": plain,
                "toolCall": {"name": "write_file", "args": {"Path": os.path.join(plain, "a.py")}},
            }
            res = run_hook(AGY_DIR, "guard-sdlc-paths.py", payload, ["--host", "antigravity", "--mode", "write"])
            self.assertEqual(res["decision"], "allow")

    def test_antigravity_frozen_ref_and_full_protection(self) -> None:
        target = str(self.root / "legacy-app" / "main.py")
        for mode in ("read", "write"):
            payload = {
                "cwd": str(self.root),
                "toolCall": {"name": "read_file" if mode == "read" else "edit_file", "args": {"Path": target}},
            }
            res = run_hook(AGY_DIR, "guard-sdlc-paths.py", payload, ["--host", "antigravity", "--mode", mode])
            self.assertEqual(res["decision"], "force_ask")

        scrum = self.root / "_sdlc" / "scrum"
        scrum.mkdir(parents=True)
        (scrum / "_ref.md").write_text("Outline ref\n", encoding="utf-8")
        res_split = run_hook(
            AGY_DIR,
            "guard-sdlc-paths.py",
            {
                "cwd": str(self.root),
                "toolCall": {"name": "write_file", "args": {"Path": str(scrum / "sprint1.0.0.md")}},
            },
            ["--host", "antigravity", "--mode", "write"],
        )
        self.assertEqual(res_split["decision"], "force_ask")

        full_file = self.root / "_sdlc" / "deploy" / "db" / "main" / "full" / "full_01_DDL.sql"
        res_stub = run_hook(
            AGY_DIR,
            "guard-sdlc-paths.py",
            {
                "cwd": str(self.root),
                "toolCall": {
                    "name": "write_file",
                    "args": {"Path": str(full_file), "Content": "-- Initial stub\n"},
                },
            },
            ["--host", "antigravity", "--mode", "write"],
        )
        self.assertEqual(res_stub["decision"], "allow")

        res_sql = run_hook(
            AGY_DIR,
            "guard-sdlc-paths.py",
            {
                "cwd": str(self.root),
                "toolCall": {
                    "name": "write_file",
                    "args": {"Path": str(full_file), "Content": "CREATE TABLE t (id INT);\n"},
                },
            },
            ["--host", "antigravity", "--mode", "write"],
        )
        self.assertEqual(res_sql["decision"], "force_ask")

    def test_claude_code_read_glob_and_write_protection(self) -> None:
        # Glob pattern targeting frozen subproject without explicit 'path' field
        glob_payload = {
            "cwd": str(self.root),
            "tool_name": "Glob",
            "tool_input": {"pattern": "legacy-app/**/*.py"},
        }
        res_glob = run_hook(CLAUDE_DIR, "guard-sdlc-paths.py", glob_payload, ["--host", "claude", "--mode", "read"])
        self.assertEqual(res_glob["hookSpecificOutput"]["permissionDecision"], "ask")

        # Write to full/ baseline
        full_file = str(self.root / "_sdlc" / "deploy" / "db" / "main" / "full" / "full_01_DDL.sql")
        write_payload = {
            "cwd": str(self.root),
            "tool_name": "Write",
            "tool_input": {"file_path": full_file, "content": "ALTER TABLE users ADD COLUMN age INT;"},
        }
        res_write = run_hook(CLAUDE_DIR, "guard-sdlc-paths.py", write_payload, ["--host", "claude", "--mode", "write"])
        self.assertEqual(res_write["hookSpecificOutput"]["permissionDecision"], "ask")

    def test_codex_apply_patch_protection_and_env_override(self) -> None:
        # 1. Comment-only bootstrap stub via apply_patch Add File -> allowed
        stub_patch = (
            "*** Begin Patch\n"
            "*** Add File: _sdlc/deploy/db/main/full/full_01_DDL.sql\n"
            "+-- Initial DDL baseline\n"
            "+-- Version: 0.1.0\n"
            "*** End Patch\n"
        )
        res_stub = run_hook(
            CODEX_DIR,
            "guard-sdlc-paths.py",
            {"cwd": str(self.root), "tool_name": "apply_patch", "tool_input": {"command": stub_patch}},
            ["--host", "codex", "--mode", "write"],
        )
        self.assertEqual(res_stub, {})

        # 2. Substantive SQL edit to full/ via apply_patch -> denied
        sql_patch = (
            "*** Begin Patch\n"
            "*** Update File: _sdlc/deploy/db/main/full/full_01_DDL.sql\n"
            "@@\n"
            "+CREATE TABLE orders (id INT PRIMARY KEY);\n"
            "*** End Patch\n"
        )
        res_deny = run_hook(
            CODEX_DIR,
            "guard-sdlc-paths.py",
            {"cwd": str(self.root), "tool_name": "apply_patch", "tool_input": {"command": sql_patch}},
            ["--host", "codex", "--mode", "write"],
        )
        self.assertEqual(res_deny["hookSpecificOutput"]["permissionDecision"], "deny")

        # 3. Parent process GZDC_SDLC_ALLOW_PROTECTED=1 override -> allowed
        res_override = run_hook(
            CODEX_DIR,
            "guard-sdlc-paths.py",
            {"cwd": str(self.root), "tool_name": "apply_patch", "tool_input": {"command": sql_patch}},
            ["--host", "codex", "--mode", "write"],
            env_overrides={"GZDC_SDLC_ALLOW_PROTECTED": "1"},
        )
        self.assertEqual(res_override, {})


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

    def test_dangerous_and_bypass_commands_across_all_hosts(self) -> None:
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

            res_claude = run_hook(
                CLAUDE_DIR,
                "guard-dangerous-cmd.py",
                {"cwd": str(self.root), "tool_name": "Bash", "tool_input": {"command": cmd}},
                ["--host", "claude"],
            )
            self.assertEqual(
                res_claude["hookSpecificOutput"]["permissionDecision"],
                "ask",
                f"Claude missed: {cmd}",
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

    def test_safe_commands_allowed_across_all_hosts(self) -> None:
        for cmd in ("git status", "python3 -m unittest discover -s tests", "ls -la _sdlc/scrum"):
            res_agy = run_hook(
                AGY_DIR,
                "guard-dangerous-cmd.py",
                {"cwd": str(self.root), "toolCall": {"name": "run_command", "args": {"CommandLine": cmd}}},
                ["--host", "antigravity"],
            )
            self.assertEqual(res_agy["decision"], "allow")

            res_claude = run_hook(
                CLAUDE_DIR,
                "guard-dangerous-cmd.py",
                {"cwd": str(self.root), "tool_name": "Bash", "tool_input": {"command": cmd}},
                ["--host", "claude"],
            )
            self.assertEqual(res_claude["hookSpecificOutput"]["permissionDecision"], "allow")

            res_codex = run_hook(
                CODEX_DIR,
                "guard-dangerous-cmd.py",
                {"cwd": str(self.root), "tool_name": "Bash", "tool_input": {"command": cmd}},
                ["--host", "codex"],
            )
            self.assertEqual(res_codex, {})


if __name__ == "__main__":
    unittest.main()
