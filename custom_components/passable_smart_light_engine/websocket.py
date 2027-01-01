"""WebSocket API handlers for Passable Smart Light Engine."""

from __future__ import annotations

import asyncio
from collections.abc import Mapping
from datetime import datetime, timedelta, timezone
import logging
import math
import re
from typing import Any, Callable, Dict, List, Optional, Tuple

from homeassistant.components import recorder, websocket_api
from homeassistant.components.recorder import history
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers import (
    area_registry as ar,
    device_registry as dr,
    entity_registry as er,
    floor_registry as fr,
)
import homeassistant.util.dt as dt_util
import voluptuous as vol

from .const import (
    CONF_BYPASS_FREEZE_ENTITIES,
    CONF_BYPASS_OFF_ENTITIES,
    CONF_CIRCADIAN_ENABLED,
    CONF_CREATE_FREEZE_SWITCH,
    CONF_CREATE_OVERRIDE_SWITCH,
    CONF_DECORATIONS_OFF_TIME,
    CONF_DECORATIONS_OFF_TRIGGER,
    CONF_DECORATIONS_ON_TIME,
    CONF_DECORATIONS_ON_TRIGGER,
    CONF_DECORATIONS_SUNSET_OFFSET_MIN,
    CONF_DEFAULT_LUX_RATIO,
    CONF_EXTERIOR_BASELINE_BRIGHTNESS_PCT,
    CONF_EXTERIOR_BASELINE_KELVIN,
    CONF_EXTERIOR_BASELINE_OVERRIDES,
    CONF_EXTERIOR_DUSK_TO_DAWN_ENABLED,
    CONF_EXTERIOR_LIGHTS,
    CONF_EXTERIOR_OFF_TIME,
    CONF_EXTERIOR_OFF_TRIGGER,
    CONF_EXTERIOR_ON_TIME,
    CONF_EXTERIOR_ON_TRIGGER,
    CONF_EXTERIOR_SUNRISE_OFFSET_MIN,
    CONF_EXTERIOR_SUNSET_OFFSET_MIN,
    CONF_HOLIDAY_DECORATIONS_ENABLED,
    CONF_HOLIDAY_GLOBAL_DECORATIONS,
    CONF_HOLIDAY_GLOBAL_LABEL,
    CONF_HOLIDAY_GLOBAL_LIGHTS,
    CONF_HOLIDAY_HOME_STATE_ENTITY,
    CONF_HOLIDAY_LATE_NIGHT_BEHAVIOR,
    CONF_HOLIDAY_LIGHTING_ENABLED,
    CONF_HOLIDAY_OFF_TIME,
    CONF_HOLIDAY_OFF_TRIGGER,
    CONF_HOLIDAY_RESPECT_PRESENCE_SIMULATION,
    CONF_WLED_AUTO_HEAL_ENABLED,
    CONF_IGNORE_MAX_BRIGHTNESS_OVERRIDE,
    CONF_LATE_NIGHT_CONDITION_TYPE,
    CONF_LATE_NIGHT_ENABLED,
    CONF_LATE_NIGHT_ENTITY,
    CONF_LATE_NIGHT_ENTITY_STATES,
    CONF_LATE_NIGHT_LEARN_PREFS,
    CONF_LATE_NIGHT_PCT,
    CONF_LATE_NIGHT_START_ENTITY,
    CONF_LATE_NIGHT_START_TIME,
    CONF_LATE_NIGHT_STOP_ENTITY,
    CONF_LATE_NIGHT_STOP_TIME,
    CONF_LIGHT_ENTITY,
    CONF_LUX_SENSOR,
    CONF_MANUAL_OVERRIDE_ENTITY,
    CONF_MAX_COLOR_TEMP,
    CONF_MEDIA_ENTITIES,
    CONF_MEDIA_LEARN_PREFS,
    CONF_MEDIA_RESPECT_AMBIENT_LUX,
    CONF_MEDIA_SEED_PCT,
    CONF_MIN_COLOR_TEMP,
    CONF_MIN_OCCUPIED_PCT,
    CONF_NOTIFICATION_BRIGHTNESS_PCT,
    CONF_NOTIFICATION_COLOR,
    CONF_NOTIFICATION_LIGHT_ENABLED,
    CONF_NOTIFICATION_LIGHT_ENTITY,
    CONF_NOTIFICATION_PRESENCE_GATED,
    CONF_NOTIFICATION_SUPPRESSION_ENTITIES,
    CONF_NOTIFICATION_TRIGGER_ENTITY,
    CONF_OUTAGE_ALLOW_MANUAL_OVERRIDE,
    CONF_OUTAGE_BATTERY_SOC_ENTITY,
    CONF_OUTAGE_DAYTIME_BLOCK_LIGHTS,
    CONF_OUTAGE_DAYTIME_EXCLUDED_LIGHTS,
    CONF_OUTAGE_DAYTIME_LUX_THRESHOLD,
    CONF_OUTAGE_DAYTIME_MIN_SUN_ELEVATION,
    CONF_OUTAGE_ENABLED,
    CONF_OUTAGE_EXCLUDED_LIGHTS,
    CONF_OUTAGE_EXTRA_LIGHTS,
    CONF_OUTAGE_GRID_ENTITY,
    CONF_OUTAGE_MAX_BRIGHTNESS_PCT,
    CONF_OUTAGE_OUTSIDE_LIGHTS,
    CONF_OUTAGE_SOC_HYSTERESIS_PCT,
    CONF_OUTAGE_SOC_TIERS_ENABLED,
    CONF_OUTAGE_TIER1_MAX_BRIGHTNESS_PCT,
    CONF_OUTAGE_TIER1_SOC_PCT,
    CONF_OUTAGE_TIER2_MAX_BRIGHTNESS_PCT,
    CONF_OUTAGE_TIER2_SOC_PCT,
    CONF_OUTAGE_TURN_OFF_OUTSIDE_LIGHTS,
    CONF_OVERRIDE_TIMEOUT_MIN,
    CONF_POWER_GRID_ENTITY,
    CONF_PRESENCE_ENTITIES,
    CONF_PRESENCE_TIMEOUT_MIN,
    CONF_ROOM_NAME,
    CONF_SECONDARY_LIGHTS,
    CONF_SETTLING_COOLDOWN_SEC,
    CONF_SUPPRESS_MAIN_WHEN_SECONDARY_ON,
    CONF_TARGET_LUX,
    CONF_TIMEOUT_SCALE_ENTITIES,
    CONF_TIMEOUT_SCALE_FACTOR,
    DEFAULT_CIRCADIAN_ENABLED,
    DEFAULT_IGNORE_MAX_BRIGHTNESS_OVERRIDE,
    DEFAULT_LATE_NIGHT_ENABLED,
    DEFAULT_LATE_NIGHT_ENTITY_STATES,
    DEFAULT_LATE_NIGHT_LEARN_PREFS,
    DEFAULT_LATE_NIGHT_PCT,
    DEFAULT_LATE_NIGHT_START_TIME,
    DEFAULT_LATE_NIGHT_STOP_TIME,
    DEFAULT_LUX_RATIO,
    DEFAULT_MAX_COLOR_TEMP,
    DEFAULT_MEDIA_LEARN_PREFS,
    DEFAULT_MEDIA_RESPECT_AMBIENT_LUX,
    DEFAULT_MEDIA_SEED_PCT,
    DEFAULT_MIN_COLOR_TEMP,
    DEFAULT_MIN_OCCUPIED_PCT,
    DEFAULT_NOTIFICATION_BRIGHTNESS_PCT,
    DEFAULT_NOTIFICATION_COLOR,
    DEFAULT_NOTIFICATION_LIGHT_ENABLED,
    DEFAULT_NOTIFICATION_PRESENCE_GATED,
    DEFAULT_OVERRIDE_TIMEOUT_MIN,
    DEFAULT_PRESENCE_TIMEOUT_MIN,
    DEFAULT_SECONDARY_LIGHTS,
    DEFAULT_SETTLING_COOLDOWN_SEC,
    DEFAULT_SUPPRESS_MAIN_WHEN_SECONDARY_ON,
    DEFAULT_TARGET_LUX,
    DEFAULT_TIMEOUT_SCALE_ENTITIES,
    DEFAULT_TIMEOUT_SCALE_FACTOR,
    DOMAIN,
    LATE_NIGHT_MODE_DATETIME_HELPER,
    LATE_NIGHT_MODE_ENTITY_STATE,
    LATE_NIGHT_MODE_FIXED_TIME,
    LIGHT_MODE_COLOR_TEMP,
    LIGHT_MODE_DEFAULT,
    LIGHT_MODE_EFFECT,
    LIGHT_MODE_HA_SCENE,
    LIGHT_MODE_HUE_SCENE,
    LIGHT_MODE_OFF,
    LIGHT_MODE_RGB,
    LIGHT_MODE_WLED_PRESET,
    LIGHT_MODES,
    PER_LIGHT_MODES,
    RESET_TYPES,
    WLED_HOLIDAY_THEMES,
)
from .engine import (
    PassableLightingEngine,
    RoomController,
    calculate_learned_target_lux,
    compute_engine_summary,
    compute_room_active_mode,
    compute_room_effective_brightness_pct,
    get_expected_lux,
    get_light_members,
    normalize_late_night_mode,
)
from .holiday_lighting import build_light_capabilities_map

_LOGGER = logging.getLogger(__name__)


def _resolve_entity_id(
    ent_reg: Any, platform: str, unique_id: str
) -> Optional[str]:
    """Resolve an entity ID from the entity registry by platform and unique ID."""
    if not ent_reg:
        return None
    try:
        resolved = ent_reg.async_get_entity_id(platform, DOMAIN, unique_id)
        if resolved:
            return resolved
    except Exception:
        pass
    for entry in getattr(ent_reg, "entities", {}).values():
        if (
            getattr(entry, "platform", None) == DOMAIN
            and getattr(entry, "domain", None) == platform
            and getattr(entry, "unique_id", None) == unique_id
        ):
            return entry.entity_id
    return None


def _find_controller_and_entry(
    hass: HomeAssistant, room_id: str
) -> Tuple[Optional[str], Optional[RoomController]]:
    """Locate (entry_id, RoomController) matching room_id."""
    data = hass.data.get(DOMAIN, {})
    controllers = data.get("controllers", {})
    for entry_id, ctrl in controllers.items():
        if ctrl.room_id == room_id:
            return entry_id, ctrl
    engine: Optional[PassableLightingEngine] = data.get("engine")
    if engine and room_id in engine.controllers:
        return None, engine.controllers[room_id]
    return None, None


def _serialize_holiday(holiday: Optional[Dict[str, Any]]) -> Optional[Dict[str, Any]]:
    """Serialize a holiday catalog entry including per-light overrides into a JSON-safe dict."""
    if not holiday:
        return None
    raw_overrides = holiday.get("light_overrides")
    light_overrides = (
        {str(k): dict(v) for k, v in raw_overrides.items() if isinstance(v, dict)}
        if isinstance(raw_overrides, dict)
        else {}
    )
    raw_rgb = holiday.get("rgb_color", [255, 140, 0])
    rgb_color = (
        [int(raw_rgb[0]), int(raw_rgb[1]), int(raw_rgb[2])]
        if isinstance(raw_rgb, (list, tuple)) and len(raw_rgb) >= 3
        else [255, 140, 0]
    )
    return {
        "id": holiday.get("id"),
        "name": holiday.get("name"),
        "enabled": bool(holiday.get("enabled", True)),
        "start_date": holiday.get("start_date", ""),
        "end_date": holiday.get("end_date", ""),
        "icon": holiday.get("icon", "mdi:calendar-star"),
        "phrase": holiday.get("phrase", ""),
        "theme_color": holiday.get("theme_color", "#b45f06"),
        "light_mode": holiday.get("light_mode", "rgb"),
        "hue_scene": holiday.get("hue_scene", "") or "",
        "dynamic_scene": bool(holiday.get("dynamic_scene", True)),
        "ha_scene": holiday.get("ha_scene", "") or "",
        "wled_preset_entity": holiday.get("wled_preset_entity", "") or "",
        "wled_preset": holiday.get("wled_preset", "") or "",
        "wled_palette_entity": holiday.get("wled_palette_entity", "") or "",
        "wled_palette": holiday.get("wled_palette", "") or "",
        "wled_colors": list(holiday.get("wled_colors") or []),
        "effect": holiday.get("effect", "") or "",
        "fallback_effect": holiday.get("fallback_effect", "") or "",
        "effect_speed": holiday.get("effect_speed"),
        "effect_intensity": holiday.get("effect_intensity"),
        "rgb_color": rgb_color,
        "color_temp_kelvin": int(holiday.get("color_temp_kelvin", 2200)),
        "brightness_pct": int(holiday.get("brightness_pct", 100)),
        "decorations_on": bool(holiday.get("decorations_on", True)),
        "participating_lights": list(holiday.get("participating_lights") or []),
        "participating_decorations": list(holiday.get("participating_decorations") or []),
        "light_overrides": light_overrides,
        "override_count": sum(
            1
            for ov in light_overrides.values()
            if ov.get("light_mode", LIGHT_MODE_DEFAULT) != LIGHT_MODE_DEFAULT
        ),
    }


def _build_ha_hierarchy(hass: HomeAssistant) -> Dict[str, Any]:
    """Build Home Assistant floor/area/light hierarchy for fallback floor discovery."""
    try:
        floor_reg = fr.async_get(hass)
        area_reg = ar.async_get(hass)
        dev_reg = dr.async_get(hass)
        ent_reg = er.async_get(hass)

        lights_by_area: Dict[str, List[str]] = {}
        for entity in getattr(ent_reg, "entities", {}).values():
            if getattr(entity, "domain", None) != "light":
                continue
            if getattr(entity, "disabled_by", None) is not None or getattr(entity, "disabled", False):
                continue
            area_id = getattr(entity, "area_id", None)
            if not area_id and getattr(entity, "device_id", None) and dev_reg:
                dev = dev_reg.async_get(entity.device_id)
                if dev:
                    area_id = getattr(dev, "area_id", None)
            if area_id:
                lights_by_area.setdefault(area_id, []).append(entity.entity_id)

        for area_lights in lights_by_area.values():
            area_lights.sort()

        floors_map: Dict[str, Dict[str, Any]] = {}
        raw_floors = list(getattr(floor_reg, "floors", {}).values()) if floor_reg else []
        raw_floors.sort(
            key=lambda f: (
                getattr(f, "level") if getattr(f, "level", None) is not None else 0,
                str(getattr(f, "name", "") or "").lower(),
            )
        )
        for f in raw_floors:
            floor_id = getattr(f, "floor_id", None) or getattr(f, "id", None)
            if not floor_id:
                continue
            floors_map[floor_id] = {
                "floor_id": floor_id,
                "name": getattr(f, "name", floor_id),
                "icon": getattr(f, "icon", None),
                "level": getattr(f, "level", None),
                "areas": [],
            }

        unassigned_areas: List[Dict[str, Any]] = []
        raw_areas = list(getattr(area_reg, "areas", {}).values()) if area_reg else []
        raw_areas.sort(key=lambda a: str(getattr(a, "name", "") or "").lower())

        for a in raw_areas:
            area_id = getattr(a, "id", None) or getattr(a, "area_id", None)
            if not area_id:
                continue
            area_record = {
                "area_id": area_id,
                "name": getattr(a, "name", area_id),
                "lights": lights_by_area.get(area_id, []),
            }
            floor_id = getattr(a, "floor_id", None)
            if floor_id and floor_id in floors_map:
                floors_map[floor_id]["areas"].append(area_record)
            else:
                unassigned_areas.append(area_record)

        return {
            "floors": list(floors_map.values()),
            "unassigned_areas": unassigned_areas,
        }
    except Exception as err:
        _LOGGER.debug("PassableSmartLighting: Could not build HA hierarchy: %s", err)
        return {"floors": [], "unassigned_areas": []}


