"""
Shift Schedule: enter upcoming shifts and use them in Home Assistant.

For more details about this integration, please refer to:
https://github.com/Waschdel/shift-schedule
"""

from typing import TYPE_CHECKING

from homeassistant.const import Platform
import homeassistant.helpers.config_validation as cv

from .const import DOMAIN
from .coordinator import ShiftScheduleDataUpdateCoordinator, async_remove_stored_shifts
from .data import ShiftScheduleData
from .frontend import async_register_cards
from .service_actions import async_setup_services

if TYPE_CHECKING:
    from homeassistant.core import HomeAssistant

    from .data import ShiftScheduleConfigEntry

PLATFORMS: list[Platform] = [
    Platform.BINARY_SENSOR,
    Platform.CALENDAR,
    Platform.SENSOR,
]

CONFIG_SCHEMA = cv.config_entry_only_config_schema(DOMAIN)


async def async_setup(hass: HomeAssistant, config: dict) -> bool:
    """
    Register the service actions and the dashboard cards.

    Returns:
        True once both are registered.

    """
    async_setup_services(hass)
    await async_register_cards(hass)
    return True


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ShiftScheduleConfigEntry,
) -> None:
    """Set up a config entry: load the stored shifts, then forward every platform."""
    coordinator = ShiftScheduleDataUpdateCoordinator(hass, entry)
    entry.runtime_data = ShiftScheduleData(coordinator=coordinator)
    entry.async_on_unload(coordinator.async_stop)

    await coordinator.async_config_entry_first_refresh()

    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)


async def async_unload_entry(
    hass: HomeAssistant,
    entry: ShiftScheduleConfigEntry,
) -> None:
    """Unload a config entry."""
    await hass.config_entries.async_unload_platforms_or_raise(entry, PLATFORMS)


async def async_remove_entry(
    hass: HomeAssistant,
    entry: ShiftScheduleConfigEntry,
) -> None:
    """Delete the stored shifts along with the config entry."""
    await async_remove_stored_shifts(hass, entry.entry_id)
