"""Decode Vimar zone schedules in Monday-to-Sunday order."""

import json
import math
import re


def decode_program(weekly: str, setpoints: str) -> dict | None:
    """Convert seven days of 20-minute slots into changes of temperature level."""
    try:
        days = json.loads(weekly)
        levels = json.loads(setpoints)
    except (TypeError, ValueError, RecursionError):
        return None
    if not isinstance(days, list) or len(days) != 7:
        return None
    if not isinstance(levels, list) or len(levels) != 3:
        return None
    if any(
        type(t) not in (int, float) or (isinstance(t, float) and not math.isfinite(t))
        for t in levels
    ):
        return None

    result = []
    for day in days:
        if not isinstance(day, list) or len(day) != 72:
            return None
        changes = []
        for slot, level in enumerate(day):
            if type(level) is not int or not 0 <= level < len(levels):
                return None
            if slot and day[slot - 1] == level:
                continue
            hour, minute = divmod(slot * 20, 60)
            changes.append(
                {
                    "start": f"{hour:02}:{minute:02}",
                    "level": level,
                    "temperature": levels[level],
                }
            )
        result.append(changes)
    return {"setpoints": levels, "days": result}


WEEKDAYS = ("mon", "tue", "wed", "thu", "fri", "sat", "sun")


def encode_changes(weekly: str, changes: dict) -> str:
    """Replace complete named days of a previously validated gateway week."""
    days = json.loads(weekly)
    if not isinstance(changes, dict) or not changes:
        raise ValueError("Expected at least one weekday")
    for name, periods in changes.items():
        if (
            name not in WEEKDAYS
            or not isinstance(periods, list)
            or not 1 <= len(periods) <= 72
        ):
            raise ValueError("Invalid weekday or period count")
        day = []
        previous = -1
        for period in periods:
            if not isinstance(period, dict) or set(period) != {"start", "level"}:
                raise ValueError("Expected start and level")
            start, level = period["start"], period["level"]
            if not isinstance(start, str) or not re.fullmatch(
                r"(?:[01][0-9]|2[0-3]):(?:00|20|40)", start
            ):
                raise ValueError("Invalid 20-minute boundary")
            if type(level) is not int or level not in (0, 1, 2):
                raise ValueError("Invalid temperature level")
            slot = int(start[:2]) * 3 + int(start[3:]) // 20
            if slot <= previous or (previous == -1 and slot != 0):
                raise ValueError("Periods must start at midnight and increase")
            day[slot:] = [level] * (72 - slot)
            previous = slot
        days[WEEKDAYS.index(name)] = day
    return json.dumps(days, separators=(",", ":"))
