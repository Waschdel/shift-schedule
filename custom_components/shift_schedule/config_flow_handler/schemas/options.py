"""Options flow schema."""

import probatio

from custom_components.shift_schedule.const import CONF_DAYS_AHEAD, CONF_SHIFT_TYPES, DEFAULT_DAYS_AHEAD, MAX_DAYS_AHEAD
from homeassistant.helpers import selector


def get_options_schema() -> probatio.Schema:
    """
    Build the options form schema.

    Returns:
        The probatio schema for the length of the plan and the shift types.

    """
    return probatio.Schema(
        {
            probatio.Required(CONF_DAYS_AHEAD, default=DEFAULT_DAYS_AHEAD): selector.NumberSelector(
                selector.NumberSelectorConfig(min=1, max=MAX_DAYS_AHEAD, step=1, mode=selector.NumberSelectorMode.BOX),
            ),
            probatio.Optional(CONF_SHIFT_TYPES): selector.ObjectSelector(
                selector.ObjectSelectorConfig(
                    multiple=True,
                    label_field="name",
                    description_field="code",
                    translation_key="shift_type",
                    fields={
                        "code": {"required": True, "selector": selector.TextSelector()},
                        "name": {"required": True, "selector": selector.TextSelector()},
                        "start": {"required": True, "selector": selector.TimeSelector()},
                        "end": {"required": True, "selector": selector.TimeSelector()},
                    },
                ),
            ),
        },
    )


__all__ = ["get_options_schema"]
