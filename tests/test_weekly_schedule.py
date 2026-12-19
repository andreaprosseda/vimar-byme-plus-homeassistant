"""Read-only Vimar climate weekly programs."""

import json

import pytest

from custom_components.vimar_byme_plus.weekly_schedule import decode_program


def test_weekly_changes():
    day = [0] * 25 + [2] * 32 + [1] * 15
    days = [day] + [[1] * 72] * 6
    result = decode_program(json.dumps(days), "[20.5, 21, 21.1]")
    assert result["days"][0] == [
        {"start": "00:00", "level": 0, "temperature": 20.5},
        {"start": "08:20", "level": 2, "temperature": 21.1},
        {"start": "19:00", "level": 1, "temperature": 21},
    ]
    assert result["days"][6] == [{"start": "00:00", "level": 1, "temperature": 21}]


@pytest.mark.parametrize("bad", [None, "", "[]", "{}", "[1,2,NaN]", "[1,true,2]"])
def test_invalid_program(bad):
    assert decode_program(bad, "[1,2,3]") is None
    assert decode_program(json.dumps([[0] * 72] * 7), bad) is None


@pytest.mark.parametrize("day", [[0] * 71, [3] * 72, [-1] * 72, [False] * 72])
def test_bad_slots(day):
    assert decode_program(json.dumps([day] * 7), "[1,2,3]") is None


async def test_schedule_action(hass, entry_caricata):
    entity = "climate.clima_clima_caldo"
    response = await hass.services.async_call(
        "vimar_byme_plus",
        "get_weekly_schedule",
        {"entity_id": entity},
        blocking=True,
        return_response=True,
    )
    assert len(response[entity]["heat"]["days"]) == 7
