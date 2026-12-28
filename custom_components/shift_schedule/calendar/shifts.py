"""Editable calendar holding the shifts."""

from datetime import datetime
from typing import TYPE_CHECKING, Any

from custom_components.shift_schedule.entity import ShiftScheduleEntity
from homeassistant.components.calendar import (
    CalendarEntity,
    CalendarEntityDescription,
    CalendarEntityFeature,
    CalendarEvent,
)
from homeassistant.util import dt as dt_util

if TYPE_CHECKING:
    from custom_components.shift_schedule.logic import Shift
    from homeassistant.core import HomeAssistant

# The calendar is what the integration is for, so it carries the device name alone.
ENTITY_DESCRIPTIONS: tuple[CalendarEntityDescription, ...] = (
    CalendarEntityDescription(
        key="shifts",
        translation_key="shifts",
        name=None,
    ),
)


def _as_event(shift: Shift) -> CalendarEvent:
    return CalendarEvent(
        uid=shift.uid,
        start=dt_util.as_local(shift.start),
        end=dt_util.as_local(shift.end),
        summary=shift.label(dt_util.get_default_time_zone()),
        description=shift.description,
        location=shift.location,
    )


class ShiftScheduleCalendar(CalendarEntity, ShiftScheduleEntity):
    """Calendar that shows the shifts and lets the user edit them."""

    _attr_supported_features = (
        CalendarEntityFeature.CREATE_EVENT | CalendarEntityFeature.DELETE_EVENT | CalendarEntityFeature.UPDATE_EVENT
    )

    @property
    def event(self) -> CalendarEvent | None:
        """Return the current shift, or the next one."""
        shift = self.coordinator.data.current or self.coordinator.data.upcoming
        return _as_event(shift) if shift else None

    async def async_get_events(
        self, hass: HomeAssistant, start_date: datetime, end_date: datetime
    ) -> list[CalendarEvent]:
        """Return the shifts between two moments."""
        return [_as_event(shift) for shift in self.coordinator.data.overlapping(start_date, end_date)]

    async def async_create_event(self, **kwargs: Any) -> None:
        """Add a shift."""
        await self.coordinator.async_create_from_event(kwargs)

    async def async_update_event(
        self,
        uid: str,
        event: dict[str, Any],
        recurrence_id: str | None = None,
        recurrence_range: str | None = None,
    ) -> None:
        """Change a shift."""
        await self.coordinator.async_update_from_event(uid, event)

    async def async_delete_event(
        self,
        uid: str,
        recurrence_id: str | None = None,
        recurrence_range: str | None = None,
    ) -> None:
        """Delete a shift."""
        await self.coordinator.async_delete(uid)
