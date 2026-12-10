---
name: ha-debug
description: Diagnose a bug reported from a real Home Assistant install of this integration (errors in logs, wrong/unavailable entities, HTTP errors from the device, setup retry loops). Use when the user brings a log excerpt, diagnostics file, issue, or "it doesn't work on my device".
argument-hint: "[log excerpt | issue URL | symptom]"
---

# Debug a real-device problem

1. **Evidence, not guesses.** Ask for (whichever is missing): the log lines with the traceback (debug logging snippet is in README › Troubleshooting), the diagnostics JSON, HA version, integration version, device model/firmware. If the Home Assistant MCP server is connected, read the entity states/logs from it instead of asking.
   Large logs/diagnostics: hand them to the `ha-api-scout` agent to extract the relevant lines rather than reading them whole.
2. **Locate.** Map the traceback to a layer: api.py (transport/parsing), coordinator (error mapping), entity (value_fn), config flow. Read only that file.
3. **Reproduce against the device** if reachable: `python tools/live_api_check.py --save bug_<short>` (read-only). Compare with existing fixtures.
4. **Regression test first** (`/ha-test` patterns) using the captured/scrubbed payload; confirm it fails.
5. **Fix** at the right layer (parsing tolerance in api.py; availability/recovery in coordinator; never swallow errors silently — log once at warning, then debug).
6. `python scripts/check.py --tests`; add a line to CHANGES.md (cause → fix). Release via `/ha-release` when the user wants it.

Typical causes seen in this family of integrations: device returns HTTP 500 on a no-op write or while a setting is greyed out; strings instead of numbers / empty strings for null; one entry's failure leaking into a shared coordinator; options not applied because the entry wasn't reloaded.