def build_engine_snapshot(hass: HomeAssistant) -> Dict[str, Any]:
    """Build complete JSON-serializable state snapshot for the frontend card."""
    data = hass.data.get(DOMAIN, {})
    engine: Optional[PassableLightingEngine] = data.get("engine")
    if not engine:
        return {
            "version": data.get("version") or "2.12.0",
            "summary": {},
            "rooms": [],
            "holiday_exterior": {},
            "presence_simulation": {},
            "ha_hierarchy": {"floors": [], "unassigned_areas": []},
        }

    store = engine.store
    learning_data = store.data
    room_datasets = store.get_room_datasets()
    controllers_by_entry: Dict[str, RoomController] = data.get("controllers", {})
    entry_id_by_room = {
        ctrl.room_id: entry_id for entry_id, ctrl in controllers_by_entry.items()
    }

    try:
        ent_reg = er.async_get(hass)
    except Exception:
        ent_reg = None

    sun_state = hass.states.get("sun.sun")
    elev = float(sun_state.attributes.get("elevation", 0)) if sun_state else 0.0
    azim = (
        float(sun_state.attributes.get("azimuth", 0))
        if sun_state and "azimuth" in sun_state.attributes
        else None
    )

    rooms_payload: List[Dict[str, Any]] = []
    for room_id, ctrl in sorted(
        engine.controllers.items(),
        key=lambda item: item[0].replace("_", " ").lower(),
    ):
        try:
            entry_data = ctrl.entry_data
            light_entity = entry_data.get(CONF_LIGHT_ENTITY)
            sec_lights = entry_data.get(CONF_SECONDARY_LIGHTS, DEFAULT_SECONDARY_LIGHTS) or []
            if isinstance(sec_lights, str):
                sec_lights = [sec_lights] if sec_lights else []
            else:
                sec_lights = [s for s in sec_lights if s]

            raw_leaves: List[str] = []
            if light_entity:
                raw_leaves.extend(get_light_members(hass, light_entity))
            for sec in sec_lights:
                raw_leaves.extend(get_light_members(hass, sec))
            leaf_lights = list(dict.fromkeys(raw_leaves))

            lux_sensor = entry_data.get(CONF_LUX_SENSOR)
            smoothed_lux = (
                engine.get_smoothed_lux_optional(room_id, lux_sensor)
                if lux_sensor
                else None
            )
            ambient_lux = round(smoothed_lux, 1) if smoothed_lux is not None else None

            seed_lux = float(entry_data.get(CONF_TARGET_LUX, DEFAULT_TARGET_LUX))
            user_prefs = learning_data.get("user_prefs", {}).get(room_id, [])
            blended_target_lux = round(
                calculate_learned_target_lux(seed_lux, user_prefs, elev, azim), 1
            )

            curves = learning_data.get("room_curves", {}).get(room_id, {})
            default_ratio = float(
                entry_data.get(CONF_DEFAULT_LUX_RATIO, DEFAULT_LUX_RATIO)
            )
            lux_yield = (
                round(get_expected_lux(curves, 50, default_ratio) / 50.0, 2)
                if curves
                else round(default_ratio, 2)
            )

            media_prefs = learning_data.get("media_prefs", {}).get(room_id, [])
            late_night_prefs = learning_data.get("late_night_prefs", {}).get(room_id, [])
            media_seed = int(entry_data.get("media_seed_pct", DEFAULT_MEDIA_SEED_PCT))
            late_night_seed = int(
                entry_data.get("late_night_pct", DEFAULT_LATE_NIGHT_PCT)
            )
            media_learn = bool(
                entry_data.get(CONF_MEDIA_LEARN_PREFS, DEFAULT_MEDIA_LEARN_PREFS)
            )
            late_night_learn = bool(
                entry_data.get(CONF_LATE_NIGHT_LEARN_PREFS, DEFAULT_LATE_NIGHT_LEARN_PREFS)
            )
            media_target_pct = (
                int(sum(media_prefs) / len(media_prefs))
                if media_learn and media_prefs
                else media_seed
            )
            late_night_target_pct = (
                int(sum(late_night_prefs) / len(late_night_prefs))
                if late_night_learn and late_night_prefs
                else late_night_seed
            )

            presence = entry_data.get(CONF_PRESENCE_ENTITIES, [])
            if isinstance(presence, str):
                presence = [presence] if presence else []
            is_occupied = engine.check_presence(presence)

            eff_timeout_min = engine.get_effective_presence_timeout_min(entry_data)
            vacancy_rem_sec = (
                round(ctrl.get_vacancy_remaining_sec(presence, eff_timeout_min * 60.0), 1)
                if ctrl.vacancy_cancel is not None
                else 0.0
            )

            scale_entities = entry_data.get(
                CONF_TIMEOUT_SCALE_ENTITIES, DEFAULT_TIMEOUT_SCALE_ENTITIES
            )
            if isinstance(scale_entities, str):
                scale_entities = [scale_entities] if scale_entities else []
            elif scale_entities is None:
                scale_entities = []

            def _as_list(val: Any) -> List[str]:
                if isinstance(val, str):
                    return [val] if val.strip() else []
                if isinstance(val, (list, tuple)):
                    return [str(v) for v in val if v]
                return []

            room_name = (
                str(entry_data.get(CONF_ROOM_NAME) or "").strip()
                or room_id.replace("_", " ").title()
            )
            media_entities = _as_list(entry_data.get(CONF_MEDIA_ENTITIES, []))
            freeze_entities = _as_list(entry_data.get(CONF_BYPASS_FREEZE_ENTITIES, []))
            off_entities = _as_list(entry_data.get(CONF_BYPASS_OFF_ENTITIES, []))
            notif_suppressions = _as_list(
                entry_data.get(CONF_NOTIFICATION_SUPPRESSION_ENTITIES, [])
            )
            raw_notif_color = entry_data.get(CONF_NOTIFICATION_COLOR, DEFAULT_NOTIFICATION_COLOR)
            if isinstance(raw_notif_color, (list, tuple)) and len(raw_notif_color) >= 3:
                notif_color = [int(raw_notif_color[0]), int(raw_notif_color[1]), int(raw_notif_color[2])]
            else:
                notif_color = list(DEFAULT_NOTIFICATION_COLOR)

            rooms_payload.append(
                {
                    "room_id": room_id,
                    "name": room_name,
                    "entry_id": entry_id_by_room.get(room_id),
                    "light_entity": light_entity,
                    "secondary_lights": sec_lights,
                    "leaf_lights": leaf_lights,
                    "lux_sensor": lux_sensor,
                    "ambient_lux": ambient_lux,
                    "live_brightness_pct": compute_room_effective_brightness_pct(hass, light_entity),
                    "seed_target_lux": int(round(seed_lux)),
                    "blended_target_lux": blended_target_lux,
                    "lux_yield": lux_yield,
                    "room_curves": dict(curves),
                    "curve_points_count": len(curves),
                    "user_prefs_count": len(user_prefs),
                    "active_mode": compute_room_active_mode(hass, engine, ctrl),
                    "is_enabled": ctrl.is_enabled,
                    "circadian_enabled": bool(
                        entry_data.get(CONF_CIRCADIAN_ENABLED, DEFAULT_CIRCADIAN_ENABLED)
                    ),
                    "min_color_temp": int(
                        entry_data.get(CONF_MIN_COLOR_TEMP, DEFAULT_MIN_COLOR_TEMP)
                    ),
                    "max_color_temp": int(
                        entry_data.get(CONF_MAX_COLOR_TEMP, DEFAULT_MAX_COLOR_TEMP)
                    ),
                    "is_occupied": is_occupied,
                    "override_active": engine.is_manual_override_active(room_id),
                    "override_remaining_sec": engine.get_override_remaining_sec(room_id),
                    "override_timeout_min": int(
                        entry_data.get(CONF_OVERRIDE_TIMEOUT_MIN, DEFAULT_OVERRIDE_TIMEOUT_MIN)
                    ),
                    "vacancy_remaining_sec": vacancy_rem_sec,
                    "freeze_bypass_active": ctrl.freeze_bypass_active,
                    "notification_enabled": ctrl.is_notification_enabled,
                    "notification_showing": ctrl.is_notification_showing,
                    "notification_pending": ctrl.is_notification_pending,
                    "notification_light_entity": ctrl.notification_light_entity,
                    "notification_trigger_entity": ctrl.notification_trigger_entity,
                    "media_target_pct": media_target_pct,
                    "late_night_target_pct": late_night_target_pct,
                    "base_presence_timeout_min": int(
                        entry_data.get(CONF_PRESENCE_TIMEOUT_MIN, DEFAULT_PRESENCE_TIMEOUT_MIN)
                    ),
                    "effective_presence_timeout_min": eff_timeout_min,
                    "timeout_scaling_active": engine.is_timeout_scaling_active(
                        scale_entities
                    ),
                    "available_datasets": room_datasets.get(room_id, []),
                    "config": {
                        CONF_ROOM_NAME: room_name,
                        CONF_LIGHT_ENTITY: light_entity,
                        CONF_SECONDARY_LIGHTS: sec_lights,
                        CONF_SUPPRESS_MAIN_WHEN_SECONDARY_ON: bool(
                            entry_data.get(
                                CONF_SUPPRESS_MAIN_WHEN_SECONDARY_ON,
                                DEFAULT_SUPPRESS_MAIN_WHEN_SECONDARY_ON,
                            )
                        ),
                        CONF_PRESENCE_ENTITIES: presence,
                        CONF_LUX_SENSOR: lux_sensor,
                        CONF_TARGET_LUX: int(round(seed_lux)),
                        CONF_DEFAULT_LUX_RATIO: float(default_ratio),
                        CONF_PRESENCE_TIMEOUT_MIN: int(
                            entry_data.get(CONF_PRESENCE_TIMEOUT_MIN, DEFAULT_PRESENCE_TIMEOUT_MIN)
                        ),
                        CONF_TIMEOUT_SCALE_ENTITIES: scale_entities,
                        CONF_TIMEOUT_SCALE_FACTOR: float(
                            entry_data.get(CONF_TIMEOUT_SCALE_FACTOR, DEFAULT_TIMEOUT_SCALE_FACTOR)
                        ),
                        CONF_MIN_OCCUPIED_PCT: int(
                            entry_data.get(CONF_MIN_OCCUPIED_PCT, DEFAULT_MIN_OCCUPIED_PCT)
                        ),
                        CONF_CIRCADIAN_ENABLED: bool(
                            entry_data.get(CONF_CIRCADIAN_ENABLED, DEFAULT_CIRCADIAN_ENABLED)
                        ),
                        CONF_MIN_COLOR_TEMP: int(
                            entry_data.get(CONF_MIN_COLOR_TEMP, DEFAULT_MIN_COLOR_TEMP)
                        ),
                        CONF_MAX_COLOR_TEMP: int(
                            entry_data.get(CONF_MAX_COLOR_TEMP, DEFAULT_MAX_COLOR_TEMP)
                        ),
                        CONF_LATE_NIGHT_ENABLED: bool(
                            entry_data.get(CONF_LATE_NIGHT_ENABLED, DEFAULT_LATE_NIGHT_ENABLED)
                        ),
                        CONF_LATE_NIGHT_PCT: late_night_seed,
                        CONF_LATE_NIGHT_LEARN_PREFS: late_night_learn,
                        CONF_LATE_NIGHT_CONDITION_TYPE: normalize_late_night_mode(entry_data),
                        CONF_LATE_NIGHT_START_TIME: str(
                            entry_data.get(CONF_LATE_NIGHT_START_TIME, DEFAULT_LATE_NIGHT_START_TIME)
                            or DEFAULT_LATE_NIGHT_START_TIME
                        ),
                        CONF_LATE_NIGHT_STOP_TIME: str(
                            entry_data.get(CONF_LATE_NIGHT_STOP_TIME, DEFAULT_LATE_NIGHT_STOP_TIME)
                            or DEFAULT_LATE_NIGHT_STOP_TIME
                        ),
                        CONF_LATE_NIGHT_START_ENTITY: entry_data.get(CONF_LATE_NIGHT_START_ENTITY) or "",
                        CONF_LATE_NIGHT_STOP_ENTITY: entry_data.get(CONF_LATE_NIGHT_STOP_ENTITY) or "",
                        CONF_LATE_NIGHT_ENTITY: entry_data.get(CONF_LATE_NIGHT_ENTITY) or "",
                        CONF_LATE_NIGHT_ENTITY_STATES: str(
                            entry_data.get(
                                CONF_LATE_NIGHT_ENTITY_STATES, DEFAULT_LATE_NIGHT_ENTITY_STATES
                            )
                            or ""
                        ),
                        CONF_MEDIA_ENTITIES: media_entities,
                        CONF_MEDIA_SEED_PCT: media_seed,
                        CONF_MEDIA_RESPECT_AMBIENT_LUX: bool(
                            entry_data.get(
                                CONF_MEDIA_RESPECT_AMBIENT_LUX, DEFAULT_MEDIA_RESPECT_AMBIENT_LUX
                            )
                        ),
                        CONF_MEDIA_LEARN_PREFS: media_learn,
                        CONF_OVERRIDE_TIMEOUT_MIN: int(
                            entry_data.get(CONF_OVERRIDE_TIMEOUT_MIN, DEFAULT_OVERRIDE_TIMEOUT_MIN)
                        ),
                        CONF_IGNORE_MAX_BRIGHTNESS_OVERRIDE: bool(
                            entry_data.get(
                                CONF_IGNORE_MAX_BRIGHTNESS_OVERRIDE,
                                DEFAULT_IGNORE_MAX_BRIGHTNESS_OVERRIDE,
                            )
                        ),
                        CONF_CREATE_OVERRIDE_SWITCH: bool(
                            entry_data.get(CONF_CREATE_OVERRIDE_SWITCH, False)
                        ),
                        CONF_MANUAL_OVERRIDE_ENTITY: entry_data.get(CONF_MANUAL_OVERRIDE_ENTITY) or "",
                        CONF_CREATE_FREEZE_SWITCH: bool(
                            entry_data.get(CONF_CREATE_FREEZE_SWITCH, False)
                        ),
                        CONF_BYPASS_FREEZE_ENTITIES: freeze_entities,
                        CONF_BYPASS_OFF_ENTITIES: off_entities,
                        CONF_SETTLING_COOLDOWN_SEC: float(
                            entry_data.get(CONF_SETTLING_COOLDOWN_SEC, DEFAULT_SETTLING_COOLDOWN_SEC)
                        ),
                        CONF_POWER_GRID_ENTITY: entry_data.get(CONF_POWER_GRID_ENTITY) or "",
                        CONF_NOTIFICATION_LIGHT_ENABLED: bool(
                            entry_data.get(
                                CONF_NOTIFICATION_LIGHT_ENABLED, DEFAULT_NOTIFICATION_LIGHT_ENABLED
                            )
                        ),
                        CONF_NOTIFICATION_TRIGGER_ENTITY: entry_data.get(
                            CONF_NOTIFICATION_TRIGGER_ENTITY
                        )
                        or "",
                        CONF_NOTIFICATION_LIGHT_ENTITY: entry_data.get(
                            CONF_NOTIFICATION_LIGHT_ENTITY
                        )
                        or "",
                        CONF_NOTIFICATION_COLOR: notif_color,
                        CONF_NOTIFICATION_BRIGHTNESS_PCT: int(
                            entry_data.get(
                                CONF_NOTIFICATION_BRIGHTNESS_PCT,
                                DEFAULT_NOTIFICATION_BRIGHTNESS_PCT,
                            )
                        ),
                        CONF_NOTIFICATION_PRESENCE_GATED: bool(
                            entry_data.get(
                                CONF_NOTIFICATION_PRESENCE_GATED,
                                DEFAULT_NOTIFICATION_PRESENCE_GATED,
                            )
                        ),
                        CONF_NOTIFICATION_SUPPRESSION_ENTITIES: notif_suppressions,
                    },
                    "entities": {
                        "auto_switch": _resolve_entity_id(
                            ent_reg, "switch", f"{DOMAIN}_{room_id}_automation_switch"
                        ),
                        "circadian_switch": _resolve_entity_id(
                            ent_reg, "switch", f"{DOMAIN}_{room_id}_circadian_switch"
                        ),
                        "target_lux_number": _resolve_entity_id(
                            ent_reg, "number", f"{DOMAIN}_{room_id}_target_lux_number"
                        ),
                        "override_switch": _resolve_entity_id(
                            ent_reg, "switch", f"{DOMAIN}_{room_id}_manual_override_switch"
                        ),
                        "freeze_switch": _resolve_entity_id(
                            ent_reg, "switch", f"{DOMAIN}_{room_id}_freeze_switch"
                        ),
                        "active_mode_sensor": _resolve_entity_id(
                            ent_reg, "sensor", f"{DOMAIN}_{room_id}_active_mode"
                        ),
                        "brightness_sensor": _resolve_entity_id(
                            ent_reg, "sensor", f"{DOMAIN}_{room_id}_brightness"
                        ),
                    },
                }
            )
        except Exception as err:
            _LOGGER.debug("PassableSmartLighting: Skipping room '%s' in snapshot: %s", room_id, err)

    holiday_payload: Dict[str, Any] = {
        "holiday_enabled": False,
        "holiday_active_now": False,
        "decorations_enabled": False,
        "exterior_enabled": False,
        "exterior_active": False,
        "baseline_active": False,
        "active_holiday": None,
        "participating_lights": [],
        "participating_decorations": [],
        "exterior_lights": [],
        "active_lights": [],
        "active_decorations": [],
        "default_lights": [],
        "light_capabilities": {},
        "options": {},
        "wled_holiday_themes": WLED_HOLIDAY_THEMES,
        "catalog": [],
    }
    holiday_coord = engine.holiday_lighting
    if holiday_coord:
        try:
            curr_holiday = holiday_coord.active_holiday
            catalog = [
                _serialize_holiday(h)
                for h in holiday_coord.store.holidays.values()
                if isinstance(h, dict)
            ]
            catalog.sort(key=lambda h: (h.get("start_date") or "99-99", h.get("name") or ""))
            holiday_payload = {
                "holiday_enabled": holiday_coord.enabled,
                "holiday_active_now": holiday_coord.is_holiday_active_now,
                "decorations_enabled": holiday_coord.decorations_enabled,
                "exterior_enabled": holiday_coord.exterior_enabled,
                "exterior_active": holiday_coord.is_exterior_active,
                "baseline_active": holiday_coord.is_baseline_active,
                "wled_auto_heal_enabled": holiday_coord.wled_auto_heal_enabled,
                "wled_auto_heal_count": holiday_coord.wled_auto_heal_count,
                "wled_last_healed": holiday_coord.wled_last_healed,
                "active_holiday": _serialize_holiday(curr_holiday),
                "participating_lights": holiday_coord.resolve_participating_lights(curr_holiday),
                "participating_decorations": holiday_coord.resolve_participating_decorations(curr_holiday),
                "exterior_lights": holiday_coord.resolve_exterior_lights(),
                "active_lights": holiday_coord.active_lights,
                "active_decorations": holiday_coord.active_decorations,
                "default_lights": holiday_coord.resolve_participating_lights(None),
                "light_capabilities": build_light_capabilities_map(hass),
                "options": dict(holiday_coord.store.options),
                "wled_holiday_themes": WLED_HOLIDAY_THEMES,
                "catalog": catalog,
            }
        except Exception as err:
            _LOGGER.debug("PassableSmartLighting: Could not serialize holiday state: %s", err)

    sim_payload: Dict[str, Any] = {
        "enabled": False,
        "is_on": False,
        "status": "idle",
        "mode": "hybrid",
        "label": "",
        "lookback_days": 7,
        "jitter_minutes": 15,
        "arrival_grace_minutes": 5,
        "next_event": None,
        "configured_lights": [],
        "active_simulated_lights": [],
    }
    sim_coord = engine.presence_simulation
    if sim_coord:
        try:
            sim_payload = {
                "enabled": sim_coord.enabled,
                "is_on": sim_coord.is_on,
                "status": sim_coord.status,
                "mode": sim_coord.mode,
                "label": sim_coord.label,
                "lookback_days": sim_coord.lookback_days,
                "jitter_minutes": sim_coord.jitter_min,
                "arrival_grace_minutes": sim_coord.arrival_grace_min,
                "next_event": sim_coord.next_event,
                "configured_lights": sim_coord.configured_target_entities,
                "active_simulated_lights": sim_coord.active_simulated_lights,
            }
        except Exception as err:
            _LOGGER.debug("PassableSmartLighting: Could not serialize simulation state: %s", err)

    outage_payload: Dict[str, Any] = {}
    outage_coord = engine.grid_outage
    if outage_coord:
        try:
            outage_payload = outage_coord.get_snapshot()
        except Exception as err:
            _LOGGER.debug("PassableSmartLighting: Could not serialize grid outage state: %s", err)

    try:
        summary_payload = compute_engine_summary(hass, engine)
    except Exception as err:
        _LOGGER.debug("PassableSmartLighting: Could not compute engine summary: %s", err)
        summary_payload = {}

    return {
        "version": data.get("version") or "2.12.0",
        "summary": summary_payload,
        "rooms": rooms_payload,
        "holiday_exterior": holiday_payload,
        "presence_simulation": sim_payload,
        "grid_outage": outage_payload,
        "ha_hierarchy": _build_ha_hierarchy(hass),
    }


