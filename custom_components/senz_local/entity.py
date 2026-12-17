"""What the entities of a thermostat share."""

from __future__ import annotations

from homeassistant.core import callback
from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.entity import Entity

from .const import DOMAIN
from .gateway import SenzGateway


class SenzEntity(Entity):
    """An entity that the thermostat updates by itself."""

    _attr_has_entity_name = True
    _attr_should_poll = False

    def __init__(self, gateway: SenzGateway, key: str) -> None:
        """Create the entity."""
        self.gateway = gateway
        self._attr_unique_id = f"{gateway.serial}_{key}"
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, gateway.serial)},
            manufacturer="Raychem",
            model="SENZ WIFI",
            name="SENZ thermostat",
            serial_number=gateway.serial,
        )

    @property
    def available(self) -> bool:
        """Tell whether the thermostat is connected."""
        return self.gateway.available

    async def async_added_to_hass(self) -> None:
        """Follow the thermostat."""
        self.async_on_remove(self.gateway.listen(self._changed))

    @callback
    def _changed(self) -> None:
        self.async_write_ha_state()
