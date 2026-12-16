#!/usr/bin/env python3
"""Zero-dependency installer/uninstaller for gzdc-sdlc-Developer-codex (OpenAI Codex CLI & Desktop).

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
MARKER_SUBSTR = "gzdc-sdlc-Developer-codex"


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
        hooks_file.write_text(json.dumps(cleaned, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        return hooks_file

    tpl_raw = (PLUGIN_ROOT / "hooks.json").read_text(encoding="utf-8")
    rendered = json.loads(
        tpl_raw.replace("./scripts/", str(SCRIPTS_DIR).replace("\\", "/") + "/")
    )
    events_map = rendered.get("hooks", rendered) if isinstance(rendered, dict) else {}
    for event_name, groups in events_map.items():
        cleaned.setdefault(event_name, []).extend(groups)

    hooks_file.parent.mkdir(parents=True, exist_ok=True)
    hooks_file.write_text(json.dumps(cleaned, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return hooks_file


def main() -> None:
    parser = argparse.ArgumentParser(description="Install or uninstall gzdc-sdlc-Developer-codex into Codex.")
    scope = parser.add_mutually_exclusive_group()
    scope.add_argument("--global", dest="is_global", action="store_true", help="Install into ~/.codex (default)")
    scope.add_argument("--project", type=Path, help="Install into <project>/.codex")
    parser.add_argument("--uninstall", action="store_true", help="Remove gzdc-sdlc-Developer-codex skills, agents, and hooks")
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
        print(f"[gzdc-sdlc-developer-codex] Uninstalled skills, agents, and hooks from {codex_dir} ({hooks_file}).")
        return

    for sdir in skill_dirs:
        link_or_copy(sdir, codex_dir / "skills" / sdir.name)
    for afile in agent_files:
        link_or_copy(afile, codex_dir / "agents" / afile.name)
    hooks_file = merge_hooks(codex_dir, uninstall=False)

    print(f"[gzdc-sdlc-developer-codex] Installed into {codex_dir}:")
    print(f"  - {len(skill_dirs)} skills  -> {codex_dir / 'skills'}")
    print(f"  - {len(agent_files)} agents  -> {codex_dir / 'agents'}")
    print(f"  - hooks     -> {hooks_file}")
    print("Tip: Run `/hooks` once inside Codex CLI to review and trust the newly registered local hooks.")


if __name__ == "__main__":
    main()
