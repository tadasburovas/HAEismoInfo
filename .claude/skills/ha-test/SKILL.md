---
name: ha-test
description: Set up, run, write or fix tests for this Home Assistant integration (pytest-homeassistant-custom-component), including local test environment setup on Windows. Use when tests fail, when coverage is needed for a change, or when the local test env is missing.
---

# Tests

## Run (output is already trimmed to failures)
`python scripts/check.py --tests`
Single test while iterating: `.venv/Scripts/python -m pytest -q --no-header -x tests/test_x.py::test_y` with `PYTHONPATH=scripts/winshim` on Windows.
Read only the failing test's traceback; don't open passing test files.

## One-time setup (if check.py warns the harness is missing)
Windows (PowerShell): `py -3.13 -m venv .venv; .venv\Scripts\python -m pip install -r requirements_test.txt`
Linux/macOS: `python3.13 -m venv .venv && .venv/bin/pip install -r requirements_test.txt`
HA's test harness is POSIX-only; `scripts/winshim/` (fcntl/resource stubs + socket shim) makes it run natively on Windows. If a new HA version breaks the shim, CI on Linux remains the source of truth.

## Patterns (conftest.py already provides `mock_client`, `config_entry`, `init_integration`, `load_fixture`)
- Integration behaviour: drive `mock_client` (`.return_value`, `.side_effect`), assert on `hass.states` / registries. Don't patch HA internals.
- api.py: `aioclient_mock.get(url, json=..., status=..., exc=...)` with `async_get_clientsession(hass)`.
- Polling/time: `await coordinator.async_refresh()`; for interval logic use `freezer.tick(timedelta(...))` + `async_fire_time_changed(hass)` + `await hass.async_block_till_done()`.
- Writes: `mock_client.async_set_x.assert_awaited_once_with(...)`; error path → `pytest.raises(HomeAssistantError)`.
- Services: `await hass.services.async_call("switch", "turn_on", {"entity_id": eid}, blocking=True)`.
- Regression first: reproduce a reported bug with a fixture from the real payload, see it fail, then fix.
- Entity ids follow `<platform>.<device_name>_<translated name>` (device "Test Device" in conftest).

## Coverage
Aim: every config-flow branch, setup success/retry/auth-fail, each platform's value + unavailable path, every write + its error, diagnostics redaction.
