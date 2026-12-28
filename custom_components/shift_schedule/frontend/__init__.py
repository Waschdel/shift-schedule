"""Dashboard cards that ship with the integration."""

from hashlib import sha256
from pathlib import Path
from typing import TYPE_CHECKING

from custom_components.shift_schedule.const import DOMAIN
from homeassistant.components.frontend import add_extra_js_url
from homeassistant.components.http import StaticPathConfig

if TYPE_CHECKING:
    from homeassistant.core import HomeAssistant

CARDS_PATH = Path(__file__).parent / "cards.js"
CARDS_URL = f"/{DOMAIN}/cards.js"


def _content_hash() -> str:
    return sha256(CARDS_PATH.read_bytes()).hexdigest()[:8]


async def async_register_cards(hass: HomeAssistant) -> None:
    """Serve the cards and load them on every dashboard; the hash in the URL makes browsers fetch a changed file."""
    version = await hass.async_add_executor_job(_content_hash)
    await hass.http.async_register_static_paths([StaticPathConfig(CARDS_URL, str(CARDS_PATH), cache_headers=True)])
    add_extra_js_url(hass, f"{CARDS_URL}?v={version}")


__all__ = ["CARDS_URL", "async_register_cards"]
