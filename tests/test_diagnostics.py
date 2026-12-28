"""Tests for the diagnostics download."""

from pytest_homeassistant.common import MockConfigEntry
from pytest_homeassistant.components.diagnostics import get_diagnostics_for_config_entry
from pytest_homeassistant.typing import ClientSessionGenerator

from custom_components.shift_schedule.const import DOMAIN
from homeassistant.const import ATTR_CONFIG_ENTRY_ID
from homeassistant.core import HomeAssistant
from homeassistant.setup import async_setup_component


async def test_diagnostics_hold_no_name_and_no_times(
    hass: HomeAssistant, hass_client: ClientSessionGenerator, init_integration: MockConfigEntry
) -> None:
    """The download says how many shifts there are, not whose or when."""
    assert await async_setup_component(hass, "diagnostics", {})
    await hass.services.async_call(
        DOMAIN, "set_shifts", {ATTR_CONFIG_ENTRY_ID: init_integration.entry_id, "shifts": "6-14 6-14"}, blocking=True
    )

    result = await get_diagnostics_for_config_entry(hass, hass_client, init_integration)

    assert result["entry"]["data"] == {"name": "**REDACTED**"}
    assert result["schedule"]["shift_count"] == 2
