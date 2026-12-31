"""Helpers shared by the EismoInfo tests."""

from __future__ import annotations

from datetime import datetime

from homeassistant.util import dt as dt_util


def measured_at(payload: list[dict], when: datetime | None = None) -> list[dict]:
    """Return the payload as if every station had measured at `when` (default: now).

    The saved fixture has a fixed date, which the integration would rightly
    treat as outdated.
    """
    timestamp = str(int((when or dt_util.utcnow()).timestamp()))
    return [{**station, "surinkimo_data_unix": timestamp} for station in payload]
