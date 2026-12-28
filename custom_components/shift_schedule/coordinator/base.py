"""Coordinator that stores the shifts and hands the current schedule to every entity."""

from collections.abc import Iterable, Mapping
from dataclasses import replace
from datetime import UTC, date, datetime, timedelta
from typing import TYPE_CHECKING, Any

from custom_components.shift_schedule.const import CONF_DAYS_AHEAD, CONF_SHIFT_TYPES, DEFAULT_DAYS_AHEAD, DOMAIN, LOGGER
from custom_components.shift_schedule.logic import (
    EmptyEntryError,
    PlanError,
    Schedule,
    Shift,
    ShiftType,
    evaluate,
    next_change,
    parse_plan,
    parse_shift,
)
from homeassistant.components.calendar import (
    EVENT_DESCRIPTION,
    EVENT_END,
    EVENT_LOCATION,
    EVENT_RRULE,
    EVENT_START,
    EVENT_SUMMARY,
)
from homeassistant.core import CALLBACK_TYPE, callback
from homeassistant.exceptions import ServiceValidationError
from homeassistant.helpers.event import async_track_point_in_utc_time
from homeassistant.helpers.storage import Store
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator
from homeassistant.util import dt as dt_util

if TYPE_CHECKING:
    from custom_components.shift_schedule.data import ShiftScheduleConfigEntry
    from homeassistant.core import HomeAssistant

STORAGE_VERSION = 1


def _store(hass: HomeAssistant, entry_id: str) -> Store[dict[str, Any]]:
    return Store(hass, STORAGE_VERSION, f"{DOMAIN}.{entry_id}")


async def async_remove_stored_shifts(hass: HomeAssistant, entry_id: str) -> None:
    """Delete the stored shifts of a config entry that was removed."""
    await _store(hass, entry_id).async_remove()


def _invalid_shift(exception: PlanError) -> ServiceValidationError:
    if isinstance(exception, EmptyEntryError):
        return ServiceValidationError(
            translation_domain=DOMAIN,
            translation_key="empty_entry",
            translation_placeholders={"position": str(exception.position)},
        )
    return ServiceValidationError(
        translation_domain=DOMAIN,
        translation_key="invalid_shift",
        translation_placeholders={"entry": exception.entry},
    )


