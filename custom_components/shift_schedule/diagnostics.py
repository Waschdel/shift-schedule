"""
Diagnostics support for shift_schedule.

https://contributors.home-assistant.io/core/integrations/diagnostics/
"""

from typing import TYPE_CHECKING, Any

from homeassistant.const import CONF_NAME
from homeassistant.helpers.redact import async_redact_data

if TYPE_CHECKING:
    from homeassistant.core import HomeAssistant

    from .data import ShiftScheduleConfigEntry


async def async_get_config_entry_diagnostics(
    hass: HomeAssistant,
    entry: ShiftScheduleConfigEntry,
) -> dict[str, Any]:
    """
    Return diagnostics for a config entry.

    The shifts themselves say when someone is away from home, so only their number is included.

    Returns:
        The redacted entry configuration and a summary of the schedule.

    """
    schedule = entry.runtime_data.coordinator.data

    return {
        "entry": {
            "version": entry.version,
            "minor_version": entry.minor_version,
            "state": str(entry.state),
            "data": async_redact_data(entry.data, {CONF_NAME}),
            "options": dict(entry.options),
        },
        "schedule": {
            "shift_count": len(schedule.shifts),
            "has_current": schedule.current is not None,
            "has_upcoming": schedule.upcoming is not None,
        },
    }
