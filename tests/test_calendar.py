"""Tests for editing shifts in the calendar."""

from typing import Any

import pytest
from pytest_homeassistant.typing import WebSocketGenerator

from custom_components.shift_schedule.const import CONF_SHIFT_TYPES
from homeassistant.core import HomeAssistant

EARLY = {"code": "F", "name": "Früh", "start": "06:00:00", "end": "14:00:00"}
ENTITY_ID = "calendar.alex"

pytestmark = [
    pytest.mark.freeze_time("2027-01-04 11:00:00+00:00"),
    pytest.mark.parametrize("config_entry", [{CONF_SHIFT_TYPES: [EARLY]}], indirect=True),
]


async def _events(hass: HomeAssistant) -> list[dict[str, Any]]:
    response = await hass.services.async_call(
        "calendar",
        "get_events",
        {"entity_id": ENTITY_ID, "start_date_time": "2027-01-04 00:00:00", "end_date_time": "2027-01-18 00:00:00"},
        blocking=True,
        return_response=True,
    )
    return response[ENTITY_ID]["events"]


async def _send(client: Any, command: str, **data: Any) -> dict[str, Any]:
    await client.send_json_auto_id({"type": f"calendar/event/{command}", "entity_id": ENTITY_ID, **data})
    return await client.receive_json()


@pytest.mark.usefixtures("init_integration")
async def test_create_update_delete(hass: HomeAssistant, hass_ws_client: WebSocketGenerator) -> None:
    """A shift entered with its times can be edited and deleted from the calendar dialog."""
    client = await hass_ws_client(hass)
    event = {"summary": "Inventur", "dtstart": "2027-01-05T08:00:00+01:00", "dtend": "2027-01-05T12:30:00+01:00"}
    assert (await _send(client, "create", event={**event, "description": "Halle 2"}))["success"]
    [created] = await _events(hass)
    assert (created["summary"], created["start"], created["description"]) == ("Inventur", event["dtstart"], "Halle 2")

    uid = await _uid(client)
    edited = {**event, "summary": "08:00-12:30", "dtend": "2027-01-05T13:00:00+01:00"}
    assert (await _send(client, "update", uid=uid, event=edited))["success"]
    [updated] = await _events(hass)
    assert updated["summary"] == "08:00-13:00"

    assert (await _send(client, "delete", uid=uid))["success"]
    assert await _events(hass) == []
    assert not (await _send(client, "delete", uid=uid))["success"]


async def _uid(client: Any) -> str:
    """Return the ID of the only event, as the calendar panel receives it."""
    await client.send_json_auto_id(
        {
            "type": "calendar/event/subscribe",
            "entity_id": ENTITY_ID,
            "start": "2027-01-04T00:00:00+01:00",
            "end": "2027-01-18T00:00:00+01:00",
        }
    )
    subscribed = await client.receive_json()
    assert subscribed["success"]
    pushed = await client.receive_json()
    await client.send_json_auto_id({"type": "unsubscribe_events", "subscription": subscribed["id"]})
    assert (await client.receive_json())["success"]
    return pushed["event"]["events"][0]["uid"]


@pytest.mark.usefixtures("init_integration")
@pytest.mark.parametrize(("title", "name"), [("früh", "Früh"), ("06:00-14:00", "06:00-14:00")])
async def test_all_day_event_takes_times_from_its_title(
    hass: HomeAssistant, hass_ws_client: WebSocketGenerator, title: str, name: str
) -> None:
    """An all-day event over three days becomes three shifts."""
    client = await hass_ws_client(hass)
    event = {"summary": title, "dtstart": "2027-01-05", "dtend": "2027-01-08"}
    assert (await _send(client, "create", event=event))["success"]

    events = await _events(hass)
    assert [(item["start"], item["summary"]) for item in events] == [
        (f"2027-01-0{day}T06:00:00+01:00", name) for day in (5, 6, 7)
    ]


@pytest.mark.usefixtures("init_integration")
@pytest.mark.parametrize(
    ("event", "message"),
    [
        pytest.param(
            {"summary": "Urlaub", "dtstart": "2027-01-05", "dtend": "2027-01-06"}, "all-day event", id="no times"
        ),
        pytest.param(
            {"summary": "F", "dtstart": "2027-01-05", "dtend": "2027-01-06", "rrule": "FREQ=DAILY;COUNT=2"},
            "Repeating events",
            id="repeating",
        ),
        pytest.param(
            {"summary": "02:30-03:15", "dtstart": "2027-03-28", "dtend": "2027-03-29"},
            "clocks go forward",
            id="skipped by the clock change",
        ),
    ],
)
async def test_unsupported_events_are_refused(
    hass: HomeAssistant, hass_ws_client: WebSocketGenerator, event: dict[str, str], message: str
) -> None:
    """The dialog reports what cannot be stored instead of dropping it silently."""
    response = await _send(await hass_ws_client(hass), "create", event=event)

    assert response["error"]["code"] == "failed"
    assert message in response["error"]["message"]
    assert await _events(hass) == []
