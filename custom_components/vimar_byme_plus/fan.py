"""Vimar fan platform."""

from .climate_fan import setup_climate_fans


async def async_setup_entry(hass, entry, async_add_entities):
    setup_climate_fans(hass, entry, async_add_entities)
