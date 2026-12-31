"""Tests for the EismoInfo road-hazard binary sensor."""

from __future__ import annotations

from types import SimpleNamespace

import pytest
from homeassistant import config_entries
from pytest_homeassistant_custom_component.common import MockConfigEntry

from custom_components.eismoinfo.api import Warning_
from custom_components.eismoinfo.binary_sensor import EismoInfoRoadHazardBinarySensor
from custom_components.eismoinfo.const import API_URL, CONF_STATION_ID, DOMAIN


async def test_road_hazard_off_for_good_conditions(hass, mock_stations_response):
    """Station 206 only has GS/NMS ('good') warnings -> hazard should be off."""
    result = await hass.config_entries.flow.async_init(
        DOMAIN, context={"source": config_entries.SOURCE_USER}
    )
    await hass.config_entries.flow.async_configure(result["flow_id"], {CONF_STATION_ID: "206"})
    await hass.async_block_till_done()

    hazard_entity_id = None
    for entity_id in hass.states.async_entity_ids("binary_sensor"):
        if entity_id.endswith("road_hazard"):
            hazard_entity_id = entity_id
            break

    assert hazard_entity_id is not None
    assert hass.states.get(hazard_entity_id).state == "off"


async def test_road_hazard_off_for_missing_warnings(hass, mock_stations_response):
    """Station 1021 has no 'perspejimai' key at all -> hazard should be off."""
    result = await hass.config_entries.flow.async_init(
        DOMAIN, context={"source": config_entries.SOURCE_USER}
    )
    await hass.config_entries.flow.async_configure(result["flow_id"], {CONF_STATION_ID: "1021"})
    await hass.async_block_till_done()

    hazard_entity_id = None
    for entity_id in hass.states.async_entity_ids("binary_sensor"):
        if entity_id.endswith("road_hazard"):
            hazard_entity_id = entity_id
            break

    assert hazard_entity_id is not None
    assert hass.states.get(hazard_entity_id).state == "off"


@pytest.mark.parametrize(
    ("codes", "expected"),
    [
        (["KDB_003"], "on"),
        (["GS", "NMS", "KR001"], "on"),  # one hazard among good conditions
        (["GS", "NMS"], "off"),
        ([], "off"),
    ],
)
async def test_road_hazard_follows_warning_codes(
    hass, aioclient_mock, stations_payload, codes, expected
):
    """Any warning other than GS/NMS turns the hazard on."""
    warnings = [{"kodas": code, "pavadinimas": f"Įspėjimas {code}"} for code in codes]
    aioclient_mock.get(API_URL, json=[{**s, "perspejimai": warnings} for s in stations_payload])
    entry = MockConfigEntry(domain=DOMAIN, data={CONF_STATION_ID: "206"}, unique_id="206")
    entry.add_to_hass(hass)
    await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()

    (entity_id,) = hass.states.async_entity_ids("binary_sensor")
    state = hass.states.get(entity_id)
    assert state.state == expected
    assert state.attributes["warning_codes"] == sorted(codes)


def test_attributes_do_not_depend_on_api_order():
    """The API shuffles warnings on every poll; attributes must stay the same."""
    warnings = [Warning_("KR001", "Lietus"), Warning_("KDB_003", "Kelio danga")]
    attributes = [
        EismoInfoRoadHazardBinarySensor.extra_state_attributes.fget(
            SimpleNamespace(station=SimpleNamespace(warnings=order))
        )
        for order in (warnings, warnings[::-1])
    ]
    assert attributes[0] == attributes[1]
