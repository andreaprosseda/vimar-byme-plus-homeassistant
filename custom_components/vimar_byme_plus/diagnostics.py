"""Config entry diagnostics. Never serialize entry data, device names or raw payloads."""

import re
from collections import Counter, defaultdict
from math import isfinite
from sqlite3 import Error as SQLiteError
from typing import Any

from homeassistant.core import HomeAssistant
from homeassistant.helpers import entity_registry as er

from . import CoordinatorConfigEntry
from .vimar.model.component.vimar_climate import VimarClimate
from .vimar.model.component.vimar_cover import VimarCover
from .vimar.model.component.vimar_light import VimarLight
from .vimar.model.component.vimar_media_player import VimarMediaPlayer
from .vimar.model.enum.sfetype_enum import SfeType
from .vimar.model.enum.sstype_enum import SsType
from .vimar.model.repository.user_component import UserComponent

_TECHNICAL_NAME = re.compile(r"[A-Za-z][A-Za-z0-9]*(?:_[A-Za-z0-9]+)*")
_SENSITIVE_NAME = re.compile(
    r"password|passwd|passcode|secret|token|credential|apikey|privatekey|username|"
    r"serialnumber|deviceuid|macaddress|email|pin|duid|uuid|bearer",
    re.IGNORECASE,
)


def _technical_name(value: str | None, prefix: str) -> bool:
    """Only allow short protocol identifiers, never labels or payloads."""
    return (
        isinstance(value, str)
        and len(value) <= 96
        and value.startswith(prefix)
        and _TECHNICAL_NAME.fullmatch(value[len(prefix) :]) is not None
        and not _SENSITIVE_NAME.search(value.replace("_", ""))
    )


_KNOWN_TYPES = {item.value for item in SsType}
_KNOWN_ELEMENTS = {item.value for item in SfeType} | {
    "SFE_State_Value",
    "SFE_Cmd_Value",
}
_CLIMATE = {
    "AmbientTemperature",
    "AmbientSetpoint",
    "Humidity",
    "HumiditySetpoint",
    "HVACMode",
    "HVACModeControl",
    "ChangeOverMode",
    "OutStatus",
    "FanMode",
    "FanSpeed",
    "FanSpeed3V",
    "TimedManual",
    "OnBehaviour",
    "OffBehaviour",
    "ExternalTemperature",
    "WaterTemperature",
    "WaterSetpoint",
}
_COVER = {"Shutter", "ShutterWithoutPosition", "Slat", "SlatWithoutPosition"}
_OUTPUT = {"OnOff", "Value", "MinimumDimmingValue"}
_SENSORS = {
    "AirQuality",
    "AirQualityGradient",
    "Humidity",
    "Current",
    "Power",
    "Tension",
    "Luminosity",
    "Pressure",
    "RainAmount",
    "WindSpeed",
    "WindSpeedMax",
    "VolumeFlow",
    "SensorTemperature",
    "SensorTemperatureMin",
    "SensorTemperatureMax",
    "AbsoluteSensorTemperatureMin",
    "AbsoluteSensorTemperatureMax",
    "AbsoluteWindSpeedMax",
    "ItsNight",
    "ItsRaining",
    "BrightnessOutput1",
}
_FAMILIES = {
    "Light": {
        "OnOff",
        "Brightness",
        "RGB",
        "HSV",
        "MinimumDimmingValue",
        "MixingWhiteValue",
    },
    "Energy": {
        "Load",
        "Power",
        "Current",
        "Tension",
        "ForcedOnTime",
        "GlobalActivePowerExchange",
        "GlobalActivePowerProduct",
        "GlobalActivePowerConsumption",
        "MeasureCounter",
        "PartialCounter",
    },
    "Sensor": _SENSORS,
    "Clima": _CLIMATE | _SENSORS,
    "Shutter": _COVER,
    "Curtain": _COVER,
    "Audio": {"Volume", "OnOff", "PlayPause", "DeviceConnected", "Sleep"},
    "Irrigation": {"ActiveZone", "OnOff"},
}
_FIELDS = {
    SsType.AUTOMATION_ON_OFF.value: {"OnOff", "Output"},
    SsType.AUTOMATION_OUTPUT_CONTROL.value: _OUTPUT,
    SsType.SCENE_EXECUTOR.value: {"Executed"},
}
_MODES = {
    "Auto",
    "Manual",
    "Timed manual",
    "Off",
    "Protection",
    "Reduction",
    "Absence",
    "Comfort",
    "Economy",
}
_LABELS = {
    "Executed": {"Executed", "NotExecuted"},
    "Output": {"On", "Off"},
    "Load": {"Auto on", "Auto off", "Forced on", "Forced off", "On", "Off"},
    "PlayPause": {"Play", "Pause", "Stop"},
    "DeviceConnected": {"Connected", "Disconnected"},
    "Sleep": {"Awake", "Sleeping"},
    "ItsNight": {"Night", "Day"},
    "ItsRaining": {"Raining", "No Raining"},
    "BrightnessOutput1": {"On", "Off"},
    "HVACMode": _MODES,
    "HVACModeControl": _MODES,
    "OnBehaviour": _MODES,
    "OffBehaviour": _MODES,
    "ChangeOverMode": {"Heating", "Cooling"},
    "OutStatus": {"Heat", "Cool", "Off", "Heat + Boost", "Cool + Boost"},
    "FanMode": {"Automatic", "Manual"},
    "FanSpeed3V": {"Off", "V1", "V2", "V3"},
    "OnOff": {"On", "Off"},
    "ShutterWithoutPosition": {"Idle", "Moving", "Stopped", "Stop", "Up", "Down"},
}


