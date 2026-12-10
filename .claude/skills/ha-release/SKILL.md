---
name: ha-release
description: Cut a release of this Home Assistant integration - version bump, README history, commit, tag, push, GitHub release.
argument-hint: "[patch|minor|major|X.Y.Z] [one-line summary]"
disable-model-invocation: true
---

# Release

Arguments: `$ARGUMENTS` (default: patch, summary from the commits since the last tag).

1. `git status --porcelain` must be clean except intended changes; `git fetch --tags`; last tag: `git describe --tags --abbrev=0`.
2. `python scripts/check.py --tests` must pass. Stop on failure.
3. Compute the new version (semver from the last tag). It must not exist as a tag (`git tag -l vX.Y.Z`). **Never move or recreate an existing tag** — HACS keys updates on the version name.
4. Edit:
   - `custom_components/*/manifest.json` → `"version": "X.Y.Z"`.
   - README.md › Version history: add `- **X.Y.Z** – <summary>` at the top, keep only the last three entries.
   - CHANGES.md (local): dated entry with what/why.
5. Show the user the diff summary and the commit message `vX.Y.Z: <summary>`; on approval:
   `git commit -am "vX.Y.Z: <summary>"` → `git tag vX.Y.Z` → ask before `git push && git push origin vX.Y.Z`.
6. After push: `gh release create vX.Y.Z --title "vX.Y.Z" --notes "<user-facing notes>"` (HACS shows release notes). Then `gh run list --limit 1` to confirm CI started; report its URL.
