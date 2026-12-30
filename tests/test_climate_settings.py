"""Climate configuration actions tested with synthetic gateway reports."""

import asyncio
from types import SimpleNamespace

import pytest
from homeassistant.exceptions import HomeAssistantError

from custom_components.vimar_byme_plus.vimar.model.component.climate_settings import (
    read_settings,
    setting_commands,
)
from custom_components.vimar_byme_plus.vimar.model.enum.action_type import ActionType
from custom_components.vimar_byme_plus.vimar.model.repository.user_component import (
    UserComponent,
)
from custom_components.vimar_byme_plus.vimar.model.repository.user_element import (
    UserElement,
)
from custom_components.vimar_byme_plus.vimar.service.handler.action_handler.clima.clima_action_handler import (
    ClimaActionHandler,
)

VALUES = {
    "cool_setpoints": [23.9, 24, 24.1],
    "heat_setpoints": [20.5, 21, 21.1],
    "heat_reduction": 18.1,
    "heat_economy": 18.1,
    "heat_protection": 18.1,
    "device_display_mode": "ambient_temperature",
    "heat_limited_setpoint_range": 0,
    "cool_limited_setpoint_range": 2,
    "device_ui_lock": True,
    "start_stop_optimization": False,
    "on_behaviour": "auto",
    "off_behaviour": "protection",
}


def test_device_settings():
    component = UserComponent(None, None, 1, None, None, None)
    for name, value in [
        ("DeviceDisplayMode", "Ambient Temperature"),
        ("HeatLimitedSetpointRange", "None"),
        ("CoolLimitedSetpointRange", "None"),
        ("DeviceUILock", "False"),
        ("StartStopOptimization", "True"),
    ]:
        component.elements.append(
            UserElement(True, 1, "SFE_State_" + name, value, None)
        )
        component.elements.append(
            UserElement(name != "DeviceUILock", 1, "SFE_Cmd_" + name, "", None)
        )
    values, writable = read_settings(component)
    assert values == {
        "device_display_mode": "ambient_temperature",
        "heat_limited_setpoint_range": 0,
        "cool_limited_setpoint_range": 0,
        "device_ui_lock": False,
        "start_stop_optimization": True,
    }
    assert set(writable) == set(values) - {"device_ui_lock"}
    with pytest.raises(ValueError):
        setting_commands(
            SimpleNamespace(writable_settings=writable), {"device_ui_lock": True}
        )
    component.elements[0].enable = False
    component.elements[2].value = "0.25"
    component.elements[4].value = "5.5"
    component.elements[6].value = "unknown"
    values, _ = read_settings(component)
    assert values == {"start_stop_optimization": True}


@pytest.mark.parametrize("season", ["heat", "cool"])
@pytest.mark.parametrize("limit", [0, 0.5, 1, 2, 3, 4, 5])
def test_adjustment_limits(season, limit):
    key = f"{season}_limited_setpoint_range"
    zone = SimpleNamespace(writable_settings=(key,))
    expected = str(float(limit)) if limit else "None"
    for value in (limit, str(limit)):
        assert setting_commands(zone, {key: value})[0][1] == expected


def test_enabled_settings():
    component = UserComponent(None, None, 1, None, None, None)
    for k, v, enabled in [
        ("State_CoolProgramSetpoints", "[23.900000,24.000000,24.100000]", True),
        ("Cmd_CoolProgramSetpoints", "", True),
        ("State_OffBehaviour", "Absence", True),
        ("Cmd_OffBehaviour", "", False),
        ("State_HeatProtectionSetpoint", "18.0", True),
        ("Cmd_HeatProtectionSetpoint", None, True),
        ("State_CoolProtectionSetpoint", "28.2", False),
        ("State_HeatProgramSetpoints", "[3]", True),
        ("State_HeatAbsenceSetpoint", "NaN", True),
    ]:
        component.elements.append(UserElement(enabled, 1, "SFE_" + k, v, None))
    values, writable = read_settings(component)
    assert values == {
        "cool_setpoints": [23.9, 24, 24.1],
        "off_behaviour": "economy",
        "heat_protection": 18.0,
    }
    assert writable == ("cool_setpoints",)


@pytest.mark.parametrize(
    "changes",
    [
        {"cool_setpoints": [24, 24, 25]},
        {"cool_setpoints": [25, 24, 26]},
        {"heat_setpoints": [21, 22]},
        {"heat_setpoints": [20, 21, 22, 23]},
        {"device_display_mode": "unknown"},
        {"heat_limited_setpoint_range": -0.5},
        {"heat_limited_setpoint_range": 1.5},
        {"cool_limited_setpoint_range": 2.5},
        {"heat_limited_setpoint_range": 3.5},
        {"cool_limited_setpoint_range": 4.5},
        {"cool_limited_setpoint_range": 5.5},
        {"heat_limited_setpoint_range": 0.1},
        {"cool_limited_setpoint_range": True},
        {"device_ui_lock": 1},
        {"start_stop_optimization": "False"},
        {"on_behaviour": "off"},
        {"off_behaviour": "manual"},
        {"heat_reduction": True},
        {"heat_economy": 18.12},
        {"heat_protection": float("inf")},
        {"heat_protection": 3.9},
        {"heat_protection": 40.1},
        {"cool_economy": 25},
    ],
)
def test_bad_commands(changes):
    zone = SimpleNamespace(writable_settings=tuple(VALUES), min_temp=4, max_temp=40)
    with pytest.raises(ValueError):
        setting_commands(zone, changes)


@pytest.fixture
async def entity(hass, entry_caricata):
    e = hass.data["entity_components"]["climate"].get_entity(
        "climate.clima_clima_caldo"
    )
    e._component.settings = VALUES.copy()
    e._component.writable_settings = tuple(VALUES)
    assert e.coordinator.data.get_by_id(e._component.id) is e._component
    return e


