"""Constants for the EismoInfo integration."""

from __future__ import annotations

from datetime import timedelta
from typing import Final

DOMAIN: Final = "eismoinfo"

API_URL: Final = "https://eismoinfo.lt/weather-conditions-service"

CONF_STATION_ID: Final = "station_id"
CONF_CUSTOM_NAME: Final = "custom_name"
CONF_SCAN_INTERVAL: Final = "scan_interval"

DEFAULT_SCAN_INTERVAL: Final = 300  # seconds
MIN_SCAN_INTERVAL: Final = 60
MAX_SCAN_INTERVAL: Final = 3600

# A measurement older than this is no longer shown as current, whether it got
# old because eismoinfo.lt is down (or returns an empty or partial list) or
# because the station itself is stuck and keeps repeating its last reading.
STALE_AFTER: Final = timedelta(hours=1)

MANUFACTURER: Final = "Via Lietuva"
MODEL: Final = "Kelių orų stotelė"
