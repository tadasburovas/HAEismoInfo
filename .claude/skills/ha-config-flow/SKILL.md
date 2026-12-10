---
name: ha-config-flow
description: Change this Home Assistant integration's config flow - new fields, multi-step setup, options, reauth, reconfigure, or discovery (zeroconf, dhcp, ssdp, usb, bluetooth). Use whenever config_flow.py, setup fields, or the config entry data shape changes.
---

# Config flow changes

The template already has: `user`, `reconfigure`, `reauth` + `reauth_confirm`, options (`scan_interval`), shared `_async_validate`. Extend, don't rewrite.

## Rules
- Validate by actually connecting (`_async_validate`); map errors to `cannot_connect` / `invalid_auth` / `unknown`. Each error and abort reason must exist in strings.json (check.py verifies).
- `async_set_unique_id(<stable id>)` before creating; `_abort_if_unique_id_configured()`; in reconfigure/reauth `_abort_if_unique_id_mismatch(reason="wrong_device")`.
- `entry.data` = what's needed to connect; `entry.options` = user preferences. Options change → reload listener already in `__init__.py`.
- Secrets use `TextSelector(TextSelectorConfig(type=TextSelectorType.PASSWORD))`. Dropdowns use `SelectSelector`; numbers `NumberSelector` (returns float → cast).
- Every field gets `data` label and, if not obvious, `data_description` in strings + en + lt.
- **Changing the shape of entry.data** → bump `VERSION`/`MINOR_VERSION` and add `async_migrate_entry` in `__init__.py` (test it with an old-format MockConfigEntry).

## Discovery (local devices) – only if the device advertises itself
1. manifest.json: `"zeroconf": ["_x._tcp.local."]` or `"dhcp": [{"macaddress": "AABBCC*"}]` / `"ssdp"`.
2. `async_step_zeroconf(self, info: ZeroconfServiceInfo)` (or `dhcp`/`ssdp`): get stable id → `await self.async_set_unique_id(id)`; `self._abort_if_unique_id_configured(updates={CONF_HOST: info.host})` (keeps IP fresh for existing entries).
3. Store host in `self._discovered`, set `self.context["title_placeholders"] = {"name": ...}`, go to `async_step_discovery_confirm` (form, with credentials fields if auth needed).
4. strings: `config.flow_title` `"{name}"`, `step.discovery_confirm`.
5. Tests: discovery creates entry; discovery of a known device updates host and aborts `already_configured`.

## Multi-step / hub with children
Step 1 connect, step 2 pick items (`SelectSelector(multiple=True)`) stored in options so they can be changed later; keep the item fetch inside `_async_validate`-style helper with the same error mapping.

## Tests (tests/test_config_flow.py)
Every step, every error branch with recovery to success, abort reasons, options. Use `entry.start_reconfigure_flow(hass)` / `entry.start_reauth_flow(hass)`.
