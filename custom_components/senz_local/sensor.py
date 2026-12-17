"""The floor temperature, for history and statistics."""

from __future__ import annotations

from homeassistant.components.sensor import (
    SensorDeviceClass,
    SensorEntity,
    SensorStateClass,
)
from homeassistant.const import UnitOfTemperature
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from . import SenzConfigEntry
from .entity import SenzEntity


async def async_setup_entry(
    hass: HomeAssistant,
    entry: SenzConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    """Add the sensor."""
    async_add_entities([SenzFloorSensor(entry.runtime_data, "floor_temperature")])


class SenzFloorSensor(SenzEntity, SensorEntity):
    """The floor temperature."""

    _attr_translation_key = "floor_temperature"
    _attr_device_class = SensorDeviceClass.TEMPERATURE
    _attr_state_class = SensorStateClass.MEASUREMENT
    _attr_native_unit_of_measurement = UnitOfTemperature.CELSIUS
    _attr_suggested_display_precision = 1

    @property
    def native_value(self) -> float | None:
        """Return the temperature the thermostat reported last."""
        return self.gateway.state.floor
