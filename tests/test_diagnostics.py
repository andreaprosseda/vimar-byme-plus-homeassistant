"""Verify the download contract without connecting to a gateway."""

import json
from pathlib import Path
from sqlite3 import OperationalError
from types import SimpleNamespace
from unittest.mock import AsyncMock, Mock, patch

import pytest
from helpers.db_loader import carica_componenti

from custom_components.vimar_byme_plus.diagnostics import (
    _safe_value,
    async_get_config_entry_diagnostics,
)
from custom_components.vimar_byme_plus.vimar.client.vimar_client import VimarClient
from custom_components.vimar_byme_plus.vimar.mapper.vimar_data_mapper import (
    VimarDataMapper,
)
from custom_components.vimar_byme_plus.vimar.model.repository.user_component import (
    UserComponent,
)
from custom_components.vimar_byme_plus.vimar.model.repository.user_element import (
    UserElement,
)


async def download(components, data=None):
    client = Mock(spec=VimarClient)
    client.is_thread_alive.return_value = True
    client.seconds_since_last_message = 3.8
    if isinstance(components, Exception):
        client.get_cached_components.side_effect = components
    else:
        client.get_cached_components.return_value = components
    hass = SimpleNamespace(
        async_add_executor_job=AsyncMock(side_effect=lambda job: job())
    )
    entry = SimpleNamespace(
        entry_id="SECRET",
        data={"password": "SECRET"},
        options={"token": "SECRET"},
        runtime_data=SimpleNamespace(
            client=client, data=data, last_update_success=True
        ),
    )
    with patch("custom_components.vimar_byme_plus.diagnostics.er") as registry:
        registry.async_entries_for_config_entry.return_value = [
            SimpleNamespace(
                domain="button", disabled_by=None, entity_id="button.SECRET"
            ),
            SimpleNamespace(
                domain="light", disabled_by="user", entity_id="light.SECRET"
            ),
        ]
        result = await async_get_config_entry_diagnostics(hass, entry)
        registry.async_entries_for_config_entry.assert_called_once_with(
            registry.async_get.return_value, entry.entry_id
        )
    assert result["entity_registry"] == {
        "by_domain": {"button": 1, "light": 1},
        "disabled_count": 1,
    }
    hass.async_add_executor_job.assert_awaited_once_with(client.get_cached_components)
    client.send.assert_not_called()
    client.get_status.assert_not_called()
    assert "SECRET" not in json.dumps(result, allow_nan=False)
    return result


async def test_cache_inventory():
    components = carica_componenti(Path(__file__).parent / "fixtures" / "master.db")
    data = VimarDataMapper.from_list(components)
    result = await download(components, data)
    assert result["seconds_since_last_message"] == 3
    assert result["mapped_component_count"] == len(data.get_all())
    inventory = result["inventory"]
    assert sum(inventory["by_type"].values()) == len(components)
    assert {row["idsf"] for row in inventory["details"]} == {c.idsf for c in components}
    assert sum(
        sum(row["mapped_models"].values()) for row in inventory["details"]
    ) == len(data.get_all())
    details = {row["type"]: row for row in inventory["details"]}
    zone = details["SS_Clima_Zone"]
    assert "hvac_action" in zone
    assert "TARGET_TEMPERATURE" in zone["features"]
    assert "SFE_State_TimedManual" in zone["elements"]
    assert "SFE_State_Slat" in details["SS_Shutter_SlatPosition"]["elements"]
    assert "SFE_State_Value" in details["SS_Automation_OutputControl"]["elements"]
    assert "rgb" in details["SS_Light_DimmerRGB"]["color_modes"]
    assert "SFE_Cmd_Execute" in details["SS_Scene_Executor"]["elements"]
    assert (
        "SFE_Cmd_DownKey_ActiveScene"
        in details["SS_SceneActivator_Activator"]["elements"]
    )
    assert details["SS_SceneActivator_Saig2"]["mapped_models"]["VimarButton"] > 1
    assert (
        "value"
        not in details["SS_Sensor_InterfaceContact"]["elements"]["SFE_State_Output"]
    )
    assert details["SS_Automation_OnOff"]["elements"]["SFE_State_OnOff"]["value"] in {
        "On",
        "Off",
    }


async def test_unknown_protocol_names_without_payloads():
    component = UserComponent(None, 1, 30000, "SECRET", "SF_Test", "SS_Test_Module")
    component.elements = [
        UserElement(True, 30000, key, "SECRET", "SECRET")
        for key in ("SFE_State_MidSeason", "SFE_Cmd_MidSeason", "SFE_State_MidSeason")
    ]
    result = await download([component])
    detail = result["inventory"]["details"][0]
    assert detail["type"] == "other"
    assert detail["sstype"] == "SS_Test_Module"
    assert detail["sftype"] == "SF_Test"
    assert detail["unknown_element_count"] == 3
    assert detail["unknown_element_names"] == [
        "SFE_Cmd_MidSeason",
        "SFE_State_MidSeason",
    ]
    assert detail["elements"] == {}


