"""Regression tests for the analog output option and gateway messages."""

from types import SimpleNamespace
from unittest.mock import Mock

import pytest
from vimar.mapper.automation.ss_automation_output_control_mapper import (
    SsAutomationOutputControlMapper as Mapper,
)
from vimar.model.enum.action_type import ActionType
from vimar.model.enum.sstype_enum import SsType
from vimar.service.handler.action_handler.automation.ss_automation_output_control_action_handler import (
    SsAutomationOutputControlActionHandler as Handler,
)

from custom_components.vimar_byme_plus.fan import VimarFan
from custom_components.vimar_byme_plus.output_control import get_output_control_domain


@pytest.mark.parametrize(
    "raw, expected",
    [
        ("Change up", None),
        ("Change down", None),
        (None, None),
        ("0", 0),
        ("25.0", 25),
        (100, 100),
        (-1, None),
        (101, None),
        ("nan", None),
    ],
)
def test_level(raw, expected):
    assert Mapper._parse_percentage(raw) == expected


def test_output_option_is_per_device():
    component = SimpleNamespace(
        id=42, device_name=SsType.AUTOMATION_OUTPUT_CONTROL.value
    )
    assert get_output_control_domain(component, {}) == "switch"
    options = {"output_control_domains": {"42": "fan"}}
    assert get_output_control_domain(component, options) == "fan"
    component.id = 43
    assert get_output_control_domain(component, options) == "switch"
    component.device_name = "SS_Automation_OnOff"
    assert get_output_control_domain(component, options) is None


@pytest.mark.parametrize("level", [25, 50, 75, 100])
def test_level_message(level):
    handler = object.__new__(Handler)
    actions = handler.get_actions(SimpleNamespace(id="42"), ActionType.SET_LEVEL, level)
    assert [(a.idsf, a.sfetype, a.value) for a in actions] == [
        ("42", "SFE_Cmd_Value", str(level))
    ]


@pytest.mark.parametrize("level", [-1, 101])
def test_reject_invalid_level(level):
    with pytest.raises(ValueError):
        object.__new__(Handler).get_actions(
            SimpleNamespace(id="42"), ActionType.SET_LEVEL, level
        )


@pytest.mark.parametrize(
    "requested, expected", [(1, 25), (50, 50), (75, 75), (110, 100)]
)
async def test_minimum_and_maximum(requested, expected):
    fan = SimpleNamespace(is_on=True, minimum_percentage=25, send=Mock())
    await VimarFan.async_set_percentage(fan, requested)
    fan.send.assert_called_once()
    action, value = fan.send.call_args.args
    assert (action.value, value) == (ActionType.SET_LEVEL.value, expected)