def _safe_value(field: str, raw: str | None) -> str | float | int | list[int] | None:
    """Keep only protocol labels or bounded numeric feedback."""
    if field in _LABELS:
        return raw if isinstance(raw, str) and raw in _LABELS[field] else None
    if field in {"RGB", "HSV"}:
        parts = str(raw).split(",")
        limits = (255, 255, 255) if field == "RGB" else (360, 100, 100)
        if len(parts) != 3 or not all(p.isdecimal() and len(p) <= 3 for p in parts):
            return None
        values = list(map(int, parts))
        return (
            values
            if all(v <= limit for v, limit in zip(values, limits, strict=True))
            else None
        )
    try:
        value = float(raw)
    except (TypeError, ValueError, OverflowError):
        return None
    if field == "AirQualityGradient":
        return int(value) if value.is_integer() and -2 <= value <= 2 else None
    minimum, maximum = 0, 100
    if "Temperature" in field or field in {"AmbientSetpoint", "WaterSetpoint"}:
        minimum, maximum = -100, 200
    elif field in {"TimedManual", "ForcedOnTime"}:
        maximum = 10080
    elif field in {"MeasureCounter", "PartialCounter"}:
        maximum = 1e12
    elif "Power" in field or field == "Current":
        minimum, maximum = -1e7, 1e7
    elif field in _SENSORS and field != "Humidity":
        maximum = 1e6
    if not minimum <= value <= maximum:
        return None
    return int(value) if value.is_integer() else round(value, 3)


def _inventory(components: list[UserComponent], mapped: list | None) -> dict[str, Any]:
    # One physical component may generate several mapped objects (e.g. scene activators).
    by_id = defaultdict(list)
    for obj in mapped or []:
        key = getattr(obj, "main_id", None) or str(obj.id).partition("_")[0]
        by_id[str(key)].append(obj)
    counts = Counter()
    details = []
    for component in components:
        kind = component.sstype if component.sstype in _KNOWN_TYPES else "other"
        counts[kind] += 1
        family = kind.split("_")[1] if kind != "other" else None
        fields = _FIELDS.get(kind, _FAMILIES.get(family, set()))
        elements = {}
        unknown = 0
        unknown_names = set()
        for element in component.elements:
            key = element.sfetype or ""
            if key not in _KNOWN_ELEMENTS:
                unknown += 1
                if _technical_name(key, "SFE_"):
                    unknown_names.add(key)
                continue
            field = key.removeprefix("SFE_State_")
            # Command values are not reliable state and can contain user input.
            item: dict[str, Any] = {"enabled": bool(element.enable)}
            if key.startswith("SFE_State_") and field in fields:
                item["value"] = _safe_value(field, element.value)
            elements[key] = item
        detail = {
            "idsf": component.idsf if type(component.idsf) is int else None,
            "type": kind,
            "elements": elements,
            "unknown_element_count": unknown,
        }
        if unknown_names:
            detail["unknown_element_names"] = sorted(unknown_names)
        if kind == "other":
            if _technical_name(component.sstype, "SS_"):
                detail["sstype"] = component.sstype
            if _technical_name(component.sftype, "SF_"):
                detail["sftype"] = component.sftype
        objects = by_id[str(component.idsf)]
        if mapped is not None:
            detail["mapped_models"] = dict(
                Counter(type(obj).__name__ for obj in objects)
            )
        for entity in objects:
            if isinstance(entity, (VimarClimate, VimarCover, VimarMediaPlayer)):
                detail["features"] = [
                    feature.name for feature in entity.supported_features
                ]
            if isinstance(entity, VimarClimate):
                detail["hvac_action"] = (
                    entity.hvac_action.value if entity.hvac_action else None
                )
            if isinstance(entity, VimarLight):
                detail["color_modes"] = sorted(
                    mode.value for mode in entity.supported_color_modes or ()
                )
        details.append(detail)
    return {
        "component_count": len(components),
        "by_type": dict(counts),
        "details": details,
    }


async def async_get_config_entry_diagnostics(
    hass: HomeAssistant, entry: CoordinatorConfigEntry
) -> dict[str, Any]:
    """Return a local snapshot for this gateway only, including when offline."""
    coordinator = getattr(entry, "runtime_data", None)
    if coordinator is None:
        return {"loaded": False}
    registry = er.async_get(hass)
    entries = er.async_entries_for_config_entry(registry, entry.entry_id)
    client = coordinator.client
    age = client.seconds_since_last_message
    data = coordinator.data
    mapped = data.get_all() if data is not None else []
    result: dict[str, Any] = {
        "loaded": True,
        "entity_registry": {
            "by_domain": dict(Counter(item.domain for item in entries)),
            "disabled_count": sum(item.disabled_by is not None for item in entries),
        },
        "service_thread_alive": client.is_thread_alive(),
        "seconds_since_last_message": int(age)
        if age is not None and isfinite(age) and age >= 0
        else None,
        "last_update_success": coordinator.last_update_success,
        "mapped_component_count": len(mapped) if data is not None else None,
    }
    try:
        components = await hass.async_add_executor_job(client.get_cached_components)
    except SQLiteError:
        result["cache_available"] = False
    else:
        result["cache_available"] = True
        result["inventory"] = _inventory(
            components, mapped if data is not None else None
        )
    return result
