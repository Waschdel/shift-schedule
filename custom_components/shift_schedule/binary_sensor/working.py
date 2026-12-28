"""Binary sensor telling whether a shift is running."""

from custom_components.shift_schedule.entity import ShiftScheduleEntity
from homeassistant.components.binary_sensor import BinarySensorEntity, BinarySensorEntityDescription

ENTITY_DESCRIPTIONS: tuple[BinarySensorEntityDescription, ...] = (
    BinarySensorEntityDescription(
        key="working",
        translation_key="working",
    ),
)


class ShiftScheduleWorkingSensor(BinarySensorEntity, ShiftScheduleEntity):
    """Binary sensor that is on during a shift."""

    @property
    def is_on(self) -> bool:
        """Return whether a shift is running."""
        return self.coordinator.data.current is not None
