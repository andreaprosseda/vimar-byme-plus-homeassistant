"""Platform for cover integration."""

from __future__ import annotations

import asyncio
from functools import reduce
from typing import Any
from zlib import crc32

from homeassistant.components.climate import (
    ATTR_TEMPERATURE,
    ClimateEntity,
    ClimateEntityFeature,
    HVACAction,
    HVACMode,
)
from homeassistant.const import UnitOfTemperature
from homeassistant.core import HomeAssistant, HomeAssistantError
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from . import CoordinatorConfigEntry
from .base_entity import BaseEntity
from .coordinator import Coordinator
from .vimar.model.component.vimar_climate import (
    ChangeOverMode,
    PresetMode,
    VimarClimate,
)
from .vimar.model.enum.action_type import ActionType
from .vimar.utils.logger import log_info


async def async_setup_entry(
    hass: HomeAssistant,
    entry: CoordinatorConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up component based on a config entry."""
    coordinator = entry.runtime_data
    components = coordinator.data.get_climates()
    entities = [Climate(coordinator, component) for component in components]
    if entry.options.get("climate_card", {}).get("enabled", False):
        for entity in entities:
            entity._attr_extra_state_attributes = {"vimar_climate_popup": True}
    log_info(__name__, f"Climates found: {len(entities)}")
    async_add_entities(entities, True)


class Climate(BaseEntity, ClimateEntity):
    """Provides a Vimar Cover."""

    _component: VimarClimate
    _enable_turn_on_off_backwards_compatibility = False

    def __init__(self, coordinator: Coordinator, component: VimarClimate) -> None:
        """Initialize the clima."""
        self._component = component
        BaseEntity.__init__(self, coordinator, component)

    @property
    def temperature_unit(self) -> str:
        """Return the unit of temperature measurement for the system (TEMP_CELSIUS or TEMP_FAHRENHEIT)."""
        return UnitOfTemperature.CELSIUS

    @property
    def current_humidity(self) -> float | None:
        """Return the current humidity."""
        return self._component.current_humidity

    @property
    def target_humidity(self) -> float | None:
        """Return the target humidity the device is trying to reach."""
        return self._component.target_humidity

    @property
    def hvac_mode(self) -> HVACMode | None:
        """Return the current operation (e.g. heat, cool, idle). Used to determine state."""
        mode = self._component.hvac_mode
        return HVACMode(mode.value) if mode else None

    @property
    def hvac_modes(self) -> list[HVACMode]:
        """Return the list of available hvac operation modes."""
        modes = self._component.hvac_modes
        return [HVACMode(mode.value) for mode in modes] if modes else []

    @property
    def hvac_action(self) -> HVACAction | None:
        """Return the current running hvac operation if supported. The current HVAC action (heating, cooling)."""
        action = self._component.hvac_action
        return HVACAction(action.value) if action else None

    @property
    def current_temperature(self) -> float | None:
        """Return the current temperature."""
        return self._component.current_temperature

    @property
    def target_temperature(self) -> float | None:
        """Return the temperature currently set to be reached."""
        return self._component.target_temperature

    @property
    def target_temperature_step(self) -> float | None:
        """Return the supported step of target temperature. Can be increased or decreased."""
        return self._component.target_temperature_step

    @property
    def target_temperature_high(self) -> float | None:
        """Return the highbound target temperature we try to reach. Requires ClimateEntityFeature.TARGET_TEMPERATURE_RANGE."""
        return self._component.target_temperature_high

    @property
    def target_temperature_low(self) -> float | None:
        """Return the lowbound target temperature we try to reach. Requires ClimateEntityFeature.TARGET_TEMPERATURE_RANGE."""
        return self._component.target_temperature_low

    @property
    def preset_mode(self) -> str | None:
        """Return the current preset mode, e.g., home, away, temp. Requires ClimateEntityFeature.PRESET_MODE."""
        return self._component.preset_mode

    @property
    def preset_modes(self) -> list[str] | None:
        """Return a list of available preset modes. Requires ClimateEntityFeature.PRESET_MODE."""
        return self._component.preset_modes

    @property
    def fan_mode(self) -> str | None:
        """Return the fan setting. Requires ClimateEntityFeature.FAN_MODE."""
        mode = self._component.fan_mode
        return mode.ha_value if mode else None

    @property
    def fan_modes(self) -> list[str] | None:
        """Return the list of available fan modes. Requires ClimateEntityFeature.FAN_MODE."""
        return [mode.ha_value for mode in self._component.fan_modes]

    @property
    def swing_mode(self) -> str | None:
        """Return the swing setting. Requires ClimateEntityFeature.SWING_MODE."""
        return self._component.swing_mode

    @property
    def swing_modes(self) -> list[str] | None:
        """Return the list of available swing modes. Requires ClimateEntityFeature.SWING_MODE."""
        return self._component.swing_modes

    @property
    def supported_features(self) -> ClimateEntityFeature:
        """Return the list of supported features defined by using values in the ClimateEntityFeature enum and are combined using the bitwise or (|) operator."""
        features = [f.value for f in self._component.supported_features]
        return reduce(lambda x, y: x | y, features, ClimateEntityFeature(0))

    @property
    def min_temp(self) -> float:
        """Return the minimum temperature in temperature_unit."""
        return self._component.min_temp

    @property
    def max_temp(self) -> float:
        """Return the maximum temperature in temperature_unit."""
        return self._component.max_temp

    @property
    def min_humidity(self) -> float:
        """Return the minimum humidity."""
        return self._component.min_humidity

    @property
    def max_humidity(self) -> float:
        """Return the maximum humidity."""
        return self._component.max_humidity

    @property
    def extra_state_attributes(self):
        """Keep HA off semantics while reporting the actual Vimar zone state."""
        attrs = dict(super().extra_state_attributes or {})
        zone = self._component
        settings = getattr(zone, "settings", None) or {}
        if any(not key.endswith("_setpoints") for key in settings):
            # Notify open editors of changes without duplicating settings in history.
            writable = getattr(zone, "writable_settings", ())
            snapshot = (sorted(settings.items()), writable)
            attrs["vimar_settings_revision"] = crc32(repr(snapshot).encode())
        if getattr(zone, "weekly_programs", None):
            attrs["vimar_weekly_schedule"] = True
            # Trigger state updates without recording hundreds of slots in HA.
            attrs["vimar_schedule_revision"] = crc32(
                repr(sorted(zone.weekly_programs.items())).encode()
            )
            attrs["vimar_schedule_writable"] = list(
                getattr(zone, "writable_programs", ())
            )
            attrs["vimar_levels_writable"] = [
                season
                for season in zone.weekly_programs
                if f"{season}_setpoints" in getattr(zone, "writable_settings", ())
            ]
        if self.hvac_mode == HVACMode.OFF:
            attrs["vimar_season"] = {
                ChangeOverMode.HEAT: "heat",
                ChangeOverMode.COOL: "cool",
            }.get(zone.change_over_mode)
            status = zone.output_status
            if status is not None:
                attrs["vimar_output"] = (
                    "heating"
                    if status.is_heat()
                    else "cooling"
                    if status.is_cool()
                    else "idle"
                )
        return attrs or None

    def set_season(self, season: str) -> None:
        """Switch heating/cooling without changing power or preset."""
        zone = self._component
        if not zone.can_change_mode or not zone.permission_granted:
            raise HomeAssistantError("Season control is not available for this zone")
        self.send(ActionType.SET_SEASON, season)

    def set_hvac_mode(self, hvac_mode: HVACMode) -> None:
        """Set new target hvac mode."""
        if self._is_change_over(hvac_mode) and not self._component.permission_granted:
            message = "Insufficient permissions to switch between heating and cooling. Please refer to the ‘Grant Right Permissions’ section in GitHub README."
            raise HomeAssistantError(message)
        self.send(ActionType.SET_HVAC_MODE, hvac_mode.value)

    def _is_change_over(self, hvac_mode: HVACMode) -> bool:
        """Can switch between heating and cooling."""
        if hvac_mode == HVACMode.OFF:
            return False
        change_over = self._component.change_over_mode
        if change_over == ChangeOverMode.HEAT:
            return hvac_mode != HVACMode.HEAT
        if change_over == ChangeOverMode.COOL:
            return hvac_mode != HVACMode.COOL
        return True

    def turn_on(self) -> None:
        """Turn the climate on, restoring the real heat/cool selection."""
        change_over = self._component.change_over_mode
        if change_over == ChangeOverMode.HEAT and HVACMode.HEAT in self.hvac_modes:
            target = HVACMode.HEAT
        elif change_over == ChangeOverMode.COOL and HVACMode.COOL in self.hvac_modes:
            target = HVACMode.COOL
        else:
            target = next((m for m in self.hvac_modes if m != HVACMode.OFF), None)
        if target:
            self.set_hvac_mode(target)

    def turn_off(self) -> None:
        """Turn the climate off."""
        self.set_hvac_mode(HVACMode.OFF)

    def set_temperature(self, **kwargs: Any) -> None:
        """Set new target temperature."""
        temperature = kwargs.get(ATTR_TEMPERATURE)
        self.send(ActionType.SET_TEMP, temperature)

    def set_fan_mode(self, fan_mode: str) -> None:
        """Set new target fan mode."""
        self.send(ActionType.SET_LEVEL, fan_mode)

    async def async_set_preset_mode(self, preset_mode: str) -> None:
        """Some zones accept Timed manual only after returning to Auto."""
        if (
            self.preset_mode == PresetMode.MANUAL.vimar_value
            and preset_mode == PresetMode.TIMED_MANUAL.vimar_value
            and self._component.timed_manual_writable
        ):
            await self._async_return_to_auto()
        await super().async_set_preset_mode(preset_mode)

    async def _async_return_to_auto(self) -> None:
        """Wait for gateway feedback before issuing a second HVAC mode command."""
        auto = PresetMode.AUTO.vimar_value
        changed = asyncio.Event()

        def check_mode() -> None:
            if self.preset_mode != PresetMode.MANUAL.vimar_value:
                changed.set()

        unsubscribe = self.coordinator.async_add_listener(check_mode)
        try:
            await super().async_set_preset_mode(auto)
            try:
                async with asyncio.timeout(5):
                    await changed.wait()
            except TimeoutError as err:
                raise HomeAssistantError(
                    "Gateway did not confirm Auto before Timed manual"
                ) from err
            if self.preset_mode != auto:
                raise HomeAssistantError("Preset changed before Timed manual")
        finally:
            unsubscribe()

    def set_preset_mode(self, preset_mode: str) -> None:
        """Set new preset mode."""
        self.send(ActionType.SET_PRESET_MODE, preset_mode)
