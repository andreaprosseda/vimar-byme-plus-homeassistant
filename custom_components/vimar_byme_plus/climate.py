"""Platform for cover integration."""

from __future__ import annotations

import asyncio
from collections.abc import Callable
from functools import reduce
from typing import Any

import voluptuous as vol
from homeassistant.components.climate import (
    ATTR_TEMPERATURE,
    ClimateEntity,
    ClimateEntityFeature,
    HVACAction,
    HVACMode,
)
from homeassistant.const import UnitOfTemperature
from homeassistant.core import HomeAssistant, HomeAssistantError, SupportsResponse
from homeassistant.helpers import entity_platform
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from . import CoordinatorConfigEntry
from .base_entity import BaseEntity
from .const import DOMAIN
from .coordinator import Coordinator
from .schedule_copy import COPY_SCHEMA, async_copy_weekly_schedule
from .vimar.model.component import climate_settings
from .vimar.model.component.climate_settings import BEHAVIOURS, setting_commands
from .vimar.model.component.vimar_climate import ChangeOverMode, VimarClimate
from .vimar.model.enum.action_type import ActionType
from .vimar.utils.logger import log_info
from .weekly_schedule import decode_program, encode_changes

SCHEDULE_TIMEOUT = 15


async def async_setup_entry(
    hass: HomeAssistant,
    entry: CoordinatorConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up component based on a config entry."""
    coordinator = entry.runtime_data
    components = coordinator.data.get_climates()
    entities = [Climate(coordinator, component) for component in components]
    log_info(__name__, f"Climates found: {len(entities)}")
    async_add_entities(entities, True)
    register = (
        entity_platform.async_get_current_platform().async_register_entity_service
    )
    register(
        "get_weekly_schedule",
        {},
        "async_get_weekly_schedule",
        supports_response=SupportsResponse.ONLY,
    )
    register(
        "copy_weekly_schedule",
        COPY_SCHEMA,
        async_copy_weekly_schedule,
        supports_response=SupportsResponse.OPTIONAL,
    )
    register(
        "set_weekly_schedule",
        {
            vol.Required("season"): vol.In(("heat", "cool")),
            vol.Required("days"): dict,
            vol.Optional("expected"): dict,
        },
        "async_set_weekly_schedule",
    )

    register(
        "get_climate_settings",
        {},
        "async_get_climate_settings",
        supports_response=SupportsResponse.ONLY,
    )
    for service, fields in (
        ("set_program_setpoints", ("t1", "t2", "t3")),
        ("set_auxiliary_setpoints", ("reduction", "economy", "protection")),
    ):
        register(
            service,
            {
                vol.Required("season"): vol.In(("heat", "cool")),
                **{vol.Optional(key): vol.Any(int, float) for key in fields},
                vol.Optional("expected"): dict,
            },
            "async_" + service,
        )
    register(
        "set_climate_behaviour",
        {
            **{
                vol.Optional(key): vol.In(options)
                for key, options in BEHAVIOURS.items()
            },
            vol.Optional("expected"): dict,
        },
        "async_set_climate_behaviour",
    )
    register(
        "set_climate_device_settings",
        {
            vol.Optional("device_display_mode"): vol.In(
                tuple(climate_settings.DISPLAY_MODES)
            ),
            **{
                vol.Optional(key): vol.All(
                    vol.Any(int, float, str),
                    vol.Msg(
                        climate_settings.setpoint_limit,
                        "Expected 0, 0.5, 1, 2, 3, 4 or 5",
                    ),
                )
                for key in climate_settings.LIMIT_FIELDS
            },
            **{vol.Optional(key): bool for key in climate_settings.SWITCH_FIELDS},
            vol.Optional("expected"): dict,
        },
        "async_set_climate_device_settings",
    )


class Climate(BaseEntity, ClimateEntity):
    """Provides a Vimar Cover."""

    _component: VimarClimate
    _enable_turn_on_off_backwards_compatibility = False

    def __init__(self, coordinator: Coordinator, component: VimarClimate) -> None:
        """Initialize the clima."""
        self._component = component
        self._schedule_lock = asyncio.Lock()
        BaseEntity.__init__(self, coordinator, component)

    async def async_set_weekly_schedule(
        self, season: str, days: dict, expected: dict | None = None
    ) -> None:
        """Write one season and wait for the full program, ignoring partial echoes."""
        if self._schedule_lock.locked():
            raise HomeAssistantError(
                translation_domain=DOMAIN, translation_key="schedule_busy"
            )
        async with self._schedule_lock:
            zone = self._component
            payload = (zone.weekly_programs or {}).get(season)
            current = decode_program(*payload) if payload else None
            if not current or season not in zone.writable_programs:
                raise HomeAssistantError(
                    translation_domain=DOMAIN, translation_key="schedule_unavailable"
                )
            if expected is not None and current != expected:
                raise HomeAssistantError(
                    translation_domain=DOMAIN, translation_key="schedule_changed"
                )
            try:
                weekly = encode_changes(payload[0], days)
            except ValueError as err:
                raise HomeAssistantError(
                    translation_domain=DOMAIN, translation_key="schedule_invalid"
                ) from err
            wanted = decode_program(weekly, payload[1])
            if wanted == current:
                return

            def matches() -> bool:
                updated = (self._component.weekly_programs or {}).get(season)
                return bool(updated and decode_program(*updated) == wanted)

            await self._async_send_confirmed(
                matches, ActionType.SET_WEEKLY_SCHEDULE, season, weekly
            )

    async def _async_send_confirmed(
        self, matches: Callable[[], bool], action: ActionType, *args
    ) -> None:
        """Wait for all fields since the gateway reports intermediate states."""
        confirmed = asyncio.Event()

        def check() -> None:
            if matches():
                confirmed.set()
            else:
                confirmed.clear()

        unsubscribe = self.coordinator.async_add_listener(check)
        try:
            async with asyncio.timeout(SCHEDULE_TIMEOUT):
                await self.hass.async_add_executor_job(self.send, action, *args)
                check()
                while not matches():
                    await confirmed.wait()
                    check()
        except TimeoutError as err:
            raise HomeAssistantError(
                translation_domain=DOMAIN, translation_key="schedule_timeout"
            ) from err
        finally:
            unsubscribe()

    async def async_get_climate_settings(self) -> dict[str, Any]:
        """Return the last reported settings and per-command write access."""
        zone = self._component
        return {"values": zone.settings, "writable": list(zone.writable_settings)}

    async def async_set_program_setpoints(
        self, season: str, expected: dict | None = None, **fields
    ) -> None:
        """Merge selected levels into the complete three-value command."""
        key = f"{season}_setpoints"
        levels = self._component.settings.get(key)
        if not levels:
            raise HomeAssistantError(
                translation_domain=DOMAIN, translation_key="schedule_unavailable"
            )
        changes = (
            {key: [fields.get(f"t{i}", value) for i, value in enumerate(levels, 1)]}
            if fields
            else {}
        )
        await self._async_write_settings(changes, expected)

    async def async_set_auxiliary_setpoints(
        self, season: str, expected: dict | None = None, **fields
    ) -> None:
        """Send just the requested auxiliary temperatures in one action."""
        await self._async_write_settings(
            {f"{season}_{k}": v for k, v in fields.items()}, expected
        )

    async def async_set_climate_behaviour(
        self, expected: dict | None = None, **fields
    ) -> None:
        """Configure future On/Off actions without changing the current preset."""
        await self._async_write_settings(fields, expected)

    async def async_set_climate_device_settings(
        self, expected: dict | None = None, **fields
    ) -> None:
        """Configure the thermostat display, adjustment limits, lock and anticipation."""
        await self._async_write_settings(fields, expected)

    async def _async_write_settings(self, changes: dict, expected: dict | None) -> None:
        if self._schedule_lock.locked():
            raise HomeAssistantError(
                translation_domain=DOMAIN, translation_key="schedule_busy"
            )
        async with self._schedule_lock:
            zone = self._component
            if not changes:
                raise HomeAssistantError(
                    translation_domain=DOMAIN, translation_key="settings_empty"
                )
            if not changes.keys() <= set(zone.writable_settings):
                raise HomeAssistantError(
                    translation_domain=DOMAIN, translation_key="schedule_unavailable"
                )
            if expected is not None and expected != zone.settings:
                raise HomeAssistantError(
                    translation_domain=DOMAIN, translation_key="schedule_changed"
                )
            try:
                setting_commands(zone, changes)
            except ValueError as err:
                raise HomeAssistantError(
                    translation_domain=DOMAIN, translation_key="settings_invalid"
                ) from err
            pending = {k: v for k, v in changes.items() if zone.settings.get(k) != v}
            if not pending:
                return

            def matches() -> bool:
                current = self._component.settings
                return all(current.get(k) == v for k, v in changes.items())

            await self._async_send_confirmed(
                matches, ActionType.SET_CLIMATE_SETTINGS, pending
            )

    async def async_get_weekly_schedule(self) -> dict[str, Any]:
        """Return the available climate programs from Monday to Sunday."""
        programs = self._component.weekly_programs or {}
        return {
            season: schedule
            for season, payload in programs.items()
            if (schedule := decode_program(*payload)) is not None
        }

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

    def set_preset_mode(self, preset_mode: str) -> None:
        """Set new preset mode."""
        self.send(ActionType.SET_PRESET_MODE, preset_mode)
