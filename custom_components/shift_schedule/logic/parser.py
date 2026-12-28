"""Parsing of typed shift plans such as `06:00-14:00, 22:00-06:00, -`."""

from collections.abc import Iterable
from datetime import time
import re

from .shift import ShiftTimes, ShiftType

_DASH = r"[-\u2013\u2014]"
_CLOCK_TIME = r"\d{1,2}:\d{2}"
_TIME = r"\d{1,2}(?::\d{2})?"
# Bare hours need a dash without spaces, so that the codes in `1 - 2` stay two shifts around a free day.
_RANGE = rf"(?:{_CLOCK_TIME}\s*{_DASH}\s*{_CLOCK_TIME}|{_TIME}{_DASH}{_TIME})"
_END = r"(?=$|[\s,;])"

_CLOCK_TIME_PATTERN = re.compile(_CLOCK_TIME)
_DASH_PATTERN = re.compile(_DASH)
_FIELD_SEPARATOR_PATTERN = re.compile(r"[,;]")
_RANGE_PATTERN = re.compile(_RANGE)
_ENTRY_PATTERN = re.compile(rf"{_RANGE}{_END}|{_DASH}{_END}|[^\s,;]+")

_MIDNIGHT_AS_END_HOUR = 24


class PlanError(ValueError):
    """An entry that is neither a time range, a shift type nor a free day."""

    def __init__(self, entry: str) -> None:
        """Keep the entry that could not be understood."""
        super().__init__(f"Not a shift: {entry}")
        self.entry = entry


class EmptyEntryError(PlanError):
    """Nothing between two separators, which would move every later entry to the wrong day."""

    def __init__(self, position: int) -> None:
        """Keep which entry of the plan is empty, counted from 1."""
        super().__init__("")
        self.position = position


def _parse_time(text: str) -> time:
    hour, _, minute = text.strip().partition(":")
    return time(int(hour), int(minute or 0))


def _parse_end(text: str) -> time:
    hour, _, minute = text.strip().partition(":")
    if int(hour) == _MIDNIGHT_AS_END_HOUR and not int(minute or 0):
        return time(0)
    return _parse_time(text)


def parse_shift(text: str, types: Iterable[ShiftType] = ()) -> ShiftTimes:
    """
    Read one shift, given as a time range or as the code or name of a shift type.

    Raises:
        PlanError: If the text is neither.

    """
    text = text.strip()
    if _RANGE_PATTERN.fullmatch(text):
        start, end = _DASH_PATTERN.split(text)
        try:
            return ShiftTimes(start=_parse_time(start), end=_parse_end(end))
        except ValueError as exception:
            raise PlanError(text) from exception
    for shift_type in types:
        if shift_type.matches(text):
            return shift_type.times
    raise PlanError(text)


def parse_plan(text: str, types: Iterable[ShiftType] = ()) -> list[ShiftTimes | None]:
    """
    Read a plan with one entry per day, separated by spaces, commas, semicolons or line breaks.

    A comma or semicolon after the last entry is ignored.

    Returns:
        The shift of each day, or None for a day entered as a dash.

    Raises:
        EmptyEntryError: If there is nothing between two separators.
        PlanError: If an entry is not understood.

    """
    types = tuple(types)
    fields = _FIELD_SEPARATOR_PATTERN.split(text)
    if not fields[-1].strip():
        fields.pop()
    days: list[ShiftTimes | None] = []
    for plan_field in fields:
        entries = _ENTRY_PATTERN.findall(plan_field)
        if not entries:
            raise EmptyEntryError(len(days) + 1)
        days.extend(None if _DASH_PATTERN.fullmatch(entry) else parse_shift(entry, types) for entry in entries)
    return days


def is_valid_name(name: str) -> bool:
    """Return whether a shift type name cannot be mistaken for a time, a time range or a free day."""
    name = name.strip()
    return bool(name) and not any(
        pattern.fullmatch(name) for pattern in (_CLOCK_TIME_PATTERN, _RANGE_PATTERN, _DASH_PATTERN)
    )


def is_valid_code(code: str) -> bool:
    """Return whether a code is a valid name that also stays one entry when typed into a plan."""
    code = code.strip()
    match = _ENTRY_PATTERN.fullmatch(code)
    return is_valid_name(code) and match is not None