@pytest.mark.parametrize(
    "suffix",
    [
        "State_Password",
        "Cmd_Api_Key",
        "State_PIN",
        "State_Token",
        "User Name",
        "State_192.168.1.1",
        "State_Test\n",
        "A" * 100,
        "",
    ],
)
async def test_unsafe_protocol_names_are_counted_only(suffix):
    component = UserComponent(None, 1, 42, "SECRET", "SF_" + suffix, "SS_" + suffix)
    component.elements = [UserElement(True, 42, "SFE_" + suffix, "SECRET", None)]
    result = await download([component])
    assert result["inventory"]["details"][0] == {
        "type": "other",
        "idsf": 42,
        "unknown_element_count": 1,
        "elements": {},
    }


async def test_untrusted_fields_and_command_values_are_excluded():
    zone = UserComponent(None, 1, 42, "SECRET", "SECRET", "SS_Clima_Zone")
    zone.elements = [
        UserElement(True, 42, "SFE_Cmd_FanSpeed", "SECRET", "SECRET"),
        UserElement(True, 42, "SFE_State_FanSpeed", "59", "SECRET"),
        UserElement(True, 42, "SFE_State_FanMode", "SECRET", None),
        UserElement(True, 42, "SFE_State_PIN", "1234", None),
        UserElement(True, 42, "SFE_State_Value", "12", None),
    ]
    unknown = UserComponent(None, 1, 43, "SECRET", "SECRET", "SECRET")
    result = await download([zone, unknown])
    assert result["inventory"]["by_type"]["other"] == 1
    assert result["inventory"]["details"] == [
        {
            "type": "SS_Clima_Zone",
            "idsf": 42,
            "unknown_element_count": 1,
            "elements": {
                "SFE_Cmd_FanSpeed": {"enabled": True},
                "SFE_State_FanSpeed": {"enabled": True, "value": 59},
                "SFE_State_FanMode": {"enabled": True, "value": None},
                "SFE_State_Value": {"enabled": True},
            },
        },
        {"type": "other", "idsf": 43, "unknown_element_count": 0, "elements": {}},
    ]


@pytest.mark.parametrize(
    ("field", "raw", "expected"),
    [
        ("HSV", "46,56,100", [46, 56, 100]),
        ("ShutterWithoutPosition", "Idle", "Idle"),
        ("AirQualityGradient", "-2", -2),
        ("AirQualityGradient", "-1", -1),
        ("AirQualityGradient", "0", 0),
        ("AirQualityGradient", "2", 2),
        ("AirQualityGradient", "3", None),
        ("AirQualityGradient", "0.5", None),
        ("RGB", "255,222,112", [255, 222, 112]),
        ("RGB", "256,0,0", None),
        ("HSV", "0,0,SECRET", None),
        ("Power", "-3241.2", -3241.2),
        ("SensorTemperature", "-1.0", -1),
        ("Executed", "SECRET", None),
    ],
)
def test_technical_values(field, raw, expected):
    assert _safe_value(field, raw) == expected


@pytest.mark.parametrize(
    ("kind", "field"),
    [
        ("SS_Audio_Zone", "CurrentArtist"),
        ("SS_Access_Gate", "Access"),
        ("SS_Automation_TechnicalAlarm", "Alarm"),
        ("SS_Sensor_InterfaceContact", "Output"),
        ("SS_Irrigation_MultiZones", "ProgramSettings"),
    ],
)
async def test_sensitive_values_are_omitted(kind, field):
    component = UserComponent(None, 1, 42, "SECRET", "SECRET", kind)
    key = f"SFE_State_{field}"
    component.elements = [UserElement(True, 42, key, "SECRET", None)]
    result = await download([component])
    assert result["inventory"]["details"][0]["elements"][key] == {"enabled": True}


@pytest.mark.parametrize("value", ["nan", "inf", "-1", "101", None, "SECRET"])
def test_invalid_percentage(value):
    assert _safe_value("FanSpeed", value) is None


async def test_unavailable_cache():
    result = await download(OperationalError("SECRET"))
    assert not result["cache_available"]
    assert "inventory" not in result


async def test_unloaded_entry():
    assert await async_get_config_entry_diagnostics(None, SimpleNamespace()) == {
        "loaded": False
    }
