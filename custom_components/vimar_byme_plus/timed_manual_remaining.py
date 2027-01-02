"""Estimated time remaining for Vimar timed overrides."""

from collections.abc import Callable
from datetime import datetime, timedelta
from math import ceil

from homeassistant.components.sensor import RestoreSensor, SensorDeviceClass
from homeassistant.const import UnitOfTime
from homeassistant.core import callback
from homeassistant.helpers.event import async_track_point_in_utc_time
from homeassistant.util import dt as dt_util

from .base_entity import BaseEntity
from .vimar.model.component.vimar_climate import PresetMode, VimarClimate


class TimedManualRemaining(BaseEntity, RestoreSensor):
    """Observe zone feedback without sending commands or polling the gateway."""

    _component: VimarClimate
    _attr_native_unit_of_measurement = UnitOfTime.MINUTES
    _attr_assumed_state = True
    _end: datetime | None = None
    _cancel: Callable[[], None] | None = None

    @property
    def unique_id(self):
        return f"{super().unique_id}_timed_manual_remaining"

    @property
    def name(self):
        return f"{self._component.name} - Estimated timed manual remaining"

    @property
    def device_class(self):
        return SensorDeviceClass.DURATION

    @property
    def available(self):
        return super().available and self._component.timed_manual_writable

    @property
    def _active(self):
        return self._component.preset_mode == PresetMode.TIMED_MANUAL.vimar_value

    @property
    def extra_state_attributes(self):
        return {
            "estimated_end": self._end.isoformat() if self._end else None,
            "duration_minutes": self._component.timed_manual_duration,
        }

    async def async_added_to_hass(self):
        """Never assume an override already active at startup has just begun."""
        await super().async_added_to_hass()
        self.async_on_remove(self._stop_timer)
        duration = self._component.timed_manual_duration
        if self._active and duration:
            last = await self.async_get_last_state()
            if last and last.attributes.get("duration_minutes") == duration:
                raw = last.attributes.get("estimated_end")
                end = dt_util.parse_datetime(raw) if isinstance(raw, str) else None
                now = dt_util.utcnow()
                if (
                    end
                    and end.tzinfo
                    and now < end <= now + timedelta(minutes=duration)
                ):
                    self._end = end
        self._refresh()

    @callback
    def _handle_coordinator_update(self):
        previous = self._component
        was_active = self._active
        self._component = self.coordinator.data.get_by_id(previous.id)
        duration = self._component.timed_manual_duration
        if (
            previous.preset_mode == self._component.preset_mode
            and previous.timed_manual_duration == duration
            and previous.timed_manual_writable == self._component.timed_manual_writable
        ):
            self.async_write_ha_state()
            return
        if not self._active or not duration or not self.available:
            self._end = None
        elif (previous.preset_mode and not was_active) or (
            was_active and previous.timed_manual_duration not in (None, duration)
        ):
            self._end = dt_util.utcnow() + timedelta(minutes=duration)
        self._refresh()
        self.async_write_ha_state()

    @callback
    def _stop_timer(self):
        if self._cancel:
            self._cancel()
            self._cancel = None

    @callback
    def _refresh(self):
        self._stop_timer()
        self._attr_native_value = (
            None if self._active or not self._component.preset_mode else 0
        )
        if self._end:
            minutes = ceil((self._end - dt_util.utcnow()).total_seconds() / 60)
            if minutes <= 0:
                # Vimar alone decides when the override actually ends.
                self._end = None
                return
            self._attr_native_value = minutes
            self._cancel = async_track_point_in_utc_time(
                self.hass, self._tick, self._end - timedelta(minutes=minutes - 1)
            )

    @callback
    def _tick(self, now: datetime):
        self._cancel = None
        self._refresh()
        self.async_write_ha_state()
