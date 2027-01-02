"""Proportional fan attached to a Vimar climate zone."""

from homeassistant.components.fan import FanEntity, FanEntityFeature
from homeassistant.const import Platform
from homeassistant.core import callback
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers import entity_registry as er

from .base_entity import BaseEntity
from .const import DOMAIN
from .vimar.model.component.vimar_climate import HVACAction, VimarClimate
from .vimar.model.enum.action_type import ActionType
from .vimar.model.enum.sstype_enum import SsType


@callback
def setup_climate_fans(hass, entry, async_add_entities):
    """Discover on first active output, then remember the type across restarts."""
    coordinator = entry.runtime_data
    registry = er.async_get(hass)
    added = set()

    @callback
    def discover():
        entities = []
        for zone in coordinator.data.get_climates():
            if zone.device_name != SsType.CLIMA_ZONE.value or zone.id in added:
                continue
            fan = ClimateFan(coordinator, zone)
            if not zone.fan_percentage_enabled and not registry.async_get_entity_id(
                Platform.FAN, DOMAIN, fan.unique_id
            ):
                continue
            added.add(zone.id)
            entities.append(fan)
        if entities:
            async_add_entities(entities)

    entry.async_on_unload(coordinator.async_add_listener(discover))
    discover()


class ClimateFan(BaseEntity, FanEntity):
    """The thermostat owns the output. Only speed and automatic control are writable."""

    _component: VimarClimate
    _attr_speed_count = 100

    @property
    def preset_modes(self):
        return ["auto", "manual"]

    @property
    def unique_id(self):
        return f"{super().unique_id}_climate_fan"

    @property
    def name(self):
        return f"{self._component.name} Fan"

    @property
    def device_class(self):
        return None

    _attr_supported_features = FanEntityFeature.SET_SPEED | FanEntityFeature.PRESET_MODE

    @property
    def percentage(self):
        return self._component.fan_percentage

    @property
    def is_on(self):
        return self.percentage > 0 if self.percentage is not None else None

    @property
    def preset_mode(self):
        automatic = self._component.fan_automatic
        if automatic is None:
            return None
        return "auto" if automatic else "manual"

    @property
    def extra_state_attributes(self):
        return {"speed_control_available": self._can_control}

    @property
    def _can_control(self):
        return bool(
            self._component.fan_writable
            and self._component.fan_percentage_enabled
            and self._component.hvac_action in (HVACAction.HEATING, HVACAction.COOLING)
        )

    def _check_output(self):
        if not self._can_control:
            raise HomeAssistantError("The climate fan output is not active or writable")

    async def async_set_percentage(self, percentage):
        # HA normally translates 0% into turn_off, which this output cannot do.
        self._check_output()
        if type(percentage) is not int or not 1 <= percentage <= 100:
            raise HomeAssistantError("Climate fan speed must be from 1 to 100%")
        await self.hass.async_add_executor_job(
            self.send, ActionType.SET_FAN_PERCENTAGE, percentage
        )

    def set_preset_mode(self, preset_mode):
        self._check_output()
        if preset_mode == "auto":
            self.send(ActionType.SET_FAN_AUTOMATIC)
        elif preset_mode == "manual":
            self.send(ActionType.SET_FAN_MANUAL)
        else:
            raise HomeAssistantError("Unsupported climate fan preset")
