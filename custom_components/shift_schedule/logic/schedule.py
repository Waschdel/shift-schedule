"""What a list of shifts means at a given moment."""

from collections.abc import Iterable
from dataclasses import dataclass
from datetime import UTC, date, datetime, time, timedelta, tzinfo

from .shift import Shift

MAX_LABEL_LENGTH = 255


@dataclass(frozen=True, kw_only=True)
class DayPlan:
    """The shifts starting on one day, summed up."""

    label: str | None = None
    start: datetime | None = None
    end: datetime | None = None


@dataclass(frozen=True, kw_only=True)
class PlanRow:
    """One line of the plan: a shift, or a day without one."""

    day: date
    shift: Shift | None = None
    label: str | None = None


@dataclass(frozen=True, kw_only=True)
class Schedule:
    """All shifts, and the ones that matter now."""

    shifts: tuple[Shift, ...]
    current: Shift | None
    upcoming: Shift | None
    upcoming_label: str | None
    today: DayPlan
    tomorrow: DayPlan
    rows: tuple[PlanRow, ...]

    def overlapping(self, start: datetime, end: datetime) -> list[Shift]:
        """Return the shifts that lie at least partly between two moments."""
        return [shift for shift in self.shifts if shift.start < end and shift.end > start]


def _plan_for(day: date, shifts: Iterable[Shift], tz: tzinfo) -> DayPlan:
    of_day = [shift for shift in shifts if shift.day(tz) == day]
    if not of_day:
        return DayPlan()
    return DayPlan(
        label=", ".join(shift.label(tz) for shift in of_day)[:MAX_LABEL_LENGTH],
        start=of_day[0].start,
        end=max(shift.end for shift in of_day),
    )


def _rows_from(first_day: date, days: int, shifts: Iterable[Shift], tz: tzinfo) -> tuple[PlanRow, ...]:
    by_day: dict[date, list[Shift]] = {first_day + timedelta(days=offset): [] for offset in range(days)}
    for shift in shifts:
        if (day := shift.day(tz)) in by_day:
            by_day[day].append(shift)
    return tuple(
        PlanRow(day=day, shift=shift, label=shift.label(tz) if shift else None)
        for day, of_day in by_day.items()
        for shift in of_day or (None,)
    )


def evaluate(shifts: Iterable[Shift], now: datetime, tz: tzinfo, days_ahead: int) -> Schedule:
    """
    Sort the shifts and work out which of them are current, next, today's and tomorrow's.

    The rows cover today and the days after it, days_ahead in total.
    """
    ordered = tuple(sorted(shifts, key=lambda shift: (shift.start, shift.end)))
    today = now.astimezone(tz).date()
    upcoming = next((shift for shift in ordered if shift.start > now), None)
    return Schedule(
        shifts=ordered,
        current=next((shift for shift in ordered if shift.start <= now < shift.end), None),
        upcoming=upcoming,
        upcoming_label=upcoming.label(tz) if upcoming else None,
        today=_plan_for(today, ordered, tz),
        tomorrow=_plan_for(today + timedelta(days=1), ordered, tz),
        rows=_rows_from(today, days_ahead, ordered, tz),
    )


def next_change(shifts: Iterable[Shift], now: datetime, tz: tzinfo) -> datetime:
    """Return when evaluate next gives a different result: a shift starts or ends, or the local day changes."""
    midnight = datetime.combine(now.astimezone(tz).date() + timedelta(days=1), time(0), tz).astimezone(UTC)
    boundaries = [moment for shift in shifts for moment in (shift.start, shift.end) if moment > now]
    return min([midnight, *boundaries])
