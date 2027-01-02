"""Platform for number integration."""

from __future__ import annotations

from homeassistant.components.number import NumberEntity
from homeassistant.const import UnitOfTime
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from . import CoordinatorConfigEntry
from .base_entity import BaseEntity
from .coordinator import Coordinator
from .vimar.model.component.vimar_climate import (
    TIMED_MANUAL_MAX,
    TIMED_MANUAL_STEP,
    VimarClimate,
    timed_manual_minutes,
)
from .vimar.model.component.vimar_number import VimarNumber
from .vimar.model.enum.action_type import ActionType
from .vimar.utils.logger import log_info


async def async_setup_entry(
    hass: HomeAssistant,
    entry: CoordinatorConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up component based on a config entry."""
    coordinator = entry.runtime_data
    components = coordinator.data.get_numbers()
    entities: list[NumberEntity] = [
        Number(coordinator, component) for component in components
    ]
    entities.extend(
        TimedManualDuration(coordinator, zone)
        for zone in coordinator.data.get_climates()
        if zone.timed_manual_writable
    )
    log_info(__name__, f"Numbers found: {len(entities)}")
    async_add_entities(entities, True)


class TimedManualDuration(BaseEntity, NumberEntity):
    """Stored override duration in minutes, independent of the current preset."""

    _component: VimarClimate
    _attr_native_min_value = TIMED_MANUAL_STEP
    _attr_native_max_value = TIMED_MANUAL_MAX
    _attr_native_step = TIMED_MANUAL_STEP
    _attr_native_unit_of_measurement = UnitOfTime.MINUTES

    @property
    def unique_id(self):
        return f"{super().unique_id}_timed_manual_duration"

    @property
    def name(self):
        return f"{self._component.name} - Timed manual duration"

    @property
    def device_class(self):
        return None

    @property
    def available(self):
        return super().available and self._component.timed_manual_writable

    @property
    def native_value(self):
        return self._component.timed_manual_duration

    def set_native_value(self, value: float) -> None:
        minutes = timed_manual_minutes(value)
        if minutes is None or not self._component.timed_manual_writable:
            raise HomeAssistantError("Invalid or unavailable timed manual duration")
        self.send(ActionType.SET_NUMBER_VALUE, minutes)


class Number(BaseEntity, NumberEntity):
    """A gateway value that can be read and written, such as a setpoint."""

    _component: VimarNumber

    def __init__(self, coordinator: Coordinator, component: VimarNumber) -> None:
        """Initialize the number."""
        self._component = component
        BaseEntity.__init__(self, coordinator, component)

    @property
    def native_value(self) -> float | None:
        """Return the value currently set on the gateway."""
        value = self._component.native_value
        return float(value) if value is not None else None

    @property
    def native_min_value(self) -> float:
        """Return the lowest value the gateway accepts."""
        return self._component.native_min_value

    @property
    def native_max_value(self) -> float:
        """Return the highest value the gateway accepts."""
        return self._component.native_max_value

    @property
    def native_step(self) -> float:
        """Return the increment the gateway works in."""
        return self._component.native_step

    @property
    def native_unit_of_measurement(self) -> str | None:
        """Return the unit of measurement, if any."""
        return self._component.unit_of_measurement

    @property
    def suggested_display_precision(self) -> int | None:
        """Return the suggested number of decimal digits for display."""
        return self._component.decimal_precision

    def set_native_value(self, value: float) -> None:
        """Write the new value to the gateway."""
        self.send(ActionType.SET_NUMBER_VALUE, value)
