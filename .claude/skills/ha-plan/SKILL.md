---
name: ha-plan
description: Research the device/service API and fill PLAN.md (API facts, unique-id strategy, entity map, polling/errors, config flow) for this Home Assistant integration, then adapt api.py and fixtures. Use at the start of a new integration, or before a feature that needs API calls not yet in PLAN.md.
argument-hint: "[docs URL | host | what to add]"
---

# Plan an integration (or a new feature)

Goal: decisions made once, written down, so later sessions read one PLAN.md section instead of re-researching.

## 1. Gather inputs (ask only what is missing)
Docs URL or API spec, how to reach a real device/account (env var names, never paste secrets into chat), what the user wants to see/control in HA.

## 2. Probe the API through the `ha-api-scout` agent
Delegate; do not fetch docs or dump payloads in the main context. Brief it with: sources, the questions below, and that it must save raw samples to `tests/fixtures/` and stay read-only.
Questions to answer:
- Endpoints for: identity (stable serial/MAC/account id), state, each control.
- Auth scheme, token lifetime/refresh, rate limits, local vs cloud.
- Push available (websocket/SSE/MQTT/long-poll)? → `*_push` iot_class and a push coordinator instead of polling.
- One request returns everything, or per-item calls? (If one response serves many entries, consider one shared coordinator — see HAEismoInfo-style design.)
- Value types/units/nulls/empty strings, enums and their full value lists.

## 3. Write PLAN.md sections 2–6
Keep each section tight; tables over prose. In the entity map choose for each row:
- platform (sensor / binary_sensor / switch / number / select / button / …), `device_class`, `state_class`, unit, `entity_category` (diagnostic/config), `entity_registry_enabled_default=False` for noisy/rare ones.
- Prefer HA device classes and units over custom strings; enums → `SensorDeviceClass.ENUM` with `options`.

## 4. Confirm with the user
Show the entity map and unique-id choice; these are expensive to change after release (unique_ids are permanent).

## 5. Apply to code
- Replace TODO endpoints in `api.py`; parse into typed dataclasses when the payload is non-trivial.
- Update `tests/fixtures/*.json` from scout output (scrubbed) and `tests/test_api.py`.
- Then implement platforms with `/ha-entities`.
- Run `python scripts/check.py --tests`.
