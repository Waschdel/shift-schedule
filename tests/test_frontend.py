"""Tests for the dashboard cards that ship with the integration."""

import pytest
from pytest_homeassistant.common import MockConfigEntry
from pytest_homeassistant.typing import ClientSessionGenerator, WebSocketGenerator

from custom_components.shift_schedule.frontend import CARDS_URL
from homeassistant.components.frontend import DATA_EXTRA_MODULE_URL
from homeassistant.core import HomeAssistant


@pytest.mark.usefixtures("init_integration")
async def test_cards_are_loaded_and_served(hass: HomeAssistant, hass_client: ClientSessionGenerator) -> None:
    """Every dashboard loads the cards from a URL that answers with them."""
    [url] = [url for url in hass.data[DATA_EXTRA_MODULE_URL].urls if url.startswith(CARDS_URL)]

    response = await (await hass_client()).get(url)

    assert response.status == 200
    assert "javascript" in response.headers["Content-Type"]
    script = await response.text()
    assert "shift-schedule-week-card" in script
    assert "shift-schedule-list-card" in script


async def test_second_schedule_does_not_register_the_cards_again(
    hass: HomeAssistant, init_integration: MockConfigEntry
) -> None:
    """The cards belong to the integration, so another person's schedule adds nothing."""
    other = MockConfigEntry(domain=init_integration.domain, title="Kim", data={"name": "Kim"})
    other.add_to_hass(hass)

    assert await hass.config_entries.async_setup(other.entry_id)
    assert len([url for url in hass.data[DATA_EXTRA_MODULE_URL].urls if url.startswith(CARDS_URL)]) == 1


@pytest.mark.freeze_time("2027-01-04 11:00:00+00:00")
async def test_calls_the_cards_make(
    hass: HomeAssistant, init_integration: MockConfigEntry, hass_ws_client: WebSocketGenerator
) -> None:
    """A card finds its schedule by the calendar, saves a run of days and receives them in local time."""
    client = await hass_ws_client(hass)
    await client.send_json_auto_id({"type": "config/entity_registry/get", "entity_id": "calendar.alex"})
    entry_id = (await client.receive_json())["result"]["config_entry_id"]
    assert entry_id == init_integration.entry_id

    await client.send_json_auto_id(
        {
            "type": "calendar/event/subscribe",
            "entity_id": "calendar.alex",
            "start": "2027-01-04T00:00:00",
            "end": "2027-01-11T00:00:00",
        }
    )
    assert (await client.receive_json())["success"]
    assert (await client.receive_json())["event"] == {"events": []}

    await hass.services.async_call(
        init_integration.domain,
        "set_shifts",
        {"config_entry_id": entry_id, "start_date": "2027-01-09", "shifts": "12:00-20:30, 22:00-06:00"},
        blocking=True,
    )

    events = (await client.receive_json())["event"]["events"]
    assert [(event["start"], event["end"]) for event in events] == [
        ("2027-01-09T12:00:00+01:00", "2027-01-09T20:30:00+01:00"),
        ("2027-01-10T22:00:00+01:00", "2027-01-11T06:00:00+01:00"),
    ]
