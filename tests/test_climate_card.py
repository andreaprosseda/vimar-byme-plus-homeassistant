"""Dashboard resource, optional thermostat dialog and gateway lifecycle."""

from dataclasses import replace
from types import SimpleNamespace
from unittest.mock import AsyncMock, Mock

import pytest
from homeassistant.components import frontend
from homeassistant.exceptions import HomeAssistantError


async def test_card_options(hass, entry_caricata):
    from custom_components.vimar_byme_plus.options.climate_card import (
        ClimateCardSection,
    )

    section = ClimateCardSection(entry_caricata)
    assert await section.is_applicable(hass)
    assert (await section.build_schema(hass, {}))({}) == {"enabled": False}
    assert (await section.build_schema(hass, {"enabled": True}))({}) == {
        "enabled": True
    }


async def test_shared_module(hass, monkeypatch):
    from custom_components.vimar_byme_plus.climate_card import enable_card

    http = SimpleNamespace(async_register_static_paths=AsyncMock())
    monkeypatch.setattr(hass, "http", http, raising=False)
    urls = frontend.UrlManager(Mock(), [])
    hass.data[frontend.DATA_EXTRA_MODULE_URL] = urls
    first, second = [], []
    for key, callbacks in [("a", first), ("b", second)]:
        enable_card(
            hass, SimpleNamespace(entry_id=key, async_on_unload=callbacks.append)
        )
    await hass.async_block_till_done()
    http.async_register_static_paths.assert_awaited_once()
    assert len(urls.urls) == 1
    assert next(iter(urls.urls)).startswith("/vimar_byme_plus/vimar-climate-card.js?v=")
    for unsubscribe in first:
        unsubscribe()
    assert len(urls.urls) == 1
    for unsubscribe in second:
        unsubscribe()
    assert not urls.urls
    enable_card(hass, SimpleNamespace(entry_id="a", async_on_unload=Mock()))
    await hass.async_block_till_done()
    assert len(urls.urls) == 1
    http.async_register_static_paths.assert_awaited_once()


async def test_settings_revision_without_schedule(
    hass, entry_caricata, eid, monkeypatch
):
    entity_id = eid("clima_caldo", "climate")
    entity = hass.data["entity_components"]["climate"].get_entity(entity_id)
    zone = entity._component
    settings = {"heat_setpoints": [18, 19, 20]}
    monkeypatch.setattr(zone, "settings", settings, raising=False)
    monkeypatch.setattr(zone, "writable_settings", (), raising=False)
    assert "vimar_settings_revision" not in (entity.extra_state_attributes or {})
    settings["heat_protection"] = 16
    revision = entity.extra_state_attributes["vimar_settings_revision"]
    settings["heat_protection"] = 17
    assert entity.extra_state_attributes["vimar_settings_revision"] != revision
    settings["heat_protection"] = 16
    monkeypatch.setattr(zone, "writable_settings", ("heat_protection",))
    assert entity.extra_state_attributes["vimar_settings_revision"] != revision


async def test_weekly_schedule_capability(hass, entry_caricata, eid, monkeypatch):
    entity_id = eid("clima_caldo", "climate")
    entity = hass.data["entity_components"]["climate"].get_entity(entity_id)
    programs = {}
    monkeypatch.setattr(entity._component, "weekly_programs", programs, raising=False)
    entity.async_write_ha_state()
    assert "vimar_weekly_schedule" not in hass.states.get(entity_id).attributes

    programs["cool"] = ("[]", "[23, 24, 25]")
    entity.async_write_ha_state()
    attrs = hass.states.get(entity_id).attributes
    assert attrs["vimar_weekly_schedule"] is True
    revision = attrs["vimar_schedule_revision"]
    programs["cool"] = ("[]", "[23, 24, 26]")
    entity.async_write_ha_state()
    assert hass.states.get(entity_id).attributes["vimar_schedule_revision"] != revision


async def test_popup_is_opt_in(hass, entry_caricata, eid, monkeypatch):
    from custom_components.vimar_byme_plus import climate

    entity_id = eid("clima_caldo", "climate")
    assert "vimar_climate_popup" not in hass.states.get(entity_id).attributes
    entry = SimpleNamespace(
        runtime_data=entry_caricata.runtime_data,
        options={"climate_card": {"enabled": True}},
    )
    add_entities = Mock()
    # The direct setup call runs outside the HA platform setup context.
    monkeypatch.setattr(
        "homeassistant.helpers.entity_platform.async_get_current_platform", Mock()
    )
    await climate.async_setup_entry(hass, entry, add_entities)
    entities = add_entities.call_args.args[0]
    assert entities
    assert all(e.extra_state_attributes["vimar_climate_popup"] for e in entities)


@pytest.mark.parametrize(
    ("season", "value"), [("heat", "Heating"), ("cool", "Cooling")]
)
async def test_season_does_not_power_on(
    hass, entry_caricata, eid, client, season, value
):
    from custom_components.vimar_byme_plus.vimar.model.component.vimar_climate import (
        ChangeOverMode,
        HVACMode,
        OutStatus,
    )
    from custom_components.vimar_byme_plus.vimar.model.enum.action_type import (
        ActionType,
    )
    from custom_components.vimar_byme_plus.vimar.service.handler.action_handler.clima.clima_action_handler import (
        ClimaActionHandler,
    )

    entity_id = eid("clima_caldo", "climate")
    entity = hass.data["entity_components"]["climate"].get_entity(entity_id)
    zone = entity._component = replace(
        entity._component,
        preset_mode="Protection",
        hvac_mode=HVACMode.OFF,
        change_over_mode=ChangeOverMode.HEAT,
        output_status=OutStatus.HEAT,
        target_temperature=18.0,
        can_change_mode=True,
        permission_granted=True,
    )
    entity.async_write_ha_state()
    state = hass.states.get(entity_id)
    assert state.state == "off"
    assert state.attributes["preset_mode"] == "Protection"
    assert state.attributes["temperature"] == 18
    assert state.attributes["vimar_season"] == "heat"
    assert state.attributes["vimar_output"] == "heating"
    before = len(client.chiamate)
    await hass.services.async_call(
        "vimar_byme_plus",
        "set_season",
        {"entity_id": entity_id, "season": season},
        blocking=True,
    )
    assert client.chiamate[before:] == [(zone.id, ActionType.SET_SEASON, (season,))]
    handler = object.__new__(ClimaActionHandler)
    commands = handler.get_actions(zone, ActionType.SET_SEASON, season)
    assert [(c.sfetype, c.value) for c in commands] == [
        ("SFE_Cmd_ChangeOverMode", value)
    ]
    entity._component = replace(zone, permission_granted=False)
    with pytest.raises(HomeAssistantError):
        entity.set_season(season)
    assert len(client.chiamate) == before + 1
