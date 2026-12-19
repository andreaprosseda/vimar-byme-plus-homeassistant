"""Load one versioned frontend module while any gateway is loaded."""

import asyncio
import hashlib
import logging
from pathlib import Path

from homeassistant.components import frontend
from homeassistant.components.http import StaticPathConfig
from homeassistant.core import callback
from homeassistant.helpers.start import async_at_started

from .const import DOMAIN

_PATH = f"/{DOMAIN}/vimar-climate-card.js"
_FILE = Path(__file__).parent / "www" / "vimar-climate-card.js"
_KEY = f"{DOMAIN}_climate_card"
_LOGGER = logging.getLogger(__name__)


class _Card:
    def __init__(self):
        self.lock = asyncio.Lock()
        self.url = None
        self.entries = set()

    async def register(self, hass):
        async with self.lock:
            if not self.entries or frontend.DATA_EXTRA_MODULE_URL not in hass.data:
                return
            if self.url is None:
                source = await hass.async_add_executor_job(_FILE.read_bytes)
                revision = hashlib.sha256(source).hexdigest()[:12]
                await hass.http.async_register_static_paths(
                    [StaticPathConfig(_PATH, str(_FILE), True)]
                )
                self.url = f"{_PATH}?v={revision}"
            if (
                self.entries
                and self.url not in hass.data[frontend.DATA_EXTRA_MODULE_URL].urls
            ):
                frontend.add_extra_js_url(hass, self.url)


def enable_card(hass, entry):
    """Keep the static route across reloads, removing only the module URL."""
    card = hass.data.setdefault(_KEY, _Card())
    card.entries.add(entry.entry_id)

    async def register(hass):
        try:
            await card.register(hass)
        except Exception:
            _LOGGER.exception("Could not register the optional Vimar climate card")

    @callback
    def remove():
        card.entries.discard(entry.entry_id)
        if (
            not card.entries
            and card.url
            and frontend.DATA_EXTRA_MODULE_URL in hass.data
            and card.url in hass.data[frontend.DATA_EXTRA_MODULE_URL].urls
        ):
            frontend.remove_extra_js_url(hass, card.url)

    entry.async_on_unload(remove)
    entry.async_on_unload(async_at_started(hass, register))
