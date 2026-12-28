"""Tests for setting up a schedule and its shift types."""

import pytest
from pytest_homeassistant.common import MockConfigEntry

from custom_components.shift_schedule.const import CONF_DAYS_AHEAD, CONF_SHIFT_TYPES, DOMAIN
from homeassistant.config_entries import SOURCE_USER
from homeassistant.const import CONF_NAME
from homeassistant.core import HomeAssistant
from homeassistant.data_entry_flow import FlowResultType

EARLY = {"code": "F", "name": "Früh", "start": "06:00:00", "end": "14:00:00"}


async def test_user_flow_creates_a_schedule(hass: HomeAssistant) -> None:
    """A name is all it takes; an empty one is refused first."""
    result = await hass.config_entries.flow.async_init(DOMAIN, context={"source": SOURCE_USER})
    assert result["type"] is FlowResultType.FORM

    result = await hass.config_entries.flow.async_configure(result["flow_id"], {CONF_NAME: "  "})
    assert result["errors"] == {CONF_NAME: "name_required"}

    result = await hass.config_entries.flow.async_configure(result["flow_id"], {CONF_NAME: " Alex "})
    assert result["type"] is FlowResultType.CREATE_ENTRY
    assert result["title"] == "Alex"
    await hass.async_block_till_done()


@pytest.mark.usefixtures("init_integration")
async def test_user_flow_refuses_the_same_name(hass: HomeAssistant) -> None:
    """Two schedules cannot share a name."""
    result = await hass.config_entries.flow.async_init(
        DOMAIN, context={"source": SOURCE_USER}, data={CONF_NAME: "Alex"}
    )
    assert result["type"] is FlowResultType.ABORT
    assert result["reason"] == "already_configured"


@pytest.mark.parametrize(
    ("shift_types", "error"),
    [
        ([EARLY, {**EARLY, "name": "Other"}], "duplicate_shift_type"),
        ([{**EARLY, "code": "A B"}], "invalid_code"),
        ([{**EARLY, "name": "-"}], "invalid_name"),
    ],
)
async def test_options_flow(
    hass: HomeAssistant,
    init_integration: MockConfigEntry,
    shift_types: list[dict[str, str]],
    error: str,
) -> None:
    """Shift types that cannot be entered are refused, and valid ones are saved from the same form."""
    result = await hass.config_entries.options.async_init(init_integration.entry_id)
    result = await hass.config_entries.options.async_configure(result["flow_id"], {CONF_SHIFT_TYPES: shift_types})
    assert result["errors"] == {CONF_SHIFT_TYPES: error}

    result = await hass.config_entries.options.async_configure(result["flow_id"], {CONF_SHIFT_TYPES: [EARLY]})
    await hass.async_block_till_done()
    assert result["type"] is FlowResultType.CREATE_ENTRY
    assert init_integration.options == {CONF_DAYS_AHEAD: 14, CONF_SHIFT_TYPES: [EARLY]}
