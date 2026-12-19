"""Weekly writes use the existing levels and require a complete gateway echo."""

import asyncio
import json
from dataclasses import replace

import pytest
from homeassistant.exceptions import HomeAssistantError

from custom_components.vimar_byme_plus import climate
from custom_components.vimar_byme_plus.vimar.model.enum.action_type import ActionType
from custom_components.vimar_byme_plus.vimar.service.handler.action_handler.clima.clima_action_handler import (
    ClimaActionHandler,
)
from custom_components.vimar_byme_plus.weekly_schedule import encode_changes

WEEK = json.dumps([[2] * 72 for _ in range(7)])
LEVELS = "[23.9,24,24.1]"
MONDAY = [
    {"start": "00:00", "level": 1},
    {"start": "01:20", "level": 2},
    {"start": "06:40", "level": 0},
    {"start": "19:40", "level": 1},
]


@pytest.mark.parametrize(
    "changes",
    [
        {},
        {"monday": MONDAY},
        {"mon": []},
        {"mon": MONDAY[1:]},
        {"mon": MONDAY + MONDAY},
        {"fri": [MONDAY[0], MONDAY[2], MONDAY[1]]},
        {"mon": [{"start": "00:00", "level": True}]},
        {"mon": [{"start": "00:00", "level": 3}]},
        {"mon": [MONDAY[0], {"start": "01:30", "level": 1}]},
        {"mon": [MONDAY[0], {"start": "24:00", "level": 1}]},
        {"mon": [{"start": "00:00", "temperature": 23}]},
    ],
)
def test_invalid_days(changes):
    with pytest.raises(ValueError):
        encode_changes(WEEK, changes)


def test_multiple_days():
    days = json.loads(encode_changes(WEEK, {"mon": MONDAY, "sun": MONDAY}))
    assert days[0] == days[6] == [1] * 4 + [2] * 16 + [0] * 39 + [1] * 13
    assert days[1:6] == json.loads(WEEK)[1:6]


@pytest.fixture
async def zone(hass, entry_caricata):
    entity = hass.data["entity_components"]["climate"].get_entity(
        "climate.clima_clima_caldo"
    )
    entity._component = replace(
        entity._component,
        weekly_programs={"heat": (WEEK, LEVELS), "cool": (WEEK, LEVELS)},
        writable_programs=("cool", "heat"),
    )
    return entity


@pytest.mark.parametrize("season", ["heat", "cool"])
async def test_write_and_confirm(hass, zone, client, season, monkeypatch):
    sent = asyncio.Event()
    original = client.send

    def send(*args):
        original(*args)
        hass.loop.call_soon_threadsafe(sent.set)

    monkeypatch.setattr(client, "send", send)
    expected = (await zone.async_get_weekly_schedule())[season]
    call = asyncio.create_task(
        hass.services.async_call(
            "vimar_byme_plus",
            "set_weekly_schedule",
            {
                "entity_id": zone.entity_id,
                "season": season,
                "days": {"mon": MONDAY},
                "expected": expected,
            },
            blocking=True,
        )
    )
    await asyncio.wait_for(sent.wait(), 3)
    _, action, args = client.chiamate[-1]
    assert action == ActionType.SET_WEEKLY_SCHEDULE
    handler = object.__new__(ClimaActionHandler)
    commands = handler.get_actions(zone._component, action, *args)
    assert len(commands) == 1
    assert commands[0].sfetype == f"SFE_Cmd_{season.title()}ProgramWeekly"
    assert commands[0].value == encode_changes(WEEK, {"mon": MONDAY})
    with pytest.raises(HomeAssistantError) as err:
        await zone.async_set_weekly_schedule(season, {"mon": MONDAY})
    assert err.value.translation_key == "schedule_busy"
    # VIEW first reports a week with one slot still unchanged.
    partial = json.loads(commands[0].value)
    partial[0][24] = 2
    for data in (json.dumps(partial), commands[0].value):
        zone._component.weekly_programs[season] = (data, LEVELS)
        zone.coordinator.async_update_listeners()
        await asyncio.sleep(0)
        if data != commands[0].value:
            assert not call.done()
    await asyncio.wait_for(call, 3)
    await zone.async_set_weekly_schedule(season, {"mon": MONDAY})
    assert len(client.chiamate) == 1


async def test_reject_stale_invalid_and_read_only(zone, client):
    with pytest.raises(HomeAssistantError) as err:
        await zone.async_set_weekly_schedule("cool", {"mon": MONDAY}, expected={})
    assert err.value.translation_key == "schedule_changed"
    with pytest.raises(HomeAssistantError) as err:
        await zone.async_set_weekly_schedule("cool", {"mon": []})
    assert err.value.translation_key == "schedule_invalid"
    zone._component.writable_programs = ()
    with pytest.raises(HomeAssistantError) as err:
        await zone.async_set_weekly_schedule("cool", {"mon": MONDAY})
    assert err.value.translation_key == "schedule_unavailable"
    assert not client.chiamate


async def test_missing_confirmation(zone, client, monkeypatch):
    monkeypatch.setattr(climate, "SCHEDULE_TIMEOUT", 0.1)
    with pytest.raises(HomeAssistantError) as err:
        await zone.async_set_weekly_schedule("cool", {"mon": MONDAY})
    assert err.value.translation_key == "schedule_timeout"
    assert len(client.chiamate) == 1
    assert not zone._schedule_lock.locked()
