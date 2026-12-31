"""Tests for the EismoInfo diagnostics download."""

from __future__ import annotations

import json

from homeassistant.helpers.json import ExtendedJSONEncoder
from pytest_homeassistant_custom_component.common import MockConfigEntry

from custom_components.eismoinfo.const import CONF_STATION_ID, DOMAIN
from custom_components.eismoinfo.diagnostics import async_get_config_entry_diagnostics


def _add_entry(hass) -> MockConfigEntry:
    entry = MockConfigEntry(domain=DOMAIN, data={CONF_STATION_ID: "206"}, unique_id="206")
    entry.add_to_hass(hass)
    return entry


async def test_diagnostics_of_loaded_station(hass, mock_stations_response):
    """The download has the station's reading and can be written as JSON."""
    entry = _add_entry(hass)
    await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()

    result = await async_get_config_entry_diagnostics(hass, entry)
    result = json.loads(json.dumps(result, cls=ExtendedJSONEncoder))

    assert result["entry"]["data"] == {CONF_STATION_ID: "206"}
    assert result["coordinator"] == {
        "last_update_success": True,
        "update_interval_seconds": 300,
        "station_count": 4,
    }
    assert result["station"]["air_temperature"] == 16.5
    assert result["station"]["collected_at"] is not None
    assert [w["code"] for w in result["station"]["warnings"]] == ["GS", "NMS"]


async def test_diagnostics_of_entry_that_is_not_loaded(hass):
    """Diagnostics are most needed when setup failed, so they must not fail too."""
    result = await async_get_config_entry_diagnostics(hass, _add_entry(hass))

    assert result["station"] is None
    assert result["coordinator"]["last_update_success"] is None
