"""Sensor entity for shift_schedule."""

from collections.abc import Callable
from dataclasses import dataclass
from datetime import datetime
from typing import Any

from custom_components.shift_schedule.entity import ShiftScheduleEntity
from custom_components.shift_schedule.logic import Schedule
from homeassistant.components.sensor import SensorEntity, SensorEntityDescription

ATTR_DAYS = "days"


@dataclass(frozen=True, kw_only=True)
class ShiftScheduleSensorEntityDescription(SensorEntityDescription):
    """Describes a sensor and how to read it from the schedule."""

    value_fn: Callable[[Schedule], str | int | datetime | None]
    attributes_fn: Callable[[Schedule], dict[str, Any]]


class ShiftScheduleSensor(SensorEntity, ShiftScheduleEntity):
    """Sensor backed by one value of the schedule."""

    _unrecorded_attributes = frozenset({ATTR_DAYS})

    entity_description: ShiftScheduleSensorEntityDescription

    @property
    def native_value(self) -> str | int | datetime | None:
        """Return the value read from the schedule."""
        return self.entity_description.value_fn(self.coordinator.data)

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        """Return the details that belong to the value."""
        return self.entity_description.attributes_fn(self.coordinator.data)
