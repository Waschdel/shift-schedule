"""Config flow for shift_schedule."""

from typing import Any

from custom_components.shift_schedule.const import DOMAIN
from homeassistant import config_entries
from homeassistant.const import CONF_NAME

from .options_flow import ShiftScheduleOptionsFlow
from .schemas import get_user_schema


class ShiftScheduleConfigFlowHandler(config_entries.ConfigFlow, domain=DOMAIN):
    """Handle the config flow for shift_schedule."""

    VERSION = 1

    @staticmethod
    def async_get_options_flow(
        config_entry: config_entries.ConfigEntry,
    ) -> ShiftScheduleOptionsFlow:
        """
        Return the options flow for this handler.

        Returns:
            The options flow instance.

        """
        return ShiftScheduleOptionsFlow()

    async def async_step_user(
        self,
        user_input: dict[str, Any] | None = None,
    ) -> config_entries.ConfigFlowResult:
        """
        Ask whose schedule this is.

        Returns:
            The form, or the created config entry.

        """
        errors: dict[str, str] = {}

        if user_input is not None:
            if name := user_input[CONF_NAME].strip():
                self._async_abort_entries_match({CONF_NAME: name})
                return self.async_create_entry(title=name, data={CONF_NAME: name})
            errors[CONF_NAME] = "name_required"

        return self.async_show_form(step_id="user", data_schema=get_user_schema(), errors=errors)


__all__ = ["ShiftScheduleConfigFlowHandler"]
