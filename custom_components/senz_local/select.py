"""Which of its three programs the thermostat follows."""

from __future__ import annotations

from homeassistant.components.select import SelectEntity
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from . import SenzConfigEntry, protocol
from .entity import SenzEntity
from .gateway import SenzError

PROGRAMS = ["Program 1", "Program 2", "Program 3"]


async def async_setup_entry(
    hass: HomeAssistant,
    entry: SenzConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    """Add the selector."""
    async_add_entities([SenzProgramSelect(entry.runtime_data, "program")])


class SenzProgramSelect(SenzEntity, SelectEntity):
    """The selected program."""

    _attr_translation_key = "program"
    _attr_options = PROGRAMS

    @property
    def available(self) -> bool:
        """Tell whether the programs are known."""
        return super().available and self.gateway.schedule is not None

    @property
    def current_option(self) -> str | None:
        """Return the selected program."""
        schedule = self.gateway.schedule
        if schedule is None or not 0 <= (index := protocol.selected_program(schedule)) < 3:
            return None
        return PROGRAMS[index]

    async def async_select_option(self, option: str) -> None:
        """Follow another program."""
        try:
            await self.gateway.select_program(PROGRAMS.index(option))
        except SenzError as error:
            raise HomeAssistantError(str(error)) from error
