"""Tests for the shared coordinator's outage tolerance."""

from __future__ import annotations

from datetime import timedelta

import aiohttp
from homeassistant import config_entries
from homeassistant.config_entries import ConfigEntryState
from homeassistant.helpers import entity_registry as er
from homeassistant.helpers import issue_registry as ir
from homeassistant.util import dt as dt_util
from pytest_homeassistant_custom_component.common import (
    MockConfigEntry,
    async_fire_time_changed,
)

from custom_components.eismoinfo.const import (
    API_URL,
    CONF_SCAN_INTERVAL,
    CONF_STATION_ID,
    DOMAIN,
    STALE_AFTER,
)

from .common import measured_at


async def _add_station(hass, station_id: str) -> None:
    result = await hass.config_entries.flow.async_init(
        DOMAIN, context={"source": config_entries.SOURCE_USER}
    )
    await hass.config_entries.flow.async_configure(result["flow_id"], {CONF_STATION_ID: station_id})
    await hass.async_block_till_done()


def _air_temp_state(hass):
    entity_id = next(
        e for e in hass.states.async_entity_ids("sensor") if e.endswith("_air_temperature")
    )
    return hass.states.get(entity_id)


async def _poll(hass, freezer, delta: timedelta) -> None:
    freezer.tick(delta)
    async_fire_time_changed(hass)
    await hass.async_block_till_done()


async def test_outage_keeps_values_until_stale(hass, aioclient_mock, stations_payload, freezer):
    """Empty/failed responses keep last values; unavailable only after STALE_AFTER."""
    aioclient_mock.get(API_URL, json=stations_payload)
    await _add_station(hass, "206")
    assert _air_temp_state(hass).state == "16.5"

    # API starts returning an empty list (the real-world outage).
    aioclient_mock.clear_requests()
    aioclient_mock.get(API_URL, json=[])

    await _poll(hass, freezer, timedelta(minutes=6))
    assert _air_temp_state(hass).state == "16.5"

    await _poll(hass, freezer, timedelta(minutes=50))
    assert _air_temp_state(hass).state == "16.5"

    await _poll(hass, freezer, STALE_AFTER)
    assert _air_temp_state(hass).state == "unavailable"

    # A total outage is not any one station's fault: no Repairs issue.
    entry = _entry_for(hass, "206")
    issue_id = f"station_unavailable_{entry.entry_id}"
    assert ir.async_get(hass).async_get_issue(DOMAIN, issue_id) is None

    # API recovers.
    aioclient_mock.clear_requests()
    aioclient_mock.get(API_URL, json=measured_at(stations_payload))
    await _poll(hass, freezer, timedelta(minutes=6))
    assert _air_temp_state(hass).state == "16.5"


async def test_stuck_station_is_unavailable_and_reported(
    hass, aioclient_mock, stations_payload, freezer
):
    """A station that keeps repeating an old measurement must not look current."""
    aioclient_mock.get(API_URL, json=stations_payload)
    await _add_station(hass, "206")
    await _add_station(hass, "157")
    stuck, other = _entry_for(hass, "206"), _entry_for(hass, "157")
    issues = ir.async_get(hass)
    issue_id = f"station_unavailable_{stuck.entry_id}"
    last_update = _entry_state(hass, stuck, "_last_update").state

    async def poll_with_206_stuck(delta: timedelta) -> None:
        now = dt_util.utcnow() + delta
        aioclient_mock.clear_requests()
        aioclient_mock.get(
            API_URL,
            json=[s for s in stations_payload if s["id"] == "206"]
            + measured_at([s for s in stations_payload if s["id"] != "206"], now),
        )
        await _poll(hass, freezer, delta)

    # Still recent enough.
    await poll_with_206_stuck(timedelta(minutes=50))
    assert _entry_air_temp(hass, stuck).state == "16.5"
    assert issues.async_get_issue(DOMAIN, issue_id) is None

    # Too old, although the API still lists the station.
    await poll_with_206_stuck(timedelta(minutes=11))
    assert _entry_air_temp(hass, stuck).state == "unavailable"
    assert _entry_state(hass, stuck, "_road_hazard").state == "unavailable"
    assert _entry_state(hass, stuck, "_last_update").state == last_update
    assert issues.async_get_issue(DOMAIN, issue_id).translation_key == "station_outdated"
    assert _entry_air_temp(hass, other).state == "17.4"

    # The station measures again.
    aioclient_mock.clear_requests()
    aioclient_mock.get(API_URL, json=measured_at(stations_payload))
    await _poll(hass, freezer, timedelta(minutes=6))
    assert _entry_air_temp(hass, stuck).state == "16.5"
    assert issues.async_get_issue(DOMAIN, issue_id) is None


