"""Calendar platform for shift_schedule."""

from typing import TYPE_CHECKING

from .shifts import ENTITY_DESCRIPTIONS, ShiftScheduleCalendar

# Edits are applied one after another.
PARALLEL_UPDATES = 1

if TYPE_CHECKING:
    from custom_components.shift_schedule.data import ShiftScheduleConfigEntry
    from homeassistant.core import HomeAssistant
    from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ShiftScheduleConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    """Set up the calendar platform."""
    async_add_entities(
        ShiftScheduleCalendar(entry.runtime_data.coordinator, description) for description in ENTITY_DESCRIPTIONS
    )
