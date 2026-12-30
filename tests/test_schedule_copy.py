"""Exercise schedule copies with synthetic thermostat confirmations."""

import json
from types import SimpleNamespace
from unittest.mock import AsyncMock

import pytest
import voluptuous as vol
from homeassistant.exceptions import HomeAssistantError, Unauthorized

from custom_components.vimar_byme_plus.schedule_copy import (
    COPY_SCHEMA,
    async_copy_weekly_schedule,
)
from custom_components.vimar_byme_plus.weekly_schedule import (
    decode_program,
    encode_changes,
)


def _zone(level, levels):
    week = json.dumps([[level] * 72] * 7)
    return SimpleNamespace(
        available=True,
        programs={s: (week, json.dumps(levels)) for s in ("heat", "cool")},
        _component=SimpleNamespace(
            min_temp=4,
            max_temp=40,
            settings={s + "_setpoints": list(levels) for s in ("heat", "cool")},
            writable_settings=("heat_setpoints", "cool_setpoints"),
            writable_programs=("heat", "cool"),
        ),
    )


def _setup(**options):
    source = _zone(2, [19, 20, 21])
    target = _zone(0, [16, 17, 18])
    target.entity_id = "climate.destination"
    target.platform = SimpleNamespace(entities={"climate.source": source})
    for zone in (source, target):

        async def read(z=zone):
            return {k: decode_program(*v) for k, v in z.programs.items()}

        zone.async_get_weekly_schedule = read

    async def write(season, days, expected):
        assert expected == (await target.async_get_weekly_schedule())[season]
        weekly, levels = target.programs[season]
        target.programs[season] = encode_changes(weekly, days), levels

    async def set_levels(season, expected, t1, t2, t3):
        assert expected == target._component.settings
        target._component.settings[season + "_setpoints"] = [t1, t2, t3]
        target.programs[season] = target.programs[season][0], json.dumps([t1, t2, t3])

    target.async_set_weekly_schedule = AsyncMock(side_effect=write)
    target.async_set_program_setpoints = AsyncMock(side_effect=set_levels)
    target.async_set_auxiliary_setpoints = AsyncMock()
    call = SimpleNamespace(
        data=vol.Schema(COPY_SCHEMA)(
            {"source_entity_id": "climate.source", "season": "heat", **options}
        ),
        return_response=True,
        context=SimpleNamespace(user_id=None),
    )
    return source, target, call


async def test_selective_auxiliary_copy():
    source, target, call = _setup(copy_auxiliary=True, preview=True)
    source.programs.update(target.programs)
    for zone in (source, target):
        zone._component.settings.update(
            heat_reduction=18, heat_economy=17, heat_protection=8
        )
    source._component.settings["heat_reduction"] = 19
    target._component.writable_settings = ("heat_reduction",)
    assert await async_copy_weekly_schedule(target, call) == {
        "status": "preview",
        "changes": {"heat": {"auxiliary": {"reduction": {"from": 18, "to": 19}}}},
    }
    target.async_set_auxiliary_setpoints.assert_not_awaited()

    async def write(season, expected, **fields):
        assert expected == target._component.settings
        assert season == "heat" and fields == {"reduction": 19}
        target._component.settings["heat_reduction"] = 19

    target.async_set_auxiliary_setpoints.side_effect = write
    call.data["preview"] = False
    assert await async_copy_weekly_schedule(target, call) == {
        "status": "copied",
        "confirmed": ["heat_auxiliary"],
    }
    assert (await async_copy_weekly_schedule(target, call))["status"] == "unchanged"
    target.async_set_auxiliary_setpoints.assert_awaited_once()
    target.async_set_weekly_schedule.assert_not_awaited()
    target.async_set_program_setpoints.assert_not_awaited()


async def test_missing_auxiliary_blocks_schedule_write():
    _, target, call = _setup(copy_auxiliary=True, copy_setpoints=True)
    assert (await async_copy_weekly_schedule(target, call))["status"] == "failed"
    target.async_set_weekly_schedule.assert_not_awaited()
    target.async_set_program_setpoints.assert_not_awaited()
    target.async_set_auxiliary_setpoints.assert_not_awaited()