@callback
def async_register_websocket_commands(hass: HomeAssistant) -> None:
    """Register WebSocket commands for frontend card interaction."""
    domain_data = hass.data.setdefault(DOMAIN, {})
    if domain_data.get("websocket_registered"):
        return

    websocket_api.async_register_command(hass, ws_get_data)
    websocket_api.async_register_command(hass, ws_get_stats)
    websocket_api.async_register_command(hass, ws_subscribe)
    websocket_api.async_register_command(hass, ws_clear_override)
    websocket_api.async_register_command(hass, ws_clear_notification)
    websocket_api.async_register_command(hass, ws_set_room_auto)
    websocket_api.async_register_command(hass, ws_set_room_circadian)
    websocket_api.async_register_command(hass, ws_set_target_lux)
    websocket_api.async_register_command(hass, ws_update_room_config)
    websocket_api.async_register_command(hass, ws_calibrate_room)
    websocket_api.async_register_command(hass, ws_reset_learning_data)
    websocket_api.async_register_command(hass, ws_preview_holiday)
    websocket_api.async_register_command(hass, ws_apply_holiday)
    websocket_api.async_register_command(hass, ws_save_holiday)
    websocket_api.async_register_command(hass, ws_delete_holiday)
    websocket_api.async_register_command(hass, ws_update_holiday_options)
    websocket_api.async_register_command(hass, ws_apply_wled_theme)
    websocket_api.async_register_command(hass, ws_update_outage_settings)
    domain_data["websocket_registered"] = True


@websocket_api.websocket_command(
    {
        vol.Required("type"): f"{DOMAIN}/get_data",
    }
)
@websocket_api.async_response
async def ws_get_data(
    hass: HomeAssistant,
    connection: websocket_api.ActiveConnection,
    msg: Dict[str, Any],
) -> None:
    """Return full smart light engine snapshot."""
    engine: Optional[PassableLightingEngine] = hass.data.get(DOMAIN, {}).get("engine")
    if not engine:
        connection.send_error(
            msg["id"], "not_found", "Passable Smart Light Engine is not loaded."
        )
        return
    connection.send_result(msg["id"], build_engine_snapshot(hass))


@websocket_api.websocket_command(
    {
        vol.Required("type"): f"{DOMAIN}/subscribe",
    }
)
@callback
def ws_subscribe(
    hass: HomeAssistant,
    connection: websocket_api.ActiveConnection,
    msg: Dict[str, Any],
) -> None:
    """Subscribe to real-time debounced engine state snapshots."""
    data = hass.data.get(DOMAIN, {})
    engine: Optional[PassableLightingEngine] = data.get("engine")
    if not engine:
        connection.send_error(
            msg["id"], "not_found", "Passable Smart Light Engine is not loaded."
        )
        return

    pending_handle: Optional[asyncio.TimerHandle] = None
    unsubs: List[Callable[[], None]] = []

    @callback
    def _push_now() -> None:
        nonlocal pending_handle
        pending_handle = None
        try:
            connection.send_message(
                websocket_api.event_message(msg["id"], build_engine_snapshot(hass))
            )
        except Exception as err:
            _LOGGER.debug("PassableSmartLighting: WS snapshot push failed: %s", err)

    @callback
    def _schedule_push() -> None:
        nonlocal pending_handle
        if pending_handle is not None:
            return
        pending_handle = hass.loop.call_later(0.15, _push_now)

    unsubs.append(engine.register_summary_listener(_schedule_push))
    unsubs.append(engine.store.register_update_listener(_schedule_push))
    holiday_coord = engine.holiday_lighting
    if holiday_coord and getattr(holiday_coord, "store", None):
        unsubs.append(holiday_coord.store.register_update_listener(_schedule_push))

    @callback
    def _cleanup() -> None:
        nonlocal pending_handle
        if pending_handle is not None:
            pending_handle.cancel()
            pending_handle = None
        for unsub in unsubs:
            try:
                unsub()
            except Exception:
                pass
        unsubs.clear()

    connection.subscriptions[msg["id"]] = _cleanup
    connection.send_result(msg["id"])
    connection.send_message(
        websocket_api.event_message(msg["id"], build_engine_snapshot(hass))
    )


@websocket_api.websocket_command(
    {
        vol.Required("type"): f"{DOMAIN}/clear_override",
        vol.Optional("room_id"): vol.Any(str, None),
    }
)
@websocket_api.async_response
async def ws_clear_override(
    hass: HomeAssistant,
    connection: websocket_api.ActiveConnection,
    msg: Dict[str, Any],
) -> None:
    """Clear manual override for one room or all rooms."""
    engine: Optional[PassableLightingEngine] = hass.data.get(DOMAIN, {}).get("engine")
    if not engine:
        connection.send_error(
            msg["id"], "not_found", "Passable Smart Light Engine is not loaded."
        )
        return

    cleared = await engine.async_clear_manual_override(msg.get("room_id"))
    connection.send_result(msg["id"], {"success": True, "cleared": cleared})


@websocket_api.websocket_command(
    {
        vol.Required("type"): f"{DOMAIN}/clear_notification",
        vol.Optional("room_id"): vol.Any(str, None),
    }
)
@websocket_api.async_response
async def ws_clear_notification(
    hass: HomeAssistant,
    connection: websocket_api.ActiveConnection,
    msg: Dict[str, Any],
) -> None:
    """Clear active or pending visual notification for one room or all rooms."""
    engine: Optional[PassableLightingEngine] = hass.data.get(DOMAIN, {}).get("engine")
    if not engine:
        connection.send_error(
            msg["id"], "not_found", "Passable Smart Light Engine is not loaded."
        )
        return

    cleared = await engine.async_clear_notification(msg.get("room_id"))
    connection.send_result(msg["id"], {"success": True, "cleared": cleared})


@websocket_api.websocket_command(
    {
        vol.Required("type"): f"{DOMAIN}/set_room_auto",
        vol.Optional("room_id"): vol.Any(str, None),
        vol.Required("enabled"): bool,
    }
)
@websocket_api.async_response
async def ws_set_room_auto(
    hass: HomeAssistant,
    connection: websocket_api.ActiveConnection,
    msg: Dict[str, Any],
) -> None:
    """Enable or disable room automation for one room or all rooms."""
    engine: Optional[PassableLightingEngine] = hass.data.get(DOMAIN, {}).get("engine")
    if not engine:
        connection.send_error(
            msg["id"], "not_found", "Passable Smart Light Engine is not loaded."
        )
        return

    room_id = msg.get("room_id")
    enabled = msg["enabled"]
    if room_id and room_id not in ("all", "*", ""):
        ctrl = engine.controllers.get(room_id)
        if not ctrl:
            connection.send_error(
                msg["id"], "not_found", f"Room '{room_id}' was not found."
            )
            return
        targets = [ctrl]
    else:
        targets = list(engine.controllers.values())

    updated: List[str] = []
    for ctrl in targets:
        ctrl.set_enabled(enabled)
        updated.append(ctrl.room_id)

    connection.send_result(
        msg["id"], {"success": True, "updated": updated, "enabled": enabled}
    )


@websocket_api.websocket_command(
    {
        vol.Required("type"): f"{DOMAIN}/set_room_circadian",
        vol.Required("room_id"): str,
        vol.Required("enabled"): bool,
    }
)
@websocket_api.async_response
async def ws_set_room_circadian(
    hass: HomeAssistant,
    connection: websocket_api.ActiveConnection,
    msg: Dict[str, Any],
) -> None:
    """Toggle circadian rhythm setting on a room's config entry."""
    data = hass.data.get(DOMAIN, {})
    engine: Optional[PassableLightingEngine] = data.get("engine")
    if not engine:
        connection.send_error(
            msg["id"], "not_found", "Passable Smart Light Engine is not loaded."
        )
        return

    room_id = msg["room_id"]
    enabled = msg["enabled"]
    entry_id, ctrl = _find_controller_and_entry(hass, room_id)
    if not ctrl:
        connection.send_error(
            msg["id"], "not_found", f"Room '{room_id}' was not found."
        )
        return

    new_data = {**ctrl.entry_data, CONF_CIRCADIAN_ENABLED: enabled}
    ctrl.entry_data = new_data
    if entry_id:
        entry = hass.config_entries.async_get_entry(entry_id)
        if entry:
            data.setdefault("skip_reload_entries", set()).add(entry.entry_id)
            hass.config_entries.async_update_entry(entry, data=new_data)

    ctrl.notify_entities()
    if enabled:
        hass.async_create_task(engine.async_evaluate_dynamic_circadian(room_id))

    connection.send_result(
        msg["id"], {"success": True, "room_id": room_id, "enabled": enabled}
    )


@websocket_api.websocket_command(
    {
        vol.Required("type"): f"{DOMAIN}/set_target_lux",
        vol.Required("room_id"): str,
        vol.Required("target_lux"): vol.All(
            vol.Coerce(int), vol.Range(min=0, max=1000)
        ),
    }
)
@websocket_api.async_response
async def ws_set_target_lux(
    hass: HomeAssistant,
    connection: websocket_api.ActiveConnection,
    msg: Dict[str, Any],
) -> None:
    """Update baseline target lux on a room's config entry and re-evaluate."""
    data = hass.data.get(DOMAIN, {})
    engine: Optional[PassableLightingEngine] = data.get("engine")
    if not engine:
        connection.send_error(
            msg["id"], "not_found", "Passable Smart Light Engine is not loaded."
        )
        return

    room_id = msg["room_id"]
    target_lux = msg["target_lux"]
    entry_id, ctrl = _find_controller_and_entry(hass, room_id)
    if not ctrl:
        connection.send_error(
            msg["id"], "not_found", f"Room '{room_id}' was not found."
        )
        return

    new_data = {**ctrl.entry_data, CONF_TARGET_LUX: target_lux}
    ctrl.entry_data = new_data
    if entry_id:
        entry = hass.config_entries.async_get_entry(entry_id)
        if entry:
            data.setdefault("skip_reload_entries", set()).add(entry.entry_id)
            hass.config_entries.async_update_entry(entry, data=new_data)

    ctrl.notify_entities()
    await ctrl.async_evaluate("target_lux_adjusted")
    connection.send_result(
        msg["id"], {"success": True, "room_id": room_id, "target_lux": target_lux}
    )


