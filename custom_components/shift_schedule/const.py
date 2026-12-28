"""Constants for shift_schedule."""

from logging import Logger, getLogger

LOGGER: Logger = getLogger(__package__)

DOMAIN = "shift_schedule"

CONF_DAYS_AHEAD = "days_ahead"
CONF_SHIFT_TYPES = "shift_types"

DEFAULT_DAYS_AHEAD = 14
MAX_DAYS_AHEAD = 60
