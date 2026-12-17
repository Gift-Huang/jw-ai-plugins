---
description: Workspace Git branching (dev-first) and single-core build verification rules for jw-ai-plugins.
---

# jw-ai-plugins Workspace Rules

## 1. Git Branch Discipline (`dev` First)
- **Default Development Branch**: Before making edits or creating commits, check `git branch --show-current` and ensure you are working on the `dev` branch (`git checkout dev`).
- **No Direct Commits to `main`**: Commit and push ongoing changes to `dev` (`origin/dev`). Never commit directly to `main`, and only merge/fast-forward `dev` into `main` (and push `origin/main`) when the user explicitly asks to release or align `main`.

## 2. Single-Source Core & 16-Target Sync
- **Edit Only Source Files**: Never manually edit generated plugin directories (`gzdc-sdlc-*`), `.claude-plugin/marketplace.json`, or `.agents/plugins/marketplace.json`. Make all changes in `core/gzdc-sdlc/` or `scripts/build_targets.py`.
- **Mandatory Pre-Commit Verification**: After modifying `core/gzdc-sdlc/` or `scripts/build_targets.py`, always rebuild and verify before committing:
  1. `python3 scripts/build_targets.py`
  2. `python3 scripts/build_targets.py --check`
  3. `python3 -m unittest discover -s tests -v`
