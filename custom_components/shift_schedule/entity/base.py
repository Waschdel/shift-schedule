"""Base entity class for shift_schedule."""

from typing import TYPE_CHECKING

from custom_components.shift_schedule.const import DOMAIN
from custom_components.shift_schedule.coordinator import ShiftScheduleDataUpdateCoordinator
from homeassistant.helpers.device_registry import DeviceEntryType, DeviceInfo
from homeassistant.helpers.update_coordinator import CoordinatorEntity

if TYPE_CHECKING:
    from homeassistant.helpers.entity import EntityDescription


class ShiftScheduleEntity(CoordinatorEntity[ShiftScheduleDataUpdateCoordinator]):
    """Base entity providing device info and unique ID."""

    _attr_has_entity_name = True

    def __init__(
        self,
        coordinator: ShiftScheduleDataUpdateCoordinator,
        entity_description: EntityDescription,
    ) -> None:
        """Initialize the entity."""
        super().__init__(coordinator)
        self.entity_description = entity_description
        entry = coordinator.config_entry
        self._attr_unique_id = f"{entry.entry_id}_{entity_description.key}"
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, entry.entry_id)},
            name=entry.title,
            manufacturer="Shift Schedule",
            entry_type=DeviceEntryType.SERVICE,
        )
