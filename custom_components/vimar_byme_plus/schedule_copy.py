"""Copy native weekly programs between climate zones on one gateway."""

from __future__ import annotations

from copy import deepcopy
from typing import TYPE_CHECKING

import voluptuous as vol
from homeassistant.auth.permissions.const import POLICY_READ
from homeassistant.core import HomeAssistantError, ServiceCall
from homeassistant.exceptions import Unauthorized
from homeassistant.helpers import config_validation as cv

from .const import DOMAIN
from .vimar.model.component.climate_settings import setting_commands
from .weekly_schedule import WEEKDAYS

if TYPE_CHECKING:
    from .climate import Climate

COPY_SCHEMA = {
    vol.Required("source_entity_id"): cv.entity_id,
    vol.Required("season"): vol.In(("heat", "cool", "both")),
    vol.Optional("days", default=list(WEEKDAYS)): vol.All(
        [vol.In(WEEKDAYS)], vol.Length(min=1), vol.Unique()
    ),
    vol.Optional("copy_setpoints", default=False): bool,
    vol.Optional("copy_auxiliary", default=False): bool,
    vol.Optional("preview", default=False): bool,
}


def _error(key: str) -> HomeAssistantError:
    return HomeAssistantError(translation_domain=DOMAIN, translation_key=key)


def _periods(day: list[dict]) -> list[dict]:
    return [{"start": p["start"], "level": p["level"]} for p in day]


def _auxiliary(zone, source_settings, season):
    """Validate the entire preset selection before touching the destination."""
    changes = {}
    for field in ("reduction", "economy", "protection"):
        key = f"{season}_{field}"
        if key not in source_settings or key not in zone.settings:
            raise _error("schedule_unavailable")
        value = source_settings[key]
        if zone.settings[key] == value:
            continue
        if key not in zone.writable_settings:
            raise _error("schedule_unavailable")
        changes[field] = value
    if changes:
        try:
            setting_commands(zone, {f"{season}_{k}": v for k, v in changes.items()})
        except ValueError as exc:
            raise _error("settings_invalid") from exc
    return changes


def _plan(zone, original, source, seasons, days, copy_setpoints, source_settings):
    """Check all requested seasons before the first write to this target."""
    plan = {}
    for season in seasons:
        if season not in original or season not in source:
            raise _error("schedule_unavailable")
        current, wanted = original[season], source[season]
        changed = {}
        for index, name in enumerate(WEEKDAYS):
            if name in days:
                periods = _periods(wanted["days"][index])
                if periods != _periods(current["days"][index]):
                    changed[name] = periods
        if changed and season not in zone.writable_programs:
            raise _error("schedule_unavailable")
        levels = None
        if copy_setpoints and current["setpoints"] != wanted["setpoints"]:
            key = season + "_setpoints"
            if key not in zone.writable_settings:
                raise _error("schedule_unavailable")
            if zone.settings.get(key) != current["setpoints"]:
                raise _error("schedule_changed")
            levels = wanted["setpoints"]
            try:
                setting_commands(zone, {key: levels})
            except ValueError as exc:
                raise _error("settings_invalid") from exc
        auxiliary = (
            _auxiliary(zone, source_settings, season)
            if source_settings is not None
            else {}
        )
        if changed or levels or auxiliary:
            plan[season] = {
                "days": changed,
                "setpoints": levels,
                "auxiliary": auxiliary,
            }
    return plan


def _preview(before, plan, settings):
    """Compare each destination with its plan without changing the write payload."""
    changes = {}
    for season, change in plan.items():
        current = before[season]
        diff = {}
        if change["days"]:
            diff["days"] = {
                name: {
                    "from": _periods(current["days"][WEEKDAYS.index(name)]),
                    "to": periods,
                }
                for name, periods in change["days"].items()
            }
        if levels := change["setpoints"]:
            diff["setpoints"] = {
                f"T{i}": {"from": old, "to": new}
                for i, (old, new) in enumerate(
                    zip(current["setpoints"], levels, strict=True), start=1
                )
                if old != new
            }
        if auxiliary := change["auxiliary"]:
            diff["auxiliary"] = {
                field: {"from": settings[f"{season}_{field}"], "to": value}
                for field, value in auxiliary.items()
            }
        changes[season] = diff
    return changes


async def async_copy_weekly_schedule(target: Climate, call: ServiceCall) -> dict:
    """HA authorizes each target. Check read permission for the source too."""
    data = call.data
    source_id = data["source_entity_id"]
    if call.context.user_id:
        user = await target.hass.auth.async_get_user(call.context.user_id)
        if not user or not user.permissions.check_entity(source_id, POLICY_READ):
            raise Unauthorized(context=call.context)
    if source_id == target.entity_id:
        return {"status": "skipped_source"}

    confirmed = []
    try:
        source = target.platform.entities.get(source_id)
        if source is None or not source.available or not target.available:
            raise _error("schedule_unavailable")
        seasons = ("heat", "cool") if data["season"] == "both" else (data["season"],)
        origin = await source.async_get_weekly_schedule()
        before = await target.async_get_weekly_schedule()
        settings = deepcopy(target._component.settings)
        source_settings = (
            deepcopy(source._component.settings) if data["copy_auxiliary"] else None
        )
        plan = _plan(
            target._component,
            before,
            origin,
            seasons,
            data["days"],
            data["copy_setpoints"],
            source_settings,
        )
        if not plan:
            return {"status": "unchanged"}
        if data["preview"]:
            return {"status": "preview", "changes": _preview(before, plan, settings)}

        expected = deepcopy(before)

        async def check_current():
            if (
                not source.available
                or not target.available
                or await source.async_get_weekly_schedule() != origin
                or await target.async_get_weekly_schedule() != expected
                or (
                    source_settings is not None
                    and source._component.settings != source_settings
                )
            ):
                raise _error("schedule_changed")

        for season, change in plan.items():
            if change["days"]:
                await check_current()
                await target.async_set_weekly_schedule(
                    season, change["days"], expected[season]
                )
                confirmed.append(season + "_days")
                for name, periods in change["days"].items():
                    expected[season]["days"][WEEKDAYS.index(name)] = [
                        {**p, "temperature": expected[season]["setpoints"][p["level"]]}
                        for p in periods
                    ]
            if levels := change["setpoints"]:
                await check_current()
                await target.async_set_program_setpoints(
                    season, expected=settings, t1=levels[0], t2=levels[1], t3=levels[2]
                )
                settings[season + "_setpoints"] = levels
                confirmed.append(season + "_setpoints")
                expected[season]["setpoints"] = levels
                for day in expected[season]["days"]:
                    for period in day:
                        period["temperature"] = levels[period["level"]]
            if auxiliary := change["auxiliary"]:
                await check_current()
                await target.async_set_auxiliary_setpoints(
                    season, expected=settings, **auxiliary
                )
                confirmed.append(season + "_auxiliary")
                settings.update({f"{season}_{k}": v for k, v in auxiliary.items()})
        if await target.async_get_weekly_schedule() != expected or (
            source_settings is not None and target._component.settings != settings
        ):
            raise _error("schedule_changed")
    except HomeAssistantError as exc:
        if not call.return_response:
            raise
        return {
            "status": "partial" if confirmed else "failed",
            "confirmed": confirmed,
            "error": exc.translation_key or "schedule_copy_failed",
        }
    return {"status": "copied", "confirmed": confirmed}
