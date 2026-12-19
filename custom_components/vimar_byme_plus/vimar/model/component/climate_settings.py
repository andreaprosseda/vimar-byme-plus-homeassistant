"""Map zone configuration independently of the current HVAC preset."""

import json
import math

from ..enum.sfetype_enum import SfeType
from ..repository.user_component import UserComponent
from .vimar_climate import PresetMode, VimarClimate

SETTINGS = {
    "heat_setpoints": (
        SfeType.STATE_HEAT_PROGRAM_SETPOINTS,
        SfeType.CMD_HEAT_PROGRAM_SETPOINTS,
    ),
    "heat_reduction": (
        SfeType.STATE_HEAT_REDUCTION_SETPOINT,
        SfeType.CMD_HEAT_REDUCTION_SETPOINT,
    ),
    "heat_economy": (
        SfeType.STATE_HEAT_ABSENCE_SETPOINT,
        SfeType.CMD_HEAT_ABSENCE_SETPOINT,
    ),
    "heat_protection": (
        SfeType.STATE_HEAT_PROTECTION_SETPOINT,
        SfeType.CMD_HEAT_PROTECTION_SETPOINT,
    ),
    "cool_setpoints": (
        SfeType.STATE_COOL_PROGRAM_SETPOINTS,
        SfeType.CMD_COOL_PROGRAM_SETPOINTS,
    ),
    "cool_reduction": (
        SfeType.STATE_COOL_REDUCTION_SETPOINT,
        SfeType.CMD_COOL_REDUCTION_SETPOINT,
    ),
    "cool_economy": (
        SfeType.STATE_COOL_ABSENCE_SETPOINT,
        SfeType.CMD_COOL_ABSENCE_SETPOINT,
    ),
    "cool_protection": (
        SfeType.STATE_COOL_PROTECTION_SETPOINT,
        SfeType.CMD_COOL_PROTECTION_SETPOINT,
    ),
    "on_behaviour": (SfeType.STATE_ON_BEHAVIOUR, SfeType.CMD_ON_BEHAVIOUR),
    "off_behaviour": (SfeType.STATE_OFF_BEHAVIOUR, SfeType.CMD_OFF_BEHAVIOUR),
}
BEHAVIOURS = {
    "on_behaviour": ("auto", "manual", "reduction"),
    "off_behaviour": ("off", "economy", "protection"),
}


def read_settings(component: UserComponent) -> tuple[dict, tuple[str, ...]]:
    """Only expose commands with an enabled, readable companion state."""
    values = {}
    writable = []
    for key, (state, command) in SETTINGS.items():
        if not component.is_enabled(state):
            continue
        raw = component.get_value(state)
        try:
            if key in BEHAVIOURS:
                mode = PresetMode.get_preset_mode(raw)
                if not mode or mode.name.lower() not in BEHAVIOURS[key]:
                    continue
                value = mode.name.lower()
            elif key.endswith("_setpoints"):
                value = json.loads(raw)
                if (
                    not isinstance(value, list)
                    or len(value) != 3
                    or not all(
                        type(t) in (float, int) and math.isfinite(t) for t in value
                    )
                ):
                    continue
            else:
                value = float(raw)
                if not math.isfinite(value):
                    continue
        except (ValueError, TypeError, RecursionError, OverflowError):
            continue
        values[key] = value
        if component.is_enabled(command) and component.get_value(command) is not None:
            writable.append(key)
    return values, tuple(writable)


def _degrees(zone: VimarClimate, value: float) -> float:
    if (
        type(value) not in (int, float)
        or not zone.min_temp <= value <= zone.max_temp
        or round(value, 1) != value
    ):
        raise ValueError("Temperature outside the zone range or precision")
    return float(value)


def setting_commands(zone: VimarClimate, changes: dict) -> list[tuple[SfeType, str]]:
    """Build only the explicit commands. Never adjust neighbouring levels."""
    if not changes or not changes.keys() <= set(zone.writable_settings):
        raise ValueError("Unknown or read-only setting")
    commands = []
    for key, value in changes.items():
        if key in BEHAVIOURS:
            if value not in BEHAVIOURS[key]:
                raise ValueError("Invalid behaviour")
            encoded = PresetMode[value.upper()].vimar_value
        elif key.endswith("_setpoints"):
            if not isinstance(value, list) or len(value) != 3:
                raise ValueError("Expected three levels")
            levels = [_degrees(zone, t) for t in value]
            if not levels[0] < levels[1] < levels[2]:
                raise ValueError("Expected T1 < T2 < T3")
            encoded = json.dumps(levels, separators=(",", ":"))
        else:
            encoded = str(_degrees(zone, value))
        commands.append((SETTINGS[key][1], encoded))
    return commands
