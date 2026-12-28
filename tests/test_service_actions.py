"""Tests for the actions that enter, delete and read shifts."""

from typing import Any

import pytest
from pytest_homeassistant.common import MockConfigEntry

from custom_components.shift_schedule.const import CONF_SHIFT_TYPES, DOMAIN
from homeassistant.const import ATTR_CONFIG_ENTRY_ID
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import ServiceValidationError

EARLY = {"code": "F", "name": "Früh", "start": "06:00:00", "end": "14:00:00"}
MONDAY = "2027-01-04"

pytestmark = pytest.mark.freeze_time("2027-01-04 11:00:00+00:00")


async def _call(hass: HomeAssistant, entry: MockConfigEntry, action: str, **data: Any) -> Any:
    return await hass.services.async_call(
        DOMAIN, action, {ATTR_CONFIG_ENTRY_ID: entry.entry_id, **data}, blocking=True, return_response=True
    )


async def test_times_are_entered_from_today(hass: HomeAssistant, init_integration: MockConfigEntry) -> None:
    """Without a start date the first entry is today's, and times need no shift type."""
    await _call(hass, init_integration, "set_shifts", shifts="06:00-14:00 - 22:00-06:00")

    response = await _call(hass, init_integration, "get_shifts", days=3)
    assert response["shifts"] == [
        {"date": MONDAY, "name": None, "start": "2027-01-04T06:00:00+01:00", "end": "2027-01-04T14:00:00+01:00"},
        {"date": "2027-01-06", "name": None, "start": "2027-01-06T22:00:00+01:00", "end": "2027-01-07T06:00:00+01:00"},
    ]
    assert len((await _call(hass, init_integration, "get_shifts", days=2))["shifts"]) == 1


@pytest.mark.parametrize("config_entry", [{CONF_SHIFT_TYPES: [EARLY]}], indirect=True)
async def test_entering_again_replaces_those_days(hass: HomeAssistant, init_integration: MockConfigEntry) -> None:
    """The entered days are replaced, a dash clears its day, and later days stay."""
    await _call(hass, init_integration, "set_shifts", start_date=MONDAY, shifts="F F F")
    for _ in range(2):
        await _call(hass, init_integration, "set_shifts", start_date=MONDAY, shifts="14:00-22:00 -")

    shifts = (await _call(hass, init_integration, "get_shifts"))["shifts"]
    assert [(shift["date"], shift["name"]) for shift in shifts] == [(MONDAY, None), ("2027-01-06", "Früh")]


async def test_delete_shifts(hass: HomeAssistant, init_integration: MockConfigEntry) -> None:
    """Both ends of the range are included, and one day is the default."""
    await _call(hass, init_integration, "set_shifts", start_date=MONDAY, shifts="6-14 6-14 6-14 6-14")

    assert await _call(hass, init_integration, "delete_shifts", start_date=MONDAY) == {"deleted": 1}
    assert await _call(hass, init_integration, "delete_shifts", start_date="2027-01-05", end_date="2027-01-06") == {
        "deleted": 2
    }
    assert len((await _call(hass, init_integration, "get_shifts"))["shifts"]) == 1


@pytest.mark.parametrize(
    ("action", "data", "key"),
    [
        ("set_shifts", {"shifts": "6-14 X"}, "invalid_shift"),
        ("set_shifts", {"shifts": " "}, "empty_plan"),
        ("set_shifts", {"shifts": "6-14,,6-14"}, "empty_entry"),
        ("set_shifts", {"start_date": "2027-03-28", "shifts": "02:30-03:15"}, "skipped_by_clock_change"),
        ("delete_shifts", {"start_date": MONDAY, "end_date": "2027-01-03"}, "end_before_start"),
    ],
)
async def test_invalid_input_changes_nothing(
    hass: HomeAssistant, init_integration: MockConfigEntry, action: str, data: dict[str, str], key: str
) -> None:
    """A mistake is reported and leaves the plan as it was."""
    await _call(hass, init_integration, "set_shifts", shifts="22-6")

    with pytest.raises(ServiceValidationError) as err:
        await _call(hass, init_integration, action, **data)

    assert err.value.translation_key == key
    assert len((await _call(hass, init_integration, "get_shifts"))["shifts"]) == 1
