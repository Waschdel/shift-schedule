"""Tests for plan parsing and schedule computation."""

from datetime import UTC, date, datetime, time, timedelta
from zoneinfo import ZoneInfo

import pytest

from custom_components.shift_schedule.logic import (
    EmptyEntryError,
    PlanError,
    ShiftTimes,
    ShiftType,
    evaluate,
    is_valid_code,
    next_change,
    parse_plan,
)

pytestmark = pytest.mark.unit

BERLIN = ZoneInfo("Europe/Berlin")
EARLY = ShiftType(code="F", name="Früh", start=time(6), end=time(14))
DAY = ShiftTimes(start=time(6), end=time(14))
NIGHT = ShiftTimes(start=time(22), end=time(6))


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        pytest.param("06:00-14:00, -, 22:00-06:00", [DAY, None, NIGHT], id="commas"),
        pytest.param("06:00-14:00 - 22:00-06:00", [DAY, None, NIGHT], id="free day between ranges"),
        pytest.param("06:00 - 14:00 - 22:00 - 06:00", [DAY, None, NIGHT], id="spaced dashes"),
        pytest.param("6-14\n22\u20136\n", [DAY, NIGHT], id="short times and en dash"),
        pytest.param("14:00-24:00", [ShiftTimes(start=time(14), end=time(0))], id="24:00"),
        pytest.param("f früh 22:00-06:00", [EARLY.times, EARLY.times, NIGHT], id="types and times mixed"),
        pytest.param("F, -,\nF,", [EARLY.times, None, EARLY.times], id="comma at the end of a line"),
        pytest.param(" ", [], id="empty"),
    ],
)
def test_parse_plan(text: str, expected: list[ShiftTimes | None]) -> None:
    """Each way of writing a plan gives one entry per day."""
    assert parse_plan(text, [EARLY]) == expected


@pytest.mark.parametrize("entry", ["X", "25:00-26:00", "06:60-14:00", "06:00", "06:00-14:00h", "24:00-06:00"])
def test_parse_plan_names_the_bad_entry(entry: str) -> None:
    """An entry that is not understood is reported as typed."""
    with pytest.raises(PlanError) as err:
        parse_plan(f"F {entry} -", [EARLY])
    assert err.value.entry == entry


@pytest.mark.parametrize("text", ["F,,F", "F, , F", "F;\n;F", "F,,"])
def test_empty_entry_is_refused(text: str) -> None:
    """A blank day is reported, because skipping it would move the later shifts."""
    with pytest.raises(EmptyEntryError) as err:
        parse_plan(text, [EARLY])
    assert err.value.position == 2


@pytest.mark.parametrize("text", ["1 - 2", "1\n-\n2"])
def test_numeric_codes_around_a_free_day(text: str) -> None:
    """Numeric codes with a spaced dash between them are not a time range."""
    first = ShiftType(code="1", name="Früh", start=time(6), end=time(14))
    second = ShiftType(code="2", name="Spät", start=time(14), end=time(22))

    assert parse_plan(text, [first, second]) == [first.times, None, second.times]


def test_shift_type_time_without_leading_zero() -> None:
    """The time selector lets such a time through, so it must not stop the schedule from loading."""
    shift_type = ShiftType.from_dict({"code": "F", "name": "Früh", "start": "6:00", "end": "14:00:00"})

    assert (shift_type.start, shift_type.end) == (time(6), time(14))


@pytest.mark.parametrize(
    ("code", "valid"),
    [
        ("F", True),
        ("N1", True),
        ("1", True),
        ("6:00", False),
        ("", False),
        ("A B", False),
        ("A,B", False),
        ("-", False),
        ("6-14", False),
    ],
)
def test_code_must_be_typeable(code: str, valid: bool) -> None:
    """A code the plan parser would read as something else is refused."""
    assert is_valid_code(code) is valid


@pytest.mark.parametrize(
    ("day", "hours"),
    [
        pytest.param(date(2027, 3, 27), 7, id="clocks go forward"),
        pytest.param(date(2027, 10, 30), 9, id="clocks go back"),
        pytest.param(date(2027, 1, 4), 8, id="ordinary night"),
    ],
)
def test_night_shift_length_follows_the_clock_change(day: date, hours: int) -> None:
    """A night shift keeps its local times, so its length changes with the clocks."""
    shift = NIGHT.on(day, BERLIN)

    assert shift.end - shift.start == timedelta(hours=hours)
    assert shift.label(BERLIN) == "22:00-06:00"
    assert shift.day(BERLIN) == day


def test_same_start_and_end_is_a_full_day() -> None:
    """A 24-hour duty is entered with the same time twice."""
    shift = ShiftTimes(start=time(7), end=time(7)).on(date(2027, 1, 4), BERLIN)

    assert shift.end - shift.start == timedelta(hours=24)


def test_night_shift_belongs_to_the_day_it_starts() -> None:
    """After midnight the night shift is still running, but today has none."""
    shift = NIGHT.on(date(2027, 1, 4), BERLIN)
    now = datetime(2027, 1, 5, 2, tzinfo=BERLIN).astimezone(UTC)

    schedule = evaluate([shift], now, BERLIN, 7)

    assert schedule.current == shift
    assert schedule.today.label is None
    assert next_change([shift], now, BERLIN) == shift.end


def test_next_change_is_midnight_without_shifts() -> None:
    """Today and tomorrow move on at local midnight."""
    now = datetime(2027, 1, 4, 12, tzinfo=BERLIN).astimezone(UTC)

    assert next_change([], now, BERLIN) == datetime(2027, 1, 5, tzinfo=BERLIN)


def test_rows_list_free_days_and_every_shift_of_a_day() -> None:
    """A day without a shift keeps its row, and a split shift takes two."""
    monday = date(2027, 1, 4)
    late = ShiftTimes(start=time(17), end=time(20))
    shifts = [late.on(monday, BERLIN), DAY.on(monday, BERLIN), DAY.on(date(2027, 1, 7), BERLIN)]
    now = datetime(2027, 1, 4, 23, 30, tzinfo=BERLIN).astimezone(UTC)

    rows = evaluate(shifts, now, BERLIN, 3).rows

    assert [(row.day.day, row.label) for row in rows] == [(4, "06:00-14:00"), (4, "17:00-20:00"), (5, None), (6, None)]
