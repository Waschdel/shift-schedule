"""Service action registration for shift_schedule."""

from collections.abc import Awaitable, Callable
from typing import TYPE_CHECKING

import probatio

from custom_components.shift_schedule.const import DOMAIN
from homeassistant.const import ATTR_CONFIG_ENTRY_ID
from homeassistant.core import SupportsResponse, callback
from homeassistant.helpers import config_validation as cv
from homeassistant.helpers.service import async_get_config_entry

from .shifts import (
    ATTR_DAYS,
    ATTR_END_DATE,
    ATTR_SHIFTS,
    ATTR_START_DATE,
    DEFAULT_DAYS,
    MAX_DAYS,
    async_handle_delete_shifts,
    async_handle_get_shifts,
    async_handle_set_shifts,
)

if TYPE_CHECKING:
    from custom_components.shift_schedule.data import ShiftScheduleConfigEntry
    from homeassistant.core import HomeAssistant, ServiceCall, ServiceResponse

    type ActionHandler = Callable[[HomeAssistant, ShiftScheduleConfigEntry, ServiceCall], Awaitable[ServiceResponse]]

SERVICE_DELETE_SHIFTS = "delete_shifts"
SERVICE_GET_SHIFTS = "get_shifts"
SERVICE_SET_SHIFTS = "set_shifts"

DELETE_SHIFTS_SCHEMA = probatio.Schema(
    {
        probatio.Required(ATTR_CONFIG_ENTRY_ID): cv.string,
        probatio.Required(ATTR_START_DATE): cv.date,
        probatio.Optional(ATTR_END_DATE): cv.date,
    },
)
GET_SHIFTS_SCHEMA = probatio.Schema(
    {
        probatio.Required(ATTR_CONFIG_ENTRY_ID): cv.string,
        probatio.Optional(ATTR_START_DATE): cv.date,
        probatio.Optional(ATTR_DAYS, default=DEFAULT_DAYS): probatio.All(
            probatio.Coerce(int), probatio.Range(min=1, max=MAX_DAYS)
        ),
    },
)
SET_SHIFTS_SCHEMA = probatio.Schema(
    {
        probatio.Required(ATTR_CONFIG_ENTRY_ID): cv.string,
        probatio.Required(ATTR_SHIFTS): cv.string,
        probatio.Optional(ATTR_START_DATE): cv.date,
    },
)


@callback
def async_setup_services(hass: HomeAssistant) -> None:
    """Register the integration's service actions once, at component level."""

    @callback
    def register(name: str, handler: ActionHandler, schema: probatio.Schema, response: SupportsResponse) -> None:
        async def handle(call: ServiceCall) -> ServiceResponse:
            entry: ShiftScheduleConfigEntry = async_get_config_entry(hass, DOMAIN, call.data[ATTR_CONFIG_ENTRY_ID])
            return await handler(hass, entry, call)

        if not hass.services.has_service(DOMAIN, name):
            hass.services.async_register(DOMAIN, name, handle, schema=schema, supports_response=response)

    register(SERVICE_DELETE_SHIFTS, async_handle_delete_shifts, DELETE_SHIFTS_SCHEMA, SupportsResponse.OPTIONAL)
    register(SERVICE_GET_SHIFTS, async_handle_get_shifts, GET_SHIFTS_SCHEMA, SupportsResponse.ONLY)
    register(SERVICE_SET_SHIFTS, async_handle_set_shifts, SET_SHIFTS_SCHEMA, SupportsResponse.OPTIONAL)
