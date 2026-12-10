---
name: ha-release
description: Cut a release of this Home Assistant integration - version bump, commit, annotated tag, push, GitHub release with house-style notes.
argument-hint: "[patch|minor|major|X.Y.Z] [one-line summary]"
disable-model-invocation: true
---

# Release

Arguments: `$ARGUMENTS` (default: version type from the changes, summary from the commits since the last tag).
Notes format, SemVer rules and title style: `.claude/skills/ha-docs/SKILL.md` › "Release notes and tagging" — read that section.

1. Working tree clean except intended changes; `git fetch --tags`; last tag `git describe --tags --abbrev=0`; review `git log <last>..HEAD` and `git diff --stat <last> HEAD -- custom_components` (only `custom_components/` reaches users).
2. `python scripts/check.py --tests` must pass. Stop on failure.
3. New version per SemVer rules; `git tag -l vX.Y.Z` must be empty. **Never move or recreate an existing tag** (HACS keys updates on the version name).
4. Edit `custom_components/*/manifest.json` `"version"`. README has no version history (it links to Releases) — but update README if features/entities/options changed (`/ha-docs`). Add a dated entry to local CHANGES.md if it exists.
5. Show the user: version, title, release notes draft. On approval:
   `git commit -am "vX.Y.Z: <summary>"` → `git tag -a vX.Y.Z -m "vX.Y.Z: <summary>"` → `git push` → `git push origin vX.Y.Z`.
6. `gh release create vX.Y.Z --title "vX.Y.Z — <summary>" --notes-file <file>` (write notes to a temp file; never `--generate-notes`). Confirm it is marked Latest (`gh release list --limit 1`) and that CI on the tag commit is green (`gh run list --limit 1`, `gh run watch`).
