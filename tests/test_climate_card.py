"""Dashboard resource, optional thermostat dialog and gateway lifecycle."""

from types import SimpleNamespace
from unittest.mock import AsyncMock, Mock

from homeassistant.components import frontend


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


async def test_popup_is_opt_in(hass, entry_caricata, eid):
    from custom_components.vimar_byme_plus import climate

    entity_id = eid("clima_caldo", "climate")
    assert "vimar_climate_popup" not in hass.states.get(entity_id).attributes
    entry = SimpleNamespace(
        runtime_data=entry_caricata.runtime_data,
        options={"climate_card": {"enabled": True}},
    )
    add_entities = Mock()
    await climate.async_setup_entry(hass, entry, add_entities)
    entities = add_entities.call_args.args[0]
    assert entities
    assert all(e.extra_state_attributes["vimar_climate_popup"] for e in entities)