@pytest.mark.parametrize(
    ("service", "data", "commands", "reports"),
    [
        (
            "set_program_setpoints",
            {"season": "cool", "t3": 25},
            {"CoolProgramSetpoints": "[23.9,24.0,25.0]"},
            [
                {"cool_setpoints": [4, 4.1, 25]},
                {"cool_setpoints": [4, 24, 25]},
                {"cool_setpoints": [23.9, 24, 25]},
            ],
        ),
        (
            "set_program_setpoints",
            {"season": "heat", "t2": 20.9, "t3": 21},
            {"HeatProgramSetpoints": "[20.5,20.9,21.0]"},
            [{"heat_setpoints": [4, 4.1, 21]}, {"heat_setpoints": [20.5, 20.9, 21]}],
        ),
        (
            "set_auxiliary_setpoints",
            {"season": "heat", "reduction": 18},
            {"HeatReductionSetpoint": "18.0"},
            [{"heat_reduction": 18}],
        ),
        (
            "set_auxiliary_setpoints",
            {"season": "heat", "economy": 18, "protection": 18, "reduction": 18.1},
            {"HeatAbsenceSetpoint": "18.0", "HeatProtectionSetpoint": "18.0"},
            [{"heat_economy": 18}, {"heat_protection": 18}],
        ),
        (
            "set_auxiliary_setpoints",
            {"season": "heat", "economy": 18, "protection": 18, "reduction": 18},
            {
                "HeatReductionSetpoint": "18.0",
                "HeatAbsenceSetpoint": "18.0",
                "HeatProtectionSetpoint": "18.0",
            },
            [{"heat_reduction": 18}, {"heat_protection": 18}, {"heat_economy": 18}],
        ),
        (
            "set_climate_device_settings",
            {
                "device_display_mode": "delta_setpoint",
                "device_ui_lock": False,
                "start_stop_optimization": True,
            },
            {
                "DeviceDisplayMode": "Delta Setpoint",
                "DeviceUILock": "False",
                "StartStopOptimization": "True",
            },
            [
                {"device_display_mode": "delta_setpoint"},
                {"device_ui_lock": False},
                {"start_stop_optimization": True},
            ],
        ),
        (
            "set_climate_device_settings",
            {"heat_limited_setpoint_range": 5, "cool_limited_setpoint_range": 0},
            {"HeatLimitedSetpointRange": "5.0", "CoolLimitedSetpointRange": "None"},
            [
                {"heat_limited_setpoint_range": 0},
                {"cool_limited_setpoint_range": 0},
                {"heat_limited_setpoint_range": 5},
            ],
        ),
        (
            "set_climate_device_settings",
            {"cool_limited_setpoint_range": "0.5"},
            {"CoolLimitedSetpointRange": "0.5"},
            [{"cool_limited_setpoint_range": 0.5}],
        ),
        (
            "set_climate_behaviour",
            {"on_behaviour": "reduction", "off_behaviour": "economy"},
            {"OnBehaviour": "Reduction", "OffBehaviour": "Absence"},
            [{"on_behaviour": "reduction"}, {"off_behaviour": "economy"}],
        ),
    ],
)
async def test_settings(
    hass, entity, client, monkeypatch, service, data, commands, reports
):
    sent = asyncio.Event()
    real = client.send

    def send(*args):
        real(*args)
        hass.loop.call_soon_threadsafe(sent.set)

    monkeypatch.setattr(client, "send", send)
    target = {"entity_id": entity.entity_id}
    response = await hass.services.async_call(
        "vimar_byme_plus",
        "get_climate_settings",
        target,
        blocking=True,
        return_response=True,
    )
    assert response[entity.entity_id]["values"] == VALUES
    assert set(response[entity.entity_id]["writable"]) == set(VALUES)
    call = asyncio.create_task(
        hass.services.async_call(
            "vimar_byme_plus",
            service,
            {**target, **data, "expected": VALUES.copy()},
            blocking=True,
        )
    )
    await asyncio.wait_for(sent.wait(), 3)
    _, action, args = client.chiamate[-1]
    assert action == ActionType.SET_CLIMATE_SETTINGS
    handler = object.__new__(ClimaActionHandler)
    actions = handler.get_actions(entity._component, action, *args)
    assert {a.sfetype: a.value for a in actions} == {
        "SFE_Cmd_" + k: v for k, v in commands.items()
    }
    for report in reports:
        assert not call.done()
        entity._component.settings.update(report)
        entity.coordinator.async_update_listeners()
        await asyncio.sleep(0)
    await asyncio.wait_for(call, 3)
    await hass.services.async_call(
        "vimar_byme_plus", service, {**target, **data}, blocking=True
    )
    assert len(client.chiamate) == 1


async def test_reject_unsafe_edits(entity, client):
    with pytest.raises(HomeAssistantError):
        await entity.async_set_program_setpoints("cool", t1=24)
    with pytest.raises(HomeAssistantError):
        await entity.async_set_program_setpoints("cool", t2=24.2, expected={})
    with pytest.raises(HomeAssistantError):
        await entity.async_set_auxiliary_setpoints("cool", economy=25)
    with pytest.raises(HomeAssistantError):
        await entity.async_set_climate_behaviour()
    with pytest.raises(HomeAssistantError):
        await entity.async_set_climate_device_settings(
            device_ui_lock=False, expected={}
        )
    with pytest.raises(HomeAssistantError):
        await entity.async_set_climate_device_settings(heat_limited_setpoint_range=1.1)
    assert not client.chiamate
