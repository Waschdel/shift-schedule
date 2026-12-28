"""Parsing of typed shift plans such as `06:00-14:00, 22:00-06:00, -`."""

from collections.abc import Iterable
from datetime import time
import re

from .shift import ShiftTimes, ShiftType

_DASH = r"[-\u2013\u2014]"
_TIME = r"\d{1,2}(?::\d{2})?"
_RANGE = rf"(?P<start>{_TIME})\s*{_DASH}\s*(?P<end>{_TIME})"
_END = r"(?=$|[\s,;])"

_RANGE_PATTERN = re.compile(_RANGE)
_FREE_PATTERN = re.compile(_DASH)
_ENTRY_PATTERN = re.compile(rf"{_RANGE}{_END}|{_DASH}{_END}|[^\s,;]+")

_MIDNIGHT_AS_END_HOUR = 24


class PlanError(ValueError):
    """An entry that is neither a time range, a shift type nor a free day."""

    def __init__(self, entry: str) -> None:
        """Keep the entry that could not be understood."""
        super().__init__(f"Not a shift: {entry}")
        self.entry = entry


def _parse_time(text: str) -> time:
    hour, _, minute = text.partition(":")
    if int(hour) == _MIDNIGHT_AS_END_HOUR and not int(minute or 0):
        return time(0)
    return time(int(hour), int(minute or 0))


def parse_shift(text: str, types: Iterable[ShiftType] = ()) -> ShiftTimes:
    """
    Read one shift, given as a time range or as the code or name of a shift type.

    Raises:
        PlanError: If the text is neither.

    """
    text = text.strip()
    if match := _RANGE_PATTERN.fullmatch(text):
        try:
            return ShiftTimes(start=_parse_time(match["start"]), end=_parse_time(match["end"]))
        except ValueError as exception:
            raise PlanError(text) from exception
    for shift_type in types:
        if shift_type.matches(text):
            return shift_type.times
    raise PlanError(text)


def parse_plan(text: str, types: Iterable[ShiftType] = ()) -> list[ShiftTimes | None]:
    """
    Read a plan with one entry per day, separated by spaces, commas, semicolons or line breaks.

    Returns:
        The shift of each day, or None for a day entered as a dash.

    Raises:
        PlanError: If an entry is not understood.

    """
    types = tuple(types)
    entries = [match.group() for match in _ENTRY_PATTERN.finditer(text)]
    return [None if _FREE_PATTERN.fullmatch(entry) else parse_shift(entry, types) for entry in entries]


def is_valid_name(name: str) -> bool:
    """Return whether a shift type name cannot be mistaken for a time range or a free day."""
    name = name.strip()
    return bool(name) and not _RANGE_PATTERN.fullmatch(name) and not _FREE_PATTERN.fullmatch(name)


def is_valid_code(code: str) -> bool:
    """Return whether a code is a valid name that also stays one entry when typed into a plan."""
    code = code.strip()
    match = _ENTRY_PATTERN.fullmatch(code)
    return is_valid_name(code) and match is not None