@websocket_api.websocket_command(
    {
        vol.Required("type"): f"{DOMAIN}/update_room_config",
        vol.Required("room_id"): str,
        vol.Required("config"): dict,
    }
)
@websocket_api.async_response
async def ws_update_room_config(
    hass: HomeAssistant,
    connection: websocket_api.ActiveConnection,
    msg: Dict[str, Any],
) -> None:
    """Validate, persist, and hot-apply updated room settings from the card editor."""
    data = hass.data.get(DOMAIN, {})
    engine: Optional[PassableLightingEngine] = data.get("engine")
    if not engine:
        connection.send_error(
            msg["id"], "not_found", "Passable Smart Light Engine is not loaded."
        )
        return

    room_id = msg["room_id"]
    entry_id, ctrl = _find_controller_and_entry(hass, room_id)
    if not ctrl:
        connection.send_error(
            msg["id"], "not_found", f"Room '{room_id}' was not found."
        )
        return

    raw_cfg = msg.get("config") or {}
    old_data = dict(ctrl.entry_data)
    updates: Dict[str, Any] = {}

    def _opt_entity(val: Any) -> Optional[str]:
        if val is None:
            return None
        s = str(val).strip()
        return s if s else None

    def _opt_list(val: Any) -> List[str]:
        if isinstance(val, str):
            return [val.strip()] if val.strip() else []
        if isinstance(val, (list, tuple)):
            return [str(v).strip() for v in val if v and str(v).strip()]
        return []

    if CONF_ROOM_NAME in raw_cfg:
        rn = str(raw_cfg[CONF_ROOM_NAME] or "").strip()
        if rn:
            updates[CONF_ROOM_NAME] = rn
    if CONF_LIGHT_ENTITY in raw_cfg and raw_cfg[CONF_LIGHT_ENTITY]:
        updates[CONF_LIGHT_ENTITY] = str(raw_cfg[CONF_LIGHT_ENTITY]).strip()
    if CONF_SECONDARY_LIGHTS in raw_cfg:
        updates[CONF_SECONDARY_LIGHTS] = _opt_list(raw_cfg[CONF_SECONDARY_LIGHTS])
    if CONF_SUPPRESS_MAIN_WHEN_SECONDARY_ON in raw_cfg:
        updates[CONF_SUPPRESS_MAIN_WHEN_SECONDARY_ON] = bool(
            raw_cfg[CONF_SUPPRESS_MAIN_WHEN_SECONDARY_ON]
        )
    if CONF_PRESENCE_ENTITIES in raw_cfg:
        pres = _opt_list(raw_cfg[CONF_PRESENCE_ENTITIES])
        if not pres:
            connection.send_error(
                msg["id"], "invalid_config", "Select at least one presence/motion sensor."
            )
            return
        updates[CONF_PRESENCE_ENTITIES] = pres
    if CONF_LUX_SENSOR in raw_cfg and raw_cfg[CONF_LUX_SENSOR]:
        updates[CONF_LUX_SENSOR] = str(raw_cfg[CONF_LUX_SENSOR]).strip()
    if CONF_TARGET_LUX in raw_cfg:
        updates[CONF_TARGET_LUX] = max(0, min(1000, int(round(float(raw_cfg[CONF_TARGET_LUX])))))
    if CONF_DEFAULT_LUX_RATIO in raw_cfg:
        updates[CONF_DEFAULT_LUX_RATIO] = max(
            0.01, min(20.0, float(raw_cfg[CONF_DEFAULT_LUX_RATIO]))
        )
    if CONF_PRESENCE_TIMEOUT_MIN in raw_cfg:
        updates[CONF_PRESENCE_TIMEOUT_MIN] = max(
            1, min(120, int(round(float(raw_cfg[CONF_PRESENCE_TIMEOUT_MIN]))))
        )
    if CONF_TIMEOUT_SCALE_ENTITIES in raw_cfg:
        updates[CONF_TIMEOUT_SCALE_ENTITIES] = _opt_list(raw_cfg[CONF_TIMEOUT_SCALE_ENTITIES])
    if CONF_TIMEOUT_SCALE_FACTOR in raw_cfg:
        updates[CONF_TIMEOUT_SCALE_FACTOR] = max(
            1.0, min(10.0, float(raw_cfg[CONF_TIMEOUT_SCALE_FACTOR]))
        )
    if CONF_MIN_OCCUPIED_PCT in raw_cfg:
        updates[CONF_MIN_OCCUPIED_PCT] = max(
            0, min(100, int(round(float(raw_cfg[CONF_MIN_OCCUPIED_PCT]))))
        )

    if CONF_CIRCADIAN_ENABLED in raw_cfg:
        updates[CONF_CIRCADIAN_ENABLED] = bool(raw_cfg[CONF_CIRCADIAN_ENABLED])
    if CONF_MIN_COLOR_TEMP in raw_cfg:
        updates[CONF_MIN_COLOR_TEMP] = max(1500, min(6500, int(round(float(raw_cfg[CONF_MIN_COLOR_TEMP])))))
    if CONF_MAX_COLOR_TEMP in raw_cfg:
        updates[CONF_MAX_COLOR_TEMP] = max(1500, min(6500, int(round(float(raw_cfg[CONF_MAX_COLOR_TEMP])))))

    min_ct = updates.get(CONF_MIN_COLOR_TEMP, old_data.get(CONF_MIN_COLOR_TEMP, DEFAULT_MIN_COLOR_TEMP))
    max_ct = updates.get(CONF_MAX_COLOR_TEMP, old_data.get(CONF_MAX_COLOR_TEMP, DEFAULT_MAX_COLOR_TEMP))
    if int(min_ct) > int(max_ct):
        updates[CONF_MIN_COLOR_TEMP] = int(max_ct)
        updates[CONF_MAX_COLOR_TEMP] = int(min_ct)

    if CONF_LATE_NIGHT_ENABLED in raw_cfg:
        updates[CONF_LATE_NIGHT_ENABLED] = bool(raw_cfg[CONF_LATE_NIGHT_ENABLED])
    if CONF_LATE_NIGHT_PCT in raw_cfg:
        updates[CONF_LATE_NIGHT_PCT] = max(0, min(100, int(round(float(raw_cfg[CONF_LATE_NIGHT_PCT])))))
    if CONF_LATE_NIGHT_LEARN_PREFS in raw_cfg:
        updates[CONF_LATE_NIGHT_LEARN_PREFS] = bool(raw_cfg[CONF_LATE_NIGHT_LEARN_PREFS])
    if CONF_LATE_NIGHT_CONDITION_TYPE in raw_cfg:
        updates[CONF_LATE_NIGHT_CONDITION_TYPE] = normalize_late_night_mode(
            {CONF_LATE_NIGHT_CONDITION_TYPE: raw_cfg[CONF_LATE_NIGHT_CONDITION_TYPE]}
        )
    if CONF_LATE_NIGHT_START_TIME in raw_cfg:
        updates[CONF_LATE_NIGHT_START_TIME] = str(raw_cfg[CONF_LATE_NIGHT_START_TIME] or "").strip()
    if CONF_LATE_NIGHT_STOP_TIME in raw_cfg:
        updates[CONF_LATE_NIGHT_STOP_TIME] = str(raw_cfg[CONF_LATE_NIGHT_STOP_TIME] or "").strip()
    if CONF_LATE_NIGHT_START_ENTITY in raw_cfg:
        updates[CONF_LATE_NIGHT_START_ENTITY] = _opt_entity(raw_cfg[CONF_LATE_NIGHT_START_ENTITY])
    if CONF_LATE_NIGHT_STOP_ENTITY in raw_cfg:
        updates[CONF_LATE_NIGHT_STOP_ENTITY] = _opt_entity(raw_cfg[CONF_LATE_NIGHT_STOP_ENTITY])
    if CONF_LATE_NIGHT_ENTITY in raw_cfg:
        updates[CONF_LATE_NIGHT_ENTITY] = _opt_entity(raw_cfg[CONF_LATE_NIGHT_ENTITY])
    if CONF_LATE_NIGHT_ENTITY_STATES in raw_cfg:
        updates[CONF_LATE_NIGHT_ENTITY_STATES] = str(
            raw_cfg[CONF_LATE_NIGHT_ENTITY_STATES] or ""
        ).strip()

    if CONF_MEDIA_ENTITIES in raw_cfg:
        updates[CONF_MEDIA_ENTITIES] = _opt_list(raw_cfg[CONF_MEDIA_ENTITIES])
    if CONF_MEDIA_SEED_PCT in raw_cfg:
        updates[CONF_MEDIA_SEED_PCT] = max(0, min(100, int(round(float(raw_cfg[CONF_MEDIA_SEED_PCT])))))
    if CONF_MEDIA_RESPECT_AMBIENT_LUX in raw_cfg:
        updates[CONF_MEDIA_RESPECT_AMBIENT_LUX] = bool(raw_cfg[CONF_MEDIA_RESPECT_AMBIENT_LUX])
    if CONF_MEDIA_LEARN_PREFS in raw_cfg:
        updates[CONF_MEDIA_LEARN_PREFS] = bool(raw_cfg[CONF_MEDIA_LEARN_PREFS])

    if CONF_OVERRIDE_TIMEOUT_MIN in raw_cfg:
        updates[CONF_OVERRIDE_TIMEOUT_MIN] = max(
            5, min(240, int(round(float(raw_cfg[CONF_OVERRIDE_TIMEOUT_MIN]))))
        )
    if CONF_IGNORE_MAX_BRIGHTNESS_OVERRIDE in raw_cfg:
        updates[CONF_IGNORE_MAX_BRIGHTNESS_OVERRIDE] = bool(
            raw_cfg[CONF_IGNORE_MAX_BRIGHTNESS_OVERRIDE]
        )
    if CONF_CREATE_OVERRIDE_SWITCH in raw_cfg:
        updates[CONF_CREATE_OVERRIDE_SWITCH] = bool(raw_cfg[CONF_CREATE_OVERRIDE_SWITCH])
    if CONF_MANUAL_OVERRIDE_ENTITY in raw_cfg:
        updates[CONF_MANUAL_OVERRIDE_ENTITY] = _opt_entity(raw_cfg[CONF_MANUAL_OVERRIDE_ENTITY])
    if CONF_CREATE_FREEZE_SWITCH in raw_cfg:
        updates[CONF_CREATE_FREEZE_SWITCH] = bool(raw_cfg[CONF_CREATE_FREEZE_SWITCH])
    if CONF_BYPASS_FREEZE_ENTITIES in raw_cfg:
        updates[CONF_BYPASS_FREEZE_ENTITIES] = _opt_list(raw_cfg[CONF_BYPASS_FREEZE_ENTITIES])
    if CONF_BYPASS_OFF_ENTITIES in raw_cfg:
        updates[CONF_BYPASS_OFF_ENTITIES] = _opt_list(raw_cfg[CONF_BYPASS_OFF_ENTITIES])
    if CONF_SETTLING_COOLDOWN_SEC in raw_cfg:
        updates[CONF_SETTLING_COOLDOWN_SEC] = max(
            5.0, min(180.0, float(raw_cfg[CONF_SETTLING_COOLDOWN_SEC]))
        )
    if CONF_POWER_GRID_ENTITY in raw_cfg:
        updates[CONF_POWER_GRID_ENTITY] = _opt_entity(raw_cfg[CONF_POWER_GRID_ENTITY])

    if CONF_NOTIFICATION_LIGHT_ENABLED in raw_cfg:
        updates[CONF_NOTIFICATION_LIGHT_ENABLED] = bool(raw_cfg[CONF_NOTIFICATION_LIGHT_ENABLED])
    if CONF_NOTIFICATION_TRIGGER_ENTITY in raw_cfg:
        updates[CONF_NOTIFICATION_TRIGGER_ENTITY] = _opt_entity(
            raw_cfg[CONF_NOTIFICATION_TRIGGER_ENTITY]
        )
    if CONF_NOTIFICATION_LIGHT_ENTITY in raw_cfg:
        updates[CONF_NOTIFICATION_LIGHT_ENTITY] = _opt_entity(
            raw_cfg[CONF_NOTIFICATION_LIGHT_ENTITY]
        )
    if CONF_NOTIFICATION_COLOR in raw_cfg:
        col = raw_cfg[CONF_NOTIFICATION_COLOR]
        if isinstance(col, (list, tuple)) and len(col) >= 3:
            updates[CONF_NOTIFICATION_COLOR] = [
                max(0, min(255, int(col[0]))),
                max(0, min(255, int(col[1]))),
                max(0, min(255, int(col[2]))),
            ]
    if CONF_NOTIFICATION_BRIGHTNESS_PCT in raw_cfg:
        updates[CONF_NOTIFICATION_BRIGHTNESS_PCT] = max(
            1, min(100, int(round(float(raw_cfg[CONF_NOTIFICATION_BRIGHTNESS_PCT]))))
        )
    if CONF_NOTIFICATION_PRESENCE_GATED in raw_cfg:
        updates[CONF_NOTIFICATION_PRESENCE_GATED] = bool(raw_cfg[CONF_NOTIFICATION_PRESENCE_GATED])
    if CONF_NOTIFICATION_SUPPRESSION_ENTITIES in raw_cfg:
        updates[CONF_NOTIFICATION_SUPPRESSION_ENTITIES] = _opt_list(
            raw_cfg[CONF_NOTIFICATION_SUPPRESSION_ENTITIES]
        )

    new_data = {**old_data, **updates}

    # Conditional validation matching ConfigFlow / OptionsFlow rules
    if bool(new_data.get(CONF_LATE_NIGHT_ENABLED, False)):
        ln_mode = normalize_late_night_mode(new_data)
        new_data[CONF_LATE_NIGHT_CONDITION_TYPE] = ln_mode
        if ln_mode == LATE_NIGHT_MODE_ENTITY_STATE and not new_data.get(CONF_LATE_NIGHT_ENTITY):
            connection.send_error(
                msg["id"],
                "invalid_config",
                "Late Night Mode (Entity State) requires a Trigger Entity / Group.",
            )
            return
        if ln_mode == LATE_NIGHT_MODE_DATETIME_HELPER and (
            not new_data.get(CONF_LATE_NIGHT_START_ENTITY)
            or not new_data.get(CONF_LATE_NIGHT_STOP_ENTITY)
        ):
            connection.send_error(
                msg["id"],
                "invalid_config",
                "Late Night Mode (Time Helpers) requires both Start and Stop input_datetime entities.",
            )
            return
        if ln_mode == LATE_NIGHT_MODE_FIXED_TIME and (
            not new_data.get(CONF_LATE_NIGHT_START_TIME)
            or not new_data.get(CONF_LATE_NIGHT_STOP_TIME)
        ):
            connection.send_error(
                msg["id"],
                "invalid_config",
                "Late Night Mode (Fixed Schedule) requires both Start and Stop times.",
            )
            return

    if bool(new_data.get(CONF_NOTIFICATION_LIGHT_ENABLED, False)):
        if not new_data.get(CONF_NOTIFICATION_TRIGGER_ENTITY) or not new_data.get(
            CONF_NOTIFICATION_LIGHT_ENTITY
        ):
            connection.send_error(
                msg["id"],
                "invalid_config",
                "Visual Notification Light requires both a Trigger Entity and a Target Notification Bulb.",
            )
            return

    switch_flags_changed = (
        bool(new_data.get(CONF_CREATE_OVERRIDE_SWITCH))
        != bool(old_data.get(CONF_CREATE_OVERRIDE_SWITCH))
        or bool(new_data.get(CONF_CREATE_FREEZE_SWITCH))
        != bool(old_data.get(CONF_CREATE_FREEZE_SWITCH))
    )

    room_name = (
        str(new_data.get(CONF_ROOM_NAME) or "").strip()
        or room_id.replace("_", " ").title()
    )
    new_title = f"Smart Lighting - {room_name}"

    if entry_id:
        entry = hass.config_entries.async_get_entry(entry_id)
        if entry:
            if not switch_flags_changed:
                data.setdefault("skip_reload_entries", set()).add(entry.entry_id)
            hass.config_entries.async_update_entry(entry, title=new_title, data=new_data)

    if not switch_flags_changed or not entry_id:
        await ctrl.async_update_config(new_data)

    connection.send_result(msg["id"], {"success": True, "room_id": room_id})


@websocket_api.websocket_command(
    {
        vol.Required("type"): f"{DOMAIN}/calibrate_room",
        vol.Required("room_id"): str,
        vol.Optional("force", default=False): bool,
    }
)
@websocket_api.async_response
async def ws_calibrate_room(
    hass: HomeAssistant,
    connection: websocket_api.ActiveConnection,
    msg: Dict[str, Any],
) -> None:
    """Trigger automated yield curve calibration for a room."""
    engine: Optional[PassableLightingEngine] = hass.data.get(DOMAIN, {}).get("engine")
    if not engine:
        connection.send_error(
            msg["id"], "not_found", "Passable Smart Light Engine is not loaded."
        )
        return

    room_id = msg["room_id"]
    if room_id not in engine.controllers:
        connection.send_error(
            msg["id"], "not_found", f"Room '{room_id}' was not found."
        )
        return

    hass.async_create_task(
        engine.async_calibrate_room_curve(room_id, force=msg.get("force", False))
    )
    connection.send_result(msg["id"], {"success": True, "room_id": room_id})


@websocket_api.websocket_command(
    {
        vol.Required("type"): f"{DOMAIN}/reset_learning_data",
        vol.Optional("room_id"): vol.Any(str, None),
        vol.Optional("reset_type", default="all"): vol.In(RESET_TYPES),
    }
)
@websocket_api.async_response
async def ws_reset_learning_data(
    hass: HomeAssistant,
    connection: websocket_api.ActiveConnection,
    msg: Dict[str, Any],
) -> None:
    """Reset learned lighting datasets for one room or all rooms."""
    store = hass.data.get(DOMAIN, {}).get("store")
    if not store:
        connection.send_error(
            msg["id"], "not_found", "Passable Smart Light Engine is not loaded."
        )
        return

    room_id = msg.get("room_id")
    reset_type = msg.get("reset_type", "all")
    await store.async_reset(room_id, reset_type)
    connection.send_result(
        msg["id"],
        {"success": True, "room_id": room_id, "reset_type": reset_type},
    )


@websocket_api.websocket_command(
    {
        vol.Required("type"): f"{DOMAIN}/preview_holiday",
        vol.Required("holiday_id"): str,
        vol.Optional("duration_sec", default=60): vol.All(
            vol.Coerce(int), vol.Range(min=5, max=300)
        ),
    }
)
@websocket_api.async_response
async def ws_preview_holiday(
    hass: HomeAssistant,
    connection: websocket_api.ActiveConnection,
    msg: Dict[str, Any],
) -> None:
    """Preview a holiday lighting configuration temporarily."""
    holiday_coord = hass.data.get(DOMAIN, {}).get("holiday_coordinator")
    if not holiday_coord:
        connection.send_error(
            msg["id"], "not_found", "Holiday Lighting Coordinator is not loaded."
        )
        return

    target = msg["holiday_id"].strip().lower()
    matched_id: Optional[str] = None
    for hid, h in holiday_coord.store.holidays.items():
        if hid.lower() == target or str(h.get("name", "")).lower() == target:
            matched_id = hid
            break

    if not matched_id:
        connection.send_error(
            msg["id"], "not_found", f"Holiday '{msg['holiday_id']}' was not found."
        )
        return

    await holiday_coord.async_preview_holiday(
        matched_id, duration_sec=msg.get("duration_sec", 60)
    )
    connection.send_result(
        msg["id"], {"success": True, "holiday_id": matched_id}
    )


@websocket_api.websocket_command(
    {
        vol.Required("type"): f"{DOMAIN}/apply_holiday",
        vol.Optional("holiday_id"): vol.Any(str, None),
    }
)
@websocket_api.async_response
async def ws_apply_holiday(
    hass: HomeAssistant,
    connection: websocket_api.ActiveConnection,
    msg: Dict[str, Any],
) -> None:
    """Apply a specific holiday lighting configuration or re-evaluate active holiday."""
    holiday_coord = hass.data.get(DOMAIN, {}).get("holiday_coordinator")
    if not holiday_coord:
        connection.send_error(
            msg["id"], "not_found", "Holiday Lighting Coordinator is not loaded."
        )
        return

    raw_id = msg.get("holiday_id")
    holiday_obj: Optional[Dict[str, Any]] = None
    if raw_id:
        target = raw_id.strip().lower()
        for hid, h in holiday_coord.store.holidays.items():
            if hid.lower() == target or str(h.get("name", "")).lower() == target:
                holiday_obj = h
                break
        if not holiday_obj:
            connection.send_error(
                msg["id"], "not_found", f"Holiday '{raw_id}' was not found."
            )
            return

    await holiday_coord.async_turn_on_holiday_lighting(preview_holiday=holiday_obj, is_preview=False)
    connection.send_result(
        msg["id"],
        {
            "success": True,
            "holiday_id": holiday_obj.get("id") if holiday_obj else None,
        },
    )


def _validate_ws_mm_dd(val: Any) -> bool:
    """Validate an MM-DD calendar date string."""
    if not isinstance(val, str):
        return False
    parts = val.strip().split("-")
    if len(parts) != 2:
        return False
    try:
        month = int(parts[0])
        day = int(parts[1])
    except ValueError:
        return False
    return 1 <= month <= 12 and 1 <= day <= 31


def _normalize_ws_rgb(raw_rgb: Any, fallback: Optional[List[int]] = None) -> List[int]:
    """Normalize an RGB color triplet to 0..255 integers."""
    base = fallback if isinstance(fallback, (list, tuple)) and len(fallback) >= 3 else [255, 140, 0]
    if isinstance(raw_rgb, (list, tuple)) and len(raw_rgb) >= 3:
        try:
            return [
                max(0, min(255, int(raw_rgb[0]))),
                max(0, min(255, int(raw_rgb[1]))),
                max(0, min(255, int(raw_rgb[2]))),
            ]
        except (TypeError, ValueError):
            pass
    return [int(base[0]), int(base[1]), int(base[2])]


