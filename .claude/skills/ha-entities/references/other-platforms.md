# Other platforms – key points only

Before writing one, read the matching HA developer doc page (via the `ha-api-scout` agent if it is long):
`https://developers.home-assistant.io/docs/core/entity/<platform>`

| Platform | Must implement | Notes |
|---|---|---|
| light | `is_on`, `async_turn_on(**kwargs)`, `async_turn_off`, `supported_color_modes`, `color_mode` | brightness 0–255 in HA; convert in api/entity |
| climate | `hvac_mode(s)`, `current_temperature`, `target_temperature`, `temperature_unit`, `supported_features`, `async_set_temperature`, `async_set_hvac_mode` | always declare `ClimateEntityFeature.TURN_ON/OFF` when supported |
| cover | `is_closed`, `current_cover_position` (0–100), `supported_features`, open/close/stop/set_position | |
| media_player | `state`, `supported_features`, volume 0..1, `source_list`, `sound_mode_list` | don't duplicate a core media_player for the same device; add extras as select/number instead |
| update | `installed_version`, `latest_version`, `async_install` (if supported) | firmware; `EntityCategory.CONFIG` |
| event | `_attr_event_types`, call `self._trigger_event(type, attrs)` + `async_write_ha_state()` | for push-style button presses/doorbells |
| camera / image | heavy; ask the user first | |

Services/actions beyond entity methods: register in `async_setup` (not per entry) with `hass.services.async_register`, document in `services.yaml` + strings `services` section, and raise `ServiceValidationError` for bad input.
