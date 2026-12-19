"""Decode Vimar zone schedules in Monday-to-Sunday order."""

import json
import math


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
