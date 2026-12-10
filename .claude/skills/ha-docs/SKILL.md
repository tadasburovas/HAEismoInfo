---
name: ha-docs
description: Write or restructure this Home Assistant integration's user documentation (README.md) and release notes to the shared house style, based on the HA docs quality-scale rules. Use when the README is created, a feature/entity/option changes, or docs are reviewed.
---

# Documentation style

Applies to every integration in this family so the repos read the same. README is for **users**; developer internals go in a collapsed `<details>` block under "Technical details".

## Languages
- International integrations: English only.
- Integrations for a Lithuanian audience: full English, then `---` and a full `# Lietuviškai` section with the **same sections in the same order** (translated headings, see `references/readme-structure.md`). Every change is made in both languages in the same commit.
- New projects: propose one of the two and ask the user.

## README rules
- Follow `references/readme-structure.md` exactly: section order, heading levels (`#` title, `##` sections, `###` subsections), section names. Omit a section only when it truly does not apply (e.g. no Options).
- Facts only from code/manifest/hacs.json (min HA version = `hacs.json` `homeassistant`); never claim untested devices work — say "should work, untested".
- No version annotations in headings or text ("new in v0.3.0") — history lives in GitHub Releases. README links there under "Changelog".
- Menu paths in bold with arrows: **Settings → Devices & services → Add integration**. Use `→`, not `->` or `--`; en dash `–` for ranges/asides.
- Entities: one table, columns `Entity | Type | Description | Default` (Default = ✅ enabled / ❌ disabled by default; mark diagnostic ones in Description).
- Examples: realistic YAML (automation and/or dashboard card) with entity ids that match what the integration creates.
- Keep it scannable: short paragraphs, lists, tables; no walls of prose. Long background → `<details>`.

## Release notes and tagging
Used by `/ha-release`:
- SemVer. patch = fixes, docs/brand shipped in the package; minor = new entities/options/features; major = anything that needs user action (removed entities, changed unique ids, new required config).
- Commit message `vX.Y.Z: <summary>`; annotated tag `git tag -a vX.Y.Z -m "vX.Y.Z: <summary>"`. Never move or recreate a pushed tag.
- GitHub release title `vX.Y.Z — <summary>` (em dash; summary ≤ 60 chars, sentence case, user-facing).
- Body:
  ```
  <1–2 sentences: what changes for the user and why it matters.>

  ### Added
  - ...
  ### Changed
  - ...
  ### Fixed
  - ...
  ### Upgrade notes
  - only when the user must do something
  ```
  Omit empty headings. Lithuanian-audience repos: the English block, then `---`, then the same in Lithuanian (`### Nauja`, `### Pakeista`, `### Pataisyta`, `### Atnaujinimo pastabos`).