async def test_station_without_timestamp_is_trusted(hass, aioclient_mock, stations_payload):
    """An unknown measurement time must not hide the values."""
    aioclient_mock.get(API_URL, json=[{**s, "surinkimo_data_unix": None} for s in stations_payload])
    await _add_station(hass, "206")
    assert _air_temp_state(hass).state == "16.5"


async def test_reload_refreshes_stale_coordinator(hass, aioclient_mock, stations_payload):
    """Reloading an entry must refetch when the station is missing from the data."""
    aioclient_mock.get(API_URL, json=stations_payload)
    await _add_station(hass, "206")
    await _add_station(hass, "157")

    coordinator = hass.data[DOMAIN]["coordinator"]
    del coordinator.data["157"]

    entry = next(
        e for e in hass.config_entries.async_entries(DOMAIN) if e.data[CONF_STATION_ID] == "157"
    )
    await hass.config_entries.async_reload(entry.entry_id)
    await hass.async_block_till_done()

    assert "157" in hass.data[DOMAIN]["coordinator"].data


def _entry_state(hass, entry, suffix: str):
    """Return the state of one entity of one specific station entry."""
    registry = er.async_get(hass)
    entity_id = next(
        e.entity_id
        for e in er.async_entries_for_config_entry(registry, entry.entry_id)
        if e.unique_id.endswith(suffix)
    )
    return hass.states.get(entity_id)


def _entry_air_temp(hass, entry):
    """Return the air temperature state of one specific station entry."""
    return _entry_state(hass, entry, "_air_temperature")


def _entry_for(hass, station_id: str):
    return next(
        e
        for e in hass.config_entries.async_entries(DOMAIN)
        if e.data[CONF_STATION_ID] == station_id
    )


def _payload_with_temp(stations_payload, station_id: str, temp: str):
    return [
        {**s, "oro_temperatura": temp} if s["id"] == station_id else s for s in stations_payload
    ]


async def test_unloading_first_entry_keeps_other_station_polling(
    hass, aioclient_mock, stations_payload, freezer
):
    """Unloading the entry that created the shared coordinator must not stop polling."""
    aioclient_mock.get(API_URL, json=stations_payload)
    await _add_station(hass, "206")
    await _add_station(hass, "157")
    other = _entry_for(hass, "157")
    assert _entry_air_temp(hass, other).state == "17.4"

    await hass.config_entries.async_unload(_entry_for(hass, "206").entry_id)
    await hass.async_block_till_done()

    aioclient_mock.clear_requests()
    aioclient_mock.get(API_URL, json=_payload_with_temp(stations_payload, "157", "3.2"))
    await _poll(hass, freezer, timedelta(minutes=6))

    assert _entry_air_temp(hass, other).state == "3.2"


async def test_options_change_keeps_other_station_polling(
    hass, aioclient_mock, stations_payload, freezer
):
    """Changing options (entry reload) on one station must not freeze the others."""
    aioclient_mock.get(API_URL, json=stations_payload)
    await _add_station(hass, "206")
    await _add_station(hass, "157")
    first = _entry_for(hass, "206")
    other = _entry_for(hass, "157")

    hass.config_entries.async_update_entry(
        first, options={**first.options, CONF_SCAN_INTERVAL: 600}
    )
    await hass.async_block_till_done()

    aioclient_mock.clear_requests()
    aioclient_mock.get(API_URL, json=_payload_with_temp(stations_payload, "157", "4.4"))
    await _poll(hass, freezer, timedelta(minutes=11))

    assert _entry_air_temp(hass, other).state == "4.4"