async def test_selected_days_and_preview():
    source, target, call = _setup(days=["mon", "sun"], preview=True)
    original = source.programs.copy()
    result = await async_copy_weekly_schedule(target, call)
    assert result["status"] == "preview"
    assert list(result["changes"]["heat"]["days"]) == ["mon", "sun"]
    assert result["changes"]["heat"]["days"]["mon"] == {
        "from": [{"start": "00:00", "level": 0}],
        "to": [{"start": "00:00", "level": 2}],
    }
    assert "setpoints" not in result["changes"]["heat"]
    target.async_set_weekly_schedule.assert_not_awaited()
    call.data["preview"] = False
    assert (await async_copy_weekly_schedule(target, call))["confirmed"] == [
        "heat_days"
    ]
    programs = await target.async_get_weekly_schedule()
    assert [day[0]["temperature"] for day in programs["heat"]["days"]] == [
        18,
        16,
        16,
        16,
        16,
        16,
        18,
    ]
    assert programs["cool"]["days"][0][0]["temperature"] == 16
    assert (await async_copy_weekly_schedule(target, call))["status"] == "unchanged"
    target.async_set_weekly_schedule.assert_awaited_once()
    target.async_set_program_setpoints.assert_not_awaited()
    assert source.programs == original


async def test_preview_only_changed_levels():
    source, target, call = _setup(season="both", copy_setpoints=True, preview=True)
    source.programs.update(target.programs)
    assert await async_copy_weekly_schedule(target, call) == {"status": "unchanged"}
    source.programs["heat"] = target.programs["heat"][0], "[16, 17.5, 18]"
    assert await async_copy_weekly_schedule(target, call) == {
        "status": "preview",
        "changes": {"heat": {"setpoints": {"T2": {"from": 17, "to": 17.5}}}},
    }
    target.async_set_weekly_schedule.assert_not_awaited()
    target.async_set_program_setpoints.assert_not_awaited()


async def test_both_with_temperatures():
    source, target, call = _setup(season="both", copy_setpoints=True)
    assert (await async_copy_weekly_schedule(target, call))["status"] == "copied"
    assert (
        await target.async_get_weekly_schedule()
        == await source.async_get_weekly_schedule()
    )
    assert target.async_set_program_setpoints.await_count == 2


async def test_preflight_and_skip():
    _, target, call = _setup(season="both")
    del target.programs["cool"]
    assert (await async_copy_weekly_schedule(target, call))["status"] == "failed"
    target.async_set_weekly_schedule.assert_not_awaited()
    call.data["source_entity_id"] = target.entity_id
    assert (await async_copy_weekly_schedule(target, call))[
        "status"
    ] == "skipped_source"


async def test_partial_conflict():
    source, target, call = _setup(copy_setpoints=True)
    write = target.async_set_weekly_schedule.side_effect

    async def concurrent_change(*args):
        await write(*args)
        del source.programs["heat"]

    target.async_set_weekly_schedule.side_effect = concurrent_change
    assert await async_copy_weekly_schedule(target, call) == {
        "status": "partial",
        "confirmed": ["heat_days"],
        "error": "schedule_changed",
    }
    target.async_set_program_setpoints.assert_not_awaited()


async def test_source_permission_and_read_only_levels():
    _, target, call = _setup(copy_setpoints=True)
    call.context.user_id = "denied"
    target.hass = SimpleNamespace(
        auth=SimpleNamespace(async_get_user=AsyncMock(return_value=None))
    )
    with pytest.raises(Unauthorized):
        await async_copy_weekly_schedule(target, call)
    call.context.user_id = None
    target._component.writable_settings = ()
    call.return_response = False
    with pytest.raises(HomeAssistantError):
        await async_copy_weekly_schedule(target, call)
    target.async_set_weekly_schedule.assert_not_awaited()


async def test_multiple_targets(hass, entry_caricata, eid, client):
    source = eid("clima_caldo", "climate")
    dest = eid("clima_freddo", "climate")
    response = await hass.services.async_call(
        "vimar_byme_plus",
        "copy_weekly_schedule",
        {
            "entity_id": [source, dest],
            "source_entity_id": source,
            "season": "heat",
            "preview": True,
        },
        blocking=True,
        return_response=True,
    )
    assert response[source]["status"] == "skipped_source"
    assert response[dest]["status"] == "unchanged"
    assert not client.chiamate
