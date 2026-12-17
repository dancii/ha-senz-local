"""Setup form of the SENZ WIFI Local integration."""

from __future__ import annotations

from typing import Any

import voluptuous as vol

from homeassistant.config_entries import ConfigFlow, ConfigFlowResult
from homeassistant.const import CONF_PORT

from .const import CONF_SERIAL, DEFAULT_PORT, DOMAIN


class SenzLocalConfigFlow(ConfigFlow, domain=DOMAIN):
    """Ask which thermostat may connect."""

    VERSION = 1

    async def async_step_user(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Handle the only step."""
        errors = {}
        if user_input is not None:
            serial = user_input[CONF_SERIAL].strip()
            if serial.isdigit():
                await self.async_set_unique_id(serial)
                self._abort_if_unique_id_configured()
                self._async_abort_entries_match({CONF_PORT: user_input[CONF_PORT]})
                return self.async_create_entry(
                    title=f"SENZ {serial}", data={**user_input, CONF_SERIAL: serial}
                )
            errors[CONF_SERIAL] = "invalid_serial"
        schema = vol.Schema(
            {
                vol.Required(CONF_SERIAL): str,
                vol.Required(CONF_PORT, default=DEFAULT_PORT): vol.All(
                    vol.Coerce(int), vol.Range(min=1024, max=65535)
                ),
            }
        )
        return self.async_show_form(
            step_id="user",
            data_schema=self.add_suggested_values_to_schema(schema, user_input),
            errors=errors,
        )
