"""
Entity package for shift_schedule.

All platform entities inherit from (PlatformEntity, ShiftScheduleEntity) and read coordinator.data.
Unique IDs follow the pattern {entry_id}_{description.key}.
"""

from .base import ShiftScheduleEntity

__all__ = ["ShiftScheduleEntity"]
