"""Handlers for the actions that enter, delete and read shifts."""

from collections.abc import Iterable
from datetime import timedelta
from typing import TYPE_CHECKING

from custom_components.shift_schedule.const import DOMAIN
from homeassistant.exceptions import ServiceValidationError
from homeassistant.util import dt as dt_util

if TYPE_CHECKING:
    from custom_components.shift_schedule.data import ShiftScheduleConfigEntry
    from custom_components.shift_schedule.logic import Shift
    from homeassistant.core import HomeAssistant, ServiceCall, ServiceResponse
    from homeassistant.util.json import JsonValueType

ATTR_DAYS = "days"
ATTR_END_DATE = "end_date"
ATTR_SHIFTS = "shifts"
ATTR_START_DATE = "start_date"

DEFAULT_DAYS = 7
MAX_DAYS = 366


def _as_response(shifts: Iterable[Shift]) -> ServiceResponse:
    """Return the shifts with local times, ready for templates."""
    tz = dt_util.get_default_time_zone()
    items: list[JsonValueType] = [
        {
            "date": shift.day(tz).isoformat(),
            "name": shift.name,
            "start": shift.start.astimezone(tz).isoformat(),
            "end": shift.end.astimezone(tz).isoformat(),
        }
        for shift in shifts
    ]
    return {"shifts": items}


async def async_handle_set_shifts(
    hass: HomeAssistant, entry: ShiftScheduleConfigEntry, call: ServiceCall
) -> ServiceResponse:
    """
    Enter one shift per day from the start date on.

    Returns:
        The shifts that were entered.

    """
    start_date = call.data.get(ATTR_START_DATE) or dt_util.now().date()
    return _as_response(await entry.runtime_data.coordinator.async_set_plan(start_date, call.data[ATTR_SHIFTS]))


async def async_handle_delete_shifts(
    hass: HomeAssistant, entry: ShiftScheduleConfigEntry, call: ServiceCall
) -> ServiceResponse:
    """
    Delete the shifts from the start date to the end date.

    Returns:
        How many shifts were deleted.

    Raises:
        ServiceValidationError: If the end date is before the start date.

    """
    start_date = call.data[ATTR_START_DATE]
    end_date = call.data.get(ATTR_END_DATE, start_date)
    if end_date < start_date:
        raise ServiceValidationError(translation_domain=DOMAIN, translation_key="end_before_start")
    return {"deleted": await entry.runtime_data.coordinator.async_delete_days(start_date, end_date)}


async def async_handle_get_shifts(
    hass: HomeAssistant, entry: ShiftScheduleConfigEntry, call: ServiceCall
) -> ServiceResponse:
    """
    Read the shifts of the next days.

    Returns:
        The shifts starting on the requested days.

    """
    start_date = call.data.get(ATTR_START_DATE) or dt_util.now().date()
    end_date = start_date + timedelta(days=call.data[ATTR_DAYS] - 1)
    return _as_response(entry.runtime_data.coordinator.shifts_between(start_date, end_date))
