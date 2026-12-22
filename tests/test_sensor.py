"""Tests for the EismoInfo sensor platform."""

from __future__ import annotations

from types import SimpleNamespace

from homeassistant import config_entries

from custom_components.eismoinfo.api import Warning_
from custom_components.eismoinfo.const import CONF_STATION_ID, DOMAIN
from custom_components.eismoinfo.sensor import (
    _precipitation_icon,
    _warnings_attrs,
    _warnings_state,
)


async def test_sensors_created_and_populated(hass, mock_stations_response):
    """Setting up an entry should create sensors with values from the API."""
    result = await hass.config_entries.flow.async_init(
        DOMAIN, context={"source": config_entries.SOURCE_USER}
    )
    result = await hass.config_entries.flow.async_configure(
        result["flow_id"], {CONF_STATION_ID: "206"}
    )
    await hass.async_block_till_done()

    air_temp_entity_id = None
    for entity_id in hass.states.async_entity_ids("sensor"):
        if entity_id.endswith("_air_temperature"):
            air_temp_entity_id = entity_id
            break
    assert air_temp_entity_id is not None, hass.states.async_entity_ids("sensor")

    state = hass.states.get(air_temp_entity_id)
    assert state is not None
    assert state.state == "16.5"

    warnings_entity_id = None
    for entity_id in hass.states.async_entity_ids("sensor"):
        if entity_id.endswith("_warnings"):
            warnings_entity_id = entity_id
            break
    assert warnings_entity_id is not None
    warnings_state = hass.states.get(warnings_entity_id)
    assert "Geros oro sąlygos" in warnings_state.state


async def test_disabled_by_default_sensors_are_not_enabled(hass, mock_stations_response):
    """Construction-temperature sensors should be disabled by default."""
    result = await hass.config_entries.flow.async_init(
        DOMAIN, context={"source": config_entries.SOURCE_USER}
    )
    result = await hass.config_entries.flow.async_configure(
        result["flow_id"], {CONF_STATION_ID: "157"}
    )
    await hass.async_block_till_done()

    entity_ids = hass.states.async_entity_ids("sensor")
    assert not any("construction_temp" in e for e in entity_ids)


async def test_missing_value_sensor_is_unavailable_not_unknown(
    hass, mock_stations_response
):
    """Station 206 has no dew point ('rasos_taskas': null in the fixture).

    That sensor should read as *unavailable*, not the more ambiguous
    "unknown" HA would otherwise show for any None state.
    """
    result = await hass.config_entries.flow.async_init(
        DOMAIN, context={"source": config_entries.SOURCE_USER}
    )
    await hass.config_entries.flow.async_configure(
        result["flow_id"], {CONF_STATION_ID: "206"}
    )
    await hass.async_block_till_done()

    dew_point_entity_id = None
    for entity_id in hass.states.async_entity_ids("sensor"):
        if entity_id.endswith("_dew_point"):
            dew_point_entity_id = entity_id
            break
    assert dew_point_entity_id is not None, hass.states.async_entity_ids("sensor")
    assert hass.states.get(dew_point_entity_id).state == "unavailable"


async def test_warnings_with_no_active_warnings_is_not_unavailable(
    hass, mock_stations_response
):
    """Station 1021 has no 'perspejimai' field at all.

    Unlike other sensors, "no warnings" is a legitimate, known value - the
    warnings sensor must stay "unknown" (or its normal empty state), not
    flip to "unavailable" the way e.g. a missing dew_point reading does.
    """
    result = await hass.config_entries.flow.async_init(
        DOMAIN, context={"source": config_entries.SOURCE_USER}
    )
    await hass.config_entries.flow.async_configure(
        result["flow_id"], {CONF_STATION_ID: "1021"}
    )
    await hass.async_block_till_done()

    warnings_entity_id = None
    for entity_id in hass.states.async_entity_ids("sensor"):
        if entity_id.endswith("_warnings"):
            warnings_entity_id = entity_id
            break
    assert warnings_entity_id is not None
    assert hass.states.get(warnings_entity_id).state != "unavailable"


def test_long_warnings_state_is_truncated_and_stable():
    """A snowstorm gives 9 warnings (~420 chars); HA rejects states > 255.

    The state must fit, the full list must stay in an attribute, and the
    API's shuffled order must not produce a different state.
    """
    names = [
        "Sniegas - silpni krituliai",
        "Kelio dangos būklė: Šlapia",
        "Teorinis lijundros rodiklis > 3h",
        "Ypač sudėtingos meteorologinės sąlygos (II-V lygis)",
        "Vidutinis 6h snygio intensyvumas > 2,5 mm/h",
        "Patenkinamos eismo sąlygos",
        "Teorinis sniego kiekio rodiklis per 24h >= 15cm",
        "Ypač sudėtingos meteorologinės sąlygos",
        "Ypač sudėtingos meteorologinės sąlygos (I lygis)",
    ]
    station = SimpleNamespace(
        warnings=[Warning_(code=f"C{i}", name=n) for i, n in enumerate(names)]
    )
    shuffled = SimpleNamespace(warnings=list(reversed(station.warnings)))

    state = _warnings_state(station)
    assert len(state) <= 255
    assert state.endswith("…")
    assert state == _warnings_state(shuffled)
    assert _warnings_attrs(station)["warnings"] == sorted(names)

    short = SimpleNamespace(warnings=[Warning_(code="GS", name="Geros oro sąlygos")])
    assert _warnings_state(short) == "Geros oro sąlygos"


async def test_two_stations_get_independent_devices(hass, mock_stations_response):
    """Two config entries for different stations should not collide."""
    for station_id in ("206", "157"):
        result = await hass.config_entries.flow.async_init(
            DOMAIN, context={"source": config_entries.SOURCE_USER}
        )
        await hass.config_entries.flow.async_configure(
            result["flow_id"], {CONF_STATION_ID: station_id}
        )
        await hass.async_block_till_done()

    entries = hass.config_entries.async_entries(DOMAIN)
    assert len(entries) == 2


def test_precipitation_icon_for_snow():
    """'Sniegas' (nominative) must match, not only 'sninga' / 'sniego'."""
    for text in ("Sniegas, silpnas", "Sninga", "Sniego kruopos"):
        station = SimpleNamespace(precipitation_type=text)
        assert _precipitation_icon(station) == "mdi:weather-snowy", text
