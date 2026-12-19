"""Opt in to replacing the thermostat more-info dialog."""

import voluptuous as vol

from .base import OptionsSection


class ClimateCardSection(OptionsSection):
    id = "climate_card"

    async def is_applicable(self, hass):
        return bool(
            self._entry.options.get(self.id)
            or self._entry.runtime_data.data.get_climates()
        )

    async def build_schema(self, hass, current):
        return vol.Schema(
            {vol.Required("enabled", default=current.get("enabled", False)): bool}
        )
