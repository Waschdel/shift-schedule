"""Binary sensor platform for shift_schedule."""

from typing import TYPE_CHECKING

from .working import ENTITY_DESCRIPTIONS, ShiftScheduleWorkingSensor

# Read-only platform.
PARALLEL_UPDATES = 0

if TYPE_CHECKING:
    from custom_components.shift_schedule.data import ShiftScheduleConfigEntry
    from homeassistant.core import HomeAssistant
    from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ShiftScheduleConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    """Set up the binary_sensor platform."""
    async_add_entities(
        ShiftScheduleWorkingSensor(entry.runtime_data.coordinator, description) for description in ENTITY_DESCRIPTIONS
    )
