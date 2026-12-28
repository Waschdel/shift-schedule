"""Options flow for shift_schedule."""

from typing import Any

from custom_components.shift_schedule.const import CONF_SHIFT_TYPES
from homeassistant import config_entries

from .schemas import get_options_schema
from .validators import validate_shift_types


class ShiftScheduleOptionsFlow(config_entries.OptionsFlowWithReload):
    """Let the user set the length of the plan and name recurring shift times."""

    async def async_step_init(
        self,
        user_input: dict[str, Any] | None = None,
    ) -> config_entries.ConfigFlowResult:
        """
        Show and process the options form.

        Returns:
            The form, or the stored options.

        """
        errors: dict[str, str] = {}

        if user_input is not None:
            if error := validate_shift_types(user_input.get(CONF_SHIFT_TYPES, [])):
                errors[CONF_SHIFT_TYPES] = error
            else:
                return self.async_create_entry(title="", data=user_input)

        return self.async_show_form(
            step_id="init",
            data_schema=self.add_suggested_values_to_schema(
                get_options_schema(),
                user_input if user_input is not None else self.config_entry.options,
            ),
            errors=errors,
        )


__all__ = ["ShiftScheduleOptionsFlow"]
