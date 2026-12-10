# Controls (write to the device)

## Write pattern (put the helper on the base entity once)
```python
# entity.py
async def _async_write(self, func, *args) -> None:
    """Send a command; translate errors; refresh state."""
    try:
        await func(*args)
    except XError as err:
        raise HomeAssistantError(
            translation_domain=DOMAIN,
            translation_key="command_failed",          # exists in strings.json exceptions
            translation_placeholders={"name": self.coordinator.config_entry.title, "error": str(err)},
        ) from err
    await self.coordinator.async_request_refresh()
```
- Skip the call when the requested value equals the current one (devices often return 500 on no-op writes).
- Device may grey-out settings briefly after a change: retry/wait in `api.py`, not in entities.
- If the API returns the new state, prefer `self.coordinator.async_set_updated_data(new)` over a refresh.
- Polling may race a write: keep a "writing" flag in the client and have the coordinator return `self.data` while set.
- Tests: assert the client method was awaited with the right args; error → `pytest.raises(HomeAssistantError)`.

## switch
```python
@dataclass(frozen=True, kw_only=True)
class XSwitchEntityDescription(SwitchEntityDescription):
    value_fn: Callable[[dict[str, Any]], bool | None]
    set_fn: Callable[[XClient, bool], Awaitable[Any]]

class XSwitch(XEntity, SwitchEntity):
    @property
    def is_on(self): return self.entity_description.value_fn(self.coordinator.data)
    async def async_turn_on(self, **kwargs): await self._set(True)
    async def async_turn_off(self, **kwargs): await self._set(False)
    async def _set(self, on: bool):
        if self.is_on is on: return
        await self._async_write(self.entity_description.set_fn, self.coordinator.client, on)
```
Config-type switches: `entity_category=EntityCategory.CONFIG`.

## number
`NumberEntityDescription` + `native_min_value`, `native_max_value`, `native_step`, `native_unit_of_measurement`, `mode=NumberMode.BOX|SLIDER`; implement `native_value` and `async_set_native_value(value: float)` (cast to int if the API wants ints).

## select
`SelectEntityDescription(options=[...], translation_key=...)`; implement `current_option` and `async_select_option(option)`. Map API values ↔ option keys with a dict in const.py; translate options in `entity.select.<key>.state.<option>`.

## button
`ButtonEntityDescription` + `press_fn`; implement `async_press`. Use `ButtonDeviceClass.RESTART/IDENTIFY/UPDATE` when they fit; restart buttons are `EntityCategory.CONFIG`.
