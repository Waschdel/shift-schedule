"""The shift data model."""

from collections.abc import Mapping
from dataclasses import dataclass, field
from datetime import UTC, date, datetime, time, timedelta, tzinfo
from typing import Any
from uuid import uuid4


@dataclass(frozen=True, kw_only=True)
class Shift:
    """
    One planned shift.

    Start and end are kept in UTC, so that comparing and subtracting them stays correct across a clock change.
    """

    start: datetime
    end: datetime
    name: str | None = None
    description: str | None = None
    location: str | None = None
    uid: str = field(default_factory=lambda: uuid4().hex)

    def day(self, tz: tzinfo) -> date:
        """Return the local day the shift belongs to, which is the day it starts on."""
        return self.start.astimezone(tz).date()

    def label(self, tz: tzinfo) -> str:
        """Return the shift's name, or its local times when it has none."""
        return self.name or f"{self.start.astimezone(tz):%H:%M}-{self.end.astimezone(tz):%H:%M}"

    def as_dict(self) -> dict[str, Any]:
        """Return the JSON-serializable form that from_dict reads back."""
        return {
            "uid": self.uid,
            "start": self.start.isoformat(),
            "end": self.end.isoformat(),
            "name": self.name,
            "description": self.description,
            "location": self.location,
        }

    @classmethod
    def from_dict(cls, data: Mapping[str, Any]) -> Shift:
        """Build a shift from its stored form."""
        return cls(
            uid=data["uid"],
            start=datetime.fromisoformat(data["start"]),
            end=datetime.fromisoformat(data["end"]),
            name=data["name"],
            description=data["description"],
            location=data["location"],
        )


def _parse_configured_time(text: str) -> time:
    """Parse a time as leniently as Home Assistant's time selector, which also lets `6:00` through."""
    hour, minute, *seconds = (int(part) for part in text.split(":"))
    return time(hour, minute, seconds[0] if seconds else 0)


@dataclass(frozen=True, kw_only=True)
class ShiftTimes:
    """The local start and end time of a shift, not yet tied to a day."""

    start: time
    end: time
    name: str | None = None

    def on(self, day: date, tz: tzinfo) -> Shift:
        """
        Return the shift starting on a day; an end that is not after the start falls on the next day.

        A start in the hour skipped when the clocks go forward can come out later than the end.
        """
        end_day = day if self.end > self.start else day + timedelta(days=1)
        return Shift(
            start=datetime.combine(day, self.start, tz).astimezone(UTC),
            end=datetime.combine(end_day, self.end, tz).astimezone(UTC),
            name=self.name,
        )


@dataclass(frozen=True, kw_only=True)
class ShiftType:
    """A named pair of times that can be entered by its code or name."""

    code: str
    name: str
    start: time
    end: time

    @property
    def times(self) -> ShiftTimes:
        """Return the times a shift of this type has."""
        return ShiftTimes(start=self.start, end=self.end, name=self.name)

    def matches(self, text: str) -> bool:
        """Return whether a text is this type's code or name, ignoring case."""
        return text.strip().casefold() in {self.code.casefold(), self.name.casefold()}

    @classmethod
    def from_dict(cls, data: Mapping[str, str]) -> ShiftType:
        """Build a shift type from its configured form."""
        return cls(
            code=data["code"].strip(),
            name=data["name"].strip(),
            start=_parse_configured_time(data["start"]),
            end=_parse_configured_time(data["end"]),
        )
