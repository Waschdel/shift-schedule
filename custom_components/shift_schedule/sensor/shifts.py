"""Sensor descriptions for today's, tomorrow's and the next shift."""

from datetime import datetime
from typing import TYPE_CHECKING, Any

from homeassistant.components.sensor import SensorDeviceClass
from homeassistant.util import dt as dt_util

from .entity import ATTR_DAYS, ShiftScheduleSensorEntityDescription

if TYPE_CHECKING:
    from custom_components.shift_schedule.logic import DayPlan, PlanRow

STATE_NO_SHIFT = "no_shift"


def _local(moment: datetime | None) -> str | None:
    return dt_util.as_local(moment).isoformat() if moment else None


def _day_attributes(day: DayPlan) -> dict[str, Any]:
    return {"shift_start": _local(day.start), "shift_end": _local(day.end)}


def _as_item(row: PlanRow) -> dict[str, str | None]:
    return {
        "date": row.day.isoformat(),
        "shift": row.label,
        "start": _local(row.shift.start if row.shift else None),
        "end": _local(row.shift.end if row.shift else None),
    }


ENTITY_DESCRIPTIONS: tuple[ShiftScheduleSensorEntityDescription, ...] = (
    ShiftScheduleSensorEntityDescription(
        key="shift_today",
        translation_key="shift_today",
        value_fn=lambda schedule: schedule.today.label or STATE_NO_SHIFT,
        attributes_fn=lambda schedule: _day_attributes(schedule.today),
    ),
    ShiftScheduleSensorEntityDescription(
        key="shift_tomorrow",
        translation_key="shift_tomorrow",
        value_fn=lambda schedule: schedule.tomorrow.label or STATE_NO_SHIFT,
        attributes_fn=lambda schedule: _day_attributes(schedule.tomorrow),
    ),
    ShiftScheduleSensorEntityDescription(
        key="next_shift_start",
        translation_key="next_shift_start",
        device_class=SensorDeviceClass.TIMESTAMP,
        value_fn=lambda schedule: schedule.upcoming.start if schedule.upcoming else None,
        attributes_fn=lambda schedule: {
            "shift": schedule.upcoming_label,
            "shift_end": _local(schedule.upcoming.end if schedule.upcoming else None),
        },
    ),
    ShiftScheduleSensorEntityDescription(
        key="upcoming_shifts",
        translation_key="upcoming_shifts",
        value_fn=lambda schedule: sum(row.shift is not None for row in schedule.rows),
        attributes_fn=lambda schedule: {ATTR_DAYS: [_as_item(row) for row in schedule.rows]},
    ),
)
