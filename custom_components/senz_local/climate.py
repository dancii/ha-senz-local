"""The thermostat itself."""

from __future__ import annotations

from collections.abc import Awaitable
from datetime import date, datetime, time, timedelta
import logging
from typing import Any
import zlib

import voluptuous as vol

from homeassistant.components.climate import (
    ATTR_HVAC_MODE,
    PRESET_BOOST,
    PRESET_NONE,
    ClimateEntity,
    ClimateEntityFeature,
    HVACAction,
    HVACMode,
)
from homeassistant.const import ATTR_TEMPERATURE, UnitOfTemperature
from homeassistant.core import HomeAssistant, SupportsResponse, callback
from homeassistant.exceptions import HomeAssistantError, ServiceValidationError
from homeassistant.helpers import config_validation as cv, entity_platform
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback
from homeassistant.helpers.event import async_track_time_change
from homeassistant.helpers.storage import Store
from homeassistant.util import dt as dt_util

from . import SenzConfigEntry, protocol
from .const import DAYS, DOMAIN
from .entity import SenzEntity
from .gateway import SenzError, SenzGateway

_LOGGER = logging.getLogger(__name__)

PRESET_HOLIDAY = "holiday"


async def async_setup_entry(
    hass: HomeAssistant,
    entry: SenzConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    """Add the thermostat and its actions."""
    async_add_entities([SenzClimate(entry.runtime_data, "climate")])
    platform = entity_platform.async_get_current_platform()
    platform.async_register_entity_service(
        "get_schedule", None, "async_get_schedule", supports_response=SupportsResponse.ONLY
    )
    platform.async_register_entity_service(
        "set_schedule",
        {
            vol.Required("program"): vol.All(vol.Coerce(int), vol.Range(min=1, max=3)),
            vol.Required("days"): vol.All(cv.ensure_list, [vol.In(DAYS)], vol.Length(min=1)),
            vol.Required("events"): vol.All(
                cv.ensure_list,
                [
                    {
                        vol.Required("time"): cv.time,
                        vol.Required("temperature"): vol.Coerce(float),
                    }
                ],
                vol.Length(min=1, max=protocol.SLOTS),
            ),
        },
        "async_set_schedule",
    )
    platform.async_register_entity_service(
        "set_temporary",
        {vol.Required("temperature"): vol.Coerce(float)},
        "async_set_temporary",
    )
    platform.async_register_entity_service(
        "boost",
        {
            vol.Optional("temperature"): vol.Coerce(float),
            vol.Optional("minutes"): vol.All(vol.Coerce(int), vol.Range(min=5, max=240)),
        },
        "async_boost",
    )
    platform.async_register_entity_service(
        "set_holiday",
        {
            vol.Required("first_day"): cv.date,
            vol.Required("last_day"): cv.date,
            vol.Required("temperature"): vol.Coerce(float),
            vol.Optional("return_time"): cv.time,
        },
        "async_set_holiday",
    )
    platform.async_register_entity_service("clear_holiday", None, "async_clear_holiday")


class SenzClimate(SenzEntity, ClimateEntity):
    """Auto follows the program on the thermostat; heat holds a temperature."""

    _attr_name = None
    _attr_translation_key = "thermostat"
    _attr_hvac_modes = [HVACMode.AUTO, HVACMode.HEAT, HVACMode.OFF]
    _attr_supported_features = (
        ClimateEntityFeature.TARGET_TEMPERATURE
        | ClimateEntityFeature.PRESET_MODE
        | ClimateEntityFeature.TURN_ON
        | ClimateEntityFeature.TURN_OFF
    )
    _attr_temperature_unit = UnitOfTemperature.CELSIUS
    _attr_target_temperature_step = 0.5
    _attr_precision = 0.1
    # Only for the card to see that the programs changed.
    _unrecorded_attributes = frozenset({"schedule_id"})

    def __init__(self, gateway: SenzGateway, key: str) -> None:
        """Create the entity."""
        super().__init__(gateway, key)
        # The thermostat only knows whole days; ending a holiday at a time is
        # done here: {"first": date, "last": date, "time": "16:00:00"}.
        self._return: dict[str, str] = {}
        self._ending = False
        self._programs: tuple[bytes | None, int | None] = (None, None)

    async def async_added_to_hass(self) -> None:
        """Follow the thermostat, and the clock for the target of the program."""
        self._store: Store[dict[str, str]] = Store(
            self.hass, 1, f"{DOMAIN}.{self.gateway.serial}"
        )
        self._return = await self._store.async_load() or {}
        await super().async_added_to_hass()
        self.async_on_remove(
            async_track_time_change(self.hass, self._tick, second=0)
        )

    @callback
    def _tick(self, _: datetime) -> None:
        self._changed()

    @callback
    def _changed(self) -> None:
        self._check_return()
        super()._changed()

    @callback
    def _check_return(self) -> None:
        """End the holiday at the return time; forget it with the holiday."""
        if not self._return or self._ending or not self.gateway.available:
            return
        state, now = self.gateway.state, dt_util.now()
        last = date.fromisoformat(self._return["last"])
        if (
            (state.holiday_first, state.holiday_last)
            != (date.fromisoformat(self._return["first"]), last)
            or now.date() > last
        ):
            self._set_return({})
        elif now >= self._moment(last, time.fromisoformat(self._return["time"])):
            self._ending = True
            self.hass.async_create_task(self._end_holiday())

    async def _end_holiday(self) -> None:
        try:
            await self.gateway.clear_holiday()
        except SenzError as error:
            # The next minute tries again.
            _LOGGER.warning("Could not end the holiday yet: %s", error)
        finally:
            self._ending = False

    @callback
    def _set_return(self, value: dict[str, str]) -> None:
        if value != self._return:
            self._return = value
            self.hass.async_create_task(self._store.async_save(value))

    @staticmethod
    def _moment(day: date, at: time) -> datetime:
        return datetime.combine(day, at, tzinfo=dt_util.now().tzinfo)

    @property
    def min_temp(self) -> float:
        """Return the limit set on the thermostat."""
        return self.gateway.state.minimum

    @property
    def max_temp(self) -> float:
        """Return the limit set on the thermostat."""
        return self.gateway.state.maximum

    @property
    def current_temperature(self) -> float | None:
        """Return the floor temperature."""
        return self.gateway.state.floor

    @property
    def hvac_mode(self) -> HVACMode | None:
        """Return the mode; below a boost or holiday the one that returns."""
        state = self.gateway.state
        if state.mode in (protocol.MODE_OFF, protocol.MODE_FROST):
            return HVACMode.OFF
        if state.mode in (protocol.MODE_TEMPORARY, protocol.MODE_HOLIDAY):
            mode = state.primary
        else:
            mode = state.mode
        return {
            protocol.MODE_SCHEDULE: HVACMode.AUTO,
            protocol.MODE_MANUAL: HVACMode.HEAT,
        }.get(mode)

    @property
    def preset_modes(self) -> list[str]:
        """Return the presets; a holiday is started with its own action."""
        if self.gateway.state.mode == protocol.MODE_HOLIDAY:
            return [PRESET_NONE, PRESET_BOOST, PRESET_HOLIDAY]
        return [PRESET_NONE, PRESET_BOOST]

    @property
    def preset_mode(self) -> str:
        """Return whether a boost or a holiday is on."""
        if self.gateway.state.boost:
            return PRESET_BOOST
        if self.gateway.state.mode == protocol.MODE_HOLIDAY:
            return PRESET_HOLIDAY
        return PRESET_NONE

    @property
    def hvac_action(self) -> HVACAction | None:
        """Return whether the floor is heating."""
        state = self.gateway.state
        if state.heating is None:
            return None
        if not state.heating:
            off = self.hvac_mode == HVACMode.OFF
            return HVACAction.OFF if off else HVACAction.IDLE
        return HVACAction.PREHEATING if state.preheating else HVACAction.HEATING

    @property
    def target_temperature(self) -> float | None:
        """Return the setpoint; that of the program is read from its events."""
        state, schedule = self.gateway.state, self.gateway.schedule
        if state.mode == protocol.MODE_MANUAL:
            return state.manual
        if state.mode == protocol.MODE_TEMPORARY:
            return state.temporary
        if state.mode == protocol.MODE_HOLIDAY:
            return state.holiday_temperature
        if state.mode == protocol.MODE_FROST:
            return state.frost
        if state.mode != protocol.MODE_SCHEDULE or schedule is None:
            return None
        now: datetime = dt_util.now()
        program = protocol.program(schedule, protocol.selected_program(schedule))
        find = protocol.event_after if state.preheating else protocol.event_at
        event = find(program, now.weekday(), now.hour * 60 + now.minute)
        return None if event is None else event.temperature

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        """Return the program, and what overrules it or is planned to."""
        schedule, state = self.gateway.schedule, self.gateway.state
        temporary = state.mode == protocol.MODE_TEMPORARY
        until = state.temporary_until if temporary else None
        return {
            "program": None if schedule is None else protocol.selected_program(schedule) + 1,
            "temporary_change": temporary and not state.boost,
            "temporary_until": None if until is None else dt_util.as_local(until).isoformat(),
            "holiday_first_day": state.holiday_first and state.holiday_first.isoformat(),
            "holiday_last_day": state.holiday_last and state.holiday_last.isoformat(),
            "holiday_temperature": state.holiday_temperature,
            "holiday_return_time": self._return.get("time", "")[:5] or None,
            "boost_temperature": state.boost_temperature,
            "boost_minutes": state.boost_minutes,
            "schedule_id": self._schedule_id(),
        }

    def _schedule_id(self) -> int | None:
        """Return a number that changes with the programs, for the card."""
        schedule = self.gateway.schedule
        if schedule is None:
            return None
        if self._programs[0] != schedule:
            programs = [
                sorted(protocol.read_program(value).items())
                for value in protocol.programs(schedule).values()
            ]
            self._programs = (schedule, zlib.crc32(repr(programs).encode()))
        return self._programs[1]

    async def async_set_hvac_mode(self, hvac_mode: HVACMode) -> None:
        """Follow the program, hold the last manual temperature, or stop."""
        if hvac_mode == HVACMode.AUTO:
            await self._do(self.gateway.set_schedule_mode())
        elif hvac_mode == HVACMode.OFF:
            await self._do(self.gateway.set_off())
        else:
            await self._do(self.gateway.set_manual())

    async def async_turn_on(self) -> None:
        """Go back to how it was before it was switched off."""
        # Turning on what is on must not end a boost or a holiday.
        if self.hvac_mode != HVACMode.OFF:
            return
        await self._do(self.gateway.set_primary())

    async def async_turn_off(self) -> None:
        """Switch the heating off."""
        await self._do(self.gateway.set_off())

    async def async_set_temperature(self, **kwargs: Any) -> None:
        """Change the boost that is on, or hold a temperature from now on."""
        mode = kwargs.get(ATTR_HVAC_MODE)
        if mode not in (None, HVACMode.HEAT):
            raise ServiceValidationError("A temperature can only be set in heat mode")
        if mode is None and self.preset_mode == PRESET_BOOST:
            await self._do(self.gateway.change_boost(kwargs[ATTR_TEMPERATURE]))
        elif mode is None and self.preset_mode == PRESET_HOLIDAY:
            raise ServiceValidationError(
                "A holiday is on; end it first, or change it with the set holiday action"
            )
        else:
            await self._do(self.gateway.set_manual(kwargs[ATTR_TEMPERATURE]))

    async def async_set_preset_mode(self, preset_mode: str) -> None:
        """Start a boost, or end a boost or holiday."""
        if preset_mode == self.preset_mode:
            return
        if preset_mode == PRESET_BOOST:
            await self.async_boost()
        elif preset_mode == PRESET_HOLIDAY:
            raise ServiceValidationError(
                "A holiday needs dates; start it with the set holiday action"
            )
        else:
            await self._do(self.gateway.set_primary())

    async def async_boost(
        self, temperature: float | None = None, minutes: int | None = None
    ) -> None:
        """Hold a temperature for a while."""
        await self._do(self.gateway.set_boost(temperature, minutes))

    async def async_set_temporary(self, temperature: float) -> None:
        """Hold a temperature until the program changes to another one."""
        schedule, now = self.gateway.schedule, dt_util.now()
        if schedule is None:
            raise HomeAssistantError("The thermostat has not told its programs yet")
        program = protocol.program(schedule, protocol.selected_program(schedule))
        # While it already heats for the next event, that one counts as now.
        for _ in range(2 if self.gateway.state.preheating else 1):
            change = protocol.next_change(
                program, now.weekday(), now.hour * 60 + now.minute
            )
            if change is None:
                raise ServiceValidationError(
                    "The program keeps one temperature; set a temperature instead"
                )
            ahead, event = change
            now = self._moment(
                now.date() + timedelta(days=ahead), time(*divmod(event.minute, 60))
            )
        await self._do(self.gateway.set_temporary(temperature, now))

    async def async_set_holiday(
        self,
        first_day: date,
        last_day: date,
        temperature: float,
        return_time: time | None = None,
    ) -> None:
        """Start or plan a holiday."""
        if return_time and self._moment(last_day, return_time) <= dt_util.now():
            raise ServiceValidationError("The return time has already passed")
        await self._do(
            self.gateway.set_holiday(
                first_day, last_day, temperature, dt_util.now().date()
            )
        )
        self._set_return(
            {
                "first": first_day.isoformat(),
                "last": last_day.isoformat(),
                "time": return_time.isoformat(),
            }
            if return_time
            else {}
        )
        self.async_write_ha_state()

    async def async_clear_holiday(self) -> None:
        """End the holiday, or drop the planned one."""
        await self._do(self.gateway.clear_holiday())

    async def _do(self, command: Awaitable[None]) -> None:
        try:
            await command
        except SenzError as error:
            raise HomeAssistantError(str(error)) from error

    async def async_get_schedule(self) -> dict[str, Any]:
        """Return the programs, in the form set_schedule takes."""
        schedule = self.gateway.schedule
        if schedule is None:
            raise HomeAssistantError("The thermostat has not told its programs yet")
        return {
            "selected_program": protocol.selected_program(schedule) + 1,
            "programs": {
                str(index + 1): {
                    DAYS[day]: [
                        {
                            "time": f"{event.minute // 60:02}:{event.minute % 60:02}",
                            "temperature": event.temperature,
                        }
                        for event in events
                    ]
                    for day, events in protocol.read_program(value).items()
                }
                for index, value in protocol.programs(schedule).items()
            },
        }

    async def async_set_schedule(
        self, program: int, days: list[str], events: list[dict[str, Any]]
    ) -> None:
        """Replace the events of some days of a program."""

        def minute(at: time) -> int:
            return at.hour * 60 + at.minute

        await self._do(
            self.gateway.set_program(
                program - 1,
                {DAYS.index(day) for day in days},
                [protocol.Event(minute(e["time"]), e["temperature"]) for e in events],
            )
        )