def _normalize_ws_light_cfg(
    raw: Mapping[str, Any],
    base: Optional[Mapping[str, Any]] = None,
    *,
    is_override: bool = False,
) -> Tuple[Optional[Dict[str, Any]], Optional[str]]:
    """Validate and normalize a holiday or per-light override lighting configuration."""
    b = base or {}
    allowed_modes = PER_LIGHT_MODES if is_override else LIGHT_MODES
    default_mode = LIGHT_MODE_DEFAULT if is_override else LIGHT_MODE_RGB
    mode = str(raw.get("light_mode", b.get("light_mode", default_mode)) or default_mode).strip()
    if mode not in allowed_modes:
        return None, f"Unsupported light mode '{mode}'."

    if is_override and mode == LIGHT_MODE_DEFAULT:
        return None, None

    if is_override and mode == LIGHT_MODE_OFF:
        return {"light_mode": LIGHT_MODE_OFF}, None

    hue_scene = str(raw.get("hue_scene", b.get("hue_scene", "")) or "").strip()
    ha_scene = str(raw.get("ha_scene", b.get("ha_scene", "")) or "").strip()
    wled_preset_entity = str(
        raw.get("wled_preset_entity", b.get("wled_preset_entity", "")) or ""
    ).strip()
    wled_preset = str(raw.get("wled_preset", b.get("wled_preset", "")) or "").strip()
    wled_palette_entity = str(
        raw.get("wled_palette_entity", b.get("wled_palette_entity", "")) or ""
    ).strip()
    wled_palette = str(raw.get("wled_palette", b.get("wled_palette", "")) or "").strip()
    effect = str(raw.get("effect", b.get("effect", "")) or "").strip()
    fallback_effect = str(
        raw.get("fallback_effect", b.get("fallback_effect", "")) or ""
    ).strip()

    if mode == LIGHT_MODE_HUE_SCENE and not hue_scene:
        return None, "Please select a Hue Scene."
    if mode == LIGHT_MODE_HA_SCENE and not ha_scene:
        return None, "Please select a Home Assistant Scene or Script."
    if mode == LIGHT_MODE_WLED_PRESET and not wled_preset:
        return None, "Please enter or select a WLED / Soffit Preset name."
    if mode == LIGHT_MODE_EFFECT and not effect:
        return None, "Please enter or select a bulb / firmware Effect."

    try:
        brightness_pct = max(
            1, min(100, int(raw.get("brightness_pct", b.get("brightness_pct", 100))))
        )
    except (TypeError, ValueError):
        brightness_pct = 100

    try:
        color_temp_kelvin = max(
            1500,
            min(6500, int(raw.get("color_temp_kelvin", b.get("color_temp_kelvin", 2200)))),
        )
    except (TypeError, ValueError):
        color_temp_kelvin = 2200

    cfg: Dict[str, Any] = {
        "light_mode": mode,
        "hue_scene": hue_scene,
        "dynamic_scene": bool(raw.get("dynamic_scene", b.get("dynamic_scene", True))),
        "ha_scene": ha_scene,
        "wled_preset_entity": wled_preset_entity,
        "wled_preset": wled_preset,
        "wled_palette_entity": wled_palette_entity,
        "wled_palette": wled_palette,
        "effect": effect,
        "fallback_effect": fallback_effect,
        "rgb_color": _normalize_ws_rgb(
            raw.get("rgb_color"),
            b.get("rgb_color") if isinstance(b.get("rgb_color"), list) else None,
        ),
        "color_temp_kelvin": color_temp_kelvin,
        "brightness_pct": brightness_pct,
    }

    for num_key in ("effect_speed", "effect_intensity"):
        raw_num = raw.get(num_key, b.get(num_key))
        if raw_num is not None and raw_num != "":
            try:
                cfg[num_key] = float(raw_num)
            except (TypeError, ValueError):
                pass

    raw_wled_colors = raw.get("wled_colors", b.get("wled_colors"))
    if isinstance(raw_wled_colors, (list, tuple)) and raw_wled_colors:
        clean_wled_colors: List[List[int]] = []
        for slot in list(raw_wled_colors)[:3]:
            if isinstance(slot, (list, tuple)) and len(slot) >= 3:
                try:
                    clean_wled_colors.append(
                        [
                            max(0, min(255, int(slot[0]))),
                            max(0, min(255, int(slot[1]))),
                            max(0, min(255, int(slot[2]))),
                        ]
                    )
                except (TypeError, ValueError):
                    pass
        if clean_wled_colors:
            cfg["wled_colors"] = clean_wled_colors

    return cfg, None


@websocket_api.websocket_command(
    {
        vol.Required("type"): f"{DOMAIN}/save_holiday",
        vol.Required("holiday"): dict,
    }
)
@websocket_api.async_response
async def ws_save_holiday(
    hass: HomeAssistant,
    connection: websocket_api.ActiveConnection,
    msg: Dict[str, Any],
) -> None:
    """Create or update a holiday configuration including per-light overrides."""
    data = hass.data.get(DOMAIN, {})
    holiday_store = data.get("holiday_store")
    holiday_coord = data.get("holiday_coordinator")
    if not holiday_store:
        connection.send_error(msg["id"], "not_found", "Holiday Store is not loaded.")
        return

    raw = msg.get("holiday") or {}
    name = str(raw.get("name") or "").strip()
    if not name:
        connection.send_error(msg["id"], "invalid_format", "Holiday name is required.")
        return

    start_date = str(raw.get("start_date") or "").strip()
    end_date = str(raw.get("end_date") or "").strip()
    if not _validate_ws_mm_dd(start_date) or not _validate_ws_mm_dd(end_date):
        connection.send_error(
            msg["id"], "invalid_format", "Start and end dates must be in MM-DD format."
        )
        return

    raw_id = str(raw.get("id") or "").strip()
    if raw_id:
        h_id = raw_id
    else:
        base_slug = re.sub(r"[^a-z0-9]+", "_", name.replace("'", "").lower()).strip("_") or "custom_holiday"
        h_id = base_slug
        suffix = 2
        while h_id in holiday_store.holidays:
            h_id = f"{base_slug}_{suffix}"
            suffix += 1

    curr_holiday = holiday_store.holidays.get(h_id, {})
    base_cfg, err_msg = _normalize_ws_light_cfg(raw, curr_holiday, is_override=False)
    if err_msg or base_cfg is None:
        connection.send_error(msg["id"], "invalid_format", err_msg or "Invalid lighting mode configuration.")
        return

    raw_overrides = raw.get("light_overrides")
    if raw_overrides is None:
        raw_overrides = curr_holiday.get("light_overrides") or {}
    if not isinstance(raw_overrides, dict):
        connection.send_error(msg["id"], "invalid_format", "light_overrides must be an object.")
        return

    clean_overrides: Dict[str, Dict[str, Any]] = {}
    for lid, ov_raw in raw_overrides.items():
        if not lid or not isinstance(ov_raw, dict):
            continue
        ov_cfg, ov_err = _normalize_ws_light_cfg(ov_raw, None, is_override=True)
        if ov_err:
            connection.send_error(msg["id"], "invalid_format", f"{lid}: {ov_err}")
            return
        if ov_cfg is not None:
            clean_overrides[str(lid).strip()] = ov_cfg

    part_lights = raw.get("participating_lights", curr_holiday.get("participating_lights", []))
    part_decos = raw.get("participating_decorations", curr_holiday.get("participating_decorations", []))

    holiday_data = {
        "id": h_id,
        "name": name,
        "enabled": bool(raw.get("enabled", curr_holiday.get("enabled", True))),
        "start_date": start_date,
        "end_date": end_date,
        "icon": str(raw.get("icon", curr_holiday.get("icon", "mdi:calendar-star")) or "mdi:calendar-star").strip(),
        "phrase": str(raw.get("phrase", curr_holiday.get("phrase", "")) or "").strip(),
        "theme_color": str(raw.get("theme_color", curr_holiday.get("theme_color", "#9c4600")) or "#9c4600").strip(),
        **base_cfg,
        "decorations_on": bool(raw.get("decorations_on", curr_holiday.get("decorations_on", True))),
        "participating_lights": [str(x).strip() for x in (part_lights or []) if str(x).strip()],
        "participating_decorations": [str(x).strip() for x in (part_decos or []) if str(x).strip()],
        "light_overrides": clean_overrides,
    }

    holiday_store.set_holiday(h_id, holiday_data)
    await holiday_store.async_save()

    if holiday_coord:
        await holiday_coord.async_refresh_after_catalog_change(changed_holiday_id=h_id)

    connection.send_result(msg["id"], {"success": True, "holiday_id": h_id})


@websocket_api.websocket_command(
    {
        vol.Required("type"): f"{DOMAIN}/delete_holiday",
        vol.Required("holiday_id"): str,
    }
)
@websocket_api.async_response
async def ws_delete_holiday(
    hass: HomeAssistant,
    connection: websocket_api.ActiveConnection,
    msg: Dict[str, Any],
) -> None:
    """Delete a holiday from the store and refresh the holiday coordinator."""
    data = hass.data.get(DOMAIN, {})
    holiday_store = data.get("holiday_store")
    holiday_coord = data.get("holiday_coordinator")
    if not holiday_store:
        connection.send_error(msg["id"], "not_found", "Holiday Store is not loaded.")
        return

    holiday_id = str(msg.get("holiday_id") or "").strip()
    if holiday_id not in holiday_store.holidays:
        connection.send_error(msg["id"], "not_found", f"Holiday '{holiday_id}' was not found.")
        return

    holiday_store.delete_holiday(holiday_id)
    await holiday_store.async_save()

    if holiday_coord:
        await holiday_coord.async_refresh_after_catalog_change(changed_holiday_id=holiday_id)

    connection.send_result(msg["id"], {"success": True, "holiday_id": holiday_id})


@websocket_api.websocket_command(
    {
        vol.Required("type"): f"{DOMAIN}/update_holiday_options",
        vol.Required("options"): dict,
    }
)
@websocket_api.async_response
async def ws_update_holiday_options(
    hass: HomeAssistant,
    connection: websocket_api.ActiveConnection,
    msg: Dict[str, Any],
) -> None:
    """Update global Exterior Dusk-to-Dawn, Holiday, and Decoration options."""
    data = hass.data.get(DOMAIN, {})
    holiday_store = data.get("holiday_store")
    holiday_coord = data.get("holiday_coordinator")
    if not holiday_store:
        connection.send_error(msg["id"], "not_found", "Holiday Store is not loaded.")
        return

    raw = msg.get("options") or {}
    updates: Dict[str, Any] = {}

    def _clean_entity_list(val: Any) -> List[str]:
        if isinstance(val, str):
            return [val.strip()] if val.strip() else []
        if isinstance(val, (list, tuple)):
            out: List[str] = []
            for item in val:
                s = str(item or "").strip()
                if s and s not in out:
                    out.append(s)
            return out
        return []

    for b_key in (
        CONF_HOLIDAY_LIGHTING_ENABLED,
        CONF_HOLIDAY_DECORATIONS_ENABLED,
        CONF_EXTERIOR_DUSK_TO_DAWN_ENABLED,
        CONF_HOLIDAY_RESPECT_PRESENCE_SIMULATION,
        CONF_WLED_AUTO_HEAL_ENABLED,
    ):
        if b_key in raw:
            updates[b_key] = bool(raw[b_key])

    for list_key in (
        CONF_EXTERIOR_LIGHTS,
        CONF_HOLIDAY_GLOBAL_LIGHTS,
        CONF_HOLIDAY_GLOBAL_DECORATIONS,
    ):
        if list_key in raw:
            updates[list_key] = _clean_entity_list(raw[list_key])

    for s_key in (
        CONF_HOLIDAY_GLOBAL_LABEL,
        CONF_HOLIDAY_HOME_STATE_ENTITY,
        CONF_EXTERIOR_ON_TIME,
        CONF_EXTERIOR_OFF_TIME,
        CONF_DECORATIONS_ON_TIME,
        CONF_DECORATIONS_OFF_TIME,
        CONF_HOLIDAY_OFF_TIME,
    ):
        if s_key in raw:
            updates[s_key] = str(raw[s_key] or "").strip()

    trigger_rules = {
        CONF_EXTERIOR_ON_TRIGGER: ("sunset", "fixed_time"),
        CONF_EXTERIOR_OFF_TRIGGER: ("sunrise", "fixed_time"),
        CONF_DECORATIONS_ON_TRIGGER: ("sunset", "fixed_time"),
        CONF_DECORATIONS_OFF_TRIGGER: ("sleep", "sunrise", "fixed_time"),
        CONF_HOLIDAY_OFF_TRIGGER: ("sleep", "sunrise", "fixed_time"),
        CONF_HOLIDAY_LATE_NIGHT_BEHAVIOR: ("all_night", "revert_to_baseline_at_sleep"),
    }
    for t_key, allowed in trigger_rules.items():
        if t_key in raw:
            val = str(raw[t_key] or "").strip()
            if val not in allowed:
                connection.send_error(
                    msg["id"], "invalid_format", f"Unsupported value '{val}' for {t_key}."
                )
                return
            updates[t_key] = val

    int_ranges = {
        CONF_EXTERIOR_SUNSET_OFFSET_MIN: (-180, 180),
        CONF_EXTERIOR_SUNRISE_OFFSET_MIN: (-180, 180),
        CONF_DECORATIONS_SUNSET_OFFSET_MIN: (-180, 180),
        CONF_EXTERIOR_BASELINE_KELVIN: (1500, 6535),
        CONF_EXTERIOR_BASELINE_BRIGHTNESS_PCT: (1, 100),
    }
    for i_key, (lo, hi) in int_ranges.items():
        if i_key in raw:
            try:
                updates[i_key] = max(lo, min(hi, int(round(float(raw[i_key])))))
            except (TypeError, ValueError):
                connection.send_error(
                    msg["id"], "invalid_format", f"Invalid integer value for {i_key}."
                )
                return

    if CONF_EXTERIOR_BASELINE_OVERRIDES in raw:
        raw_ov = raw[CONF_EXTERIOR_BASELINE_OVERRIDES]
        if raw_ov is None:
            raw_ov = {}
        if not isinstance(raw_ov, dict):
            connection.send_error(
                msg["id"],
                "invalid_format",
                "exterior_baseline_overrides must be an object.",
            )
            return
        clean_ov: Dict[str, Dict[str, Any]] = {}
        for lid, ov_raw in raw_ov.items():
            if not lid or not isinstance(ov_raw, dict):
                continue
            ov_cfg, ov_err = _normalize_ws_light_cfg(ov_raw, None, is_override=True)
            if ov_err:
                connection.send_error(msg["id"], "invalid_format", f"{lid}: {ov_err}")
                return
            if ov_cfg is not None:
                clean_ov[str(lid).strip()] = ov_cfg
        updates[CONF_EXTERIOR_BASELINE_OVERRIDES] = clean_ov

    holiday_store.update_options(updates)
    await holiday_store.async_save()

    if holiday_coord:
        holiday_coord._active_holiday = holiday_coord.evaluate_active_holiday()
        # Force re-actuation if currently active so new lights/baseline overrides apply immediately
        was_holiday = holiday_coord.is_holiday_active_now
        was_baseline = holiday_coord.is_baseline_active
        holiday_coord._is_holiday_active = False
        holiday_coord._is_baseline_active = False
        await holiday_coord._async_evaluate_schedule_trigger()
        holiday_coord._refresh_wled_watchers()
        if not (was_holiday or was_baseline):
            holiday_coord._update_entities()

    connection.send_result(
        msg["id"], {"success": True, "options": dict(holiday_store.options)}
    )


@websocket_api.websocket_command(
    {
        vol.Required("type"): f"{DOMAIN}/apply_wled_theme",
        vol.Required("entity_id"): str,
        vol.Optional("theme_id"): vol.Any(str, None),
        vol.Optional("light_mode"): str,
        vol.Optional("effect"): str,
        vol.Optional("wled_palette"): str,
        vol.Optional("wled_palette_entity"): str,
        vol.Optional("wled_preset"): str,
        vol.Optional("wled_preset_entity"): str,
        vol.Optional("effect_speed"): vol.Any(int, float, None),
        vol.Optional("effect_intensity"): vol.Any(int, float, None),
        vol.Optional("brightness_pct"): vol.Any(int, float, None),
        vol.Optional("color_temp_kelvin"): vol.Any(int, float, None),
        vol.Optional("rgb_color"): list,
        vol.Optional("wled_colors"): list,
    }
)
@websocket_api.async_response
async def ws_apply_wled_theme(
    hass: HomeAssistant,
    connection: websocket_api.ActiveConnection,
    msg: Dict[str, Any],
) -> None:
    """Apply a curated WLED theme or custom effect/palette/speed/intensity look immediately."""
    holiday_coord = hass.data.get(DOMAIN, {}).get("holiday_coordinator")
    if not holiday_coord:
        connection.send_error(
            msg["id"], "not_found", "Holiday Lighting Coordinator is not loaded."
        )
        return

    entity_id = str(msg.get("entity_id") or "").strip()
    if not entity_id:
        connection.send_error(msg["id"], "invalid_format", "entity_id is required.")
        return

    cfg: Dict[str, Any] = {}
    theme_id = str(msg.get("theme_id") or "").strip()
    if theme_id:
        matched = next(
            (t for t in WLED_HOLIDAY_THEMES if t.get("id") == theme_id),
            None,
        )
        if not matched:
            connection.send_error(
                msg["id"], "not_found", f"WLED theme '{theme_id}' was not found."
            )
            return
        cfg.update(matched)

    for key in (
        "light_mode",
        "effect",
        "wled_palette",
        "wled_palette_entity",
        "wled_preset",
        "wled_preset_entity",
        "effect_speed",
        "effect_intensity",
        "brightness_pct",
        "color_temp_kelvin",
        "rgb_color",
        "wled_colors",
    ):
        if msg.get(key) is not None:
            cfg[key] = msg[key]

    result = await holiday_coord.async_apply_wled_theme(entity_id, cfg)
    connection.send_result(msg["id"], result)


