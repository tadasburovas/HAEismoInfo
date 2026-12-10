# Read-only platforms

## sensor (pattern already in sensor.py)
```python
XSensorEntityDescription(
    key="power",
    translation_key="power",
    device_class=SensorDeviceClass.POWER,
    native_unit_of_measurement=UnitOfPower.WATT,
    state_class=SensorStateClass.MEASUREMENT,       # TOTAL_INCREASING for meters
    suggested_display_precision=0,
    value_fn=lambda d: d.get("power"),
)
```
- Enum: `device_class=SensorDeviceClass.ENUM, options=["idle", "running", "error"]`, value must be one of options (lowercase snake). Translate states in `entity.sensor.<key>.state.<option>`.
- Timestamp: `device_class=SensorDeviceClass.TIMESTAMP`, value an aware `datetime` (`dt_util.utc_from_timestamp`).
- Diagnostic (RSSI, uptime, firmware): `entity_category=EntityCategory.DIAGNOSTIC`, often `entity_registry_enabled_default=False`.
- Missing value → return `None` (state `unknown`), don't raise.

## binary_sensor
```python
@dataclass(frozen=True, kw_only=True)
class XBinarySensorEntityDescription(BinarySensorEntityDescription):
    value_fn: Callable[[dict[str, Any]], bool | None]

class XBinarySensor(XEntity, BinarySensorEntity):
    entity_description: XBinarySensorEntityDescription
    def __init__(self, coordinator, description):
        super().__init__(coordinator, description.key)
        self.entity_description = description
    @property
    def is_on(self) -> bool | None:
        return self.entity_description.value_fn(self.coordinator.data)
```
Use `BinarySensorDeviceClass` (PROBLEM, CONNECTIVITY, DOOR, MOTION, RUNNING...). Connectivity sensors are usually DIAGNOSTIC.

## Per-item entities (lists from the API)
Build descriptions per item at setup; if items can appear later, add a coordinator listener in `async_setup_entry` that adds new ones (track known ids in a set) and remove stale devices with `device_registry.async_update_device(..., remove_config_entry_id=entry.entry_id)`.
