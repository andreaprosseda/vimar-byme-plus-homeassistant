"""OptionsFlow section for analog output representation."""

import voluptuous as vol
from homeassistant.helpers.selector import SelectSelector, SelectSelectorConfig

from ..output_control import (
    OUTPUT_CONTROL_DOMAINS,
    SECTION_OUTPUT_CONTROL,
    get_output_control_domain,
)
from .base import OptionsSection


class OutputControlSection(OptionsSection):
    id = SECTION_OUTPUT_CONTROL

    def __init__(self, entry):
        super().__init__(entry)
        self._by_label = {}

    def _collect(self):
        coordinator = getattr(self._entry, "runtime_data", None)
        data = getattr(coordinator, "data", None)
        if data is None:
            return []
        return [
            c
            for c in data.get_switches()
            if get_output_control_domain(c, self._entry.options) is not None
        ]

    async def is_applicable(self, hass):
        return bool(self._collect())

    async def build_schema(self, hass, current):
        self._by_label = {f"{c.name} (#{c.id})": c for c in self._collect()}
        selector = SelectSelector(
            SelectSelectorConfig(
                options=[
                    {"value": "fan", "label": "Fan (speed control)"},
                    {"value": "switch", "label": "Switch (On/Off)"},
                ]
            )
        )
        return vol.Schema(
            {
                vol.Required(
                    label,
                    default=get_output_control_domain(component, {self.id: current}),
                ): selector
                for label, component in self._by_label.items()
            }
        )

    async def transform_user_input(self, hass, user_input):
        # Preserve choices for devices temporarily absent from discovery.
        result = dict(self._entry.options.get(self.id, {}))
        for label, domain in user_input.items():
            component = self._by_label.get(label)
            if component is not None and domain in OUTPUT_CONTROL_DOMAINS:
                result[str(component.id)] = domain
        return result