async def test_last_entry_unload_shuts_coordinator_down(hass, aioclient_mock, stations_payload):
    """Unloading the final entry drops and shuts down the shared coordinator."""
    aioclient_mock.get(API_URL, json=stations_payload)
    await _add_station(hass, "206")
    coordinator = hass.data[DOMAIN]["coordinator"]

    await hass.config_entries.async_unload(_entry_for(hass, "206").entry_id)
    await hass.async_block_till_done()

    assert DOMAIN not in hass.data
    assert coordinator._shutdown_requested


async def test_setup_not_ready_when_api_down(hass, aioclient_mock):
    """A failing first fetch puts the entry into setup-retry and leaves no coordinator."""
    aioclient_mock.get(API_URL, exc=aiohttp.ClientError("boom"))
    entry = MockConfigEntry(
        domain=DOMAIN,
        data={CONF_STATION_ID: "206"},
        unique_id="206",
        options={},
    )
    entry.add_to_hass(hass)

    await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()

    assert entry.state is ConfigEntryState.SETUP_RETRY
    assert "coordinator" not in hass.data.get(DOMAIN, {})


async def test_non_json_response_keeps_last_values_and_warns_once(
    hass, aioclient_mock, stations_payload, freezer, caplog
):
    """An HTML error page is an outage like any other, logged once, not per poll."""
    aioclient_mock.get(API_URL, json=stations_payload)
    await _add_station(hass, "206")

    aioclient_mock.clear_requests()
    aioclient_mock.get(API_URL, text="<html>Maintenance</html>")
    for _ in range(3):
        await _poll(hass, freezer, timedelta(minutes=6))

    assert _air_temp_state(hass).state == "16.5"
    assert caplog.text.count("keeping last known data") == 1


async def test_unloaded_entry_does_not_affect_interval_or_repairs(
    hass, aioclient_mock, stations_payload, freezer
):
    """A disabled station must not dictate the interval or raise a Repairs issue."""
    aioclient_mock.get(API_URL, json=stations_payload)
    await _add_station(hass, "206")
    await _add_station(hass, "157")
    disabled = _entry_for(hass, "206")
    hass.config_entries.async_update_entry(
        disabled, options={**disabled.options, CONF_SCAN_INTERVAL: 60}
    )
    await hass.async_block_till_done()
    coordinator = hass.data[DOMAIN]["coordinator"]
    assert coordinator.update_interval == timedelta(seconds=60)

    await hass.config_entries.async_set_disabled_by(
        disabled.entry_id, config_entries.ConfigEntryDisabler.USER
    )
    await hass.async_block_till_done()
    assert coordinator.update_interval == timedelta(seconds=300)

    aioclient_mock.clear_requests()
    aioclient_mock.get(API_URL, json=[s for s in stations_payload if s["id"] == "157"])
    await _poll(hass, freezer, STALE_AFTER + timedelta(minutes=6))
    assert "206" not in coordinator.data
    issues = ir.async_get(hass)
    assert issues.async_get_issue(DOMAIN, f"station_unavailable_{disabled.entry_id}") is None


async def test_missing_station_raises_repairs_issue(hass, aioclient_mock, stations_payload):
    """A station absent from the very first response is reported in Repairs."""
    aioclient_mock.get(API_URL, json=[s for s in stations_payload if s["id"] != "206"])
    entry = MockConfigEntry(domain=DOMAIN, data={CONF_STATION_ID: "206"}, unique_id="206")
    entry.add_to_hass(hass)

    await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()

    issues = ir.async_get(hass)
    issue_id = f"station_unavailable_{entry.entry_id}"
    assert issues.async_get_issue(DOMAIN, issue_id) is not None

    await hass.config_entries.async_unload(entry.entry_id)
    assert issues.async_get_issue(DOMAIN, issue_id) is None
