"""Vimar zone override duration and commands observed in VIEW."""

from dataclasses import replace
from unittest.mock import Mock

import pytest
from helpers.ha_harness import action_type_prefissato
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers import entity_registry as er
from vimar.mapper.clima.ss_clima_zone_mapper import SsClimaZoneMapper
from vimar.model.component.vimar_climate import PresetMode, timed_manual_minutes
from vimar.model.enum.action_type import ActionType
from vimar.model.enum.sfetype_enum import SfeType
from vimar.service.handler.action_handler.clima.clima_action_handler import (
    ClimaActionHandler,
)


@pytest.fixture
def zone(componenti):
    return next(c for c in componenti if c.name == "clima_caldo")


def commands(component, action, value):
    handler = object.__new__(ClimaActionHandler)
    return [
        (a.idsf, a.sfetype, a.value)
        for a in handler.get_actions(component, action, value)
    ]


@pytest.mark.parametrize("value", [30, 60.0, 90, 120, 240, 1410])
def test_duration_only(zone, value):
    climate = SsClimaZoneMapper().from_obj(zone)[0]
    assert climate.timed_manual_duration == 60
    assert commands(climate, ActionType.SET_NUMBER_VALUE, value) == [
        (zone.idsf, "SFE_Cmd_TimedManual", str(int(value)))
    ]


@pytest.mark.parametrize(
    "value", [None, "", "nan", "inf", "invalid", 0, -30, 45, 60.5, 1440]
)
def test_invalid_duration(zone, value):
    assert timed_manual_minutes(value) is None
    with pytest.raises(ValueError):
        commands(
            SsClimaZoneMapper().from_obj(zone)[0], ActionType.SET_NUMBER_VALUE, value
        )


@pytest.mark.parametrize("key", [SfeType.CMD_TIMED_MANUAL, SfeType.STATE_TIMED_MANUAL])
@pytest.mark.parametrize("missing", [False, True])
def test_missing_or_disabled_element(zone, key, missing):
    elements = [e for e in zone.elements if e.sfetype != key.value]
    if not missing:
        original = next(e for e in zone.elements if e.sfetype == key.value)
        elements.append(replace(original, enable=False))
    climate = SsClimaZoneMapper().from_obj(replace(zone, elements=elements))[0]
    assert not climate.timed_manual_writable
    with pytest.raises(ValueError):
        commands(climate, ActionType.SET_NUMBER_VALUE, 90)


def test_follow_gateway_feedback(zone):
    elements = [
        replace(e, value="120") if e.sfetype == "SFE_State_TimedManual" else e
        for e in zone.elements
    ]
    climate = SsClimaZoneMapper().from_obj(replace(zone, elements=elements))[0]
    assert climate.timed_manual_duration == 120


def test_temperature_does_not_reenter_active_override(zone):
    climate = SsClimaZoneMapper().from_obj(zone)[0]
    active = replace(climate, preset_mode="Timed manual", on_behaviour=PresetMode.AUTO)
    target = (zone.idsf, "SFE_Cmd_AmbientSetpoint", "21.6")
    assert commands(active, ActionType.SET_TEMP, 21.6) == [target]
    auto = replace(climate, preset_mode="Auto", on_behaviour=PresetMode.MANUAL)
    assert commands(auto, ActionType.SET_TEMP, 21.6) == [
        (zone.idsf, "SFE_Cmd_HVACMode", "Timed manual"),
        target,
    ]


async def test_duration_service(hass, entry_caricata, client, eid, zone):
    entity_id = eid("clima_caldo", "number", "timed_manual_duration")
    registry = er.async_get(hass)
    thermostat = registry.async_get(eid("clima_caldo", "climate"))
    assert (
        thermostat.device_id
        and registry.async_get(entity_id).device_id == thermostat.device_id
    )
    assert hass.states.get(entity_id).state == "60"
    await hass.services.async_call(
        "number", "set_value", {"entity_id": entity_id, "value": 90}, blocking=True
    )
    assert client.chiamate[-1] == (
        zone.idsf,
        action_type_prefissato().SET_NUMBER_VALUE,
        (90,),
    )
    count = len(client.chiamate)
    with pytest.raises(HomeAssistantError):
        await hass.services.async_call(
            "number", "set_value", {"entity_id": entity_id, "value": 45}, blocking=True
        )
    assert len(client.chiamate) == count


@pytest.mark.parametrize(
    ("initial", "requested", "feedback", "expected"),
    [
        ("Auto", "Timed manual", None, ["Timed manual"]),
        ("Manual", "Auto", None, ["Auto"]),
        ("Manual", "Timed manual", "Auto", ["Auto", "Timed manual"]),
        ("Manual", "Timed manual", "Off", ["Auto"]),
        ("Manual", "Timed manual", None, ["Auto"]),
        ("Reduction", "Auto", None, ["Auto"]),
        ("Reduction", "Timed manual", "Auto", ["Auto", "Timed manual"]),
        ("Reduction", "Timed manual", "Manual", ["Auto"]),
        ("Reduction", "Timed manual", None, ["Auto"]),
    ],
)
async def test_preset_transition(hass, zone, initial, requested, feedback, expected):
    from custom_components.vimar_byme_plus.climate import Climate

    coordinator = Mock()
    component = replace(SsClimaZoneMapper().from_obj(zone)[0], preset_mode=initial)
    entity = Climate(coordinator, component)
    entity.hass = hass
    sent = []

    def notify():
        # An unrelated coordinator update must not count as a preset change.
        coordinator.async_add_listener.call_args.args[0]()
        if not feedback:
            return
        entity._component = replace(component, preset_mode=feedback)
        coordinator.async_add_listener.call_args.args[0]()

    def send(mode):
        sent.append(mode)
        if mode == "Auto" and requested == "Timed manual":
            hass.loop.call_soon_threadsafe(notify)

    entity.set_preset_mode = send
    if expected != [requested] and feedback != "Auto":
        message = "Preset changed" if feedback else "Gateway did not confirm"
        with pytest.raises(HomeAssistantError, match=message):
            await entity.async_set_preset_mode(requested)
    else:
        await entity.async_set_preset_mode(requested)
    assert sent == expected
    if initial in ("Manual", "Reduction") and requested == "Timed manual":
        coordinator.async_add_listener.return_value.assert_called_once_with()
    else:
        coordinator.async_add_listener.assert_not_called()
