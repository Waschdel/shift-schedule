"""
Runtime data types for shift_schedule.

Access pattern: entry.runtime_data.coordinator
"""

from dataclasses import dataclass
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from homeassistant.config_entries import ConfigEntry

    from .coordinator import ShiftScheduleDataUpdateCoordinator


type ShiftScheduleConfigEntry = ConfigEntry[ShiftScheduleData]


@dataclass
class ShiftScheduleData:
    """Runtime data stored on the config entry after a successful setup."""

    coordinator: ShiftScheduleDataUpdateCoordinator