class ShiftScheduleDataUpdateCoordinator(DataUpdateCoordinator[Schedule]):
    """Own the shifts of one config entry and recompute the schedule whenever it changes."""

    config_entry: ShiftScheduleConfigEntry

    def __init__(self, hass: HomeAssistant, config_entry: ShiftScheduleConfigEntry) -> None:
        """Set up the coordinator for one config entry."""
        super().__init__(hass, LOGGER, name=DOMAIN, config_entry=config_entry, update_interval=None)
        self._store = _store(hass, config_entry.entry_id)
        self._shifts: tuple[Shift, ...] = ()
        self._shift_types = tuple(ShiftType.from_dict(item) for item in config_entry.options.get(CONF_SHIFT_TYPES, ()))
        self._days_ahead = int(config_entry.options.get(CONF_DAYS_AHEAD, DEFAULT_DAYS_AHEAD))
        self._cancel_timer: CALLBACK_TYPE | None = None

    async def _async_setup(self) -> None:
        """Load the stored shifts before the first refresh."""
        if stored := await self._store.async_load():
            self._shifts = tuple(Shift.from_dict(item) for item in stored["shifts"])

    async def _async_update_data(self) -> Schedule:
        """
        Compute the schedule for the current moment.

        Returns:
            The schedule entities read.

        """
        return self._evaluate()

    @callback
    def async_stop(self) -> None:
        """Cancel the pending recomputation."""
        if self._cancel_timer:
            self._cancel_timer()
            self._cancel_timer = None

    @callback
    def _evaluate(self) -> Schedule:
        """Compute the schedule and plan the next computation for the moment it changes."""
        now = dt_util.utcnow()
        tz = dt_util.get_default_time_zone()
        self.async_stop()
        self._cancel_timer = async_track_point_in_utc_time(
            self.hass, self._handle_timer, next_change(self._shifts, now, tz)
        )
        return evaluate(self._shifts, now, tz, self._days_ahead)

    @callback
    def _handle_timer(self, _now: datetime) -> None:
        self._cancel_timer = None
        self.async_set_updated_data(self._evaluate())

    async def _async_save(self, shifts: Iterable[Shift]) -> None:
        """
        Store the shifts and hand them to the entities.

        Raises:
            ServiceValidationError: If the clocks going forward leave a shift without any duration.

        """
        shifts = tuple(shifts)
        for shift in shifts:
            if shift.end <= shift.start:
                raise ServiceValidationError(
                    translation_domain=DOMAIN,
                    translation_key="skipped_by_clock_change",
                    translation_placeholders={"date": shift.day(dt_util.get_default_time_zone()).isoformat()},
                )
        self._shifts = shifts
        self.async_set_updated_data(self._evaluate())
        await self._store.async_save({"shifts": [shift.as_dict() for shift in self.data.shifts]})

    def shifts_between(self, first_day: date, last_day: date) -> list[Shift]:
        """Return the shifts starting on the given local days, both included."""
        tz = dt_util.get_default_time_zone()
        return [shift for shift in self.data.shifts if first_day <= shift.day(tz) <= last_day]

    async def async_set_plan(self, first_day: date, plan: str) -> list[Shift]:
        """
        Enter one plan entry per day, replacing every shift that starts on those days.

        Returns:
            The shifts that were entered.

        Raises:
            ServiceValidationError: If the plan or an entry is empty, or an entry is not understood.

        """
        try:
            days = parse_plan(plan, self._shift_types)
        except PlanError as exception:
            raise _invalid_shift(exception) from exception
        if not days:
            raise ServiceValidationError(translation_domain=DOMAIN, translation_key="empty_plan")

        tz = dt_util.get_default_time_zone()
        added = [times.on(first_day + timedelta(days=offset), tz) for offset, times in enumerate(days) if times]
        replaced = {shift.uid for shift in self.shifts_between(first_day, first_day + timedelta(days=len(days) - 1))}
        await self._async_save([*(shift for shift in self._shifts if shift.uid not in replaced), *added])
        return added

    async def async_delete_days(self, first_day: date, last_day: date) -> int:
        """
        Delete every shift starting on the given local days, both included.

        Returns:
            How many shifts were deleted.

        """
        deleted = {shift.uid for shift in self.shifts_between(first_day, last_day)}
        await self._async_save(shift for shift in self._shifts if shift.uid not in deleted)
        return len(deleted)

    async def async_create_from_event(self, event: Mapping[str, Any]) -> None:
        """Add the shifts a calendar event describes."""
        await self._async_save([*self._shifts, *self._shifts_from_event(event)])

    async def async_update_from_event(self, uid: str, event: Mapping[str, Any]) -> None:
        """Replace a shift with what the edited calendar event describes."""
        self._ensure_exists(uid)
        first, *others = self._shifts_from_event(event)
        kept = (shift for shift in self._shifts if shift.uid != uid)
        await self._async_save([*kept, replace(first, uid=uid), *others])

    async def async_delete(self, uid: str) -> None:
        """Delete one shift."""
        self._ensure_exists(uid)
        await self._async_save(shift for shift in self._shifts if shift.uid != uid)

    def _ensure_exists(self, uid: str) -> None:
        if all(shift.uid != uid for shift in self._shifts):
            raise ServiceValidationError(translation_domain=DOMAIN, translation_key="shift_not_found")

    def _shifts_from_event(self, event: Mapping[str, Any]) -> list[Shift]:
        """
        Translate a calendar event into shifts.

        An event with times is one shift. An all-day event takes its times from its title and is one shift per day.

        Returns:
            At least one shift.

        Raises:
            ServiceValidationError: If the event repeats, or is an all-day event whose title gives no times.

        """
        if event.get(EVENT_RRULE):
            raise ServiceValidationError(translation_domain=DOMAIN, translation_key="recurring_not_supported")

        start, end = event[EVENT_START], event[EVENT_END]
        summary = (event.get(EVENT_SUMMARY) or "").strip()
        details: dict[str, Any] = {
            "description": event.get(EVENT_DESCRIPTION) or None,
            "location": event.get(EVENT_LOCATION) or None,
        }

        if isinstance(start, datetime):
            return [
                Shift(start=start.astimezone(UTC), end=end.astimezone(UTC), name=self._name_from(summary), **details)
            ]

        try:
            times = parse_shift(summary, self._shift_types)
        except PlanError as exception:
            raise ServiceValidationError(
                translation_domain=DOMAIN, translation_key="all_day_without_times"
            ) from exception
        tz = dt_util.get_default_time_zone()
        return [
            replace(times.on(start + timedelta(days=offset), tz), **details)
            for offset in range(max((end - start).days, 1))
        ]

    def _name_from(self, summary: str) -> str | None:
        """Return the shift name an event title stands for; a title that only repeats times is none."""
        try:
            return parse_shift(summary, self._shift_types).name
        except PlanError:
            return summary or None