@websocket_api.websocket_command(
    {
        vol.Required("type"): f"{DOMAIN}/update_outage_settings",
        vol.Required("options"): dict,
    }
)
@websocket_api.async_response
async def ws_update_outage_settings(
    hass: HomeAssistant,
    connection: websocket_api.ActiveConnection,
    msg: Dict[str, Any],
) -> None:
    """Validate, persist, and apply Grid Outage Energy Conservation settings."""
    data = hass.data.get(DOMAIN, {})
    outage_coord = data.get("outage_coordinator")
    if not outage_coord:
        connection.send_error(
            msg["id"], "not_found", "Grid Outage Coordinator is not loaded."
        )
        return

    raw = msg.get("options") or {}
    updates: Dict[str, Any] = {}

    def _clean_list(val: Any) -> List[str]:
        if isinstance(val, str):
            return [val.strip()] if val.strip() else []
        if isinstance(val, (list, tuple, set)):
            seen = set()
            out: List[str] = []
            for item in val:
                if item:
                    cleaned = str(item).strip()
                    if cleaned and cleaned not in seen:
                        seen.add(cleaned)
                        out.append(cleaned)
            return out
        return []

    for b_key in (
        CONF_OUTAGE_ENABLED,
        CONF_OUTAGE_ALLOW_MANUAL_OVERRIDE,
        CONF_OUTAGE_TURN_OFF_OUTSIDE_LIGHTS,
        CONF_OUTAGE_DAYTIME_BLOCK_LIGHTS,
        CONF_OUTAGE_SOC_TIERS_ENABLED,
    ):
        if b_key in raw:
            updates[b_key] = bool(raw[b_key])

    if CONF_OUTAGE_GRID_ENTITY in raw:
        updates[CONF_OUTAGE_GRID_ENTITY] = str(raw[CONF_OUTAGE_GRID_ENTITY] or "").strip()

    if CONF_OUTAGE_BATTERY_SOC_ENTITY in raw:
        updates[CONF_OUTAGE_BATTERY_SOC_ENTITY] = str(
            raw[CONF_OUTAGE_BATTERY_SOC_ENTITY] or ""
        ).strip()

    pct_bounds = {
        CONF_OUTAGE_MAX_BRIGHTNESS_PCT: (5, 100),
        CONF_OUTAGE_TIER1_SOC_PCT: (15, 90),
        CONF_OUTAGE_TIER1_MAX_BRIGHTNESS_PCT: (5, 100),
        CONF_OUTAGE_TIER2_SOC_PCT: (5, 89),
        CONF_OUTAGE_TIER2_MAX_BRIGHTNESS_PCT: (5, 100),
        CONF_OUTAGE_SOC_HYSTERESIS_PCT: (2, 15),
    }
    for p_key, (p_min, p_max) in pct_bounds.items():
        if p_key in raw:
            try:
                updates[p_key] = max(p_min, min(p_max, int(round(float(raw[p_key])))))
            except (TypeError, ValueError):
                connection.send_error(
                    msg["id"],
                    "invalid_format",
                    f"{p_key} must be a number between {p_min} and {p_max}.",
                )
                return

    eff_t1 = updates.get(CONF_OUTAGE_TIER1_SOC_PCT, outage_coord.tier1_soc_pct)
    if CONF_OUTAGE_TIER2_SOC_PCT in updates and updates[CONF_OUTAGE_TIER2_SOC_PCT] >= eff_t1:
        updates[CONF_OUTAGE_TIER2_SOC_PCT] = max(5, eff_t1 - 1)

    if CONF_OUTAGE_DAYTIME_MIN_SUN_ELEVATION in raw:
        try:
            updates[CONF_OUTAGE_DAYTIME_MIN_SUN_ELEVATION] = max(
                -6.0, min(25.0, round(float(raw[CONF_OUTAGE_DAYTIME_MIN_SUN_ELEVATION]), 1))
            )
        except (TypeError, ValueError):
            connection.send_error(
                msg["id"],
                "invalid_format",
                "outage_daytime_min_sun_elevation must be a number between -6 and 25.",
            )
            return

    if CONF_OUTAGE_DAYTIME_LUX_THRESHOLD in raw:
        try:
            updates[CONF_OUTAGE_DAYTIME_LUX_THRESHOLD] = max(
                0, min(150, int(round(float(raw[CONF_OUTAGE_DAYTIME_LUX_THRESHOLD]))))
            )
        except (TypeError, ValueError):
            connection.send_error(
                msg["id"],
                "invalid_format",
                "outage_daytime_lux_threshold must be a number between 0 and 150.",
            )
            return

    for l_key in (
        CONF_OUTAGE_EXTRA_LIGHTS,
        CONF_OUTAGE_EXCLUDED_LIGHTS,
        CONF_OUTAGE_OUTSIDE_LIGHTS,
        CONF_OUTAGE_DAYTIME_EXCLUDED_LIGHTS,
    ):
        if l_key in raw:
            updates[l_key] = _clean_list(raw[l_key])

    # Persist into the unified system ConfigEntry so settings survive restarts
    system_entries = [
        e for e in hass.config_entries.async_entries(DOMAIN) if e.data.get("entry_type") == "system"
    ]
    if system_entries:
        sys_entry = system_entries[0]
        new_data = {**sys_entry.data, **updates}
        data.setdefault("skip_reload_entries", set()).add(sys_entry.entry_id)
        hass.config_entries.async_update_entry(sys_entry, data=new_data)

    await outage_coord.async_update_options(updates)
    connection.send_result(
        msg["id"], {"success": True, "grid_outage": outage_coord.get_snapshot()}
    )


# ==========================================
# LIGHT STATS ANALYTICS HELPERS & WS COMMAND
# ==========================================


def _safe_float(val: Any) -> Optional[float]:
    """Parse a value to a finite float, returning None for invalid/unavailable states."""
    if val is None or isinstance(val, bool):
        return None
    if isinstance(val, (int, float)):
        fval = float(val)
        return None if (math.isnan(fval) or math.isinf(fval)) else fval
    text = str(val).strip()
    if not text or text.lower() in ("unknown", "unavailable", "none", "nan", "null"):
        return None
    try:
        fval = float(text)
    except (ValueError, TypeError):
        return None
    return None if (math.isnan(fval) or math.isinf(fval)) else fval


def _ensure_utc(ts_raw: Any) -> Optional[datetime]:
    """Normalize a datetime or ISO timestamp string to timezone-aware UTC."""
    if ts_raw is None:
        return None
    dt_obj: Optional[datetime] = None
    if isinstance(ts_raw, datetime):
        dt_obj = ts_raw
    elif isinstance(ts_raw, str):
        dt_obj = dt_util.parse_datetime(ts_raw)
        if dt_obj is None:
            try:
                dt_obj = datetime.fromisoformat(ts_raw)
            except ValueError:
                return None
    if dt_obj is None:
        return None
    if dt_obj.tzinfo is None:
        return dt_obj.replace(tzinfo=timezone.utc)
    return dt_obj.astimezone(timezone.utc)


def _extract_state_ts(st: Any) -> Tuple[str, Dict[str, Any], Optional[datetime]]:
    """Safely extract (state, attributes, timestamp) preferring last_updated over last_changed."""
    if isinstance(st, Mapping):
        raw_state = st.get("state")
        raw_attrs = st.get("attributes")
        ts_raw = st.get("last_updated") or st.get("last_changed")
    else:
        raw_state = getattr(st, "state", None)
        raw_attrs = getattr(st, "attributes", None)
        ts_raw = getattr(st, "last_updated", None) or getattr(st, "last_changed", None)

    state_str = str(raw_state) if raw_state is not None else ""
    attrs = dict(raw_attrs) if isinstance(raw_attrs, Mapping) else {}
    return state_str, attrs, _ensure_utc(ts_raw)


def _resolve_room_floor(
    hass: HomeAssistant, light_entity: Optional[str]
) -> Tuple[Optional[str], Optional[str]]:
    """Resolve (floor_id, floor_name) for a room light entity via HA registries."""
    if not light_entity:
        return None, None
    try:
        ent_reg = er.async_get(hass)
        dev_reg = dr.async_get(hass)
        area_reg = ar.async_get(hass)
        floor_reg = fr.async_get(hass)
    except Exception:
        return None, None

    candidates = [light_entity]
    for member in get_light_members(hass, light_entity):
        if member and member not in candidates:
            candidates.append(member)

    for eid in candidates:
        ent = ent_reg.async_get(eid) if ent_reg and hasattr(ent_reg, "async_get") else None
        if not ent:
            continue
        area_id = getattr(ent, "area_id", None)
        if not area_id and getattr(ent, "device_id", None) and dev_reg:
            dev = dev_reg.async_get(ent.device_id)
            if dev:
                area_id = getattr(dev, "area_id", None)
        if not area_id or not area_reg:
            continue

        area = (
            area_reg.async_get_area(area_id)
            if hasattr(area_reg, "async_get_area")
            else getattr(area_reg, "areas", {}).get(area_id)
        )
        if not area:
            continue
        floor_id = getattr(area, "floor_id", None)
        if not floor_id or not floor_reg:
            continue

        floor = (
            floor_reg.async_get_floor(floor_id)
            if hasattr(floor_reg, "async_get_floor")
            else getattr(floor_reg, "floors", {}).get(floor_id)
        )
        floor_name = getattr(floor, "name", None) if floor else None
        return str(floor_id), str(floor_name or floor_id)

    return None, None


def _bucket_numeric_series(
    states: List[Any],
    start_dt: datetime,
    end_dt: datetime,
    bucket_sec: int,
    n_buckets: int,
) -> Tuple[List[Optional[float]], Optional[float], Optional[float], Optional[float]]:
    """Downsample numeric sensor states into n_buckets using carry-forward and in-bucket mean."""
    records: List[Tuple[datetime, float]] = []
    for st in states or []:
        state_str, _, ts = _extract_state_ts(st)
        val = _safe_float(state_str)
        if ts is None or val is None:
            continue
        records.append((ts, val))
    records.sort(key=lambda item: item[0])

    idx = 0
    n_rec = len(records)
    carry_val: Optional[float] = None
    while idx < n_rec and records[idx][0] < start_dt:
        carry_val = records[idx][1]
        idx += 1

    all_observed: List[float] = []
    if carry_val is not None:
        all_observed.append(carry_val)

    series: List[Optional[float]] = []
    for b_idx in range(n_buckets):
        b_end = (
            end_dt
            if b_idx == n_buckets - 1
            else start_dt + timedelta(seconds=(b_idx + 1) * bucket_sec)
        )
        bucket_vals: List[float] = []
        while idx < n_rec:
            ts, val = records[idx]
            if (ts <= b_end) if b_idx == n_buckets - 1 else (ts < b_end):
                bucket_vals.append(val)
                all_observed.append(val)
                carry_val = val
                idx += 1
            else:
                break

        if bucket_vals:
            series.append(round(sum(bucket_vals) / len(bucket_vals), 1))
        elif carry_val is not None:
            series.append(round(carry_val, 1))
        else:
            series.append(None)

    valid_buckets = [v for v in series if v is not None]
    if not valid_buckets or not all_observed:
        return series, None, None, None

    min_val = round(min(all_observed), 1)
    max_val = round(max(all_observed), 1)
    avg_val = round(sum(valid_buckets) / len(valid_buckets), 1)
    return series, min_val, avg_val, max_val


def _light_state_to_pct(state_str: str, attrs: Dict[str, Any]) -> int:
    """Convert a Home Assistant light state and attributes to brightness 0..100."""
    if state_str.strip().lower() != "on":
        return 0
    raw_b = _safe_float(attrs.get("brightness"))
    if raw_b is not None:
        return max(1, min(100, int(round((raw_b / 255.0) * 100.0))))
    raw_bp = _safe_float(attrs.get("brightness_pct"))
    if raw_bp is not None:
        return max(1, min(100, int(round(raw_bp))))
    return 100


def _build_light_intervals(
    states: List[Any],
    start_dt: datetime,
    end_dt: datetime,
) -> List[Tuple[datetime, datetime, int]]:
    """Build piecewise-constant brightness (0-100) intervals over [start_dt, end_dt]."""
    if start_dt >= end_dt:
        return []

    records: List[Tuple[datetime, int]] = []
    for st in states or []:
        state_str, attrs, ts = _extract_state_ts(st)
        if ts is None or not state_str:
            continue
        records.append((ts, _light_state_to_pct(state_str, attrs)))
    records.sort(key=lambda item: item[0])

    idx = 0
    n_rec = len(records)
    cur_pct = 0
    while idx < n_rec and records[idx][0] <= start_dt:
        cur_pct = records[idx][1]
        idx += 1

    intervals: List[Tuple[datetime, datetime, int]] = []
    cursor = start_dt
    while idx < n_rec and records[idx][0] < end_dt:
        ev_ts, next_pct = records[idx]
        if ev_ts > cursor:
            intervals.append((cursor, ev_ts, cur_pct))
            cursor = ev_ts
        cur_pct = next_pct
        idx += 1
    if cursor < end_dt:
        intervals.append((cursor, end_dt, cur_pct))
    return intervals


def _build_numeric_pct_intervals(
    states: List[Any],
    start_dt: datetime,
    end_dt: datetime,
) -> Tuple[List[Tuple[datetime, datetime, int]], Optional[datetime]]:
    """Build piecewise-constant intervals from recorded brightness % sensor states."""
    records: List[Tuple[datetime, int]] = []
    for st in states or []:
        state_str, _, ts = _extract_state_ts(st)
        val = _safe_float(state_str)
        if ts is None or val is None:
            continue
        records.append((ts, max(0, min(100, int(round(val))))))
    records.sort(key=lambda item: item[0])

    if not records:
        return [], None

    first_ts = records[0][0]
    if first_ts >= end_dt or start_dt >= end_dt:
        return [], first_ts

    idx = 0
    n_rec = len(records)
    if first_ts <= start_dt:
        cur_pct = 0
        while idx < n_rec and records[idx][0] <= start_dt:
            cur_pct = records[idx][1]
            idx += 1
        cursor = start_dt
    else:
        cur_pct = records[0][1]
        cursor = first_ts
        idx = 1

    intervals: List[Tuple[datetime, datetime, int]] = []
    while idx < n_rec and records[idx][0] < end_dt:
        ev_ts, next_pct = records[idx]
        if ev_ts > cursor:
            intervals.append((cursor, ev_ts, cur_pct))
            cursor = ev_ts
        cur_pct = next_pct
        idx += 1
    if cursor < end_dt:
        intervals.append((cursor, end_dt, cur_pct))
    return intervals, first_ts


def _build_multi_leaf_fallback_intervals(
    leaf_states_map: Dict[str, List[Any]],
    primary_leaves: List[str],
    light_entity_states: List[Any],
    start_dt: datetime,
    end_dt: datetime,
) -> List[Tuple[datetime, datetime, int]]:
    """Estimate room brightness intervals by averaging available primary leaf lights."""
    if start_dt >= end_dt:
        return []
    if len(primary_leaves) <= 1:
        return _build_light_intervals(light_entity_states, start_dt, end_dt)

    leaf_records: Dict[str, List[Tuple[datetime, Optional[int]]]] = {}
    leaf_idx: Dict[str, int] = {}
    leaf_cur: Dict[str, Optional[int]] = {}
    boundaries = {start_dt, end_dt}

    for eid in primary_leaves:
        recs: List[Tuple[datetime, Optional[int]]] = []
        for st in leaf_states_map.get(eid) or []:
            state_str, attrs, ts = _extract_state_ts(st)
            if ts is None or not state_str:
                continue
            cleaned = state_str.strip().lower()
            pct: Optional[int] = (
                None
                if cleaned in ("unavailable", "unknown", "none")
                else _light_state_to_pct(state_str, attrs)
            )
            recs.append((ts, pct))
            if start_dt < ts < end_dt:
                boundaries.add(ts)
        recs.sort(key=lambda item: item[0])
        idx = 0
        cur: Optional[int] = None
        while idx < len(recs) and recs[idx][0] <= start_dt:
            cur = recs[idx][1]
            idx += 1
        leaf_records[eid] = recs
        leaf_idx[eid] = idx
        leaf_cur[eid] = cur

    group_recs: List[Tuple[datetime, int]] = []
    for st in light_entity_states or []:
        state_str, attrs, ts = _extract_state_ts(st)
        if ts is None or not state_str:
            continue
        group_recs.append((ts, _light_state_to_pct(state_str, attrs)))
        if start_dt < ts < end_dt:
            boundaries.add(ts)
    group_recs.sort(key=lambda item: item[0])
    g_idx = 0
    g_cur = 0
    while g_idx < len(group_recs) and group_recs[g_idx][0] <= start_dt:
        g_cur = group_recs[g_idx][1]
        g_idx += 1

    sorted_bounds = sorted(boundaries)
    intervals: List[Tuple[datetime, datetime, int]] = []
    for i in range(len(sorted_bounds) - 1):
        t0 = sorted_bounds[i]
        t1 = sorted_bounds[i + 1]
        if t1 <= t0:
            continue
        for eid in primary_leaves:
            recs = leaf_records[eid]
            idx = leaf_idx[eid]
            while idx < len(recs) and recs[idx][0] <= t0:
                leaf_cur[eid] = recs[idx][1]
                idx += 1
            leaf_idx[eid] = idx
        while g_idx < len(group_recs) and group_recs[g_idx][0] <= t0:
            g_cur = group_recs[g_idx][1]
            g_idx += 1

        avail = [v for v in leaf_cur.values() if v is not None]
        if avail:
            any_on = any(v > 0 for v in avail)
            avg = int(round(sum(avail) / len(avail)))
            pct = 1 if (any_on and avg == 0) else max(0, min(100, avg))
        else:
            pct = g_cur

        if intervals and intervals[-1][2] == pct and intervals[-1][1] == t0:
            intervals[-1] = (intervals[-1][0], t1, pct)
        else:
            intervals.append((t0, t1, pct))

    return intervals


