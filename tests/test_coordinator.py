"""Tests for the sensors over time and for keeping the shifts across restarts."""

from datetime import datetime, timedelta
from typing import Any

from freezegun.api import FrozenDateTimeFactory
import pytest
from pytest_homeassistant.common import MockConfigEntry, async_fire_time_changed

from custom_components.shift_schedule.const import CONF_DAYS_AHEAD, DOMAIN
from homeassistant.const import ATTR_CONFIG_ENTRY_ID
from homeassistant.core import HomeAssistant

pytestmark = pytest.mark.freeze_time("2027-01-04 11:00:00+00:00")


async def _set_shifts(hass: HomeAssistant, entry: MockConfigEntry, shifts: str) -> None:
    await hass.services.async_call(
        DOMAIN, "set_shifts", {ATTR_CONFIG_ENTRY_ID: entry.entry_id, "shifts": shifts}, blocking=True
    )
    await hass.async_block_till_done()


def _states(hass: HomeAssistant) -> tuple[str, str, str, str, str]:
    return tuple(
        hass.states.get(entity_id).state
        for entity_id in (
            "sensor.alex_shift_today",
            "sensor.alex_shift_tomorrow",
            "sensor.alex_next_shift_start",
            "binary_sensor.alex_working",
            "calendar.alex",
        )
    )


async def test_states_follow_the_clock(
    hass: HomeAssistant, init_integration: MockConfigEntry, freezer: FrozenDateTimeFactory
) -> None:
    """Every entity changes at the start, at midnight and at the end of a night shift."""
    assert _states(hass) == ("no_shift", "no_shift", "unknown", "off", "off")

    await _set_shifts(hass, init_integration, "22:00-06:00 14:00-22:00")
    first, second = "2027-01-04T21:00:00+00:00", "2027-01-05T13:00:00+00:00"
    assert _states(hass) == ("22:00-06:00", "14:00-22:00", first, "off", "off")
    assert hass.states.get("sensor.alex_shift_today").attributes["shift_end"] == "2027-01-05T06:00:00+01:00"

    for moment, expected in (
        ("2027-01-04T22:00:00+01:00", ("22:00-06:00", "14:00-22:00", second, "on", "on")),
        ("2027-01-05T00:00:00+01:00", ("14:00-22:00", "no_shift", second, "on", "on")),
        ("2027-01-05T06:00:00+01:00", ("14:00-22:00", "no_shift", second, "off", "off")),
        ("2027-01-05T14:00:00+01:00", ("14:00-22:00", "no_shift", "unknown", "on", "on")),
        ("2027-01-06T00:00:00+01:00", ("no_shift", "no_shift", "unknown", "off", "off")),
    ):
        freezer.move_to(datetime.fromisoformat(moment))
        async_fire_time_changed(hass)
        await hass.async_block_till_done()
        assert _states(hass) == expected, moment


async def test_shifts_survive_a_reload_and_go_with_the_entry(
    hass: HomeAssistant, init_integration: MockConfigEntry, hass_storage: dict[str, Any]
) -> None:
    """Shifts are stored until the schedule is removed."""
    await _set_shifts(hass, init_integration, "22:00-06:00")
    key = f"{DOMAIN}.{init_integration.entry_id}"
    assert key in hass_storage

    await hass.config_entries.async_reload(init_integration.entry_id)
    await hass.async_block_till_done()
    assert hass.states.get("sensor.alex_shift_today").state == "22:00-06:00"

    await hass.config_entries.async_remove(init_integration.entry_id)
    await hass.async_block_till_done()
    assert key not in hass_storage


@pytest.mark.parametrize("config_entry", [{CONF_DAYS_AHEAD: 3.0}], indirect=True)
async def test_upcoming_shifts_list_free_days(
    hass: HomeAssistant, init_integration: MockConfigEntry, freezer: FrozenDateTimeFactory
) -> None:
    """The list covers the configured days, follows edits to later days, and moves on at midnight."""
    entity_id = "sensor.alex_upcoming_shifts"
    free = {"shift": None, "start": None, "end": None}
    await _set_shifts(hass, init_integration, "- - 6-14")
    before = hass.states.get(entity_id)
    assert before.state == "1"
    assert before.attributes["days"] == [
        {"date": "2027-01-04", **free},
        {"date": "2027-01-05", **free},
        {
            "date": "2027-01-06",
            "shift": "06:00-14:00",
            "start": "2027-01-06T06:00:00+01:00",
            "end": "2027-01-06T14:00:00+01:00",
        },
    ]

    freezer.tick(timedelta(minutes=1))
    await _set_shifts(hass, init_integration, "- - 7-15")
    after = hass.states.get(entity_id)
    assert after.attributes["days"][2]["shift"] == "07:00-15:00"
    assert after.last_updated > before.last_updated

    freezer.move_to("2027-01-05T00:00:00+01:00")
    async_fire_time_changed(hass)
    await hass.async_block_till_done()
    assert [day["date"] for day in hass.states.get(entity_id).attributes["days"]] == [
        "2027-01-05",
        "2027-01-06",
        "2027-01-07",
    ]
