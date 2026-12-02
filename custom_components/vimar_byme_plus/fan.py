"""Vimar analog output fan control."""

from homeassistant.components.fan import (
    FanEntity,
    FanEntityFeature,
)
from homeassistant.exceptions import HomeAssistantError

from .base_entity import BaseEntity
from .output_control import get_output_control_domain
from .vimar.model.enum.action_type import ActionType


async def async_setup_entry(hass, entry, async_add_entities):
    coordinator = entry.runtime_data

    entities = [
        VimarFan(coordinator, component)
        for component in coordinator.data.get_switches()
        if get_output_control_domain(component, entry.options) == "fan"
    ]

    async_add_entities(entities, True)


class VimarFan(BaseEntity, FanEntity):

    _attr_supported_features = (
        FanEntityFeature.SET_SPEED
        | FanEntityFeature.TURN_ON
        | FanEntityFeature.TURN_OFF
    )

    _attr_speed_count = 100

    @property
    def device_class(self):
        return None

    @property
    def is_on(self):
        return self._component.is_on

    @property
    def percentage(self):
        if not self.is_on:
            return 0
        return self._component.percentage

    @property
    def minimum_percentage(self):
        value = self._component.minimum_percentage
        return value if value is not None else 1

    @property
    def extra_state_attributes(self):
        return {
            "minimum_percentage": self.minimum_percentage,
            "vimar_output_value": self._component.percentage,
        }

    async def async_set_percentage(self, percentage):
        percentage = int(percentage)

        if percentage == 0:
            await self.async_turn_off()
            return

        if not self.is_on:
            raise HomeAssistantError(
                "Turn on the fan before setting its percentage"
            )

        percentage = max(
            self.minimum_percentage,
            min(100, percentage),
        )

        self.send(ActionType.SET_LEVEL, percentage)

    async def async_turn_on(
        self, percentage=None, preset_mode=None, **kwargs
    ):
        if percentage is not None:
            await self.async_set_percentage(percentage)
        elif not self.is_on:
            self.send(ActionType.ON)

    async def async_turn_off(self, **kwargs):
        self.send(ActionType.OFF)
