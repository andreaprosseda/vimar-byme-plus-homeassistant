"""Replay proportional zone states without a gateway."""

from types import SimpleNamespace
from unittest.mock import AsyncMock, Mock, patch

import pytest
from homeassistant.exceptions import HomeAssistantError

from custom_components.vimar_byme_plus.climate_fan import ClimateFan, setup_climate_fans
from custom_components.vimar_byme_plus.vimar.mapper.clima.ss_clima_zone_mapper import (
    SsClimaZoneMapper,
)
from custom_components.vimar_byme_plus.vimar.model.component.vimar_climate import (
    ClimateEntityFeature,
    HVACAction,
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


def zone(speed="52", mode="Automatic", active=True, three=False, writable=True):
    mapper = SsClimaZoneMapper()
    component = UserComponent(
        None,
        1,
        42,
        "Test",
        "SF_Clima",
        mapper.SSTYPE,
        ambient=SimpleNamespace(name="Room"),
    )
    for key, enabled, value in [
        ("State_HVACMode", True, "Timed manual"),
        ("State_ChangeOverMode", True, "Heating"),
        ("State_OutStatus", True, "Heat" if active else "Off"),
        ("State_FanMode", True, mode),
        ("State_FanSpeed", active and not three, speed),
        ("State_FanSpeed3V", three, "V2"),
        ("Cmd_FanMode", writable, ""),
        ("Cmd_FanSpeed", active and writable and not three, ""),
    ]:
        component.elements.append(UserElement(enabled, 42, "SFE_" + key, value, None))
    return mapper.from_obj(component)[0]


def commands(component, action, *args):
    handler = object.__new__(ClimaActionHandler)
    return [(a.sfetype, a.value) for a in handler.get_actions(component, action, *args)]


@pytest.mark.parametrize("speed", [1, 55, 100])
def test_manual_and_auto(speed):
    z = zone()
    assert z.hvac_action == HVACAction.HEATING
    assert z.fan_percentage == 52 and z.fan_percentage_enabled and z.fan_writable
    level = ("SFE_Cmd_FanSpeed", str(speed))
    assert commands(z, ActionType.SET_FAN_PERCENTAGE, speed) == [
        ("SFE_Cmd_FanMode", "Manual"),
        level,
    ]
    manual = zone(mode="Manual")
    assert commands(manual, ActionType.SET_FAN_PERCENTAGE, speed) == [level]
    assert commands(manual, ActionType.SET_FAN_AUTOMATIC) == [
        ("SFE_Cmd_FanMode", "Automatic")
    ]


@pytest.mark.parametrize("invalid", [0, -1, 101, True, 2.5])
def test_reject_invalid_speed(invalid):
    with pytest.raises(ValueError):
        commands(zone(), ActionType.SET_FAN_PERCENTAGE, invalid)


def test_three_speed_preserved():
    z = zone(three=True)
    assert not z.fan_percentage_enabled
    assert ClimateEntityFeature.FAN_MODE in z.supported_features
    assert commands(z, ActionType.SET_LEVEL, "medium")[-1] == (
        "SFE_Cmd_FanSpeed3V",
        "V2",
    )


def test_discovery_and_restart():
    entry = Mock()
    coordinator = entry.runtime_data
    idle = zone("0", active=False)
    assert idle.hvac_action == HVACAction.IDLE
    coordinator.data.get_climates.return_value = [idle]
    add = Mock()
    with patch(
        "custom_components.vimar_byme_plus.climate_fan.er.async_get"
    ) as registry:
        lookup = registry.return_value.async_get_entity_id
        lookup.return_value = None
        setup_climate_fans(None, entry, add)
        add.assert_not_called()
        discover = coordinator.async_add_listener.call_args.args[0]
        coordinator.data.get_climates.return_value = [zone()]
        discover()
        discover()
        add.assert_called_once()
        fan = add.call_args.args[0][0]
        assert fan.percentage == 52 and fan.is_on and fan.preset_mode == "auto"
        coordinator.data.get_climates.return_value = [idle]
        lookup.return_value = "fan.test"
        setup_climate_fans(None, entry, add)
        restored = add.call_args.args[0][0]
        assert restored.unique_id == fan.unique_id
        assert not restored.is_on and restored.percentage == 0


@pytest.mark.parametrize(
    "component", [zone(active=False), zone(writable=False), zone(three=True)]
)
@pytest.mark.parametrize("preset", ["auto", "manual"])
def test_block_inactive_or_read_only(component, preset):
    coordinator = Mock()
    fan = ClimateFan(coordinator, component)
    with pytest.raises(HomeAssistantError):
        fan.set_preset_mode(preset)
    coordinator.send.assert_not_called()


def test_manual_preset_changes_only_mode():
    coordinator = Mock()
    component = zone("59")
    fan = ClimateFan(coordinator, component)
    assert fan.preset_modes == ["auto", "manual"]
    fan.set_preset_mode("manual")
    coordinator.send.assert_called_once_with(component, ActionType.SET_FAN_MANUAL)
    assert commands(*coordinator.send.call_args.args) == [("SFE_Cmd_FanMode", "Manual")]
    assert fan.preset_mode == "auto"  # Wait for feedback from the gateway.
    fan._component = zone("59", mode="Manual")
    assert fan.preset_mode == "manual" and fan.percentage == 59


def test_unknown_mode_is_not_manual():
    coordinator = Mock()
    fan = ClimateFan(coordinator, zone(mode="Unknown"))
    assert fan.preset_mode is None
    with pytest.raises(HomeAssistantError):
        fan.set_preset_mode("unknown")
    coordinator.send.assert_not_called()


async def test_speed_service_and_preset():
    coordinator = Mock()
    fan = ClimateFan(coordinator, zone())
    fan.hass = SimpleNamespace(async_add_executor_job=AsyncMock())
    assert fan.extra_state_attributes["speed_control_available"]
    await fan.async_set_percentage(55)
    fan.hass.async_add_executor_job.assert_awaited_once_with(
        fan.send, ActionType.SET_FAN_PERCENTAGE, 55
    )
    with pytest.raises(HomeAssistantError):
        await fan.async_set_percentage(0)
    fan.set_preset_mode("auto")
    coordinator.send.assert_called_once_with(
        fan._component, ActionType.SET_FAN_AUTOMATIC
    )


@pytest.mark.parametrize("speed", [None, "", "Off", "101", "-1"])
def test_invalid_feedback_is_unknown(speed):
    fan = ClimateFan(Mock(), zone(speed))
    assert fan.percentage is None and fan.is_on is None
