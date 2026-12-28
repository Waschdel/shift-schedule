"""Config flow schema for the user step."""

import probatio

from homeassistant.const import CONF_NAME
from homeassistant.helpers import selector


def get_user_schema() -> probatio.Schema:
    """
    Build the schema for the user step.

    Returns:
        The probatio schema asking for the schedule's name.

    """
    return probatio.Schema({probatio.Required(CONF_NAME): selector.TextSelector()})


__all__ = ["get_user_schema"]