def _bucket_intervals(
    intervals: List[Tuple[datetime, datetime, int]],
    start_dt: datetime,
    end_dt: datetime,
    bucket_sec: int,
    n_buckets: int,
) -> List[int]:
    """Compute time-weighted per-bucket averages from piecewise-constant intervals."""
    series: List[int] = []
    iv_idx = 0
    n_iv = len(intervals)
    for b_idx in range(n_buckets):
        b_start = start_dt + timedelta(seconds=b_idx * bucket_sec)
        b_end = (
            end_dt
            if b_idx == n_buckets - 1
            else start_dt + timedelta(seconds=(b_idx + 1) * bucket_sec)
        )
        b_dur = max(1.0, (b_end - b_start).total_seconds())
        while iv_idx < n_iv and intervals[iv_idx][1] <= b_start:
            iv_idx += 1

        weighted = 0.0
        scan = iv_idx
        while scan < n_iv and intervals[scan][0] < b_end:
            iv_start, iv_end, pct = intervals[scan]
            ov_start = max(b_start, iv_start)
            ov_end = min(b_end, iv_end)
            if ov_end > ov_start and pct > 0:
                weighted += (ov_end - ov_start).total_seconds() * pct
            if iv_end <= b_end:
                iv_idx = scan + 1
            scan += 1

        series.append(max(0, min(100, int(round(weighted / b_dur)))))

    return series


def _bucket_light_brightness(
    states: List[Any],
    start_dt: datetime,
    end_dt: datetime,
    bucket_sec: int,
    n_buckets: int,
) -> Tuple[List[int], float]:
    """Compute time-weighted per-bucket brightness (0-100) and exact lit_hours."""
    intervals = _build_light_intervals(states, start_dt, end_dt)
    lit_sec = sum((t1 - t0).total_seconds() for t0, t1, pct in intervals if pct > 0)
    lit_hours = round(lit_sec / 3600.0, 2)
    series = _bucket_intervals(intervals, start_dt, end_dt, bucket_sec, n_buckets)
    return series, lit_hours


def _compute_room_brightness_stats(
    brightness_sensor_states: List[Any],
    light_entity_states: List[Any],
    primary_leaves: List[str],
    hist_map: Dict[str, List[Any]],
    start_dt: datetime,
    end_dt: datetime,
    bucket_sec: int,
    n_buckets: int,
) -> Tuple[List[int], float, str]:
    """Compute room brightness series (sensor/hybrid/estimated) and unioned lit_hours."""
    group_intervals = _build_light_intervals(light_entity_states, start_dt, end_dt)
    lit_sec = sum((t1 - t0).total_seconds() for t0, t1, pct in group_intervals if pct > 0)
    lit_hours = round(lit_sec / 3600.0, 2)

    sensor_intervals, first_sensor_ts = _build_numeric_pct_intervals(
        brightness_sensor_states, start_dt, end_dt
    )

    if first_sensor_ts is not None and first_sensor_ts <= start_dt and sensor_intervals:
        combined_intervals = sensor_intervals
        brightness_source = "sensor"
    elif first_sensor_ts is not None and start_dt < first_sensor_ts < end_dt and sensor_intervals:
        fallback_intervals = _build_multi_leaf_fallback_intervals(
            hist_map, primary_leaves, light_entity_states, start_dt, first_sensor_ts
        )
        combined_intervals = fallback_intervals + sensor_intervals
        brightness_source = (
            "sensor"
            if (first_sensor_ts - start_dt).total_seconds() <= bucket_sec
            else "hybrid"
        )
    else:
        combined_intervals = _build_multi_leaf_fallback_intervals(
            hist_map, primary_leaves, light_entity_states, start_dt, end_dt
        )
        brightness_source = "estimated"

    series = _bucket_intervals(combined_intervals, start_dt, end_dt, bucket_sec, n_buckets)
    return series, lit_hours, brightness_source


def _compute_entity_lit_hours(
    states: List[Any],
    start_dt: datetime,
    end_dt: datetime,
) -> float:
    """Compute total hours an entity was in the 'on' state over [start_dt, end_dt]."""
    intervals = _build_light_intervals(states, start_dt, end_dt)
    lit_sec = sum((t1 - t0).total_seconds() for t0, t1, pct in intervals if pct > 0)
    return round(lit_sec / 3600.0, 2)


def _compute_mode_timeline(
    states: List[Any],
    start_dt: datetime,
    end_dt: datetime,
    fallback_mode: str = "vacant",
    hours: int = 24,
) -> Tuple[List[Dict[str, Any]], Dict[str, float], int]:
    """Build merged mode segments, exact per-mode durations (sec), and override transition count."""
    records: List[Tuple[datetime, str]] = []
    for st in states or []:
        state_str, _, ts = _extract_state_ts(st)
        cleaned = state_str.strip().lower()
        if ts is None or not cleaned or cleaned in ("unknown", "unavailable", "none"):
            continue
        records.append((ts, cleaned))
    records.sort(key=lambda item: item[0])

    total_sec = max(0.0, (end_dt - start_dt).total_seconds())
    start_ms = int(round(start_dt.timestamp() * 1000))
    end_ms = int(round(end_dt.timestamp() * 1000))

    if not records:
        safe_mode = (fallback_mode or "vacant").strip().lower()
        return (
            [{"start_ms": start_ms, "end_ms": end_ms, "mode": safe_mode}],
            {safe_mode: round(total_sec, 3)},
            0,
        )

    idx = 0
    n_rec = len(records)
    cur_mode: Optional[str] = None
    while idx < n_rec and records[idx][0] <= start_dt:
        cur_mode = records[idx][1]
        idx += 1
    if cur_mode is None:
        cur_mode = records[0][1]

    raw_intervals: List[Tuple[datetime, datetime, str]] = []
    override_events = 0
    cursor = start_dt
    prev_mode = cur_mode

    while idx < n_rec and records[idx][0] < end_dt:
        ev_ts, next_mode = records[idx]
        if ev_ts > cursor:
            raw_intervals.append((cursor, ev_ts, cur_mode))
            cursor = ev_ts
        if next_mode != prev_mode:
            if next_mode == "manual_override":
                override_events += 1
            prev_mode = next_mode
        cur_mode = next_mode
        idx += 1

    # Also catch an event exactly at end_dt for transition counting if distinct
    while idx < n_rec and records[idx][0] == end_dt:
        next_mode = records[idx][1]
        if next_mode != prev_mode:
            if next_mode == "manual_override":
                override_events += 1
            prev_mode = next_mode
        idx += 1

    if cursor < end_dt:
        raw_intervals.append((cursor, end_dt, cur_mode))

    # Merge adjacent identical intervals
    merged_intervals: List[List[Any]] = []
    for t0, t1, mode in raw_intervals:
        if t1 <= t0:
            continue
        if merged_intervals and merged_intervals[-1][2] == mode:
            merged_intervals[-1][1] = t1
        else:
            merged_intervals.append([t0, t1, mode])

    # Exact durations across the window
    mode_durations_sec: Dict[str, float] = {}
    for t0, t1, mode in merged_intervals:
        dur = (t1 - t0).total_seconds()
        mode_durations_sec[mode] = mode_durations_sec.get(mode, 0.0) + dur
    for k in list(mode_durations_sec.keys()):
        mode_durations_sec[k] = round(mode_durations_sec[k], 3)

    # Smooth transient (< 15s) non-override blips on >=24h views for clean timeline rendering
    smoothed = [list(iv) for iv in merged_intervals]
    if hours >= 24 and len(smoothed) > 1:
        changed = True
        while changed and len(smoothed) > 1:
            changed = False
            for i, (t0, t1, mode) in enumerate(smoothed):
                if mode != "manual_override" and (t1 - t0).total_seconds() < 15.0:
                    if i > 0:
                        smoothed[i - 1][1] = t1
                    else:
                        smoothed[i + 1][0] = t0
                    smoothed.pop(i)
                    # Re-merge adjacent identical modes
                    remerged: List[List[Any]] = []
                    for st0, st1, sm in smoothed:
                        if remerged and remerged[-1][2] == sm:
                            remerged[-1][1] = st1
                        else:
                            remerged.append([st0, st1, sm])
                    smoothed = remerged
                    changed = True
                    break

    segments = [
        {
            "start_ms": int(round(t0.timestamp() * 1000)),
            "end_ms": int(round(t1.timestamp() * 1000)),
            "mode": mode,
        }
        for t0, t1, mode in smoothed
    ]
    return segments, mode_durations_sec, override_events


def _compute_daylight_harvest(
    mode_states: List[Any],
    light_states: List[Any],
    start_dt: datetime,
    end_dt: datetime,
    fallback_mode: str = "vacant",
    fallback_light_on: bool = False,
) -> Tuple[float, float]:
    """Compute (occupied_sec, occupied_lights_off_sec) across [start_dt, end_dt]."""
    mode_events: List[Tuple[datetime, str]] = []
    for st in mode_states or []:
        state_str, _, ts = _extract_state_ts(st)
        cleaned = state_str.strip().lower()
        if ts is None or not cleaned or cleaned in ("unknown", "unavailable", "none"):
            continue
        mode_events.append((ts, cleaned))
    mode_events.sort(key=lambda item: item[0])

    light_events: List[Tuple[datetime, bool]] = []
    for st in light_states or []:
        state_str, _, ts = _extract_state_ts(st)
        if ts is None or not state_str:
            continue
        light_events.append((ts, state_str.strip().lower() == "on"))
    light_events.sort(key=lambda item: item[0])

    m_idx = 0
    cur_mode = (fallback_mode or "vacant").strip().lower()
    if mode_events:
        while m_idx < len(mode_events) and mode_events[m_idx][0] <= start_dt:
            cur_mode = mode_events[m_idx][1]
            m_idx += 1
        if m_idx == 0:
            cur_mode = mode_events[0][1]

    l_idx = 0
    cur_light_on = bool(fallback_light_on)
    if light_events:
        while l_idx < len(light_events) and light_events[l_idx][0] <= start_dt:
            cur_light_on = light_events[l_idx][1]
            l_idx += 1

    boundaries = {start_dt, end_dt}
    for ts, _ in mode_events[m_idx:]:
        if start_dt < ts < end_dt:
            boundaries.add(ts)
    for ts, _ in light_events[l_idx:]:
        if start_dt < ts < end_dt:
            boundaries.add(ts)

    sorted_bounds = sorted(boundaries)
    occupied_sec = 0.0
    occupied_lights_off_sec = 0.0

    for i in range(len(sorted_bounds) - 1):
        t0 = sorted_bounds[i]
        t1 = sorted_bounds[i + 1]
        while m_idx < len(mode_events) and mode_events[m_idx][0] <= t0:
            cur_mode = mode_events[m_idx][1]
            m_idx += 1
        while l_idx < len(light_events) and light_events[l_idx][0] <= t0:
            cur_light_on = light_events[l_idx][1]
            l_idx += 1

        dt_sec = (t1 - t0).total_seconds()
        if cur_mode == "occupied" and dt_sec > 0:
            occupied_sec += dt_sec
            if not cur_light_on:
                occupied_lights_off_sec += dt_sec

    return round(occupied_sec, 3), round(occupied_lights_off_sec, 3)


def _compute_night_bands(
    sun_states: List[Any],
    start_dt: datetime,
    end_dt: datetime,
) -> List[Dict[str, int]]:
    """Extract below-horizon intervals from sun.sun history clipped to [start_dt, end_dt]."""
    events: List[Tuple[datetime, str]] = []
    for st in sun_states or []:
        state_str, _, ts = _extract_state_ts(st)
        cleaned = state_str.strip().lower()
        if ts is None or cleaned not in ("below_horizon", "above_horizon"):
            continue
        events.append((ts, cleaned))
    events.sort(key=lambda item: item[0])

    if not events:
        return []

    idx = 0
    n_ev = len(events)
    cur_state: Optional[str] = None
    while idx < n_ev and events[idx][0] <= start_dt:
        cur_state = events[idx][1]
        idx += 1
    if cur_state is None:
        # Infer state prior to first transition within window
        cur_state = "above_horizon" if events[0][1] == "below_horizon" else "below_horizon"

    bands: List[Dict[str, int]] = []
    cursor = start_dt
    while idx < n_ev and events[idx][0] < end_dt:
        ev_ts, next_state = events[idx]
        if ev_ts > cursor and cur_state == "below_horizon":
            s_ms = int(round(cursor.timestamp() * 1000))
            e_ms = int(round(ev_ts.timestamp() * 1000))
            if bands and bands[-1]["end_ms"] == s_ms:
                bands[-1]["end_ms"] = e_ms
            else:
                bands.append({"start_ms": s_ms, "end_ms": e_ms})
        if ev_ts > cursor:
            cursor = ev_ts
        cur_state = next_state
        idx += 1

    if cursor < end_dt and cur_state == "below_horizon":
        s_ms = int(round(cursor.timestamp() * 1000))
        e_ms = int(round(end_dt.timestamp() * 1000))
        if bands and bands[-1]["end_ms"] == s_ms:
            bands[-1]["end_ms"] = e_ms
        else:
            bands.append({"start_ms": s_ms, "end_ms": e_ms})

    return bands


def _compute_lights_on_timeline(
    hist_map: Dict[str, List[Any]],
    light_ids: List[str],
    start_dt: datetime,
    end_dt: datetime,
    bucket_sec: int,
    n_buckets: int,
) -> Dict[str, Any]:
    """Compute per-bucket peak concurrent lights ON across all tracked lights."""
    unique_lights = list(dict.fromkeys(eid for eid in light_ids if eid))
    delta_events: List[Tuple[datetime, int]] = []
    active = 0

    for eid in unique_lights:
        states = hist_map.get(eid) or []
        per_light: List[Tuple[datetime, bool]] = []
        for st in states:
            state_str, _, ts = _extract_state_ts(st)
            if ts is None or not state_str:
                continue
            per_light.append((ts, state_str.strip().lower() == "on"))
        per_light.sort(key=lambda item: item[0])

        idx = 0
        was_on = False
        while idx < len(per_light) and per_light[idx][0] <= start_dt:
            was_on = per_light[idx][1]
            idx += 1
        if was_on:
            active += 1

        while idx < len(per_light) and per_light[idx][0] < end_dt:
            ev_ts, is_on = per_light[idx]
            if is_on != was_on:
                delta_events.append((ev_ts, 1 if is_on else -1))
                was_on = is_on
            idx += 1

    delta_events.sort(key=lambda item: item[0])
    ev_idx = 0
    n_ev = len(delta_events)

    counts: List[int] = []
    total_weighted_sec = 0.0
    for b_idx in range(n_buckets):
        b_start = start_dt + timedelta(seconds=b_idx * bucket_sec)
        b_end = (
            end_dt
            if b_idx == n_buckets - 1
            else start_dt + timedelta(seconds=(b_idx + 1) * bucket_sec)
        )
        while ev_idx < n_ev and delta_events[ev_idx][0] <= b_start:
            active = max(0, active + delta_events[ev_idx][1])
            ev_idx += 1

        b_peak = active
        cursor = b_start
        while ev_idx < n_ev and delta_events[ev_idx][0] < b_end:
            ev_ts, delta = delta_events[ev_idx]
            if ev_ts > cursor:
                total_weighted_sec += active * (ev_ts - cursor).total_seconds()
                cursor = ev_ts
            active = max(0, active + delta)
            if active > b_peak:
                b_peak = active
            ev_idx += 1

        if b_end > cursor:
            total_weighted_sec += active * (b_end - cursor).total_seconds()

        counts.append(max(0, b_peak))

    window_sec = max(1.0, (end_dt - start_dt).total_seconds())
    return {
        "counts": counts,
        "peak_on": max(counts) if counts else 0,
        "avg_on": round(total_weighted_sec / window_sec, 1),
        "total_tracked": len(unique_lights),
    }


def _build_sun_pref_curve(
    seed_lux: float, user_prefs: List[Dict[str, Any]]
) -> List[List[float]]:
    """Evaluate blended target lux across sun elevations -30..70 degrees."""
    return [
        [
            float(elev),
            round(calculate_learned_target_lux(seed_lux, user_prefs, float(elev), None), 1),
        ]
        for elev in range(-30, 75, 5)
    ]


