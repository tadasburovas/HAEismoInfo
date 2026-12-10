# Eismo Info — Home Assistant custom integration

Domain `eismoinfo` · `cloud_polling` · public API, no auth · repo `tadasburovas/HAEismoInfo`.
Lithuanian road weather stations (KOS) from `https://eismoinfo.lt/weather-conditions-service`; one config entry per station.
API facts and history: `PLAN.md` / `CHANGES.md` (local, gitignored) – read only the section you need.

## Layout
- `custom_components/eismoinfo/api.py` – client + `Station` dataclass; all values arrive as strings or null/""
- `coordinator.py` – **one shared coordinator for all entries** (the API always returns every station); keeps a station's last values for `STALE_AFTER` before it goes unavailable
- `__init__.py` – shared-coordinator lifecycle under an `asyncio.Lock`, fastest requested scan interval wins, Repairs issue when a station disappears, stale device cleanup after reconfigure
- `entity.py` (`resolve_device_name`), `sensor.py`, `binary_sensor.py` (road hazard), `diagnostics.py`
- `config_flow.py` – station dropdown sorted by distance from home, reconfigure, options (name, scan interval)
- `tests/fixtures/weather-conditions.json` + `aioclient_mock` on `API_URL`

## Rules
- The coordinator has `config_entry=None` on purpose; don't tie it to one entry. Setup/unload of entries must stay race-free (lock).
- Parsing must tolerate null/empty strings/missing fields; add the odd payload to the fixture with a test.
- unique_id = station id; never change entity unique_ids.
- strings.json = translations/en.json, plus lt.json complete (including `issues`).
- Releases via `/ha-release`; never move a pushed tag (a lesson recorded in CHANGES.md).
- README and release notes follow `/ha-docs`, in English **and** Lithuanian (same sections, changed together); code in English; talk to the user in Lithuanian.

## Verify
`python scripts/check.py --tests` (works on Windows via `scripts/winshim`). CI: hassfest, HACS, ruff, pytest.
