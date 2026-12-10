---
name: ha-entities
description: Add or change Home Assistant entities in this integration (sensor, binary_sensor, switch, number, select, button, light, climate, cover, media_player, update...) using the EntityDescription + coordinator pattern, including controls that write to the device. Use when adding entities or a new platform.
---

# Add / change entities

## Checklist (every change)
1. Data reachable from `coordinator.data` (else extend `api.py` + coordinator first).
2. Description in `<platform>.py`: `key`, `translation_key`, device_class/unit/state_class/entity_category, `value_fn` (and `set_fn` for controls). Unique id = `<device_id>_<key>` via the base entity — **never rename an existing key**.
3. New platform → add to `PLATFORMS` in `__init__.py`; module sets `PARALLEL_UPDATES = 0` (read-only) or `1` (writes to a device that dislikes concurrency).
4. Names: `entity.<platform>.<translation_key>.name` in strings.json **and** translations/en.json (identical) **and** lt.json. Enum states: `state` sub-keys. Icons: optional `icons.json`.
5. Tests: state values, unavailable on failure, writes call the client with the right args.
6. `python scripts/check.py --tests`.

## Read the reference for the platform you touch (only that one)
- Read-only values (sensor, binary_sensor, enum/timestamp sensors): `references/read-only.md`
- Controls (switch, number, select, button) and the write pattern: `references/controls.md`
- Anything else (light, climate, cover, media_player, update, event): `references/other-platforms.md`

## Non-negotiables
- Entities hold no state of their own; derive from `coordinator.data`.
- `available` falls back to the coordinator; override only to add "and my key is present".
- Attributes: avoid big/changing `extra_state_attributes` (recorder bloat) — make a separate diagnostic sensor instead.
- Optional per-device features: create the entity only if the device reports the capability.