@websocket_api.websocket_command(
    {
        vol.Required("type"): f"{DOMAIN}/get_stats",
        vol.Optional("hours", default=24): vol.All(vol.Coerce(int), vol.In([6, 24, 168])),
        vol.Optional("light_entities", default=[]): [str],
    }
)
@websocket_api.async_response
async def ws_get_stats(
    hass: HomeAssistant,
    connection: websocket_api.ActiveConnection,
    msg: Dict[str, Any],
) -> None:
    """Return Recorder-backed historical lighting analytics and learned sun preferences."""
    engine: Optional[PassableLightingEngine] = hass.data.get(DOMAIN, {}).get("engine")
    if not engine:
        connection.send_error(
            msg["id"], "not_found", "Passable Smart Light Engine is not loaded."
        )
        return

    hours = int(msg.get("hours", 24))
    bucket_map = {6: (72, 300), 24: (96, 900), 168: (168, 3600)}
    n_buckets, bucket_sec = bucket_map.get(hours, (96, 900))

    end_dt = dt_util.utcnow()
    start_dt = end_dt - timedelta(hours=hours)
    start_ms = int(round(start_dt.timestamp() * 1000))
    end_ms = int(round(end_dt.timestamp() * 1000))
    timestamps_ms = [
        int(round((start_dt + timedelta(seconds=(i + 0.5) * bucket_sec)).timestamp() * 1000))
        for i in range(n_buckets)
    ]

    try:
        ent_reg = er.async_get(hass)
    except Exception:
        ent_reg = None

    sun_state = hass.states.get("sun.sun")
    elev = _safe_float(sun_state.attributes.get("elevation")) if sun_state else 0.0
    elev = elev if elev is not None else 0.0
    azim = (
        _safe_float(sun_state.attributes.get("azimuth"))
        if sun_state and "azimuth" in sun_state.attributes
        else None
    )

    store = engine.store
    learning_data = store.data

    # Collect entities to query in Query 1 (room telemetry + sun.sun)
    room_meta: List[Dict[str, Any]] = []
    query1_entities: List[str] = ["sun.sun"]
    for room_id, ctrl in sorted(
        engine.controllers.items(),
        key=lambda item: item[0].replace("_", " ").lower(),
    ):
        entry_data = ctrl.entry_data
        light_entity = entry_data.get(CONF_LIGHT_ENTITY)
        lux_sensor = entry_data.get(CONF_LUX_SENSOR)
        target_lux_sensor = _resolve_entity_id(
            ent_reg, "sensor", f"{DOMAIN}_{room_id}_target_lux_sensor"
        )
        active_mode_sensor = _resolve_entity_id(
            ent_reg, "sensor", f"{DOMAIN}_{room_id}_active_mode"
        )
        brightness_sensor = _resolve_entity_id(
            ent_reg, "sensor", f"{DOMAIN}_{room_id}_brightness"
        )
        for eid in (
            lux_sensor,
            target_lux_sensor,
            active_mode_sensor,
            brightness_sensor,
            light_entity,
        ):
            if eid and eid not in query1_entities:
                query1_entities.append(eid)

        sec_lights = entry_data.get(CONF_SECONDARY_LIGHTS, DEFAULT_SECONDARY_LIGHTS) or []
        if isinstance(sec_lights, str):
            sec_lights = [sec_lights] if sec_lights else []
        primary_leaves = (
            list(dict.fromkeys(get_light_members(hass, light_entity)))
            if light_entity
            else []
        )
        secondary_leaves = [
            m
            for m in dict.fromkeys(
                member
                for sec in sec_lights
                if sec
                for member in get_light_members(hass, sec)
            )
            if m not in primary_leaves
        ]
        leaf_lights = list(dict.fromkeys(primary_leaves + secondary_leaves))

        room_meta.append(
            {
                "room_id": room_id,
                "ctrl": ctrl,
                "entry_data": entry_data,
                "light_entity": light_entity,
                "primary_leaves": primary_leaves,
                "secondary_leaves": secondary_leaves,
                "leaf_lights": leaf_lights,
                "lux_sensor": lux_sensor,
                "target_lux_sensor": target_lux_sensor,
                "active_mode_sensor": active_mode_sensor,
                "brightness_sensor": brightness_sensor,
            }
        )

    req_lights = [
        eid
        for eid in dict.fromkeys(msg.get("light_entities") or [])
        if isinstance(eid, str) and eid.startswith("light.")
    ][:120]
    if not req_lights:
        fallback_lights: List[str] = []
        for rm in room_meta:
            for lid in rm["leaf_lights"] or ([rm["light_entity"]] if rm["light_entity"] else []):
                if lid and lid not in fallback_lights:
                    fallback_lights.append(lid)
        req_lights = fallback_lights[:120]

    room_leaf_lights: List[str] = []
    for rm in room_meta:
        for lid in rm["leaf_lights"]:
            if lid and lid not in room_leaf_lights:
                room_leaf_lights.append(lid)

    extra_lights = [
        eid
        for eid in dict.fromkeys(room_leaf_lights + req_lights)
        if eid not in query1_entities
    ][:150]

    hist_map: Dict[str, List[Any]] = {}
    recorder_available = True

    def _fetch_room_history() -> Dict[str, List[Any]]:
        return history.get_significant_states(
            hass,
            start_time=start_dt,
            end_time=end_dt,
            entity_ids=query1_entities,
            include_start_time_state=True,
            significant_changes_only=False,
        )

    def _fetch_extra_lights_history() -> Dict[str, List[Any]]:
        try:
            return history.get_significant_states(
                hass,
                start_time=start_dt,
                end_time=end_dt,
                entity_ids=extra_lights,
                include_start_time_state=True,
                significant_changes_only=True,
                no_attributes=True,
            )
        except TypeError:
            return history.get_significant_states(
                hass,
                start_time=start_dt,
                end_time=end_dt,
                entity_ids=extra_lights,
                include_start_time_state=True,
                significant_changes_only=True,
            )

    try:
        rec = recorder.get_instance(hass)
        if query1_entities:
            q1_res = await rec.async_add_executor_job(_fetch_room_history)
            if isinstance(q1_res, dict):
                hist_map.update(q1_res)
        if extra_lights:
            q2_res = await rec.async_add_executor_job(_fetch_extra_lights_history)
            if isinstance(q2_res, dict):
                hist_map.update(q2_res)
    except Exception as err:
        _LOGGER.debug("PassableSmartLighting: Recorder stats query unavailable: %s", err)
        recorder_available = False

    sun_states = hist_map.get("sun.sun") or ([sun_state] if sun_state else [])
    night_bands = _compute_night_bands(sun_states, start_dt, end_dt)

    floors_dict: Dict[str, str] = {}
    rooms_stats: List[Dict[str, Any]] = []
    total_active_sec = 0.0
    total_override_sec = 0.0
    total_override_events = 0
    total_occupied_sec = 0.0
    total_occupied_off_sec = 0.0
    total_pref_samples = 0

    for rm in room_meta:
        room_id = rm["room_id"]
        ctrl = rm["ctrl"]
        entry_data = rm["entry_data"]
        light_entity = rm["light_entity"]
        lux_sensor = rm["lux_sensor"]
        target_lux_sensor = rm["target_lux_sensor"]
        active_mode_sensor = rm["active_mode_sensor"]
        brightness_sensor = rm["brightness_sensor"]

        floor_id, floor_name = _resolve_room_floor(hass, light_entity)
        if floor_id:
            floors_dict.setdefault(floor_id, floor_name or floor_id)

        seed_lux = float(entry_data.get(CONF_TARGET_LUX, DEFAULT_TARGET_LUX))
        user_prefs = learning_data.get("user_prefs", {}).get(room_id, [])
        blended_target_lux = round(
            calculate_learned_target_lux(seed_lux, user_prefs, elev, azim), 1
        )
        curves = learning_data.get("room_curves", {}).get(room_id, {})

        live_mode = compute_room_active_mode(hass, engine, ctrl)
        live_light_st = hass.states.get(light_entity) if light_entity else None
        is_light_on = bool(live_light_st and live_light_st.state == "on")

        smoothed_lux = (
            engine.get_smoothed_lux_optional(room_id, lux_sensor)
            if lux_sensor
            else None
        )
        ambient_lux = round(smoothed_lux, 1) if smoothed_lux is not None else None
        if ambient_lux is None and lux_sensor:
            raw_lux_st = hass.states.get(lux_sensor)
            ambient_lux = _safe_float(raw_lux_st.state) if raw_lux_st else None
            if ambient_lux is not None:
                ambient_lux = round(ambient_lux, 1)

        if lux_sensor:
            lux_states = hist_map.get(lux_sensor) or (
                [hass.states.get(lux_sensor)] if hass.states.get(lux_sensor) else []
            )
            lux_series, lux_min, lux_avg, lux_max = _bucket_numeric_series(
                lux_states, start_dt, end_dt, bucket_sec, n_buckets
            )
        else:
            lux_series = [None] * n_buckets
            lux_min = lux_avg = lux_max = None

        tgt_states = hist_map.get(target_lux_sensor) if target_lux_sensor else []
        target_lux_series, _, _, _ = _bucket_numeric_series(
            tgt_states or [], start_dt, end_dt, bucket_sec, n_buckets
        )
        if all(v is None for v in target_lux_series):
            target_lux_series = [blended_target_lux] * n_buckets

        light_states = hist_map.get(light_entity) if light_entity else []
        if not light_states and live_light_st:
            light_states = [live_light_st]
        brightness_states = hist_map.get(brightness_sensor) if brightness_sensor else []
        if not brightness_states and brightness_sensor:
            live_bright_st = hass.states.get(brightness_sensor)
            if live_bright_st is not None:
                brightness_states = [live_bright_st]
        for lid in rm["primary_leaves"]:
            if lid not in hist_map:
                cur_lid_st = hass.states.get(lid)
                if cur_lid_st is not None:
                    hist_map[lid] = [cur_lid_st]
        brightness_series, lit_hours, brightness_source = _compute_room_brightness_stats(
            brightness_states or [],
            light_states or [],
            rm["primary_leaves"],
            hist_map,
            start_dt,
            end_dt,
            bucket_sec,
            n_buckets,
        )

        media_prefs = learning_data.get("media_prefs", {}).get(room_id, [])
        late_night_prefs = learning_data.get("late_night_prefs", {}).get(room_id, [])
        media_seed = int(entry_data.get("media_seed_pct", DEFAULT_MEDIA_SEED_PCT))
        late_night_seed = int(entry_data.get("late_night_pct", DEFAULT_LATE_NIGHT_PCT))
        media_learn = bool(
            entry_data.get(CONF_MEDIA_LEARN_PREFS, DEFAULT_MEDIA_LEARN_PREFS)
        )
        late_night_learn = bool(
            entry_data.get(CONF_LATE_NIGHT_LEARN_PREFS, DEFAULT_LATE_NIGHT_LEARN_PREFS)
        )
        media_target_pct = (
            int(sum(media_prefs) / len(media_prefs))
            if media_learn and media_prefs
            else media_seed
        )
        late_night_target_pct = (
            int(sum(late_night_prefs) / len(late_night_prefs))
            if late_night_learn and late_night_prefs
            else late_night_seed
        )
        media_respect_ambient_lux = bool(
            entry_data.get(
                CONF_MEDIA_RESPECT_AMBIENT_LUX, DEFAULT_MEDIA_RESPECT_AMBIENT_LUX
            )
        )

        fixtures: List[Dict[str, Any]] = []
        for role, role_leaves in (
            ("primary", rm["primary_leaves"]),
            ("secondary", rm["secondary_leaves"]),
        ):
            for lid in role_leaves:
                f_st = hass.states.get(lid)
                f_hist = hist_map.get(lid)
                if not f_hist and f_st is not None:
                    f_hist = [f_st]
                f_lit_hours = _compute_entity_lit_hours(f_hist or [], start_dt, end_dt)
                f_is_on = bool(f_st and f_st.state == "on")
                f_pct = (
                    _light_state_to_pct(f_st.state, dict(f_st.attributes))
                    if f_st
                    else 0
                )
                f_name = (
                    str(f_st.attributes.get("friendly_name")).strip()
                    if f_st and f_st.attributes.get("friendly_name")
                    else lid.split(".", 1)[-1].replace("_", " ").title()
                )
                fixtures.append(
                    {
                        "entity_id": lid,
                        "name": f_name,
                        "role": role,
                        "lit_hours": f_lit_hours,
                        "is_on": f_is_on,
                        "brightness_pct": f_pct,
                    }
                )

        mode_states = hist_map.get(active_mode_sensor) if active_mode_sensor else []
        mode_segments, mode_durations_sec, override_events = _compute_mode_timeline(
            mode_states or [], start_dt, end_dt, fallback_mode=live_mode, hours=hours
        )
        mode_hours = {
            m: round(dur / 3600.0, 2) for m, dur in mode_durations_sec.items() if dur > 0
        }

        override_sec = mode_durations_sec.get("manual_override", 0.0)
        override_hours = round(override_sec / 3600.0, 2)
        room_active_sec = sum(
            dur
            for m, dur in mode_durations_sec.items()
            if m not in ("vacant", "disabled", "forced_off", "frozen")
        )
        lit_sec = lit_hours * 3600.0
        denom_sec = room_active_sec if room_active_sec > 0 else lit_sec
        if denom_sec > 0:
            auto_pct = round(max(0.0, min(100.0, 100.0 * (1.0 - override_sec / denom_sec))), 1)
        else:
            auto_pct = 100.0 if override_sec == 0 else 0.0

        total_active_sec += denom_sec
        total_override_sec += override_sec
        total_override_events += override_events

        occ_sec, occ_off_sec = _compute_daylight_harvest(
            mode_states or [],
            light_states or [],
            start_dt,
            end_dt,
            fallback_mode=live_mode,
            fallback_light_on=is_light_on,
        )
        daylight_harvest_pct = (
            round(100.0 * occ_off_sec / occ_sec, 1) if occ_sec > 0 else None
        )
        if lux_sensor and occ_sec > 0:
            total_occupied_sec += occ_sec
            total_occupied_off_sec += occ_off_sec

        samples = []
        for pref in user_prefs:
            if not isinstance(pref, Mapping):
                continue
            p_elev = _safe_float(pref.get("sun_elev"))
            p_lux = _safe_float(pref.get("preferred_lux"))
            if p_elev is None or p_lux is None:
                continue
            p_azim = _safe_float(pref.get("sun_azimuth"))
            samples.append(
                {
                    "elev": round(p_elev, 1),
                    "azim": round(p_azim, 1) if p_azim is not None else None,
                    "lux": round(p_lux, 1),
                }
            )
        total_pref_samples += len(samples)

        room_name = (
            str(entry_data.get(CONF_ROOM_NAME) or "").strip()
            or room_id.replace("_", " ").title()
        )
        rooms_stats.append(
            {
                "room_id": room_id,
                "name": room_name,
                "floor_id": floor_id,
                "floor_name": floor_name,
                "light_entity": light_entity,
                "lux_sensor": lux_sensor,
                "has_lux_sensor": bool(lux_sensor),
                "active_mode": live_mode,
                "is_light_on": is_light_on,
                "ambient_lux": ambient_lux,
                "seed_target_lux": int(round(seed_lux)),
                "blended_target_lux": blended_target_lux,
                "lux_series": lux_series,
                "target_lux_series": target_lux_series,
                "brightness_series": brightness_series,
                "brightness_source": brightness_source,
                "live_brightness_pct": compute_room_effective_brightness_pct(
                    hass, light_entity
                ),
                "media_target_pct": media_target_pct,
                "late_night_target_pct": late_night_target_pct,
                "media_respect_ambient_lux": media_respect_ambient_lux,
                "fixtures": fixtures,
                "mode_segments": mode_segments,
                "mode_hours": mode_hours,
                "lit_hours": lit_hours,
                "override_events": override_events,
                "override_hours": override_hours,
                "auto_pct": auto_pct,
                "daylight_harvest_pct": daylight_harvest_pct,
                "lux_min": lux_min,
                "lux_avg": lux_avg,
                "lux_max": lux_max,
                "curve_points_count": len(curves),
                "sun_prefs": {
                    "seed_lux": int(round(seed_lux)),
                    "blended_lux": blended_target_lux,
                    "samples": samples,
                    "curve": _build_sun_pref_curve(seed_lux, user_prefs),
                },
            }
        )

    # Whole-home lights ON timeline
    # Include fallback current states for lights with empty recorder history
    for eid in req_lights:
        if eid not in hist_map:
            cur_st = hass.states.get(eid)
            if cur_st is not None:
                hist_map[eid] = [cur_st]
    lights_on_timeline = _compute_lights_on_timeline(
        hist_map, req_lights, start_dt, end_dt, bucket_sec, n_buckets
    )

    busiest_room = max(rooms_stats, key=lambda r: r["lit_hours"], default=None)
    busiest_hours = busiest_room["lit_hours"] if busiest_room else 0.0

    try:
        summary_payload = compute_engine_summary(hass, engine)
    except Exception:
        summary_payload = {}

    if total_active_sec > 0:
        overall_auto_pct = round(
            max(0.0, min(100.0, 100.0 * (1.0 - total_override_sec / total_active_sec))),
            1,
        )
    else:
        overall_auto_pct = 100.0 if total_override_sec == 0 else 0.0

    overall_daylight_pct = (
        round(100.0 * total_occupied_off_sec / total_occupied_sec, 1)
        if total_occupied_sec > 0
        else None
    )

    floors_list = [
        {"id": fid, "name": fname}
        for fid, fname in sorted(floors_dict.items(), key=lambda item: item[1].lower())
    ]

    connection.send_result(
        msg["id"],
        {
            "hours": hours,
            "start_ms": start_ms,
            "end_ms": end_ms,
            "bucket_sec": bucket_sec,
            "timestamps_ms": timestamps_ms,
            "recorder_available": recorder_available,
            "current_sun_elev": round(elev, 1),
            "current_sun_azim": round(azim, 1) if azim is not None else None,
            "night_bands": night_bands,
            "floors": floors_list,
            "kpis": {
                "total_lit_hours": round(sum(r["lit_hours"] for r in rooms_stats), 1),
                "busiest_room_name": (
                    busiest_room["name"] if busiest_room and busiest_hours > 0 else None
                ),
                "busiest_room_hours": round(busiest_hours, 1),
                "auto_pct": overall_auto_pct,
                "override_events": total_override_events,
                "override_hours": round(total_override_sec / 3600.0, 1),
                "daylight_harvest_pct": overall_daylight_pct,
                "calibrated_rooms": sum(
                    1 for r in rooms_stats if r["curve_points_count"] > 0
                ),
                "total_rooms": len(rooms_stats),
                "total_pref_samples": total_pref_samples,
                "current_circadian_kelvin": summary_payload.get("current_circadian_kelvin"),
            },
            "lights_on_timeline": lights_on_timeline,
            "rooms": rooms_stats,
        },
    )
