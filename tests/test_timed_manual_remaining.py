"""Estimated overrides from real HA coordinator feedback and a simulated clock."""

from dataclasses import replace
from datetime import timedelta
from unittest.mock import AsyncMock, patch

import pytest
from homeassistant.core import State
from homeassistant.helpers import entity_registry as er
from homeassistant.util import dt as dt_util
from pytest_homeassistant_custom_component.common import async_fire_time_changed


@pytest.fixture
def remaining(hass, eid):
    sensor_id = eid("clima_caldo", "sensor", "timed_manual_remaining")
    registry = er.async_get(hass)
    assert (
        registry.async_get(sensor_id).device_id
        == registry.async_get(eid("clima_caldo", "climate")).device_id
    )
    return hass.data["entity_components"]["sensor"].get_entity(sensor_id)


def feedback(entity, **changes):
    coordinator = entity.coordinator
    data = coordinator.data
    updated = replace(entity._component, **changes)
    coordinator.async_set_updated_data(
        replace(
            data,
            _components=[
                updated if c is entity._component else c for c in data.get_all()
            ],
        )
    )


async def advance(hass, freezer, seconds):
    freezer.tick(timedelta(seconds=seconds))
    async_fire_time_changed(hass)
    await hass.async_block_till_done()


async def test_override(hass, remaining, freezer, client):
    sent = len(client.chiamate)
    feedback(remaining, preset_mode="Auto", timed_manual_duration=120)
    assert remaining.native_value == 0
    feedback(remaining, preset_mode="Timed manual")
    end = dt_util.utcnow() + timedelta(minutes=120)
    assert remaining.extra_state_attributes["estimated_end"] == end.isoformat()
    assert hass.states.get(remaining.entity_id).state == "120"
    await advance(hass, freezer, 61)
    assert remaining.native_value == 119
    feedback(remaining, target_temperature=22.5)
    assert remaining.extra_state_attributes["estimated_end"] == end.isoformat()
    await advance(hass, freezer, 125)
    assert remaining.native_value == 117
    feedback(remaining, timed_manual_duration=90)
    assert remaining.native_value == 90
    feedback(remaining, preset_mode="Auto")
    assert remaining.native_value == 0
    assert remaining.extra_state_attributes["estimated_end"] is None
    assert remaining._cancel is None
    assert len(client.chiamate) == sent


async def test_expiry_does_not_change_mode(hass, remaining, freezer, client):
    sent = len(client.chiamate)
    feedback(remaining, preset_mode="Auto")
    feedback(remaining, preset_mode="Timed manual", timed_manual_duration=30)
    await advance(hass, freezer, 1801)
    assert hass.states.get(remaining.entity_id).state == "unknown"
    feedback(remaining, target_temperature=23)
    assert remaining.native_value is None
    assert remaining._cancel is None
    assert len(client.chiamate) == sent


@pytest.mark.parametrize(
    ("minutes", "duration", "expected"),
    [(42, 60, 42), (42, 90, None), (-1, 60, None), (61, 60, None), (None, 60, None)],
)
async def test_restore_active_override(
    hass, remaining, freezer, minutes, duration, expected
):
    zone = replace(
        remaining._component, preset_mode="Timed manual", timed_manual_duration=60
    )
    sensor = type(remaining)(remaining.coordinator, zone)
    sensor.hass = hass
    sensor.entity_id = remaining.entity_id
    last = None
    if minutes is not None:
        end = dt_util.utcnow() + timedelta(minutes=minutes)
        last = State(
            sensor.entity_id,
            "60",
            {"estimated_end": end.isoformat(), "duration_minutes": duration},
        )
    with (
        patch.object(sensor, "async_get_last_state", AsyncMock(return_value=last)),
        patch.object(sensor, "async_on_remove"),
    ):
        await sensor.async_added_to_hass()
        assert sensor.native_value == expected
        sensor._stop_timer()
