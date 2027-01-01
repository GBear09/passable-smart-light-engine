"""Core algorithmic lighting engine for Passable Smart Light Engine."""

import asyncio
from collections.abc import Mapping
from datetime import datetime, time as dtime, timedelta
import logging
import math
import time
from typing import Any, Callable, Dict, List, Optional, Set, Tuple, Union

from homeassistant.core import CALLBACK_TYPE, Context, Event, HomeAssistant, State, callback
from homeassistant.helpers.event import (
    async_call_later,
    async_track_point_in_time,
    async_track_state_change_event,
    async_track_time_change,
    async_track_time_interval,
)
import homeassistant.util.dt as dt_util

from .const import (
    ACTIVE_STATES,
    BRIGHTNESS_HYSTERESIS_PCT,
    CONF_BYPASS_FREEZE_ENTITIES,
    CONF_BYPASS_OFF_ENTITIES,
    CONF_CIRCADIAN_ENABLED,
    CONF_IGNORE_MAX_BRIGHTNESS_OVERRIDE,
    CONF_LIGHT_ENTITY,
    CONF_LUX_SENSOR,
    CONF_MANUAL_OVERRIDE_ENTITY,
    CONF_MAX_COLOR_TEMP,
    CONF_MEDIA_ENTITIES,
    CONF_MEDIA_LEARN_PREFS,
    CONF_MEDIA_RESPECT_AMBIENT_LUX,
    CONF_LATE_NIGHT_CONDITION_TYPE,
    CONF_LATE_NIGHT_LEARN_PREFS,
    CONF_LATE_NIGHT_ENABLED,
    CONF_LATE_NIGHT_ENTITY_STATES,
    CONF_LATE_NIGHT_START_ENTITY,
    CONF_LATE_NIGHT_STOP_ENTITY,
    CONF_MIN_COLOR_TEMP,
    CONF_NOTIFICATION_BRIGHTNESS_PCT,
    CONF_NOTIFICATION_COLOR,
    CONF_NOTIFICATION_LIGHT_ENABLED,
    CONF_NOTIFICATION_LIGHT_ENTITY,
    CONF_NOTIFICATION_PRESENCE_GATED,
    CONF_NOTIFICATION_SUPPRESSION_ENTITIES,
    CONF_NOTIFICATION_TRIGGER_ENTITY,
    CONF_POWER_GRID_ENTITY,
    CONF_PRESENCE_ENTITIES,
    CONF_PRESENCE_TIMEOUT_MIN,
    CONF_ROOM_ID,
    CONF_SECONDARY_LIGHTS,
    CONF_SETTLING_COOLDOWN_SEC,
    CONF_SUPPRESS_MAIN_WHEN_SECONDARY_ON,
    CONF_TIMEOUT_SCALE_ENTITIES,
    CONF_TIMEOUT_SCALE_FACTOR,
    DEFAULT_CIRCADIAN_ENABLED,
    DEFAULT_CIRCADIAN_MIN_DELTA_KELVIN,
    DEFAULT_CIRCADIAN_TRANSITION_SEC,
    DEFAULT_CIRCADIAN_UPDATE_INTERVAL_SEC,
    DEFAULT_IGNORE_MAX_BRIGHTNESS_OVERRIDE,
    DEFAULT_LATE_NIGHT_ACTIVE_STATES,
    DEFAULT_LATE_NIGHT_CONDITION_TYPE,
    DEFAULT_LATE_NIGHT_ENABLED,
    DEFAULT_LATE_NIGHT_LEARN_PREFS,
    DEFAULT_LATE_NIGHT_PCT,
    DEFAULT_LATE_NIGHT_START_TIME,
    DEFAULT_LATE_NIGHT_STOP_TIME,
    DEFAULT_LUX_RATIO,
    DEFAULT_MAX_COLOR_TEMP,
    DEFAULT_MEDIA_LEARN_PREFS,
    DEFAULT_MEDIA_RESPECT_AMBIENT_LUX,
    DEFAULT_MEDIA_SEED_PCT,
    DEFAULT_MESH_SETTLE_SEC,
    DEFAULT_MIN_COLOR_TEMP,
    DEFAULT_MIN_OCCUPIED_PCT,
    DEFAULT_NOTIFICATION_BRIGHTNESS_PCT,
    DEFAULT_NOTIFICATION_COLOR,
    DEFAULT_NOTIFICATION_LIGHT_ENABLED,
    DEFAULT_NOTIFICATION_PRESENCE_GATED,
    DEFAULT_NOTIFICATION_SUPPRESSION_ENTITIES,
    DEFAULT_OVERRIDE_TIMEOUT_MIN,
    DEFAULT_POWER_GRID_ENTITY,
    DEFAULT_PRESENCE_TIMEOUT_MIN,
    DEFAULT_SECONDARY_LIGHTS,
    DEFAULT_SETTLING_COOLDOWN_SEC,
    DEFAULT_SUPPRESS_MAIN_WHEN_SECONDARY_ON,
    DEFAULT_TARGET_LUX,
    DEFAULT_TIMEOUT_SCALE_ENTITIES,
    DEFAULT_TIMEOUT_SCALE_FACTOR,
    DOMAIN,
    DWELL_TIME_SEC,
    ECHO_CONVERGENCE_SETTLE_SEC,
    ECHO_GUARD_TOLERANCE_PCT,
    ECHO_GUARD_WINDOW_SEC,
    LATE_NIGHT_MODE_DATETIME_HELPER,
    LATE_NIGHT_MODE_ENTITY_STATE,
    LATE_NIGHT_MODE_FIXED_TIME,
    LUX_ADJUST_RATE_LIMIT_SEC,
    LUX_DEADBAND_PCT,
    MAX_CLOSED_LOOP_TRIM_PCT,
    MIN_LUX_DEADBAND,
    MIN_VISIBLE_PCT,
    MODE_HOLIDAY,
    MODE_NOTIFICATION,
    MODE_PRESENCE_SIMULATION,
    OUTAGE_CLAMP_TOLERANCE_PCT,
    OVERRIDE_FADE_TRANSITION_SEC,
    SENSOR_DEBOUNCE_SEC,
    SEVERE_LUX_DEFICIT_THRESHOLD,
    STAGGERED_TURN_ON_WINDOW_SEC,
    STARTUP_SETTLE_SEC,
    TURN_ON_SETTLE_DEBOUNCE_SEC,
)
from .storage import LearningDataStore

_LOGGER = logging.getLogger(__name__)


def safe_get_state(hass: HomeAssistant, entity_id: Optional[str], default: Any = 0) -> Any:
    """Safely fetch an entity state or attribute."""
    if not entity_id or not isinstance(entity_id, str):
        return default
    try:
        st = hass.states.get(entity_id)
        if st and st.state not in (None, "unknown", "unavailable"):
            return st.state
        return default
    except Exception:
        return default


def normalize_late_night_mode(data: Mapping[str, Any]) -> str:
    """Normalize legacy or explicit late-night trigger mode into one of the 3 explicit modes."""
    raw = str(data.get(CONF_LATE_NIGHT_CONDITION_TYPE, DEFAULT_LATE_NIGHT_CONDITION_TYPE) or "").strip().lower()
    if raw in (LATE_NIGHT_MODE_FIXED_TIME, LATE_NIGHT_MODE_DATETIME_HELPER, LATE_NIGHT_MODE_ENTITY_STATE):
        return raw
    if raw == "time":
        if data.get("late_night_start_entity") or data.get("late_night_stop_entity"):
            return LATE_NIGHT_MODE_DATETIME_HELPER
        return LATE_NIGHT_MODE_FIXED_TIME
    return LATE_NIGHT_MODE_FIXED_TIME


def parse_time_string(t_str: Any, default_val: dtime) -> dtime:
    """Parse HH:MM[:SS] or 'YYYY-MM-DD HH:MM[:SS]' into a time object."""
    if not t_str or not isinstance(t_str, str):
        return default_val
    cleaned = t_str.strip()
    if not cleaned:
        return default_val
    time_token = cleaned.split()[-1]
    if "T" in time_token:
        time_token = time_token.split("T")[-1]
    try:
        parts = [int(p) for p in time_token.split(":")]
        if len(parts) == 2:
            return dtime(parts[0], parts[1])
        if len(parts) >= 3:
            return dtime(parts[0], parts[1], parts[2])
    except Exception:
        pass
    return default_val


def get_light_members(hass: HomeAssistant, light_entity: str) -> List[str]:
    """Return leaf light entities if light_entity is a group, else [light_entity]."""
    if not light_entity:
        return []
    st = hass.states.get(light_entity)
    if not st:
        return [light_entity]
    members = st.attributes.get("entity_id")
    if isinstance(members, (list, tuple)) and members:
        expanded: List[str] = []
        for m in members:
            if isinstance(m, str):
                expanded.extend(get_light_members(hass, m))
        return expanded if expanded else [light_entity]
    return [light_entity]


def compute_room_effective_brightness_pct(
    hass: HomeAssistant, light_entity: Optional[str]
) -> int:
    """Compute effective room brightness (0-100%) across available primary leaf fixtures."""
    if not light_entity:
        return 0

    def _state_pct(st: Optional[State]) -> Optional[int]:
        if not st or st.state in ("unavailable", "unknown", "none"):
            return None
        if st.state != "on":
            return 0
        raw_b = st.attributes.get("brightness")
        if raw_b is not None:
            try:
                return max(1, min(100, int(round((float(raw_b) / 255.0) * 100.0))))
            except (ValueError, TypeError):
                pass
        raw_bp = st.attributes.get("brightness_pct")
        if raw_bp is not None:
            try:
                return max(1, min(100, int(round(float(raw_bp)))))
            except (ValueError, TypeError):
                pass
        return 100

    members = get_light_members(hass, light_entity)
    pcts: List[int] = []
    any_on = False
    for member in members:
        pct = _state_pct(hass.states.get(member))
        if pct is None:
            continue
        pcts.append(pct)
        if pct > 0:
            any_on = True

    if pcts:
        avg = int(round(sum(pcts) / len(pcts)))
        if any_on and avg == 0:
            return 1
        return max(0, min(100, avg))

    fallback = _state_pct(hass.states.get(light_entity))
    return fallback if fallback is not None else 0


def get_circadian_temp(
    hass: HomeAssistant, min_temp: int = DEFAULT_MIN_COLOR_TEMP, max_temp: int = DEFAULT_MAX_COLOR_TEMP
) -> int:
    """Calculate circadian color temperature (Kelvin) based on sun elevation with raised-cosine smoothing."""
    try:
        sun_state = hass.states.get("sun.sun")
        elev = float(sun_state.attributes.get("elevation", 0)) if sun_state else 0.0
    except Exception:
        elev = 0.0

    low_k = min(int(min_temp), int(max_temp))
    high_k = max(int(min_temp), int(max_temp))

    # Smooth raised-cosine curve across civil twilight (-6° to 60°)
    norm = max(0.0, min(1.0, (elev + 6.0) / 66.0))
    factor = 0.5 * (1.0 - math.cos(math.pi * norm))
    return int(round(low_k + factor * (high_k - low_k)))


def clamp_kelvin_for_entity(
    hass: HomeAssistant, entity_id: Union[str, List[str]], target_kelvin: int
) -> Optional[int]:
    """Clamp target Kelvin to the physical limits of target light(s), or return None if color_temp unsupported."""
    entities = [entity_id] if isinstance(entity_id, str) else list(entity_id)
    expanded: List[str] = []
    for ent in entities:
        if ent:
            expanded.extend(get_light_members(hass, ent))
    if not expanded:
        expanded = [e for e in entities if e]

    any_supports_ct = False
    any_state_found = False
    low_bound = 1500
    high_bound = 9000

    for ent in expanded:
        st = hass.states.get(ent)
        if not st:
            continue
        any_state_found = True
        attrs = st.attributes
        modes = [str(m).lower() for m in (attrs.get("supported_color_modes") or [])]
        if modes and "color_temp" not in modes:
            continue
        any_supports_ct = True

        min_k = attrs.get("min_color_temp_kelvin")
        max_k = attrs.get("max_color_temp_kelvin")
        if min_k is None and attrs.get("max_mireds"):
            try:
                min_k = int(1000000 / float(attrs["max_mireds"]))
            except (ValueError, TypeError, ZeroDivisionError):
                min_k = None
        if max_k is None and attrs.get("min_mireds"):
            try:
                max_k = int(1000000 / float(attrs["min_mireds"]))
            except (ValueError, TypeError, ZeroDivisionError):
                max_k = None

        if min_k is not None:
            low_bound = max(low_bound, int(min_k))
        if max_k is not None:
            high_bound = min(high_bound, int(max_k))

    if any_state_found and not any_supports_ct:
        return None
    if low_bound > high_bound:
        low_bound, high_bound = high_bound, low_bound
    return max(low_bound, min(high_bound, int(target_kelvin)))


def get_expected_lux(curve: Dict[str, Any], pct: float, default_lux_ratio: float = DEFAULT_LUX_RATIO) -> float:
    """Calculate expected room lux for a given dimmer percentage based on learned curve."""
    if not curve:
        return float(pct) * float(default_lux_ratio)

    pts: List[Tuple[float, float]] = []
    for p_str, lux_val in curve.items():
        try:
            pts.append((float(p_str), float(lux_val)))
        except (ValueError, TypeError):
            continue

    if not pts:
        return float(pct) * float(default_lux_ratio)

    pts.sort(key=lambda x: x[0])

    if pct <= pts[0][0]:
        if pts[0][0] == 0:
            return pts[0][1]
        slope = pts[0][1] / pts[0][0]
        return max(0.0, slope * pct)

    if pct >= pts[-1][0]:
        slope = (pts[-1][1] - pts[-2][1]) / (pts[-1][0] - pts[-2][0]) if len(pts) > 1 else default_lux_ratio
        slope = max(0.1, slope)
        return pts[-1][1] + slope * (pct - pts[-1][0])

    for i in range(len(pts) - 1):
        p1, l1 = pts[i]
        p2, l2 = pts[i + 1]
        if p1 <= pct <= p2:
            if p2 == p1:
                return l1
            factor = (pct - p1) / (p2 - p1)
            return l1 + factor * (l2 - l1)

    return float(pct) * float(default_lux_ratio)


def calculate_required_pct(
    target_lux: float,
    current_lux: float,
    curve: Dict[str, Any],
    default_lux_ratio: float = DEFAULT_LUX_RATIO,
    min_pct: int = 0,
    active_pct: int = 0,
) -> int:
    """Calculate the light brightness % needed to reach target ambient lux with bulb separation."""
    # When the light is currently on at active_pct, separate the bulb's expected output
    # from the sensor reading to determine the natural daylight baseline.
    if active_pct > 0:
        current_bulb_lux = get_expected_lux(curve, float(active_pct), default_lux_ratio)
        natural_ambient = max(0.0, current_lux - current_bulb_lux)
    else:
        natural_ambient = max(0.0, current_lux)

    lux_needed = target_lux - natural_ambient
    if lux_needed <= 0:
        return 0

    best_pct = 100
    for pct in range(1, 101):
        expected = get_expected_lux(curve, pct, default_lux_ratio)
        if expected >= lux_needed:
            best_pct = pct
            break

    effective_floor = max(MIN_VISIBLE_PCT, int(min_pct or 0))
    return max(effective_floor, min(100, best_pct))


def calculate_learned_target_lux(
    seed_lux: float,
    user_prefs: List[Dict[str, Any]],
    current_elevation: float,
    current_azimuth: Optional[float] = None,
) -> float:
    """Blend seed lux with historical user preferences weighted by sun elevation and azimuth proximity."""
    if not user_prefs:
        return float(seed_lux)

    total_weight = 0.0
    weighted_lux = 0.0

    for pref in user_prefs:
        pref_elev = float(pref.get("sun_elev", 0.0))
        pref_lux = float(pref.get("preferred_lux", seed_lux))
        diff_elev = abs(current_elevation - pref_elev)

        pref_azim = pref.get("sun_azimuth")
        if current_azimuth is not None and pref_azim is not None:
            diff_azim = abs(current_azimuth - float(pref_azim))
            diff_azim = min(diff_azim, 360.0 - diff_azim)
            weight = math.exp(-0.5 * ((diff_elev / 15.0) ** 2 + (diff_azim / 45.0) ** 2))
        else:
            weight = math.exp(-0.5 * (diff_elev / 15.0) ** 2)

        weighted_lux += pref_lux * weight
        total_weight += weight

    if total_weight < 0.01:
        return float(seed_lux)

    learned_avg = weighted_lux / total_weight
    # Blend with seed based on effective local kernel weight rather than global list length
    blend_factor = min(1.0, total_weight / 3.0)
    return (learned_avg * blend_factor) + (float(seed_lux) * (1.0 - blend_factor))


def _update_monotonic_curve_point(curves: Dict[str, Any], pct: int, lux_val: float) -> None:
    """Update a single dimmer point on a yield curve while enforcing non-decreasing monotonicity."""
    rounded_lux = round(max(0.1, float(lux_val)), 1)
    curves[str(int(pct))] = rounded_lux
    for k_str, existing_val in list(curves.items()):
        try:
            k_pct = int(float(k_str))
            e_lux = float(existing_val)
        except (ValueError, TypeError):
            continue
        if k_pct < pct and e_lux > rounded_lux:
            curves[k_str] = rounded_lux
        elif k_pct > pct and e_lux < rounded_lux:
            curves[k_str] = rounded_lux


def compute_room_active_mode(
    hass: HomeAssistant, engine: "PassableLightingEngine", controller: "RoomController"
) -> str:
    """Determine and return current active operating mode for a room controller."""
    if not controller.is_enabled:
        return "disabled"

    room_id = controller.room_id
    if engine.is_manual_override_active(room_id):
        return "manual_override"

    if controller.is_holiday_active:
        return MODE_HOLIDAY

    if controller.is_simulating_presence:
        return MODE_PRESENCE_SIMULATION

    freezes = controller.entry_data.get(CONF_BYPASS_FREEZE_ENTITIES, [])
    offs = controller.entry_data.get(CONF_BYPASS_OFF_ENTITIES, [])
    manual_override_entity = controller.entry_data.get(CONF_MANUAL_OVERRIDE_ENTITY)
    is_frozen, is_off = engine.check_bypasses(freezes, offs, manual_override_entity)
    if controller.freeze_bypass_active:
        is_frozen = True

    if is_off:
        return "forced_off"
    if is_frozen:
        return "frozen"

    if controller.is_notification_showing:
        return MODE_NOTIFICATION

    media = controller.entry_data.get(CONF_MEDIA_ENTITIES, [])
    if engine.check_media(media):
        return "media"

    is_night = engine.is_late_night_active(
        bool(controller.entry_data.get("late_night_enabled", False)),
        str(controller.entry_data.get("late_night_condition_type", DEFAULT_LATE_NIGHT_CONDITION_TYPE)),
        controller.entry_data.get("late_night_entity"),
        str(controller.entry_data.get("late_night_start_time", DEFAULT_LATE_NIGHT_START_TIME)),
        str(controller.entry_data.get("late_night_stop_time", DEFAULT_LATE_NIGHT_STOP_TIME)),
        controller.entry_data.get("late_night_start_entity"),
        controller.entry_data.get("late_night_stop_entity"),
        entity_states=controller.entry_data.get(CONF_LATE_NIGHT_ENTITY_STATES),
    )
    if is_night:
        return "late_night"

    presence = controller.entry_data.get(CONF_PRESENCE_ENTITIES, [])
    is_occupied = engine.check_presence(presence)

    sec_lights = controller.entry_data.get(CONF_SECONDARY_LIGHTS, DEFAULT_SECONDARY_LIGHTS)
    if isinstance(sec_lights, str):
        sec_lights = [sec_lights] if sec_lights else []
    any_sec_on = any(safe_get_state(hass, s, "off") == "on" for s in (sec_lights or []))
    suppress_main = bool(
        controller.entry_data.get(
            CONF_SUPPRESS_MAIN_WHEN_SECONDARY_ON, DEFAULT_SUPPRESS_MAIN_WHEN_SECONDARY_ON
        )
    )

    if suppress_main and any_sec_on and is_occupied:
        return "secondary_active"

    if is_occupied:
        return "occupied"

    return "vacant"


def compute_engine_summary(
    hass: HomeAssistant, engine: "PassableLightingEngine"
) -> Dict[str, Any]:
    """Compute cross-room and subsystem summary metrics for sensors and WebSocket snapshots."""
    controllers = dict(sorted(engine.controllers.items()))
    total_rooms = len(controllers)
    rooms_auto_enabled = 0
    overridden_rooms: List[str] = []
    circadian_rooms_count = 0
    frozen_rooms_count = 0
    occupied_rooms_count = 0
    notification_active_rooms: List[str] = []
    notification_pending_rooms: List[str] = []
    room_modes: Dict[str, str] = {}

    for room_id, ctrl in controllers.items():
        mode = compute_room_active_mode(hass, engine, ctrl)
        room_modes[room_id] = mode
        if ctrl.is_enabled:
            rooms_auto_enabled += 1
        if engine.is_manual_override_active(room_id):
            overridden_rooms.append(room_id)
        if bool(ctrl.entry_data.get(CONF_CIRCADIAN_ENABLED, DEFAULT_CIRCADIAN_ENABLED)):
            circadian_rooms_count += 1
        if mode == "frozen":
            frozen_rooms_count += 1
        presence = ctrl.entry_data.get(CONF_PRESENCE_ENTITIES, [])
        if isinstance(presence, str):
            presence = [presence] if presence else []
        if engine.check_presence(presence):
            occupied_rooms_count += 1
        if ctrl.is_notification_showing:
            notification_active_rooms.append(room_id)
        if ctrl.is_notification_pending:
            notification_pending_rooms.append(room_id)

    sun_state = hass.states.get("sun.sun")
    sun_elevation: Optional[float] = None
    if sun_state and "elevation" in sun_state.attributes:
        try:
            sun_elevation = round(float(sun_state.attributes["elevation"]), 2)
        except (TypeError, ValueError):
            sun_elevation = None

    holiday_coord = engine.holiday_lighting
    active_holiday_obj = holiday_coord.active_holiday if holiday_coord else None
    sim_coord = engine.presence_simulation
    outage_coord = engine.grid_outage

    return {
        "total_rooms": total_rooms,
        "rooms_auto_enabled": rooms_auto_enabled,
        "rooms_disabled": total_rooms - rooms_auto_enabled,
        "manual_overrides_count": len(overridden_rooms),
        "overridden_rooms": overridden_rooms,
        "circadian_rooms_count": circadian_rooms_count,
        "frozen_rooms_count": frozen_rooms_count,
        "occupied_rooms_count": occupied_rooms_count,
        "notifications_count": len(notification_active_rooms),
        "notification_active_rooms": notification_active_rooms,
        "notifications_pending_count": len(notification_pending_rooms),
        "notification_pending_rooms": notification_pending_rooms,
        "current_circadian_kelvin": get_circadian_temp(hass),
        "sun_elevation": sun_elevation,
        "holiday_enabled": bool(holiday_coord.enabled) if holiday_coord else False,
        "holiday_active": bool(holiday_coord.is_holiday_active_now) if holiday_coord else False,
        "active_holiday": active_holiday_obj.get("name") if active_holiday_obj else None,
        "exterior_enabled": bool(holiday_coord.exterior_enabled) if holiday_coord else False,
        "exterior_active": bool(holiday_coord.is_exterior_active) if holiday_coord else False,
        "decorations_enabled": bool(holiday_coord.decorations_enabled) if holiday_coord else False,
        "presence_simulation_enabled": bool(sim_coord.enabled) if sim_coord else False,
        "presence_simulation_active": bool(sim_coord.is_on) if sim_coord else False,
        "presence_simulation_status": str(sim_coord.status) if sim_coord else "idle",
        "grid_outage_enabled": bool(outage_coord.enabled) if outage_coord else False,
        "grid_outage_active": bool(outage_coord.is_active) if outage_coord else False,
        "grid_outage_phase": str(outage_coord.phase) if outage_coord else "inactive",
        "grid_outage_daytime_active": bool(outage_coord.is_daytime_block_active) if outage_coord else False,
        "grid_outage_base_max_brightness_pct": int(outage_coord.base_max_brightness_pct) if outage_coord else 100,
        "grid_outage_max_brightness_pct": int(outage_coord.max_brightness_pct) if outage_coord else 100,
        "grid_outage_soc_tiers_enabled": bool(outage_coord.soc_tiers_enabled) if outage_coord else False,
        "grid_outage_battery_soc_pct": outage_coord.battery_soc_pct if outage_coord else None,
        "grid_outage_active_soc_tier": str(outage_coord.active_soc_tier) if outage_coord else "inactive",
        "grid_outage_allow_manual_override": bool(outage_coord.allow_manual_override) if outage_coord else True,
        "grid_outage_turn_off_outside_lights": bool(outage_coord.turn_off_outside_lights) if outage_coord else False,
        "grid_outage_outside_suppressed": bool(outage_coord.is_outside_shutoff_active) if outage_coord else False,
        "grid_outage_grid_entity": str(outage_coord.grid_entity) if outage_coord else "",
        "room_modes": room_modes,
    }


class PassableLightingEngine:
    """Central engine managing memory, echo guards, timers, and execution."""

    def __init__(self, hass: HomeAssistant, store: LearningDataStore) -> None:
        """Initialize the lighting engine."""
        self.hass = hass
        self.store = store
        self._lux_history: Dict[str, List[Tuple[float, float]]] = {}
        self._lux_last_updated: Dict[str, float] = {}
        self._room_locks: Dict[str, asyncio.Lock] = {}
        self._echo_guards: Dict[str, Dict[str, Any]] = {}
        self._override_timers: Dict[str, Dict[str, Any]] = {}
        self._pending_learning_handles: Dict[str, CALLBACK_TYPE] = {}
        self._automated_learning_handles: Dict[str, CALLBACK_TYPE] = {}
        self._last_ambient_adjust: Dict[str, float] = {}
        self._last_engine_target: Dict[str, int] = {}
        self._last_engine_command: Dict[str, float] = {}
        self._engine_contexts: Dict[str, float] = {}
        self._stabilizing_tasks: Dict[str, asyncio.Task] = {}
        self._controllers: Dict[str, "RoomController"] = {}
        self._notification_showing_active: Dict[str, bool] = {}
        self._presence_simulation: Optional[Any] = None
        self._holiday_lighting: Optional[Any] = None
        self._grid_outage: Optional[Any] = None
        self._media_daylight_suppressed: Dict[str, bool] = {}
        self._circadian_unsub: Optional[CALLBACK_TYPE] = None
        self._sun_unsub: Optional[CALLBACK_TYPE] = None
        self._calibrating_rooms: Set[str] = set()
        self._last_circadian_eval: Dict[str, float] = {}
        self._last_active_mode: Dict[str, str] = {}
        self._summary_listeners: List[Callable[[], None]] = []
        self._last_circadian_kelvin: Optional[int] = None
        self._is_stopping: bool = False
        self._expired_restored_overrides: Set[str] = set()

    @property
    def is_stopping(self) -> bool:
        """Return True when Home Assistant is shutting down the engine."""
        return self._is_stopping

    def register_summary_listener(self, cb: Callable[[], None]) -> Callable[[], None]:
        """Register a callback notified whenever engine-wide summary state changes."""
        if cb not in self._summary_listeners:
            self._summary_listeners.append(cb)

        def _unsub() -> None:
            if cb in self._summary_listeners:
                self._summary_listeners.remove(cb)

        return _unsub

    def notify_summary_listeners(self) -> None:
        """Notify registered summary listeners of state updates."""
        for cb in list(self._summary_listeners):
            try:
                cb()
            except Exception as err:
                _LOGGER.debug("Error notifying summary listener: %s", err)

    def is_notification_active(self, room_id: Optional[str] = None, entity_id: Optional[str] = None) -> bool:
        """Check if visual notification light is actively showing in a room or for an entity."""
        if room_id and room_id in self._controllers:
            return self._controllers[room_id].is_notification_showing
        if entity_id:
            for controller in self._controllers.values():
                if not controller.is_notification_showing:
                    continue
                notif_light = controller.notification_light_entity
                main_light = controller.entry_data.get(CONF_LIGHT_ENTITY)
                if entity_id == notif_light or entity_id == main_light:
                    return True
                if main_light:
                    members = get_light_members(self.hass, main_light)
                    if entity_id in members:
                        return True
        return False

    def is_media_daylight_suppressed(self, room_id: str) -> bool:
        """Check if media lighting is currently suppressed due to natural daylight."""
        return self._media_daylight_suppressed.get(room_id, False)

    @property
    def controllers(self) -> Dict[str, "RoomController"]:
        """Return registered room controllers."""
        return self._controllers

    @property
    def presence_simulation(self) -> Optional[Any]:
        """Return presence simulation coordinator."""
        return self._presence_simulation

    @presence_simulation.setter
    def presence_simulation(self, coordinator: Any) -> None:
        """Set presence simulation coordinator."""
        self._presence_simulation = coordinator

    def is_simulating_presence(self, entity_id: Optional[str]) -> bool:
        """Check if an entity or any of its group members is currently actively simulating presence."""
        if not entity_id or not self._presence_simulation:
            return False
        if self._presence_simulation.is_light_simulating(entity_id):
            return True
        for member in get_light_members(self.hass, entity_id):
            if self._presence_simulation.is_light_simulating(member):
                return True
        return False

    @property
    def holiday_lighting(self) -> Optional[Any]:
        """Return holiday lighting coordinator."""
        return self._holiday_lighting

    @holiday_lighting.setter
    def holiday_lighting(self, coordinator: Any) -> None:
        """Set holiday lighting coordinator."""
        self._holiday_lighting = coordinator

    @property
    def grid_outage(self) -> Optional[Any]:
        """Return grid outage energy conservation coordinator."""
        return self._grid_outage

    @grid_outage.setter
    def grid_outage(self, coordinator: Any) -> None:
        """Set grid outage energy conservation coordinator."""
        self._grid_outage = coordinator

    @property
    def is_grid_outage_active(self) -> bool:
        """Return True when Grid Outage Energy Conservation is actively enforcing."""
        return bool(self._grid_outage and self._grid_outage.is_active)

    @property
    def is_outage_outside_shutoff_active(self) -> bool:
        """Return True when outside/holiday lights should stay off due to grid outage."""
        return bool(self._grid_outage and self._grid_outage.is_outside_shutoff_active)

    @property
    def outage_allow_manual_override(self) -> bool:
        """Return True when manual raises above the outage cap are permitted."""
        if not self._grid_outage:
            return True
        return bool(self._grid_outage.allow_manual_override)

    @property
    def is_in_grid_restore_settle(self) -> bool:
        """Return True shortly after grid restoration to absorb surge events."""
        return bool(self._grid_outage and self._grid_outage.is_in_restore_settle_window)

    def get_effective_max_brightness_pct(
        self, entity_id: Optional[Union[str, List[str]]] = None
    ) -> int:
        """Return the effective max brightness cap (100 when outage saver inactive or excluded)."""
        if not self._grid_outage:
            return 100
        return int(self._grid_outage.get_effective_max_brightness_pct(entity_id))

    def _get_room_lux_for_controller(self, room_id: Optional[str]) -> Optional[float]:
        """Return smoothed ambient lux for a room if configured and available."""
        if not room_id:
            return None
        ctrl = self._controllers.get(room_id)
        if not ctrl:
            return None
        lux_sensor = ctrl.entry_data.get(CONF_LUX_SENSOR)
        if not lux_sensor:
            return None
        return self.get_smoothed_lux_optional(room_id, lux_sensor)

    def is_outage_daytime_blocked(
        self,
        entity_id: Optional[Union[str, List[str]]] = None,
        room_id: Optional[str] = None,
    ) -> bool:
        """Return True when daytime grid outage conservation blocks turning on entity_id."""
        if not self._grid_outage or not self._grid_outage.is_daytime_block_active:
            return False
        room_lux = self._get_room_lux_for_controller(room_id)
        if entity_id is None:
            lux_thresh = self._grid_outage.daytime_lux_threshold
            if lux_thresh > 0 and room_lux is not None and room_lux < float(lux_thresh):
                return False
            return True
        return bool(self._grid_outage.is_entity_daytime_blocked(entity_id, room_lux=room_lux))

    def is_holiday_active(self, entity_id: Optional[str]) -> bool:
        """Check if an entity or any of its group members is currently actively controlled by holiday lighting."""
        if not entity_id or not self._holiday_lighting:
            return False
        if self._holiday_lighting.is_light_active(entity_id):
            return True
        for member in get_light_members(self.hass, entity_id):
            if self._holiday_lighting.is_light_active(member):
                return True
        return False

    def _cleanup_contexts(self) -> None:
        """Prune expired engine context IDs."""
        now = time.time()
        self._engine_contexts = {cid: exp for cid, exp in self._engine_contexts.items() if exp > now}

    def register_engine_context(self, context_id: str, ttl_sec: float) -> None:
        """Register an integration service call context ID with TTL."""
        self._engine_contexts[context_id] = time.time() + ttl_sec
        self._cleanup_contexts()

    def is_engine_context(self, context: Optional[Context]) -> bool:
        """Check if an event was triggered by an automated engine command."""
        if not context:
            return False
        self._cleanup_contexts()
        if context.id in self._engine_contexts:
            return True
        if context.parent_id and context.parent_id in self._engine_contexts:
            return True
        return False

    def get_lock(self, room_id: str) -> asyncio.Lock:
        """Return or create a mutex lock for a room."""
        if room_id not in self._room_locks:
            self._room_locks[room_id] = asyncio.Lock()
        return self._room_locks[room_id]

    def register_controller(self, room_id: str, controller: "RoomController") -> None:
        """Register an active native room controller."""
        self._controllers[room_id] = controller
        if self._grid_outage:
            self._grid_outage.refresh_watchers_if_active()
        self.notify_summary_listeners()
        if self._circadian_unsub or self._sun_unsub:
            self.hass.async_create_task(self.async_evaluate_dynamic_circadian(room_id))

    def unregister_controller(self, room_id: str) -> None:
        """Unregister an active native room controller and clean up pending room timers."""
        self._controllers.pop(room_id, None)
        if self._grid_outage:
            self._grid_outage.refresh_watchers_if_active()
        if self._is_stopping:
            override = self._override_timers.get(room_id)
            if override and override.get("cancel_cb"):
                try:
                    override["cancel_cb"]()
                except Exception:
                    pass
                override["cancel_cb"] = None
        else:
            self.clear_manual_override(room_id)
        self.cancel_pending_learning(room_id)
        self._echo_guards.pop(room_id, None)
        self._calibrating_rooms.discard(room_id)
        self.notify_summary_listeners()

    def clear_lux_history(self, room_id: str) -> None:
        """Clear smoothed lux history buffer and last update timestamp for a room."""
        self._lux_history.pop(room_id, None)
        self._lux_last_updated.pop(room_id, None)

    def get_smoothed_lux_optional(
        self, room_id: str, lux_sensor: str, max_readings: int = 5, ttl_sec: float = 180.0
    ) -> Optional[float]:
        """Compute spike-smoothed ambient lux reading, or None if sensor is unavailable and history is empty."""
        now = time.time()

        # Prune expired samples older than ttl_sec (default: 180s)
        history = [
            (ts, val)
            for ts, val in self._lux_history.get(room_id, [])
            if (now - ts) <= ttl_sec
        ]

        sensor_st = self.hass.states.get(lux_sensor) if lux_sensor else None
        valid_reading: Optional[float] = None
        if sensor_st and sensor_st.state not in (None, "unknown", "unavailable"):
            try:
                parsed = float(sensor_st.state)
                if math.isfinite(parsed) and parsed >= 0.0:
                    valid_reading = parsed
            except (ValueError, TypeError):
                valid_reading = None

        if valid_reading is not None and sensor_st is not None:
            st_updated = (
                dt_util.as_utc(sensor_st.last_updated).timestamp()
                if sensor_st.last_updated
                else now
            )
            last_recorded_ts = self._lux_last_updated.get(room_id, 0.0)

            if not history or st_updated > last_recorded_ts:
                history.append((now, valid_reading))
                self._lux_last_updated[room_id] = st_updated
                if len(history) > max_readings:
                    history.pop(0)

        self._lux_history[room_id] = history

        values = [val for _, val in history]
        if len(values) >= 3:
            sorted_readings = sorted(values)
            trimmed = sorted_readings[1:-1]
            return sum(trimmed) / len(trimmed)
        if values:
            return sum(values) / len(values)
        return valid_reading

    def get_smoothed_lux(
        self, room_id: str, lux_sensor: str, max_readings: int = 5, ttl_sec: float = 180.0
    ) -> float:
        """Compute spike-smoothed ambient lux reading with TTL sample aging (0.0 fallback)."""
        val = self.get_smoothed_lux_optional(room_id, lux_sensor, max_readings=max_readings, ttl_sec=ttl_sec)
        return val if val is not None else 0.0

    def set_echo_guard(
        self, room_id: str, target_pct: int, start_pct: int, transition_sec: float = 1.0
    ) -> None:
        """Record an intended lighting adjustment for trajectory-bounded convergence guarding."""
        now = time.time()
        duration_sec = transition_sec + DEFAULT_MESH_SETTLE_SEC
        direction = 1 if target_pct > start_pct else (-1 if target_pct < start_pct else 0)
        self._echo_guards[room_id] = {
            "expires_at": now + duration_sec,
            "target_pct": target_pct,
            "start_pct": start_pct,
            "last_reported_pct": start_pct,
            "direction": direction,
            "settled_since": None,
            "timestamp": now,
            "transition_sec": float(transition_sec),
        }

    def check_echo_guard(self, room_id: str, current_pct: int) -> bool:
        """Check if an incoming light state update is an echo of an automated change."""
        guard = self._echo_guards.get(room_id)
        now = time.time()

        if guard:
            if now > guard["expires_at"]:
                self._echo_guards.pop(room_id, None)
            else:
                target_pct = guard["target_pct"]
                start_pct = guard["start_pct"]
                tolerance = ECHO_GUARD_TOLERANCE_PCT

                min_p = min(start_pct, target_pct) - tolerance
                max_p = max(start_pct, target_pct) + tolerance

                # Check if current_pct falls within trajectory bounds
                if min_p <= current_pct <= max_p:
                    guard["last_reported_pct"] = current_pct
                    if abs(current_pct - target_pct) <= 3:
                        if guard["settled_since"] is None:
                            guard["settled_since"] = now
                        elif (
                            (now - guard["timestamp"]) >= guard.get("transition_sec", 1.0)
                            and (now - guard["settled_since"]) >= ECHO_CONVERGENCE_SETTLE_SEC
                        ):
                            _LOGGER.debug(
                                "PassableSmartLighting [%s]: Hardware reached target %s%% and settled after transition. Closing echo guard early.",
                                room_id,
                                target_pct,
                            )
                            self._echo_guards.pop(room_id, None)
                    else:
                        guard["settled_since"] = None
                    return True

        # Secondary check: If within mesh settle window of last command and close to target
        last_target = self._last_engine_target.get(room_id)
        last_cmd_time = self._last_engine_command.get(room_id, 0.0)
        if last_target is not None and (now - last_cmd_time) <= DEFAULT_MESH_SETTLE_SEC:
            if abs(current_pct - last_target) <= ECHO_GUARD_TOLERANCE_PCT:
                return True

        return False

    def is_manual_override_active(self, room_id: str) -> bool:
        """Check if manual override is currently active for a room."""
        override = self._override_timers.get(room_id)
        if not override:
            return False
        if time.time() > override.get("expires_at", 0):
            self._override_timers.pop(room_id, None)
            return False
        return True

    def get_override_remaining_sec(self, room_id: str) -> int:
        """Return remaining seconds of manual override."""
        override = self._override_timers.get(room_id)
        if not override:
            return 0
        rem = int(override.get("expires_at", 0) - time.time())
        return max(0, rem)

    def get_override_expires_at_iso(self, room_id: str) -> Optional[str]:
        """Return ISO-8601 UTC expiration timestamp for an active manual override."""
        override = self._override_timers.get(room_id)
        if not override:
            return None
        expires_at = override.get("expires_at", 0.0)
        if time.time() > expires_at:
            return None
        return dt_util.utc_from_timestamp(expires_at).isoformat()

    def schedule_manual_override(
        self,
        room_id: str,
        timeout_min: int,
        manual_override_entity: Optional[str] = None,
        *,
        duration_sec: Optional[float] = None,
    ) -> None:
        """Activate manual override for a room with thread-safe timer and helper synchronization."""
        now = time.time()
        self._expired_restored_overrides.discard(room_id)
        prev = self._override_timers.get(room_id)
        was_recently_activated = bool(
            prev and (now - prev.get("activated_at", 0.0)) < 5.0 and now < prev.get("expires_at", 0.0)
        )
        if prev and prev.get("cancel_cb"):
            try:
                prev["cancel_cb"]()
            except Exception:
                pass

        total_sec = max(
            1.0, float(duration_sec) if duration_sec is not None else float(timeout_min * 60)
        )
        expires_at = now + total_sec
        duration_label = (
            f"{total_sec / 60.0:.1f} min"
            if duration_sec is not None and total_sec >= 60.0
            else (f"{int(round(total_sec))}s" if duration_sec is not None else f"{timeout_min} min")
        )

        @callback
        def _on_override_expired(_now: Any) -> None:
            _LOGGER.info(
                "PassableSmartLighting [%s]: ⏰ Manual override lockout timer expired (%s)",
                room_id,
                duration_label,
            )
            self.clear_manual_override(room_id)
            if manual_override_entity:
                self.hass.async_create_task(self.async_sync_helper(manual_override_entity, False))
            # Trigger a room re-evaluation with graceful cross-fade
            ctrl = self._controllers.get(room_id)
            if ctrl:
                self.hass.async_create_task(
                    ctrl.async_evaluate("override_expired", {"transition": OVERRIDE_FADE_TRANSITION_SEC})
                )

        cancel_listener = async_call_later(self.hass, total_sec, _on_override_expired)
        self._override_timers[room_id] = {
            "expires_at": expires_at,
            "activated_at": now,
            "cancel_cb": cancel_listener,
            "helper_entity": manual_override_entity,
        }
        if was_recently_activated:
            _LOGGER.debug(
                "PassableSmartLighting [%s]: Refreshed manual override timer (%s) on staggered group report",
                room_id,
                duration_label,
            )
        elif duration_sec is not None:
            _LOGGER.info(
                "PassableSmartLighting [%s]: 🔒 Manual override ACTIVE for %s (restored)",
                room_id,
                duration_label,
            )
        else:
            _LOGGER.info("PassableSmartLighting [%s]: 🔒 Manual override ACTIVE for %s", room_id, duration_label)
        ctrl = self._controllers.get(room_id)
        if ctrl:
            ctrl.notify_entities()
        self.notify_summary_listeners()

    def set_manual_override(
        self, room_id: str, timeout_min: int, cancel_cb: Optional[CALLBACK_TYPE] = None
    ) -> None:
        """Activate manual override for a room."""
        now = time.time()
        prev = self._override_timers.get(room_id)
        if prev and prev.get("cancel_cb"):
            try:
                prev["cancel_cb"]()
            except Exception:
                pass

        expires_at = now + (timeout_min * 60)
        self._override_timers[room_id] = {
            "expires_at": expires_at,
            "activated_at": now,
            "cancel_cb": cancel_cb,
        }
        _LOGGER.info("PassableSmartLighting [%s]: 🔒 Manual override ACTIVE for %s min", room_id, timeout_min)
        ctrl = self._controllers.get(room_id)
        if ctrl:
            ctrl.notify_entities()
        self.notify_summary_listeners()

    def clear_manual_override(self, room_id: str) -> None:
        """Clear manual override for a room."""
        prev = self._override_timers.pop(room_id, None)
        if prev and prev.get("cancel_cb"):
            try:
                prev["cancel_cb"]()
            except Exception:
                pass
        if prev:
            _LOGGER.info("PassableSmartLighting [%s]: 🔓 Manual override CLEARED", room_id)
            ctrl = self._controllers.get(room_id)
            if ctrl:
                ctrl.notify_entities()
            self.notify_summary_listeners()

    async def async_restore_manual_override(
        self,
        room_id: str,
        last_state: Optional[State],
        default_timeout_min: int,
        manual_override_entity: Optional[str] = None,
        *,
        allow_default_fallback: bool = True,
    ) -> None:
        """Restore an active manual override across Home Assistant restarts without resetting its timer."""
        if (
            self._is_stopping
            or self.is_manual_override_active(room_id)
            or room_id in self._expired_restored_overrides
        ):
            return
        ctrl = self._controllers.get(room_id)
        if ctrl and not ctrl.is_enabled:
            return
        if not last_state or last_state.state != "on":
            return

        remaining_sec: Optional[float] = None
        attrs = getattr(last_state, "attributes", None) or {}
        raw_expires = attrs.get("expires_at")
        if isinstance(raw_expires, (int, float)):
            remaining_sec = float(raw_expires) - time.time()
        elif isinstance(raw_expires, str) and raw_expires.strip():
            parsed_dt = dt_util.parse_datetime(raw_expires.strip())
            if parsed_dt is not None:
                remaining_sec = dt_util.as_utc(parsed_dt).timestamp() - time.time()

        if remaining_sec is None:
            rem_sec = attrs.get("remaining_seconds")
            if isinstance(rem_sec, (int, float)):
                elapsed_downtime = 0.0
                last_updated = getattr(last_state, "last_updated", None)
                if last_updated is not None:
                    elapsed_downtime = max(
                        0.0, time.time() - dt_util.as_utc(last_updated).timestamp()
                    )
                remaining_sec = float(rem_sec) - elapsed_downtime
            elif allow_default_fallback:
                remaining_sec = float(default_timeout_min * 60)
            else:
                return

        if remaining_sec <= 0.0:
            _LOGGER.info(
                "PassableSmartLighting [%s]: Restored manual override already expired during downtime; clearing.",
                room_id,
            )
            self._expired_restored_overrides.add(room_id)
            if manual_override_entity:
                self.hass.async_create_task(self.async_sync_helper(manual_override_entity, False))
            return

        self.schedule_manual_override(
            room_id,
            default_timeout_min,
            manual_override_entity,
            duration_sec=remaining_sec,
        )

    async def async_clear_manual_override(
        self, room_id: Optional[str] = None, reevaluate: bool = True
    ) -> List[str]:
        """Clear manual override for a specific room or all rooms and smoothly re-evaluate."""
        if room_id and room_id not in ("all", "*", ""):
            targets = (
                [room_id]
                if room_id in self._controllers or room_id in self._override_timers
                else []
            )
        else:
            targets = list(set(self._controllers.keys()) | set(self._override_timers.keys()))

        cleared: List[str] = []
        for rid in targets:
            ctrl = self._controllers.get(rid)
            helper_entity = (
                ctrl.entry_data.get(CONF_MANUAL_OVERRIDE_ENTITY)
                if ctrl
                else (self._override_timers.get(rid) or {}).get("helper_entity")
            )
            was_active = self.is_manual_override_active(rid) or rid in self._override_timers
            helper_is_on = bool(
                helper_entity and safe_get_state(self.hass, helper_entity, "off") == "on"
            )
            if not was_active and not helper_is_on:
                continue

            if was_active:
                self.clear_manual_override(rid)
            if helper_entity:
                await self.async_sync_helper(helper_entity, False)
            if ctrl and reevaluate:
                self.hass.async_create_task(
                    ctrl.async_evaluate(
                        "override_cleared", {"transition": OVERRIDE_FADE_TRANSITION_SEC}
                    )
                )
            elif ctrl:
                ctrl.notify_entities()
            cleared.append(rid)

        return cleared

    async def async_clear_notification(
        self, room_id: Optional[str] = None, reevaluate: bool = True
    ) -> List[str]:
        """Clear an active or pending visual notification for a room or all rooms."""
        if room_id and room_id not in ("all", "*", ""):
            targets = [room_id] if room_id in self._controllers else []
        else:
            targets = list(self._controllers.keys())

        cleared: List[str] = []
        for rid in targets:
            ctrl = self._controllers.get(rid)
            if not ctrl or not ctrl.is_notification_enabled:
                continue

            trigger_ent = ctrl.notification_trigger_entity
            was_showing = ctrl.is_notification_showing or self._notification_showing_active.get(rid, False)
            was_pending = ctrl.is_notification_pending
            trigger_st = self.hass.states.get(trigger_ent) if trigger_ent else None
            trigger_is_active = bool(
                trigger_st and str(trigger_st.state).lower() in ("on", "true", "active")
            )
            if not was_showing and not was_pending and not trigger_is_active:
                continue

            ctrl.dismiss_notification()
            if (
                trigger_ent
                and trigger_is_active
                and trigger_ent.split(".")[0] in ("input_boolean", "switch")
            ):
                await self.async_sync_helper(trigger_ent, False)

            _LOGGER.info("PassableSmartLighting [%s]: 🔔 Visual notification CLEARED", rid)
            if reevaluate:
                await ctrl.async_evaluate("notification_cleared")
            else:
                ctrl.notify_entities()
            cleared.append(rid)

        if cleared:
            self.notify_summary_listeners()
        return cleared

    async def async_turn_on_light(
        self,
        room_id: str,
        light_entity: Union[str, List[str]],
        brightness_pct: int,
        circadian_enabled: bool,
        min_temp: int,
        max_temp: int,
        transition: float = 1.0,
    ) -> None:
        """Send turn_on command to Home Assistant light with echo guard and context tracking."""
        if not light_entity:
            return
        sample_entity = light_entity[0] if isinstance(light_entity, list) else light_entity
        current_state = self.hass.states.get(sample_entity) if sample_entity else None
        start_pct = 0
        if current_state and current_state.state == "on":
            start_pct = int(round((current_state.attributes.get("brightness", 0) / 255.0) * 100))

        raw_target_pct = max(1, min(100, brightness_pct))
        clamped_pct = max(
            1, min(self.get_effective_max_brightness_pct(light_entity), raw_target_pct)
        )

        # If a group mixes excluded/daytime-blocked leaves during an outage, split or filter calls
        if self.is_grid_outage_active and self._grid_outage:
            raw_entities = [light_entity] if isinstance(light_entity, str) else list(light_entity)
            expanded_leaves: List[str] = []
            for ent in raw_entities:
                if ent:
                    for member in get_light_members(self.hass, ent):
                        if member and member not in expanded_leaves:
                            expanded_leaves.append(member)
            if self._grid_outage.is_daytime_block_active and expanded_leaves:
                room_lux = self._get_room_lux_for_controller(room_id)
                allowed_leaves = [
                    l
                    for l in expanded_leaves
                    if not self._grid_outage.is_leaf_daytime_blocked(l, room_lux=room_lux)
                ]
                if not allowed_leaves:
                    _LOGGER.debug(
                        "PassableSmartLighting [%s]: Suppressing turn_on on '%s' due to daytime grid outage conservation.",
                        room_id,
                        light_entity,
                    )
                    return
                if len(allowed_leaves) < len(expanded_leaves):
                    light_entity = allowed_leaves
                    expanded_leaves = allowed_leaves
                    clamped_pct = max(
                        1, min(self.get_effective_max_brightness_pct(light_entity), raw_target_pct)
                    )
            excluded_leaves = self._grid_outage.resolve_excluded_leaf_lights()
            if (
                len(expanded_leaves) > 1
                and any(l in excluded_leaves for l in expanded_leaves)
                and any(l not in excluded_leaves for l in expanded_leaves)
            ):
                capped_leaves = [l for l in expanded_leaves if l not in excluded_leaves]
                uncapped_leaves = [l for l in expanded_leaves if l in excluded_leaves]
                global_cap = self._grid_outage.max_brightness_pct
                capped_pct = max(1, min(global_cap, raw_target_pct))
                engine_context = Context()
                ttl = transition + DEFAULT_MESH_SETTLE_SEC + 5.0
                self.register_engine_context(engine_context.id, ttl)
                self._last_engine_target[room_id] = capped_pct
                self._last_engine_command[room_id] = time.time()
                self.set_echo_guard(room_id, capped_pct, start_pct, transition)
                raw_kelvin = get_circadian_temp(self.hass, min_temp, max_temp) if circadian_enabled else None
                for subset, pct in ((capped_leaves, capped_pct), (uncapped_leaves, raw_target_pct)):
                    svc_data: Dict[str, Any] = {
                        "entity_id": subset,
                        "brightness_pct": pct,
                        "transition": transition,
                    }
                    if raw_kelvin is not None:
                        ck = clamp_kelvin_for_entity(self.hass, subset, raw_kelvin)
                        if ck is not None:
                            svc_data["color_temp_kelvin"] = ck
                    await self.hass.services.async_call("light", "turn_on", svc_data, context=engine_context)
                return

        service_data: Dict[str, Any] = {
            "entity_id": light_entity,
            "brightness_pct": clamped_pct,
            "transition": transition,
        }

        if circadian_enabled:
            raw_kelvin = get_circadian_temp(self.hass, min_temp, max_temp)
            clamped_kelvin = clamp_kelvin_for_entity(self.hass, light_entity, raw_kelvin)
            if clamped_kelvin is not None:
                service_data["color_temp_kelvin"] = clamped_kelvin

        # Track HA Context and engine targets
        engine_context = Context()
        ttl = transition + DEFAULT_MESH_SETTLE_SEC + 5.0
        self.register_engine_context(engine_context.id, ttl)
        self._last_engine_target[room_id] = clamped_pct
        self._last_engine_command[room_id] = time.time()

        self.set_echo_guard(room_id, clamped_pct, start_pct, transition)
        await self.hass.services.async_call("light", "turn_on", service_data, context=engine_context)

    async def async_turn_off_light(
        self, room_id: str, light_entity: Union[str, List[str]], transition: float = 2.0
    ) -> None:
        """Send turn_off command to Home Assistant light with echo guard and context tracking."""
        if not light_entity:
            return
        sample_entity = light_entity[0] if isinstance(light_entity, list) else light_entity
        current_state = self.hass.states.get(sample_entity) if sample_entity else None
        start_pct = 0
        if current_state and current_state.state == "on":
            start_pct = int(round((current_state.attributes.get("brightness", 0) / 255.0) * 100))

        # Track HA Context and engine targets
        engine_context = Context()
        ttl = transition + DEFAULT_MESH_SETTLE_SEC + 5.0
        self.register_engine_context(engine_context.id, ttl)
        self._last_engine_target[room_id] = 0
        self._last_engine_command[room_id] = time.time()

        self.set_echo_guard(room_id, 0, start_pct, transition)
        await self.hass.services.async_call(
            "light", "turn_off", {"entity_id": light_entity, "transition": transition}, context=engine_context
        )

    async def async_set_notification_light(
        self, room_id: str, light_entity: str, rgb_color: List[int], brightness_pct: int
    ) -> None:
        """Actuate visual notification light bulb with engine context."""
        st = self.hass.states.get(light_entity)
        clamped_pct = max(
            1, min(self.get_effective_max_brightness_pct(light_entity), brightness_pct)
        )

        # Check if already matching to avoid redundant commands
        if st and st.state == "on":
            curr_b = int(round((st.attributes.get("brightness", 0) / 255.0) * 100))
            curr_rgb = st.attributes.get("rgb_color")
            if abs(curr_b - clamped_pct) <= 2 and curr_rgb == list(rgb_color):
                return

        engine_context = Context()
        ttl = 30.0
        self.register_engine_context(engine_context.id, ttl)
        service_data = {
            "entity_id": light_entity,
            "rgb_color": list(rgb_color),
            "brightness_pct": clamped_pct,
            "transition": 1.0,
        }
        await self.hass.services.async_call("light", "turn_on", service_data, context=engine_context)

    async def async_start(self) -> None:
        """Start central background services including dynamic circadian rhythm tracking."""
        if self._circadian_unsub:
            self._circadian_unsub()
            self._circadian_unsub = None
        if self._sun_unsub:
            self._sun_unsub()
            self._sun_unsub = None

        @callback
        def _on_circadian_tick(_now: Any) -> None:
            self.hass.async_create_task(self.async_evaluate_dynamic_circadian())

        self._circadian_unsub = async_track_time_interval(
            self.hass, _on_circadian_tick, timedelta(seconds=DEFAULT_CIRCADIAN_UPDATE_INTERVAL_SEC)
        )

        @callback
        def _on_sun_change(_evt: Event) -> None:
            self.hass.async_create_task(self.async_evaluate_dynamic_circadian())

        self._sun_unsub = async_track_state_change_event(self.hass, ["sun.sun"], _on_sun_change)
        _LOGGER.info("PassableSmartLighting: Dynamic circadian rhythm tracking started.")

    def stop(self) -> None:
        """Stop background tasks and listeners."""
        self._is_stopping = True
        for ctrl in list(self._controllers.values()):
            try:
                ctrl.stop()
            except Exception:
                pass
        if self._circadian_unsub:
            try:
                self._circadian_unsub()
            except Exception:
                pass
            self._circadian_unsub = None
        if self._sun_unsub:
            try:
                self._sun_unsub()
            except Exception:
                pass
            self._sun_unsub = None
        # Cancel timer handles without clearing _override_timers so RestoreEntity
        # snapshots preserve the active override and remaining time on HA shutdown.
        for override in self._override_timers.values():
            cancel_cb = override.get("cancel_cb")
            if cancel_cb:
                try:
                    cancel_cb()
                except Exception:
                    pass
                override["cancel_cb"] = None
        all_learning_rooms = (
            set(self._pending_learning_handles.keys())
            | set(self._automated_learning_handles.keys())
            | set(self._stabilizing_tasks.keys())
        )
        for r_id in all_learning_rooms:
            self.cancel_pending_learning(r_id)

    async def async_apply_circadian_to_entity(
        self,
        room_id: str,
        entity_id: str,
        target_kelvin: int,
        transition: float = DEFAULT_CIRCADIAN_TRANSITION_SEC,
        force_color_mode: bool = False,
    ) -> bool:
        """Apply circadian color temperature to an active light entity if eligible and delta threshold exceeded."""
        st = self.hass.states.get(entity_id)
        if not st or st.state != "on":
            return False

        attrs = st.attributes
        supported_modes = [str(m).lower() for m in (attrs.get("supported_color_modes") or [])]
        if "color_temp" not in supported_modes:
            return False

        # Guard against disrupting active bulb effects (e.g. candle, fire, prism)
        effect = attrs.get("effect")
        if effect and str(effect).lower() not in ("off", "none"):
            return False

        # Guard against disrupting explicit color modes (e.g. RGB / HS / XY) unless restoring after notification
        color_mode = attrs.get("color_mode")
        is_explicit_color_mode = bool(
            color_mode and str(color_mode).lower() not in ("color_temp", "white", "unknown")
        )
        if is_explicit_color_mode and not force_color_mode:
            return False

        # Clamp target kelvin to hardware fixture limits (including group member limits)
        effective_target = clamp_kelvin_for_entity(self.hass, entity_id, target_kelvin)
        if effective_target is None:
            return False

        current_kelvin = attrs.get("color_temp_kelvin")
        if not current_kelvin and attrs.get("color_temp"):
            try:
                current_kelvin = int(1000000 / attrs["color_temp"])
            except (ZeroDivisionError, ValueError, TypeError):
                current_kelvin = None

        # Skip delta check when forcing exit from an explicit color mode so a stale kelvin attribute cannot block restore
        if current_kelvin is not None and not (force_color_mode and is_explicit_color_mode):
            delta = abs(effective_target - current_kelvin)
            if delta < DEFAULT_CIRCADIAN_MIN_DELTA_KELVIN:
                return False

        current_pct = int(round((attrs.get("brightness", 0) / 255.0) * 100))
        effective_max_pct = self.get_effective_max_brightness_pct(entity_id)
        target_pct = max(
            1,
            min(effective_max_pct, self._last_engine_target.get(room_id) or current_pct or 1),
        )

        # Include explicit brightness_pct and arm echo guard so Hue bulbs in prior XY scenes
        # never revert to cached scene brightness or trigger false manual overrides during the 15s fade
        service_data: Dict[str, Any] = {
            "entity_id": entity_id,
            "color_temp_kelvin": effective_target,
            "brightness_pct": target_pct,
            "transition": transition,
        }
        engine_context = Context()
        ttl = transition + DEFAULT_MESH_SETTLE_SEC + 5.0
        self.register_engine_context(engine_context.id, ttl)
        self._last_engine_target[room_id] = target_pct
        self._last_engine_command[room_id] = time.time()
        self.set_echo_guard(room_id, target_pct, current_pct, transition)

        _LOGGER.info(
            "PassableSmartLighting [%s]: Dynamic circadian transition: shifting %s from %sK to %sK at %s%% (trans: %.1fs)",
            room_id,
            entity_id,
            current_kelvin or "unknown",
            effective_target,
            target_pct,
            transition,
        )
        try:
            await self.hass.services.async_call("light", "turn_on", service_data, context=engine_context)
            return True
        except Exception as err:
            _LOGGER.warning(
                "PassableSmartLighting [%s]: Failed to apply dynamic circadian transition to %s: %s",
                room_id,
                entity_id,
                err,
            )
            return False

    async def async_evaluate_dynamic_circadian(self, room_id: Optional[str] = None) -> None:
        """Evaluate and apply dynamic circadian color temperature for active rooms."""
        cur_k = get_circadian_temp(self.hass)
        if cur_k != self._last_circadian_kelvin:
            self._last_circadian_kelvin = cur_k
            self.notify_summary_listeners()

        target_controllers = (
            [self._controllers[room_id]]
            if room_id and room_id in self._controllers
            else list(self._controllers.values())
        )

        for ctrl in target_controllers:
            if not ctrl.is_enabled:
                continue

            entry_data = ctrl.entry_data
            if not bool(entry_data.get(CONF_CIRCADIAN_ENABLED, DEFAULT_CIRCADIAN_ENABLED)):
                continue

            r_id = ctrl.room_id
            if r_id in self._calibrating_rooms:
                continue

            now = time.time()
            if room_id is None and (now - self._last_circadian_eval.get(r_id, 0.0)) < 30.0:
                continue

            async with self.get_lock(r_id):
                # Skip if manual override is active
                if self.is_manual_override_active(r_id):
                    continue

                # Skip if freeze bypass or force-off bypass is active
                is_frozen, is_forced_off = self.check_bypasses(
                    entry_data.get(CONF_BYPASS_FREEZE_ENTITIES) or [],
                    entry_data.get(CONF_BYPASS_OFF_ENTITIES) or [],
                    entry_data.get(CONF_MANUAL_OVERRIDE_ENTITY),
                )
                if is_frozen or is_forced_off or ctrl.freeze_bypass_active:
                    continue

                light_entity = entry_data.get(CONF_LIGHT_ENTITY)
                if not light_entity:
                    continue

                # Skip if simulating presence or holiday lighting active on this fixture
                if self.is_simulating_presence(light_entity) or self.is_holiday_active(light_entity):
                    continue

                self._last_circadian_eval[r_id] = time.time()
                min_temp = int(entry_data.get(CONF_MIN_COLOR_TEMP, DEFAULT_MIN_COLOR_TEMP))
                max_temp = int(entry_data.get(CONF_MAX_COLOR_TEMP, DEFAULT_MAX_COLOR_TEMP))
                target_kelvin = get_circadian_temp(self.hass, min_temp, max_temp)

                # Apply to primary light entity (or non-claimed members if notification is active)
                notif_showing = ctrl.is_notification_showing
                notif_light = ctrl.notification_light_entity
                if notif_showing and notif_light:
                    all_members = get_light_members(self.hass, light_entity)
                    remaining_members = [m for m in all_members if m != notif_light]
                    for member_ent in remaining_members:
                        await self.async_apply_circadian_to_entity(r_id, member_ent, target_kelvin)
                else:
                    await self.async_apply_circadian_to_entity(r_id, light_entity, target_kelvin)

                # Also apply to secondary lights if on and supported
                sec_lights = entry_data.get(CONF_SECONDARY_LIGHTS, DEFAULT_SECONDARY_LIGHTS) or []
                if isinstance(sec_lights, str):
                    sec_lights = [sec_lights]
                for sec_ent in sec_lights:
                    if sec_ent and not self.is_simulating_presence(sec_ent) and not self.is_holiday_active(sec_ent):
                        await self.async_apply_circadian_to_entity(r_id, sec_ent, target_kelvin)

    async def async_sync_helper(self, entity_id: Optional[str], target_state: bool) -> None:
        """Synchronize an existing helper entity (e.g. input_boolean) with engine context."""
        if not entity_id or not isinstance(entity_id, str):
            return
        domain = entity_id.split(".")[0]
        svc = "turn_on" if target_state else "turn_off"
        try:
            curr = safe_get_state(self.hass, entity_id, "unknown")
            expected = "on" if target_state else "off"
            if curr != expected:
                ctx = Context()
                self.register_engine_context(ctx.id, 10.0)
                await self.hass.services.async_call(domain, svc, {"entity_id": entity_id}, context=ctx)
        except Exception as err:
            _LOGGER.debug("Could not sync helper entity %s: %s", entity_id, err)

    def is_late_night_active(
        self,
        enabled: bool,
        cond_type: str,
        entity_id: Optional[Union[str, List[str]]],
        start_time_str: str,
        stop_time_str: str,
        start_entity: Optional[str] = None,
        stop_entity: Optional[str] = None,
        entity_states: Optional[Union[str, List[str]]] = None,
    ) -> bool:
        """Determine if late night mode is currently active."""
        if not enabled:
            return False

        raw_type = str(cond_type or "").strip().lower()
        if raw_type == "time":
            norm_type = LATE_NIGHT_MODE_DATETIME_HELPER if (start_entity or stop_entity) else LATE_NIGHT_MODE_FIXED_TIME
        elif raw_type in (LATE_NIGHT_MODE_FIXED_TIME, LATE_NIGHT_MODE_DATETIME_HELPER, LATE_NIGHT_MODE_ENTITY_STATE):
            norm_type = raw_type
        else:
            norm_type = LATE_NIGHT_MODE_FIXED_TIME

        if norm_type == LATE_NIGHT_MODE_ENTITY_STATE:
            if isinstance(entity_id, str):
                entities = [entity_id.strip()] if entity_id.strip() else []
            elif isinstance(entity_id, list):
                entities = [str(e).strip() for e in entity_id if e and str(e).strip()]
            else:
                entities = []

            if not entities:
                return False

            if isinstance(entity_states, str) and entity_states.strip():
                active_set = {s.strip().lower() for s in entity_states.split(",") if s.strip()}
            elif isinstance(entity_states, list) and entity_states:
                active_set = {str(s).strip().lower() for s in entity_states if str(s).strip()}
            else:
                active_set = set(DEFAULT_LATE_NIGHT_ACTIVE_STATES)

            for eid in entities:
                val = str(safe_get_state(self.hass, eid, "off")).strip().lower()
                if val in active_set:
                    return True
            return False

        # Time evaluation (fixed_time or datetime_helper)
        now_dt = dt_util.now()
        now_t = now_dt.time()

        if norm_type == LATE_NIGHT_MODE_DATETIME_HELPER:
            s_raw = safe_get_state(self.hass, start_entity, None) if start_entity else None
            e_raw = safe_get_state(self.hass, stop_entity, None) if stop_entity else None
            start_t = parse_time_string(s_raw if s_raw is not None else start_time_str, dtime(22, 0))
            stop_t = parse_time_string(e_raw if e_raw is not None else stop_time_str, dtime(6, 0))
        else:
            start_t = parse_time_string(start_time_str, dtime(22, 0))
            stop_t = parse_time_string(stop_time_str, dtime(6, 0))

        if start_t <= stop_t:
            return start_t <= now_t <= stop_t
        # Overnight wrapping
        return now_t >= start_t or now_t <= stop_t

    def check_bypasses(
        self,
        freeze_entities: List[str],
        off_entities: List[str],
        manual_override_entity: Optional[str] = None,
    ) -> Tuple[bool, bool]:
        """Check if any freeze or force-off bypasses are active. Returns (is_frozen, is_off)."""
        is_frozen = False
        is_off = False

        for ent in freeze_entities:
            if manual_override_entity and ent == manual_override_entity:
                continue
            val = str(safe_get_state(self.hass, ent, "off")).lower()
            if val in ACTIVE_STATES:
                is_frozen = True
                break

        for ent in off_entities:
            if manual_override_entity and ent == manual_override_entity:
                continue
            val = str(safe_get_state(self.hass, ent, "off")).lower()
            if val in ACTIVE_STATES:
                is_off = True
                break

        return is_frozen, is_off

    def check_presence(self, presence_entities: List[str]) -> bool:
        """Check if any configured presence sensor is ON."""
        for ent in presence_entities:
            val = str(safe_get_state(self.hass, ent, "off")).lower()
            if val in ("on", "home", "true", "active"):
                return True
        return False

    def check_media(self, media_entities: List[str]) -> bool:
        """Check if any configured media player is active."""
        for ent in media_entities:
            val = str(safe_get_state(self.hass, ent, "off")).lower()
            if val in ACTIVE_STATES:
                return True
        return False

    def is_timeout_scaling_active(self, scale_entities: Optional[Union[str, List[str]]]) -> bool:
        """Return True if any configured timeout scaling entity is active."""
        if scale_entities is None:
            entities = DEFAULT_TIMEOUT_SCALE_ENTITIES
        elif isinstance(scale_entities, str):
            entities = [scale_entities] if scale_entities else []
        else:
            entities = list(scale_entities)

        for ent in entities:
            val = str(safe_get_state(self.hass, ent, "off")).lower()
            if val in ACTIVE_STATES:
                return True
        return False

    def get_effective_presence_timeout_min(self, config: Dict[str, Any]) -> float:
        """Calculate effective vacancy timeout in minutes, applying scaling if active."""
        base_min = float(config.get(CONF_PRESENCE_TIMEOUT_MIN, DEFAULT_PRESENCE_TIMEOUT_MIN))
        scale_entities = config.get(CONF_TIMEOUT_SCALE_ENTITIES, DEFAULT_TIMEOUT_SCALE_ENTITIES)
        try:
            scale_factor = float(config.get(CONF_TIMEOUT_SCALE_FACTOR, DEFAULT_TIMEOUT_SCALE_FACTOR))
        except (TypeError, ValueError):
            scale_factor = DEFAULT_TIMEOUT_SCALE_FACTOR

        if scale_factor > 1.0 and self.is_timeout_scaling_active(scale_entities):
            return max(1.0, base_min * scale_factor)
        return max(1.0, base_min)

    async def async_handle_engine_cycle(self, params: Dict[str, Any]) -> None:
        """Execute one complete evaluation cycle for a room."""
        if self._is_stopping:
            return
        room_id = str(params.get("room_id", "default_room"))
        if room_id in self._calibrating_rooms:
            return
        async with self.get_lock(room_id):
            if room_id in self._calibrating_rooms:
                return
            await self._async_execute_cycle(params)

    async def _async_execute_cycle(self, p: Dict[str, Any]) -> None:
        """Internal execution of lighting engine logic with all safety guards."""
        room_id = str(p.get("room_id", "default"))
        light_entity = str(p.get("light_entity", ""))
        lux_sensor = str(p.get("lux_sensor", ""))
        trigger_id = str(p.get("trigger_id", "none"))

        if not light_entity or room_id in self._calibrating_rooms:
            return

        # Configuration unpacking
        presence_entities = p.get("presence_entity", [])
        if isinstance(presence_entities, str):
            presence_entities = [presence_entities] if presence_entities else []

        media_entities = p.get("media_entities", [])
        if isinstance(media_entities, str):
            media_entities = [media_entities] if media_entities else []

        bypass_freeze_entities = p.get("bypass_freeze_entities", [])
        if isinstance(bypass_freeze_entities, str):
            bypass_freeze_entities = [bypass_freeze_entities] if bypass_freeze_entities else []

        bypass_off_entities = p.get("bypass_off_entities", [])
        if isinstance(bypass_off_entities, str):
            bypass_off_entities = [bypass_off_entities] if bypass_off_entities else []

        secondary_lights = p.get(CONF_SECONDARY_LIGHTS, DEFAULT_SECONDARY_LIGHTS)
        if isinstance(secondary_lights, str):
            secondary_lights = [secondary_lights] if secondary_lights else []
        elif secondary_lights is None:
            secondary_lights = []

        suppress_main_when_secondary_on = bool(
            p.get(CONF_SUPPRESS_MAIN_WHEN_SECONDARY_ON, DEFAULT_SUPPRESS_MAIN_WHEN_SECONDARY_ON)
        )

        target_lux_seed = float(p.get("target_lux", DEFAULT_TARGET_LUX))
        default_lux_ratio = float(p.get("default_lux_ratio", DEFAULT_LUX_RATIO))
        presence_timeout_min = self.get_effective_presence_timeout_min(p)
        min_occupied_pct = int(p.get("min_occupied_pct", DEFAULT_MIN_OCCUPIED_PCT))
        circadian_enabled = bool(p.get("circadian_enabled", DEFAULT_CIRCADIAN_ENABLED))
        min_color_temp = int(p.get("min_color_temp", DEFAULT_MIN_COLOR_TEMP))
        max_color_temp = int(p.get("max_color_temp", DEFAULT_MAX_COLOR_TEMP))
        media_seed_pct = int(p.get("media_seed_pct", DEFAULT_MEDIA_SEED_PCT))
        media_learn_prefs = bool(p.get(CONF_MEDIA_LEARN_PREFS, DEFAULT_MEDIA_LEARN_PREFS))
        override_timeout_min = int(p.get("override_timeout_min", DEFAULT_OVERRIDE_TIMEOUT_MIN))
        manual_override_entity = p.get("manual_override_entity")
        ignore_max_override = bool(p.get("ignore_max_brightness_override", DEFAULT_IGNORE_MAX_BRIGHTNESS_OVERRIDE))

        late_night_enabled = bool(p.get("late_night_enabled", DEFAULT_LATE_NIGHT_ENABLED))
        late_night_pct = int(p.get("late_night_pct", DEFAULT_LATE_NIGHT_PCT))
        late_night_cond_type = str(p.get("late_night_condition_type", DEFAULT_LATE_NIGHT_CONDITION_TYPE))
        late_night_entity = p.get("late_night_entity")
        late_night_learn_prefs = bool(p.get(CONF_LATE_NIGHT_LEARN_PREFS, DEFAULT_LATE_NIGHT_LEARN_PREFS))
        late_night_start_time = str(p.get("late_night_start_time", DEFAULT_LATE_NIGHT_START_TIME))
        late_night_start_entity = p.get("late_night_start_entity")
        late_night_stop_time = str(p.get("late_night_stop_time", DEFAULT_LATE_NIGHT_STOP_TIME))
        late_night_stop_entity = p.get("late_night_stop_entity")
        late_night_entity_states = p.get(CONF_LATE_NIGHT_ENTITY_STATES)

        # Notification Light State & Group Disaggregation
        ctrl = self._controllers.get(room_id)
        notif_showing = ctrl.is_notification_showing if ctrl else False
        notif_light = ctrl.notification_light_entity if ctrl else None
        was_notif_showing = self._notification_showing_active.get(room_id, False)

        if notif_showing and notif_light:
            all_members = get_light_members(self.hass, light_entity)
            remaining_members = [m for m in all_members if m != notif_light]
            if len(remaining_members) == 1:
                active_light_target: Optional[Union[str, List[str]]] = remaining_members[0]
            elif len(remaining_members) > 1:
                active_light_target = remaining_members
            else:
                active_light_target = None

            # Read state from the remaining room lights, not the claimed notification bulb
            if remaining_members:
                target_state = None
                for t in remaining_members:
                    st = self.hass.states.get(t)
                    if st and st.state == "on":
                        target_state = st
                        break
                if target_state is None:
                    target_state = self.hass.states.get(remaining_members[0])

                is_light_on = target_state is not None and target_state.state == "on"
                current_pct = (
                    int(round((target_state.attributes.get("brightness", 0) / 255.0) * 100))
                    if is_light_on and target_state
                    else 0
                )
            else:
                is_light_on = False
                current_pct = 0
        else:
            active_light_target = light_entity
            light_state = self.hass.states.get(light_entity)
            is_light_on = light_state is not None and light_state.state == "on"
            current_pct = (
                int(round((light_state.attributes.get("brightness", 0) / 255.0) * 100))
                if is_light_on and light_state
                else 0
            )

        active_secondary_lights: List[str] = []
        for sec_ent in secondary_lights:
            sec_st = self.hass.states.get(sec_ent)
            if sec_st and sec_st.state == "on":
                active_secondary_lights.append(sec_ent)
        any_secondary_on = len(active_secondary_lights) > 0

        # 1. Power grid restoration protection
        # When Grid Outage Saver is enabled, powered rooms stay automated under the brightness cap.
        # Only halt evaluation via the legacy per-room guard when Grid Outage Saver is disabled/absent.
        if not (self._grid_outage and self._grid_outage.enabled):
            grid_entity = p.get("power_grid_entity")
            if grid_entity:
                grid_entity_str = str(grid_entity).strip()
                if grid_entity_str and grid_entity_str.lower() != "none":
                    grid_state = safe_get_state(self.hass, grid_entity_str, "on")
                    if str(grid_state).lower() in ("off", "unavailable", "unknown"):
                        _LOGGER.debug("PassableSmartLighting [%s]: Power grid offline. Halting cycle.", room_id)
                        return

        # 2. Bypass check
        is_simulating = self.is_simulating_presence(light_entity) or any(
            self.is_simulating_presence(s) for s in secondary_lights if s
        )
        is_holiday = self.is_holiday_active(light_entity) or any(
            self.is_holiday_active(s) for s in secondary_lights if s
        )

        is_frozen, is_forced_off = self.check_bypasses(
            bypass_freeze_entities, bypass_off_entities, manual_override_entity
        )
        if p.get("internal_freeze") or (ctrl and ctrl.freeze_bypass_active):
            is_frozen = True
        if is_simulating or is_holiday:
            is_forced_off = False

        if is_forced_off:
            if is_light_on:
                _LOGGER.info("PassableSmartLighting [%s]: Force-off bypass active. Turning off lights.", room_id)
                await self.async_turn_off_light(room_id, light_entity)
            if notif_light:
                await self.async_turn_off_light(room_id, notif_light)
            self._notification_showing_active[room_id] = False
            for sec_ent in active_secondary_lights:
                _LOGGER.info(
                    "PassableSmartLighting [%s]: Force-off bypass active. Turning off secondary light %s.",
                    room_id,
                    sec_ent,
                )
                await self.async_turn_off_light(room_id, sec_ent)
            self.clear_manual_override(room_id)
            await self.async_sync_helper(manual_override_entity, False)
            return

        # Check if notification just ended or was suppressed
        if was_notif_showing and not notif_showing:
            self._notification_showing_active[room_id] = False
            if (is_frozen or (ctrl and ctrl.is_notification_suppressed)) and notif_light:
                _LOGGER.info(
                    "PassableSmartLighting [%s]: Notification ended or suppressed; turning off %s.",
                    room_id,
                    notif_light,
                )
                await self.async_turn_off_light(room_id, notif_light)

        if is_frozen:
            _LOGGER.debug("PassableSmartLighting [%s]: Freeze bypass active. Holding current state.", room_id)
            return

        # 3. Hardware Echo Guard & Manual Override Detection
        if trigger_id == "secondary_light_change" and (is_simulating or is_holiday):
            _LOGGER.debug(
                "PassableSmartLighting [%s]: Secondary light change absorbed by active presence simulation or holiday lighting.",
                room_id,
            )
            return

        if trigger_id == "light_change":
            evt_context = p.get("context")

            # A0. Active presence simulation match
            if is_simulating:
                _LOGGER.debug(
                    "PassableSmartLighting [%s]: Light change event absorbed by active presence simulation.",
                    room_id,
                )
                return

            # A00. Active holiday lighting match
            if is_holiday:
                _LOGGER.debug(
                    "PassableSmartLighting [%s]: Light change event absorbed by active holiday lighting.",
                    room_id,
                )
                return

            # A000. Active visual notification match (only absorb if the entire light target is the notification bulb)
            if notif_showing and notif_light and notif_light == light_entity:
                _LOGGER.debug(
                    "PassableSmartLighting [%s]: Light change event absorbed by active visual notification.",
                    room_id,
                )
                return

            # A. Explicit Engine Context match
            if self.is_engine_context(evt_context):
                _LOGGER.debug(
                    "PassableSmartLighting [%s]: Echo guard absorbed light change via Context ID", room_id
                )
                return

            # B. Echo Guard Trajectory & Mesh Settle match
            if self.check_echo_guard(room_id, current_pct):
                _LOGGER.debug(
                    "PassableSmartLighting [%s]: Echo guard absorbed light change via Trajectory/Settling (%s%%)",
                    room_id,
                    current_pct,
                )
                return

            # C. Commanded Target match (within tolerance)
            last_target = self._last_engine_target.get(room_id)
            if last_target is not None and abs(current_pct - last_target) <= ECHO_GUARD_TOLERANCE_PCT:
                _LOGGER.debug(
                    "PassableSmartLighting [%s]: Absorbed report matching commanded target (%s%% ≈ %s%%)",
                    room_id,
                    current_pct,
                    last_target,
                )
                return

            # D. Startup Grace Period & Grid Restoration Settle Filter
            # (prevent false overrides during bridge/device reconnection or power restoration surges)
            ctrl = self._controllers.get(room_id)
            if ctrl and (time.time() - ctrl.started_at) < STARTUP_SETTLE_SEC:
                _LOGGER.debug(
                    "PassableSmartLighting [%s]: Ignoring light change during startup grace period (%s%%)",
                    room_id,
                    current_pct,
                )
                return
            if self.is_in_grid_restore_settle:
                _LOGGER.debug(
                    "PassableSmartLighting [%s]: Ignoring light change during grid restoration settle window (%s%%)",
                    room_id,
                    current_pct,
                )
                return

            # E. Entity availability / restoration filter
            from_st = str(p.get("trigger_from_state", "")).lower()
            if from_st in ("unavailable", "unknown", "none"):
                _LOGGER.debug(
                    "PassableSmartLighting [%s]: Ignoring light change from uninitialized/restored state (%s)",
                    room_id,
                    from_st,
                )
                return

            # F. Determine if this is a genuine user manual action
            is_user_ui = evt_context and getattr(evt_context, "user_id", None) is not None
            is_physical_turn_on = (from_st == "off" and is_light_on)
            from_b = p.get("trigger_from_brightness", 0)
            from_pct = int(round((from_b / 255.0) * 100)) if from_b else 0
            is_physical_dim = (
                from_st == "on"
                and is_light_on
                and abs(current_pct - from_pct) >= BRIGHTNESS_HYSTERESIS_PCT
            )
            is_color_change = bool(p.get("trigger_color_changed", False)) and from_st == "on" and is_light_on
            within_turn_on_window = bool(p.get("trigger_within_turn_on_window", False))

            # If not UI, not physical toggle from off, not physical dimmer/color adjustment, and not turned off: ignore
            if not (is_user_ui or is_physical_turn_on or is_physical_dim or is_color_change or not is_light_on):
                _LOGGER.debug(
                    "PassableSmartLighting [%s]: Ignoring minor fluctuation or attribute report (pct=%s%%, from=%s%%)",
                    room_id,
                    current_pct,
                    from_pct,
                )
                return

            # Genuine manual action detected
            is_manual_action = True

            # If turning on to 100% from OFF (or settling across staggered multi-dimmer reports):
            # Check the "Ignore Max Brightness Override" setting.
            # When enabled (default: True), turning on to 100% from off is treated as a normal turn-on
            # and MUST NOT engage manual override or lockout.
            # When disabled (False), turning on to 100% from off locks manual override.
            is_staggered_max_settle = (
                within_turn_on_window
                and ignore_max_override
                and not is_user_ui
            )
            if current_pct >= 95 and (from_st == "off" or is_staggered_max_settle):
                if ignore_max_override:
                    _LOGGER.info(
                        "PassableSmartLighting [%s]: Light turned on to %s%% (%s); ignoring manual override as configured.",
                        room_id,
                        current_pct,
                        "from off" if from_st == "off" else "staggered turn-on settle",
                    )
                    is_manual_action = False
                else:
                    _LOGGER.info(
                        "PassableSmartLighting [%s]: Light turned on to 100%% from off (Task full-brightness lock).",
                        room_id,
                    )
                    is_manual_action = True

            if is_manual_action and is_light_on:
                if self.is_grid_outage_active and not self.outage_allow_manual_override:
                    if active_light_target and self.is_outage_daytime_blocked(
                        active_light_target, room_id=room_id
                    ):
                        _LOGGER.info(
                            "PassableSmartLighting [%s]: Daytime grid outage strict mode active; turning manual light back OFF without locking override.",
                            room_id,
                        )
                        await self.async_turn_off_light(room_id, active_light_target, transition=1.0)
                        return
                    effective_max_pct = self.get_effective_max_brightness_pct(active_light_target)
                    if current_pct > (effective_max_pct + OUTAGE_CLAMP_TOLERANCE_PCT):
                        _LOGGER.info(
                            "PassableSmartLighting [%s]: Grid outage strict cap active; clamping manual %s%% to %s%%.",
                            room_id,
                            current_pct,
                            effective_max_pct,
                        )
                        if active_light_target:
                            await self.async_turn_on_light(
                                room_id,
                                active_light_target,
                                effective_max_pct,
                                circadian_enabled,
                                min_color_temp,
                                max_color_temp,
                                transition=1.0,
                            )
                        self.schedule_manual_override(room_id, override_timeout_min, manual_override_entity)
                        await self.async_sync_helper(manual_override_entity, True)
                        return

                self.schedule_manual_override(room_id, override_timeout_min, manual_override_entity)
                await self.async_sync_helper(manual_override_entity, True)

                # Trigger background learning from manual override with 180s dwell validation
                self._schedule_preference_learning(room_id, lux_sensor, current_pct, p)
                return

            if not is_light_on:
                # Turned off manually: if room is currently occupied, lock manual override so lights stay OFF
                self.cancel_pending_learning(room_id)
                is_currently_occupied = self.check_presence(presence_entities) if presence_entities else True
                if is_currently_occupied:
                    _LOGGER.info(
                        "PassableSmartLighting [%s]: Light turned OFF manually while room is occupied; locking manual override for %s min.",
                        room_id,
                        override_timeout_min,
                    )
                    self.schedule_manual_override(room_id, override_timeout_min, manual_override_entity)
                    await self.async_sync_helper(manual_override_entity, True)
                else:
                    self.clear_manual_override(room_id)
                    await self.async_sync_helper(manual_override_entity, False)
                return

        # 4. Check if manual override is currently locked via helper entity
        if manual_override_entity:
            if room_id in self._expired_restored_overrides:
                self._expired_restored_overrides.discard(room_id)
                if str(safe_get_state(self.hass, manual_override_entity, "off")).lower() in ("on", "true"):
                    await self.async_sync_helper(manual_override_entity, False)
            else:
                helper_val = str(safe_get_state(self.hass, manual_override_entity, "off")).lower()
                if helper_val in ("on", "true"):
                    if not self.is_manual_override_active(room_id):
                        # Helper was turned ON externally (e.g. from dashboard)
                        self.schedule_manual_override(room_id, override_timeout_min, manual_override_entity)
                elif helper_val in ("off", "false"):
                    if self.is_manual_override_active(room_id):
                        # Helper was turned OFF externally (e.g. from dashboard)
                        self.clear_manual_override(room_id)

        if self.is_manual_override_active(room_id) and trigger_id != "presence_off_timeout":
            _LOGGER.debug("PassableSmartLighting [%s]: Manual override active. Skipping auto-adjustment.", room_id)
            return

        # Presence Simulation Check (Yields control to PresenceSimulationCoordinator)
        if is_simulating:
            if ctrl and ctrl.vacancy_cancel is not None:
                ctrl.cancel_vacancy_timer()
            _LOGGER.debug(
                "PassableSmartLighting [%s]: Light '%s' is actively managed by Presence Simulation. Holding state.",
                room_id,
                light_entity,
            )
            return

        # Holiday Lighting Check (Yields control to HolidayLightingCoordinator)
        if is_holiday:
            if ctrl and ctrl.vacancy_cancel is not None:
                ctrl.cancel_vacancy_timer()
            _LOGGER.debug(
                "PassableSmartLighting [%s]: Light '%s' is actively managed by Holiday Lighting. Holding state.",
                room_id,
                light_entity,
            )
            return

        # 5. Presence & Vacancy Evaluation
        is_occupied = self.check_presence(presence_entities) if presence_entities else True

        if not is_occupied:
            # If notification ended or was suppressed while room is vacant, ensure notification bulb turns off
            if was_notif_showing and not notif_showing and notif_light:
                _LOGGER.info(
                    "PassableSmartLighting [%s]: Notification ended or suppressed while room is vacant; turning off %s.",
                    room_id,
                    notif_light,
                )
                await self.async_turn_off_light(room_id, notif_light)
                self._notification_showing_active[room_id] = False

            # Vacancy timeout handling
            if trigger_id == "presence_off_timeout":
                _LOGGER.info("PassableSmartLighting [%s]: Vacancy timeout elapsed. Turning lights OFF.", room_id)
                await self.async_turn_off_light(room_id, light_entity)
                if notif_light:
                    await self.async_turn_off_light(room_id, notif_light)
                self._notification_showing_active[room_id] = False
                if not is_frozen:
                    for sec_ent in active_secondary_lights:
                        _LOGGER.info(
                            "PassableSmartLighting [%s]: Vacancy timeout elapsed. Turning secondary light %s OFF.",
                            room_id,
                            sec_ent,
                        )
                        await self.async_turn_off_light(room_id, sec_ent)
                self.clear_manual_override(room_id)
                self.cancel_pending_learning(room_id)
                self.clear_lux_history(room_id)
                await self.async_sync_helper(manual_override_entity, False)
                return

            # Live Turn-On while Vacant vs Startup/Fail-Safe Vacancy Recovery:
            # If lights are on in an unoccupied room and no timer is currently running:
            if is_light_on or any_secondary_on or (notif_light and safe_get_state(self.hass, notif_light) == "on"):
                ctrl = self._controllers.get(room_id)
                if ctrl and ctrl.vacancy_cancel is None:
                    timeout_sec = float(presence_timeout_min * 60)

                    # Check if this is a live switch action (e.g. someone turned on lights from off,
                    # or adjusted brightness before entering the room).
                    # Grant a fresh entry vacancy countdown forward in time (Approach A) so occupants
                    # entering a dark room are not plunged into darkness before crossing the doorway.
                    if trigger_id in ("light_change", "manual_turn_on", "secondary_light_change"):
                        _LOGGER.info(
                            "PassableSmartLighting [%s]: Light turned on in unoccupied room via %s. Arming %s min entry vacancy countdown.",
                            room_id,
                            trigger_id,
                            presence_timeout_min,
                        )
                        ctrl.schedule_vacancy_timer(delay_sec=timeout_sec)
                    else:
                        # Startup / Offline / Periodic Recovery (e.g. startup, reload, heartbeat):
                        # Use historical presence timestamps to check if timeout already elapsed while offline.
                        remaining_sec = ctrl.get_vacancy_remaining_sec(presence_entities, timeout_sec)
                        if remaining_sec <= 0.0:
                            _LOGGER.info(
                                "PassableSmartLighting [%s]: Vacancy timeout elapsed while offline/reboot. Turning lights OFF immediately.",
                                room_id,
                            )
                            await self.async_turn_off_light(room_id, light_entity)
                            if notif_light:
                                await self.async_turn_off_light(room_id, notif_light)
                            self._notification_showing_active[room_id] = False
                            if not is_frozen:
                                for sec_ent in active_secondary_lights:
                                    await self.async_turn_off_light(room_id, sec_ent)
                            self.clear_manual_override(room_id)
                            self.cancel_pending_learning(room_id)
                            self.clear_lux_history(room_id)
                            await self.async_sync_helper(manual_override_entity, False)
                        else:
                            _LOGGER.info(
                                "PassableSmartLighting [%s]: Unoccupied room with lights on detected on %s. Resuming vacancy timer (%.1fs remaining).",
                                room_id,
                                trigger_id,
                                remaining_sec,
                            )
                            ctrl.schedule_vacancy_timer(delay_sec=remaining_sec)
            return

        # Main Ceiling Light Suppression when secondary lights are active in occupied room
        if suppress_main_when_secondary_on and any_secondary_on:
            if is_light_on and active_light_target:
                _LOGGER.info(
                    "PassableSmartLighting [%s]: Secondary light(s) %s active with main suppression enabled. Turning main lights OFF.",
                    room_id,
                    active_secondary_lights,
                )
                await self.async_turn_off_light(room_id, active_light_target)
            _LOGGER.debug(
                "PassableSmartLighting [%s]: Room occupied with secondary light(s) active. Suppressing main lights.",
                room_id,
            )
            return

        # Actuate notification light if actively showing
        if notif_showing and notif_light:
            notif_color = ctrl.entry_data.get(CONF_NOTIFICATION_COLOR, DEFAULT_NOTIFICATION_COLOR)
            notif_pct = int(ctrl.entry_data.get(CONF_NOTIFICATION_BRIGHTNESS_PCT, DEFAULT_NOTIFICATION_BRIGHTNESS_PCT))
            await self.async_set_notification_light(room_id, notif_light, notif_color, notif_pct)
            self._notification_showing_active[room_id] = True
        elif was_notif_showing and not notif_showing:
            self._notification_showing_active[room_id] = False
            if notif_light:
                min_temp = int(p.get(CONF_MIN_COLOR_TEMP, DEFAULT_MIN_COLOR_TEMP))
                max_temp = int(p.get(CONF_MAX_COLOR_TEMP, DEFAULT_MAX_COLOR_TEMP))
                all_members = get_light_members(self.hass, light_entity)
                other_members = [m for m in all_members if m != notif_light]

                if notif_light in all_members and other_members:
                    other_on_states = [
                        st
                        for m in other_members
                        if (st := self.hass.states.get(m)) is not None and st.state == "on"
                    ]
                    if is_occupied and other_on_states:
                        if self._last_engine_target.get(room_id) is None:
                            pcts = [
                                int(round(((st.attributes.get("brightness") or 0) / 255.0) * 100))
                                for st in other_on_states
                            ]
                            avg_other_pct = int(round(sum(pcts) / len(pcts))) if pcts else 100
                            self._last_engine_target[room_id] = max(1, min(100, avg_other_pct))
                        _LOGGER.info(
                            "PassableSmartLighting [%s]: Notification ended in occupied room. Restoring %s to circadian white.",
                            room_id,
                            notif_light,
                        )
                        restored = await self.async_apply_circadian_to_entity(
                            room_id,
                            notif_light,
                            get_circadian_temp(self.hass, min_temp, max_temp),
                            force_color_mode=True,
                        )
                        if not restored:
                            await self.async_turn_on_light(
                                room_id,
                                notif_light,
                                self._last_engine_target.get(room_id, 100),
                                circadian_enabled,
                                min_temp,
                                max_temp,
                                transition=float(p.get("transition", 1.0)),
                            )
                    else:
                        _LOGGER.info(
                            "PassableSmartLighting [%s]: Notification ended with other room lights off; turning off %s.",
                            room_id,
                            notif_light,
                        )
                        await self.async_turn_off_light(room_id, notif_light)
                        is_light_on = False
                        current_pct = 0
                elif notif_light in all_members:
                    if is_occupied and is_light_on:
                        _LOGGER.info(
                            "PassableSmartLighting [%s]: Notification ended in occupied room. Restoring %s to circadian white.",
                            room_id,
                            notif_light,
                        )
                        await self.async_apply_circadian_to_entity(
                            room_id,
                            notif_light,
                            get_circadian_temp(self.hass, min_temp, max_temp),
                            force_color_mode=True,
                        )
                    else:
                        await self.async_turn_off_light(room_id, notif_light)
                else:
                    _LOGGER.info(
                        "PassableSmartLighting [%s]: Dedicated notification light ended; turning off %s.",
                        room_id,
                        notif_light,
                    )
                    await self.async_turn_off_light(room_id, notif_light)

        # 6. Mode & Target Calculation (Occupied Room)
        learning_data = self.store.data
        room_curves = learning_data.get("room_curves", {}).get(room_id, {})
        user_prefs = learning_data.get("user_prefs", {}).get(room_id, [])
        media_prefs = learning_data.get("media_prefs", {}).get(room_id, [])
        late_night_prefs = learning_data.get("late_night_prefs", {}).get(room_id, [])
        cmd_transition = float(p.get("transition", 1.0))
        effective_max_pct = self.get_effective_max_brightness_pct(active_light_target)

        # Daytime Grid Outage Conservation: prevent automated indoor turn-ons when daylight is sufficient
        if active_light_target and self.is_outage_daytime_blocked(
            active_light_target, room_id=room_id
        ):
            self._last_active_mode[room_id] = "grid_outage_daytime"
            if is_light_on and not self.is_manual_override_active(room_id):
                _LOGGER.info(
                    "PassableSmartLighting [%s]: Daytime grid outage conservation active; turning lights OFF.",
                    room_id,
                )
                await self.async_turn_off_light(room_id, active_light_target)
            else:
                _LOGGER.debug(
                    "PassableSmartLighting [%s]: Daytime grid outage conservation active; suppressing automated turn-on.",
                    room_id,
                )
            return

        # Mode A: Media Playing
        if self.check_media(media_entities):
            self._last_active_mode[room_id] = "media"
            media_respect_ambient = bool(
                p.get(CONF_MEDIA_RESPECT_AMBIENT_LUX, DEFAULT_MEDIA_RESPECT_AMBIENT_LUX)
            )
            if media_respect_ambient and lux_sensor:
                opt_lux = self.get_smoothed_lux_optional(room_id, lux_sensor)
                if opt_lux is not None:
                    sun_state = self.hass.states.get("sun.sun")
                    elev = float(sun_state.attributes.get("elevation", 0)) if sun_state else 0.0
                    azim = (
                        float(sun_state.attributes.get("azimuth", 0))
                        if sun_state and "azimuth" in sun_state.attributes
                        else None
                    )
                    target_lux = calculate_learned_target_lux(target_lux_seed, user_prefs, elev, azim)
                    lux_deadband = max(MIN_LUX_DEADBAND, target_lux * LUX_DEADBAND_PCT)

                    # Bulb separation: determine natural ambient daylight without bulb contribution
                    if is_light_on and current_pct > 0:
                        current_bulb_lux = get_expected_lux(room_curves, float(current_pct), default_lux_ratio)
                        natural_ambient = max(0.0, opt_lux - current_bulb_lux)
                    else:
                        natural_ambient = max(0.0, opt_lux)

                    was_suppressed = self._media_daylight_suppressed.get(room_id, False)
                    should_suppress = (
                        natural_ambient >= (target_lux - lux_deadband)
                        if was_suppressed
                        else natural_ambient >= (target_lux + lux_deadband)
                    )
                    if should_suppress:
                        self._media_daylight_suppressed[room_id] = True
                        if is_light_on and active_light_target:
                            _LOGGER.info(
                                "PassableSmartLighting [%s]: Media active but natural daylight sufficient (%.1f >= %.1f). Turning lights OFF.",
                                room_id,
                                natural_ambient,
                                target_lux,
                            )
                            await self.async_turn_off_light(room_id, active_light_target)
                        else:
                            _LOGGER.debug(
                                "PassableSmartLighting [%s]: Media active but natural daylight sufficient (%.1f >= %.1f). Keeping lights OFF.",
                                room_id,
                                natural_ambient,
                                target_lux,
                            )
                        return

            self._media_daylight_suppressed[room_id] = False
            target_pct = (
                int(sum(media_prefs) / len(media_prefs))
                if (media_prefs and media_learn_prefs)
                else media_seed_pct
            )
            if target_pct <= 0:
                if is_light_on and active_light_target:
                    await self.async_turn_off_light(room_id, active_light_target)
                return
            target_pct = min(target_pct, effective_max_pct)
            if abs(current_pct - target_pct) >= 3 and active_light_target:
                _LOGGER.info(
                    "PassableSmartLighting [%s]: Media active. Setting lights to %s%% (learned/seed)",
                    room_id,
                    target_pct,
                )
                await self.async_turn_on_light(
                    room_id,
                    active_light_target,
                    target_pct,
                    circadian_enabled,
                    min_color_temp,
                    max_color_temp,
                    transition=cmd_transition,
                )
            return
        else:
            self._media_daylight_suppressed[room_id] = False

        # Mode B: Late Night Mode
        if self.is_late_night_active(
            late_night_enabled,
            late_night_cond_type,
            late_night_entity,
            late_night_start_time,
            late_night_stop_time,
            late_night_start_entity,
            late_night_stop_entity,
            entity_states=late_night_entity_states,
        ):
            self._last_active_mode[room_id] = "late_night"
            target_pct = (
                int(sum(late_night_prefs) / len(late_night_prefs))
                if (late_night_prefs and late_night_learn_prefs)
                else late_night_pct
            )
            if target_pct <= 0:
                if is_light_on and active_light_target:
                    await self.async_turn_off_light(room_id, active_light_target)
                return
            target_pct = min(target_pct, effective_max_pct)
            if abs(current_pct - target_pct) >= 3 and active_light_target:
                _LOGGER.info(
                    "PassableSmartLighting [%s]: Late night mode active. Setting lights to %s%%",
                    room_id,
                    target_pct,
                )
                await self.async_turn_on_light(
                    room_id,
                    active_light_target,
                    target_pct,
                    circadian_enabled,
                    min_color_temp,
                    max_color_temp,
                    transition=cmd_transition,
                )
            return

        # Mode C: Daytime Ambient Lux Targeting
        prev_mode = self._last_active_mode.get(room_id)
        self._last_active_mode[room_id] = "occupied"
        mode_just_changed = prev_mode in ("media", "late_night") or trigger_id in (
            "media_change",
            "late_night_change",
            "override_expired",
            "notification_trigger_change",
            "notification_cleared",
            "grid_outage_started",
            "grid_outage_daytime_started",
            "grid_outage_daytime_ended",
            "grid_outage_soc_tier_changed",
            "grid_outage_settings_updated",
            "grid_outage_disabled",
            "grid_restored",
        )

        sun_state = self.hass.states.get("sun.sun")
        elev = float(sun_state.attributes.get("elevation", 0)) if sun_state else 0.0
        azim = float(sun_state.attributes.get("azimuth", 0)) if sun_state and "azimuth" in sun_state.attributes else None
        target_lux = calculate_learned_target_lux(target_lux_seed, user_prefs, elev, azim)

        opt_lux = self.get_smoothed_lux_optional(room_id, lux_sensor) if lux_sensor else None
        if opt_lux is None:
            if not is_light_on and (elev <= 0.0 or min_occupied_pct > 0):
                fallback_pct = min(
                    effective_max_pct,
                    max(MIN_VISIBLE_PCT, int(min_occupied_pct) if min_occupied_pct > 0 else 50),
                )
                _LOGGER.info(
                    "PassableSmartLighting [%s]: Lux sensor unavailable/unknown on occupancy; applying fallback brightness %s%%.",
                    room_id,
                    fallback_pct,
                )
                self._last_ambient_adjust[room_id] = time.time()
                if active_light_target:
                    await self.async_turn_on_light(
                        room_id,
                        active_light_target,
                        fallback_pct,
                        circadian_enabled,
                        min_color_temp,
                        max_color_temp,
                        transition=cmd_transition,
                    )
            else:
                _LOGGER.debug(
                    "PassableSmartLighting [%s]: Lux sensor unavailable/unknown; holding current light state.",
                    room_id,
                )
            return

        current_lux = opt_lux
        if is_light_on and current_pct > 0:
            current_bulb_lux = get_expected_lux(room_curves, float(current_pct), default_lux_ratio)
            natural_ambient = max(0.0, current_lux - current_bulb_lux)
        else:
            natural_ambient = max(0.0, current_lux)

        needed_pct = calculate_required_pct(
            target_lux, current_lux, room_curves, default_lux_ratio, min_occupied_pct, active_pct=current_pct
        )
        if needed_pct > 0:
            needed_pct = min(needed_pct, effective_max_pct)

        # Check hysteresis and deadbands
        pct_diff = abs(current_pct - needed_pct)
        lux_diff = abs(current_lux - target_lux)
        lux_deadband = max(MIN_LUX_DEADBAND, target_lux * LUX_DEADBAND_PCT)

        now_ts = time.time()
        last_adj = self._last_ambient_adjust.get(room_id, 0.0)
        time_since_last_adj = now_ts - last_adj

        if not is_light_on and needed_pct > 0:
            _LOGGER.info(
                "PassableSmartLighting [%s]: Occupancy detected. Turning lights ON to %s%% (Target Lux: %.1f, Current: %.1f)",
                room_id,
                needed_pct,
                target_lux,
                current_lux,
            )
            self._last_ambient_adjust[room_id] = now_ts
            if active_light_target:
                await self.async_turn_on_light(
                    room_id,
                    active_light_target,
                    needed_pct,
                    circadian_enabled,
                    min_color_temp,
                    max_color_temp,
                    transition=cmd_transition,
                )
            # Schedule automated yield calibration if dark outside (sun elev < -4°) and no secondary lights on
            if elev < -4.0 and not any_secondary_on and not notif_showing:
                self._schedule_automated_yield_learning(room_id, lux_sensor, needed_pct, current_lux, p)
        elif is_light_on:
            if needed_pct == 0 and trigger_id in ("light_change", "manual_turn_on"):
                # User just turned on the switch; maintain comfortable floor rather than plunging room into darkness
                effective_floor = min(effective_max_pct, max(MIN_VISIBLE_PCT, int(min_occupied_pct or 0)))
                if abs(current_pct - effective_floor) >= 5:
                    _LOGGER.info(
                        "PassableSmartLighting [%s]: Light turned on while ambient lux sufficient; holding minimum floor (%s%%) instead of turning off.",
                        room_id,
                        effective_floor,
                    )
                    self._last_ambient_adjust[room_id] = now_ts
                    if active_light_target:
                        await self.async_turn_on_light(
                            room_id,
                            active_light_target,
                            effective_floor,
                            circadian_enabled,
                            min_color_temp,
                            max_color_temp,
                            transition=cmd_transition,
                        )
            else:
                # 1. Staleness & Settling Cooldown Check for slow sensors (e.g. Matter/Zigbee)
                if not mode_just_changed:
                    cooldown_sec = float(p.get(CONF_SETTLING_COOLDOWN_SEC, DEFAULT_SETTLING_COOLDOWN_SEC))
                    last_cmd_ts = self._last_engine_command.get(room_id, 0.0)
                    time_since_last_cmd = now_ts - last_cmd_ts

                    sensor_st = self.hass.states.get(lux_sensor)
                    is_sensor_stale = False
                    if sensor_st and sensor_st.last_updated:
                        sensor_ts = dt_util.as_utc(sensor_st.last_updated).timestamp()
                        if sensor_ts <= (last_cmd_ts + ECHO_CONVERGENCE_SETTLE_SEC):
                            is_sensor_stale = True

                    if (is_sensor_stale or time_since_last_cmd < cooldown_sec) and trigger_id in (
                        "lux_change",
                        "heartbeat",
                        "time_pattern",
                    ):
                        _LOGGER.debug(
                            "PassableSmartLighting [%s]: Skipping closed-loop trim — sensor settling/stale (stale=%s, elapsed=%.1fs < %.1fs cooldown).",
                            room_id,
                            is_sensor_stale,
                            time_since_last_cmd,
                            cooldown_sec,
                        )
                        return

                # Ambient daylight shut-off with Schmitt-trigger deadband and rate-limit guard
                if needed_pct == 0 and min_occupied_pct == 0:
                    if mode_just_changed or (
                        trigger_id in ("lux_change", "heartbeat", "time_pattern")
                        and natural_ambient >= (target_lux + lux_deadband)
                        and time_since_last_adj >= LUX_ADJUST_RATE_LIMIT_SEC
                    ):
                        _LOGGER.info(
                            "PassableSmartLighting [%s]: Natural ambient lux sufficient (%.1f >= %.1f). Turning lights OFF.",
                            room_id,
                            natural_ambient,
                            target_lux,
                        )
                        self._last_ambient_adjust[room_id] = now_ts
                        if active_light_target:
                            await self.async_turn_off_light(room_id, active_light_target)
                    return

                # Direct transition when exiting Media / Late Night / Manual Override mode
                if mode_just_changed:
                    if pct_diff >= BRIGHTNESS_HYSTERESIS_PCT and needed_pct > 0:
                        _LOGGER.info(
                            "PassableSmartLighting [%s]: Mode transition to occupied ambient target: setting brightness from %s%% to %s%% (Trans: %.1fs)",
                            room_id,
                            current_pct,
                            needed_pct,
                            cmd_transition,
                        )
                        self._last_ambient_adjust[room_id] = now_ts
                        if active_light_target:
                            await self.async_turn_on_light(
                                room_id,
                                active_light_target,
                                needed_pct,
                                circadian_enabled,
                                min_color_temp,
                                max_color_temp,
                                transition=cmd_transition,
                            )
                    return

                # 2. Severe lux deficit & hysteresis evaluation
                is_severe_deficit = (current_lux < (target_lux - SEVERE_LUX_DEFICIT_THRESHOLD))
                should_adjust = (pct_diff >= BRIGHTNESS_HYSTERESIS_PCT and lux_diff > lux_deadband) or (
                    is_severe_deficit and lux_diff > lux_deadband
                )

                if should_adjust:
                    if needed_pct == current_pct:
                        return

                    # Rate limit to prevent hunting during rapid outdoor fluctuations
                    if time_since_last_adj < LUX_ADJUST_RATE_LIMIT_SEC and trigger_id == "lux_change" and not is_severe_deficit:
                        _LOGGER.debug(
                            "PassableSmartLighting [%s]: Ambient adjustment rate-limited (%.1fs < %.1fs).",
                            room_id,
                            time_since_last_adj,
                            LUX_ADJUST_RATE_LIMIT_SEC,
                        )
                        return

                    # 3. Bounded gentle step trimming
                    effective_floor = min(effective_max_pct, max(MIN_VISIBLE_PCT, int(min_occupied_pct or 0)))
                    if needed_pct > current_pct:
                        step = min(MAX_CLOSED_LOOP_TRIM_PCT, needed_pct - current_pct)
                        target_trim_pct = min(effective_max_pct, current_pct + max(5, step))
                    else:
                        step = min(MAX_CLOSED_LOOP_TRIM_PCT, current_pct - needed_pct)
                        target_trim_pct = max(effective_floor, current_pct - max(5, step))
                    target_trim_pct = min(effective_max_pct, target_trim_pct)

                    if target_trim_pct == current_pct:
                        return

                    transition = cmd_transition
                    _LOGGER.info(
                        "PassableSmartLighting [%s]: Adjusting brightness from %s%% to %s%% (Target Lux: %.1f, Current: %.1f, Needed: %s%%, Trans: %.1fs)",
                        room_id,
                        current_pct,
                        target_trim_pct,
                        target_lux,
                        current_lux,
                        needed_pct,
                        transition,
                    )
                    self._last_ambient_adjust[room_id] = now_ts
                    if active_light_target:
                        await self.async_turn_on_light(
                            room_id,
                            active_light_target,
                            target_trim_pct,
                            circadian_enabled,
                            min_color_temp,
                            max_color_temp,
                            transition=transition,
                        )
                    if elev < -4.0 and not any_secondary_on and not notif_showing:
                        self._schedule_automated_yield_learning(room_id, lux_sensor, target_trim_pct, current_lux, p)

    def cancel_pending_learning(self, room_id: str) -> None:
        """Cancel any scheduled preference or automated learning for a room."""
        handle = self._pending_learning_handles.pop(room_id, None)
        if handle:
            try:
                handle()
            except Exception:
                pass
        auto_handle = self._automated_learning_handles.pop(room_id, None)
        if auto_handle:
            try:
                auto_handle()
            except Exception:
                pass
        task = self._stabilizing_tasks.pop(room_id, None)
        if task and not task.done():
            task.cancel()

    def _schedule_preference_learning(
        self, room_id: str, lux_sensor: str, current_pct: int, p: Dict[str, Any]
    ) -> None:
        """Schedule preference learning with 180s dwell validation to filter transient adjustments."""
        self.cancel_pending_learning(room_id)

        if self.is_grid_outage_active:
            _LOGGER.debug(
                "PassableSmartLighting [%s]: Skipping preference learning while grid outage cap is active.",
                room_id,
            )
            return

        if self.is_notification_active(room_id):
            _LOGGER.debug(
                "PassableSmartLighting [%s]: Skipping preference learning while visual notification is active.",
                room_id,
            )
            return

        # Tag operating context at adjustment time
        is_media = self.check_media(p.get("media_entities", []))
        is_late_night = self.is_late_night_active(
            bool(p.get("late_night_enabled", False)),
            str(p.get("late_night_condition_type", "time")),
            p.get("late_night_entity"),
            str(p.get("late_night_start_time", "22:00:00")),
            str(p.get("late_night_stop_time", "06:00:00")),
            p.get("late_night_start_entity"),
            p.get("late_night_stop_entity"),
        )
        if is_media and not bool(p.get(CONF_MEDIA_LEARN_PREFS, DEFAULT_MEDIA_LEARN_PREFS)):
            _LOGGER.debug(
                "PassableSmartLighting [%s]: Skipping preference learning (media preference learning is disabled).",
                room_id,
            )
            return

        if is_late_night and not bool(p.get(CONF_LATE_NIGHT_LEARN_PREFS, DEFAULT_LATE_NIGHT_LEARN_PREFS)):
            _LOGGER.debug(
                "PassableSmartLighting [%s]: Skipping preference learning (late night preference learning is disabled).",
                room_id,
            )
            return

        mode_tag = "media" if is_media else ("late_night" if is_late_night else "general")

        @callback
        def _on_dwell_completed(_now: Any) -> None:
            self._pending_learning_handles.pop(room_id, None)
            task = self.hass.async_create_task(
                self._async_commit_learned_preference(
                    room_id, lux_sensor, current_pct, p, mode_tag=mode_tag
                )
            )
            self._stabilizing_tasks[room_id] = task

        _LOGGER.debug(
            "PassableSmartLighting [%s]: Scheduled preference learning (%s mode) with %.0fs dwell validation",
            room_id,
            mode_tag,
            DWELL_TIME_SEC,
        )
        self._pending_learning_handles[room_id] = async_call_later(
            self.hass, DWELL_TIME_SEC, _on_dwell_completed
        )

    async def _async_commit_learned_preference(
        self, room_id: str, lux_sensor: str, current_pct: int, p: Dict[str, Any], mode_tag: str = "general"
    ) -> None:
        """Commit learned user preference and update yield curves with daylight protection."""
        try:
            if self.is_notification_active(room_id):
                _LOGGER.debug(
                    "PassableSmartLighting [%s]: Visual notification active during dwell; discarding preference point.",
                    room_id,
                )
                return

            # 1. Verify light is still on and close to commanded percentage
            light_entity = p.get("light_entity")
            light_st = self.hass.states.get(light_entity) if light_entity else None
            if not light_st or light_st.state != "on":
                _LOGGER.debug("PassableSmartLighting [%s]: Light turned off during dwell; discarding preference.", room_id)
                return

            live_pct = int(round((light_st.attributes.get("brightness", 0) / 255.0) * 100))
            if abs(live_pct - current_pct) > 5:
                _LOGGER.debug("PassableSmartLighting [%s]: Light brightness altered during dwell; discarding preference.", room_id)
                return

            # 1b. Verify active operating mode at dwell completion still matches mode_tag
            now_media = self.check_media(p.get("media_entities", []))
            now_late_night = self.is_late_night_active(
                bool(p.get("late_night_enabled", False)),
                str(p.get("late_night_condition_type", "time")),
                p.get("late_night_entity"),
                str(p.get("late_night_start_time", "22:00:00")),
                str(p.get("late_night_stop_time", "06:00:00")),
                p.get("late_night_start_entity"),
                p.get("late_night_stop_entity"),
            )
            now_mode_tag = "media" if now_media else ("late_night" if now_late_night else "general")
            if now_mode_tag != mode_tag:
                _LOGGER.debug(
                    "PassableSmartLighting [%s]: Operating mode changed during dwell (%s -> %s); discarding preference.",
                    room_id,
                    mode_tag,
                    now_mode_tag,
                )
                return

            # Context-Aware Preference Commit Branching
            if mode_tag == "media":
                if not bool(p.get(CONF_MEDIA_LEARN_PREFS, DEFAULT_MEDIA_LEARN_PREFS)):
                    _LOGGER.debug(
                        "PassableSmartLighting [%s]: Media preference learning disabled; discarding preference point.",
                        room_id,
                    )
                    return
                m_prefs = self.store.data.setdefault("media_prefs", {}).setdefault(room_id, [])
                m_prefs.append(current_pct)
                if len(m_prefs) > 20:
                    del m_prefs[:-20]
                self.store.schedule_save(delay=30.0)
                _LOGGER.info(
                    "PassableSmartLighting [%s]: 📺 Committed media brightness preference: %s%% (history: %s)",
                    room_id,
                    current_pct,
                    m_prefs,
                )
                return

            if mode_tag == "late_night":
                if not bool(p.get(CONF_LATE_NIGHT_LEARN_PREFS, DEFAULT_LATE_NIGHT_LEARN_PREFS)):
                    _LOGGER.debug(
                        "PassableSmartLighting [%s]: Late night preference learning disabled; discarding preference point.",
                        room_id,
                    )
                    return
                ln_prefs = self.store.data.setdefault("late_night_prefs", {}).setdefault(room_id, [])
                ln_prefs.append(current_pct)
                if len(ln_prefs) > 20:
                    del ln_prefs[:-20]
                self.store.schedule_save(delay=30.0)
                _LOGGER.info(
                    "PassableSmartLighting [%s]: 🌙 Committed late night brightness preference: %s%% (history: %s)",
                    room_id,
                    current_pct,
                    ln_prefs,
                )
                return

            # General mode (ambient daylight & dark-hours yield curves)
            # 2. Get settled ambient lux (dwell time guarantees sensor lag has fully resolved)
            lux_now = self.get_smoothed_lux(room_id, lux_sensor)
            if lux_now <= 0:
                _LOGGER.warning("PassableSmartLighting [%s]: Rejecting pref — lux reading is %.1f", room_id, lux_now)
                return

            sun_state = self.hass.states.get("sun.sun")
            elev = float(sun_state.attributes.get("elevation", 0)) if sun_state else 0.0
            azim = float(sun_state.attributes.get("azimuth", 0)) if sun_state and "azimuth" in sun_state.attributes else None

            # 3. Store user preference
            prefs = self.store.data.setdefault("user_prefs", {}).setdefault(room_id, [])
            pref_entry: Dict[str, Any] = {
                "sun_elev": round(elev, 1),
                "preferred_lux": round(lux_now, 1),
            }
            if azim is not None:
                pref_entry["sun_azimuth"] = round(azim, 1)

            prefs.append(pref_entry)
            if len(prefs) > 50:
                prefs.pop(0)

            # 4. Yield Curve Update with Daylight & Secondary Light Protection:
            # ONLY record yield curves during dark hours (sun elevation < -4°) where ambient daylight ~ 0,
            # AND when no secondary/auxiliary lights are active (to prevent lumen contamination).
            sec_lights = p.get(CONF_SECONDARY_LIGHTS, DEFAULT_SECONDARY_LIGHTS)
            if isinstance(sec_lights, str):
                sec_lights = [sec_lights] if sec_lights else []
            any_sec_on = any(safe_get_state(self.hass, s, "off") == "on" for s in (sec_lights or []))

            if elev < -4.0:
                if any_sec_on:
                    _LOGGER.debug(
                        "PassableSmartLighting [%s]: Secondary light(s) active. Preserved yield curve from contamination.",
                        room_id,
                    )
                else:
                    curves = self.store.data.setdefault("room_curves", {}).setdefault(room_id, {})
                    _update_monotonic_curve_point(curves, current_pct, lux_now)
                    _LOGGER.info(
                        "PassableSmartLighting [%s]: 🌙 Dark hours yield curve updated: %s%% = %.1f lx",
                        room_id,
                        current_pct,
                        lux_now,
                    )
            else:
                _LOGGER.debug(
                    "PassableSmartLighting [%s]: Daylight present (elev=%.1f°). Preserved yield curve from daylight contamination.",
                    room_id,
                    elev,
                )

            # Schedule delayed atomic save to eliminate flash wear
            self.store.schedule_save(delay=30.0)
            _LOGGER.info(
                "PassableSmartLighting [%s]: 💾 Saved learned preference: Elev=%.1f°, Lux=%.1f at %s%%",
                room_id,
                elev,
                lux_now,
                current_pct,
            )

        except asyncio.CancelledError:
            pass
        except Exception as err:
            _LOGGER.error("PassableSmartLighting [%s]: Error committing learned preference: %s", room_id, err)
        finally:
            self._stabilizing_tasks.pop(room_id, None)

    def _schedule_automated_yield_learning(
        self, room_id: str, lux_sensor: str, target_pct: int, baseline_lux: float, p: Dict[str, Any]
    ) -> None:
        """Schedule automated dark-hours yield learning with 180s dwell validation."""
        prev = self._automated_learning_handles.pop(room_id, None)
        if prev:
            try:
                prev()
            except Exception:
                pass

        if self.is_grid_outage_active:
            _LOGGER.debug(
                "PassableSmartLighting [%s]: Skipping automated yield calibration while grid outage cap is active.",
                room_id,
            )
            return

        if self.is_notification_active(room_id):
            _LOGGER.debug(
                "PassableSmartLighting [%s]: Skipping automated yield calibration while visual notification is active.",
                room_id,
            )
            return

        @callback
        def _on_automated_dwell_completed(_now: Any) -> None:
            self._automated_learning_handles.pop(room_id, None)
            task = self.hass.async_create_task(
                self._async_commit_automated_yield(room_id, lux_sensor, target_pct, baseline_lux, p)
            )
            self._stabilizing_tasks[room_id] = task

        _LOGGER.debug(
            "PassableSmartLighting [%s]: Scheduled automated dark-hours yield calibration at %s%% (%.0fs dwell)",
            room_id,
            target_pct,
            DWELL_TIME_SEC,
        )
        self._automated_learning_handles[room_id] = async_call_later(
            self.hass, DWELL_TIME_SEC, _on_automated_dwell_completed
        )

    async def _async_commit_automated_yield(
        self, room_id: str, lux_sensor: str, target_pct: int, baseline_lux: float, p: Dict[str, Any]
    ) -> None:
        """Commit automatically learned yield curve point during dark hours."""
        try:
            if self.is_notification_active(room_id):
                _LOGGER.debug(
                    "PassableSmartLighting [%s]: Visual notification active during dwell; discarding automated yield point.",
                    room_id,
                )
                return

            # 1. Verify light is still on and close to target_pct
            light_entity = p.get("light_entity")
            light_st = self.hass.states.get(light_entity) if light_entity else None
            if not light_st or light_st.state != "on":
                _LOGGER.debug(
                    "PassableSmartLighting [%s]: Light turned off during automated dwell; discarding yield point.",
                    room_id,
                )
                return

            live_pct = int(round((light_st.attributes.get("brightness", 0) / 255.0) * 100))
            if abs(live_pct - target_pct) > 5:
                _LOGGER.debug(
                    "PassableSmartLighting [%s]: Brightness altered during automated dwell; discarding yield point.",
                    room_id,
                )
                return

            # 2. Verify still dark outside
            sun_state = self.hass.states.get("sun.sun")
            elev = float(sun_state.attributes.get("elevation", 0)) if sun_state else 0.0
            if elev >= -4.0:
                _LOGGER.debug(
                    "PassableSmartLighting [%s]: Daylight present (elev=%.1f°); discarding automated yield point.",
                    room_id,
                    elev,
                )
                return

            # 3. Verify room is still occupied
            presence_entities = p.get("presence_entity", [])
            if isinstance(presence_entities, str):
                presence_entities = [presence_entities] if presence_entities else []
            if presence_entities and not self.check_presence(presence_entities):
                _LOGGER.debug(
                    "PassableSmartLighting [%s]: Room vacant at dwell completion; discarding automated yield point.",
                    room_id,
                )
                return

            # 4. Verify no secondary lights are active (prevent lux contamination)
            secondary_lights = p.get(CONF_SECONDARY_LIGHTS, DEFAULT_SECONDARY_LIGHTS)
            if isinstance(secondary_lights, str):
                secondary_lights = [secondary_lights] if secondary_lights else []
            if any(safe_get_state(self.hass, s, "off") == "on" for s in (secondary_lights or [])):
                _LOGGER.debug(
                    "PassableSmartLighting [%s]: Secondary light active at dwell completion; discarding automated yield point.",
                    room_id,
                )
                return

            # 5. Read settled lux (180s dwell guarantees even slow Matter sensors have fully updated)
            settled_lux = self.get_smoothed_lux(room_id, lux_sensor)
            if settled_lux <= 0:
                _LOGGER.debug(
                    "PassableSmartLighting [%s]: Settled lux <= 0 (%.1f); skipping yield point.",
                    room_id,
                    settled_lux,
                )
                return

            net_yield_lux = max(0.5, round(settled_lux, 1))
            curves = self.store.data.setdefault("room_curves", {}).setdefault(room_id, {})
            _update_monotonic_curve_point(curves, target_pct, net_yield_lux)

            self.store.schedule_save(delay=30.0)
            _LOGGER.info(
                "PassableSmartLighting [%s]: 🌙 Automated dark-hours yield curve calibrated: %s%% = %.1f lx (baseline was %.1f lx)",
                room_id,
                target_pct,
                net_yield_lux,
                baseline_lux,
            )

            ready_sensor = self.hass.data.get(DOMAIN, {}).get("ready_sensor")
            if ready_sensor:
                ready_sensor.async_write_ha_state()

        except asyncio.CancelledError:
            pass
        except Exception as err:
            _LOGGER.error("PassableSmartLighting [%s]: Error committing automated yield: %s", room_id, err)
        finally:
            self._stabilizing_tasks.pop(room_id, None)

    async def async_calibrate_room_curve(self, room_id: str, force: bool = False) -> None:
        """Run automated one-shot calibration routine for a room across test brightness levels."""
        ctrl = self._controllers.get(room_id)
        if not ctrl:
            _LOGGER.warning("PassableSmartLighting [%s]: Cannot calibrate — room controller not found.", room_id)
            return

        p = ctrl.entry_data
        light_entity = p.get(CONF_LIGHT_ENTITY)
        lux_sensor = p.get(CONF_LUX_SENSOR)
        if not light_entity or not lux_sensor:
            _LOGGER.warning("PassableSmartLighting [%s]: Missing light_entity or lux_sensor for calibration.", room_id)
            return

        # Daylight protection: Yield curves must measure pure bulb lumen output.
        # If the sun is up (elevation >= -4.0°), reject execution unless force is specified.
        sun_state = self.hass.states.get("sun.sun")
        elev = float(sun_state.attributes.get("elevation", 0)) if sun_state else 0.0
        if elev >= -4.0 and not force:
            _LOGGER.warning(
                "PassableSmartLighting [%s]: Calibration rejected — ambient daylight detected (sun elevation is %.1f° >= -4.0°). "
                "Calibration requires dark conditions to avoid light contamination. Run after sunset or pass force=True.",
                room_id,
                elev,
            )
            try:
                await self.hass.services.async_call(
                    "persistent_notification",
                    "create",
                    {
                        "notification_id": f"passable_lighting_calibrate_{room_id}",
                        "title": f"Calibration Blocked: {room_id.replace('_', ' ').title()}",
                        "message": (
                            f"Automated yield calibration for **{room_id}** was cancelled because the sun is still up "
                            f"(elevation: **{elev:.1f}°**).\n\n"
                            "Calibration requires dark conditions (sun elevation < -4.0°) so the illuminance sensor measures "
                            "pure bulb lumen output without window daylight contamination.\n\n"
                            "**Next steps:**\n"
                            "- Trigger this calibration after sunset / when dark outside, or\n"
                            "- Re-run with `force: true` if blackout shades are fully closed or the room has no windows."
                        ),
                    },
                )
            except Exception as notify_err:
                _LOGGER.debug("Could not create persistent notification: %s", notify_err)
            return

        # Secondary light protection: Yield curves must measure pure primary fixture lumen output.
        sec_lights = p.get(CONF_SECONDARY_LIGHTS, DEFAULT_SECONDARY_LIGHTS)
        if isinstance(sec_lights, str):
            sec_lights = [sec_lights] if sec_lights else []
        active_sec = [s for s in (sec_lights or []) if safe_get_state(self.hass, s, "off") == "on"]
        if active_sec and not force:
            _LOGGER.warning(
                "PassableSmartLighting [%s]: Calibration rejected — secondary light(s) %s active.",
                room_id,
                active_sec,
            )
            try:
                await self.hass.services.async_call(
                    "persistent_notification",
                    "create",
                    {
                        "notification_id": f"passable_lighting_calibrate_{room_id}",
                        "title": f"Calibration Blocked: {room_id.replace('_', ' ').title()}",
                        "message": (
                            f"Automated yield calibration for **{room_id}** was cancelled because secondary light(s) "
                            f"(**{', '.join(active_sec)}**) are currently on.\n\n"
                            "Calibration requires only the primary light to be on so the sensor measures accurate fixture lumens.\n\n"
                            "Turn off secondary lamps and retry, or pass `force: true` to override."
                        ),
                    },
                )
            except Exception as notify_err:
                _LOGGER.debug("Could not create persistent notification: %s", notify_err)
            return

        self._calibrating_rooms.add(room_id)
        try:
            async with self.get_lock(room_id):
                _LOGGER.info("PassableSmartLighting [%s]: 🚀 Starting automated yield calibration routine...", room_id)
                test_levels = [25, 50, 75, 100]
                cooldown = float(p.get(CONF_SETTLING_COOLDOWN_SEC, DEFAULT_SETTLING_COOLDOWN_SEC))
                max_wait_sec = max(cooldown, 90.0)
                calibrated_points: Dict[str, float] = {}

                # Ensure light starts from off so 25% represents a clean step change
                light_st = self.hass.states.get(light_entity)
                if light_st and light_st.state == "on":
                    await self.async_turn_off_light(room_id, light_entity, transition=1.0)
                    await asyncio.sleep(2.0)

                for lvl in test_levels:
                    _LOGGER.info(
                        "PassableSmartLighting [%s]: Calibrating at %s%% (waiting for fresh sensor update, max %.0fs)...",
                        room_id,
                        lvl,
                        max_wait_sec,
                    )
                    self.clear_lux_history(room_id)
                    fresh_event = asyncio.Event()
                    fresh_lux_val: Optional[float] = None
                    cmd_ts = time.time()

                    @callback
                    def _on_sensor_update(evt: Event) -> None:
                        nonlocal fresh_lux_val
                        new_st = evt.data.get("new_state")
                        if not new_st or new_st.state in (None, "unknown", "unavailable"):
                            return
                        ts = getattr(new_st, "last_updated_timestamp", None)
                        if ts is None:
                            dt = getattr(new_st, "last_updated", None)
                            ts = dt.timestamp() if dt else 0.0
                        if ts >= cmd_ts:
                            try:
                                val = float(new_st.state)
                                if val >= 0:
                                    fresh_lux_val = val
                                    fresh_event.set()
                            except (ValueError, TypeError):
                                pass

                    await self.async_turn_on_light(
                        room_id, light_entity, lvl, False, DEFAULT_MIN_COLOR_TEMP, DEFAULT_MAX_COLOR_TEMP, transition=1.0
                    )
                    # Wait for hardware transition (1.0s) to finish before accepting sensor samples
                    await asyncio.sleep(1.2)
                    cmd_ts = time.time()

                    unsub = async_track_state_change_event(self.hass, [lux_sensor], _on_sensor_update)
                    try:
                        # Check if sensor updated after the hardware ramp completed
                        cur_st = self.hass.states.get(lux_sensor)
                        if cur_st and cur_st.state not in (None, "unknown", "unavailable"):
                            cur_ts = getattr(cur_st, "last_updated_timestamp", None)
                            if cur_ts is None and getattr(cur_st, "last_updated", None):
                                cur_ts = cur_st.last_updated.timestamp()
                            if cur_ts and cur_ts >= cmd_ts:
                                try:
                                    val = float(cur_st.state)
                                    if val >= 0:
                                        fresh_lux_val = val
                                        fresh_event.set()
                                except (ValueError, TypeError):
                                    pass

                        await asyncio.wait_for(fresh_event.wait(), timeout=max_wait_sec)
                        await asyncio.sleep(2.0)  # Settling buffer
                    except asyncio.TimeoutError:
                        _LOGGER.warning(
                            "PassableSmartLighting [%s]: Lux sensor %s failed to report fresh reading within %.0fs at %s%% brightness. Aborting calibration to prevent saving stale data.",
                            room_id,
                            lux_sensor,
                            max_wait_sec,
                            lvl,
                        )
                        await self.async_turn_off_light(room_id, light_entity, transition=1.0)
                        try:
                            await self.hass.services.async_call(
                                "persistent_notification",
                                "create",
                                {
                                    "notification_id": f"passable_lighting_calibrate_{room_id}",
                                    "title": f"Calibration Incomplete: {room_id.replace('_', ' ').title()}",
                                    "message": (
                                        f"Automated yield calibration for **{room_id.replace('_', ' ').title()}** was aborted at **{lvl}%** brightness.\n\n"
                                        f"The illuminance sensor (`{lux_sensor}`) did not report a new reading within {int(max_wait_sec)} seconds.\n\n"
                                        "**Why did this happen?**\n"
                                        "Many battery-powered sensors (such as Aqara Matter-over-Thread) enter deep sleep to save power and only report illuminance changes when motion is detected or after extended reporting intervals.\n\n"
                                        "**Recommendations:**\n"
                                        "- Wave your hand or walk past the sensor during calibration to wake it up, or\n"
                                        "- Increase the settling cooldown in the room settings."
                                    ),
                                },
                            )
                        except Exception as notify_err:
                            _LOGGER.debug("Could not create persistent notification: %s", notify_err)
                        return
                    finally:
                        unsub()

                    self.clear_lux_history(room_id)
                    lux_val = fresh_lux_val if fresh_lux_val is not None else self.get_smoothed_lux(room_id, lux_sensor)
                    calibrated_points[str(lvl)] = round(max(0.1, lux_val), 1)
                    _LOGGER.info(
                        "PassableSmartLighting [%s]: Recorded yield: %s%% = %.1f lx",
                        room_id,
                        lvl,
                        calibrated_points[str(lvl)],
                    )

                # Monotonicity & validity check across all points
                vals = [calibrated_points[str(l)] for l in test_levels]
                if vals[-1] <= vals[0] or len(set(vals)) == 1:
                    _LOGGER.warning(
                        "PassableSmartLighting [%s]: Calibration curve failed validity check (non-increasing or flat: %s). Aborting save to protect curve integrity.",
                        room_id,
                        calibrated_points,
                    )
                    await self.async_turn_off_light(room_id, light_entity, transition=2.0)
                    try:
                        await self.hass.services.async_call(
                            "persistent_notification",
                            "create",
                            {
                                "notification_id": f"passable_lighting_calibrate_{room_id}",
                                "title": f"Calibration Invalid: {room_id.replace('_', ' ').title()}",
                                "message": (
                                    f"Automated yield calibration for **{room_id.replace('_', ' ').title()}** produced flat or non-increasing readings: `{calibrated_points}`.\n\n"
                                    f"The illuminance sensor (`{lux_sensor}`) did not detect a distinct increase in light level from 25% to 100%.\n\n"
                                    "Calibration data was discarded to protect room curve integrity."
                                ),
                            },
                        )
                    except Exception as notify_err:
                        _LOGGER.debug("Could not create persistent notification: %s", notify_err)
                    return

                curves = self.store.data.setdefault("room_curves", {}).setdefault(room_id, {})
                curves.update(calibrated_points)
                await self.async_turn_off_light(room_id, light_entity, transition=2.0)
                await self.store.async_save()
                _LOGGER.info(
                    "PassableSmartLighting [%s]: ✅ Automated yield calibration complete! Saved curve: %s",
                    room_id,
                    curves,
                )
                ready_sensor = self.hass.data.get(DOMAIN, {}).get("ready_sensor")
                if ready_sensor:
                    ready_sensor.async_write_ha_state()
        finally:
            self._calibrating_rooms.discard(room_id)
            self.clear_lux_history(room_id)
            if ctrl.is_enabled:
                ctrl.schedule_evaluation("calibration_complete", delay_sec=1.0)


class RoomController:
    """Manages an individual room's lifecycle and event listeners when configured via native UI."""

    def __init__(self, hass: HomeAssistant, engine: PassableLightingEngine, entry_data: Dict[str, Any]) -> None:
        """Initialize room controller."""
        self.hass = hass
        self.engine = engine
        self.entry_data = entry_data
        self.room_id = entry_data[CONF_ROOM_ID]
        self._unsub_listeners: List[CALLBACK_TYPE] = []
        self._late_night_time_unsubs: List[CALLBACK_TYPE] = []
        self._entity_listeners: List[Callable[[], None]] = []
        self._is_enabled = True
        self._freeze_bypass_active = False
        self._notification_dismissed: bool = False
        self._vacancy_cancel: Optional[CALLBACK_TYPE] = None
        self._debounce_cancels: Dict[str, CALLBACK_TYPE] = {}
        self._recent_turn_on_ts: float = 0.0
        self._pending_light_params: Optional[Dict[str, Any]] = None
        self.selected_reset_target: str = "all"
        self.started_at: float = time.time()

    def register_entity_listener(self, cb: Callable[[], None]) -> Callable[[], None]:
        """Register a callback to notify room entities on state changes and return an unsubscribe function."""
        if cb not in self._entity_listeners:
            self._entity_listeners.append(cb)

        def _unsub() -> None:
            if cb in self._entity_listeners:
                self._entity_listeners.remove(cb)

        return _unsub

    def notify_entities(self) -> None:
        """Notify all registered room entities to write their state."""
        for cb in list(self._entity_listeners):
            try:
                cb()
            except Exception as err:
                _LOGGER.debug("Error notifying room entity listener: %s", err)
        self.engine.notify_summary_listeners()

    @property
    def is_enabled(self) -> bool:
        """Return whether automation is enabled for this room."""
        return self._is_enabled

    def set_enabled(self, enabled: bool, *, evaluate: bool = True) -> None:
        """Enable or disable automation for this room."""
        self._is_enabled = enabled
        if not evaluate:
            return
        if not enabled:
            self.cancel_vacancy_timer()
            self.engine.clear_manual_override(self.room_id)
        else:
            self.schedule_evaluation("enabled_toggle", delay_sec=0.0)
        self.notify_entities()

    @property
    def vacancy_cancel(self) -> Optional[CALLBACK_TYPE]:
        """Return active vacancy timer cancel handle."""
        return self._vacancy_cancel

    def schedule_vacancy_timer(self, delay_sec: Optional[float] = None) -> None:
        """Arm or update the vacancy timeout countdown for this room."""
        presence_entities = self.entry_data.get(CONF_PRESENCE_ENTITIES, [])
        if isinstance(presence_entities, str):
            presence_entities = [presence_entities] if presence_entities else []
        elif presence_entities is None:
            presence_entities = []

        timeout_m = self.engine.get_effective_presence_timeout_min(self.entry_data)
        default_delay = max(1.0, float(timeout_m * 60.0))

        if delay_sec is None:
            delay_sec = default_delay

        if self._vacancy_cancel:
            self._vacancy_cancel()
            self._vacancy_cancel = None

        @callback
        def _on_vacancy_timeout(_now: Any) -> None:
            self._vacancy_cancel = None
            if not self.engine.check_presence(presence_entities):
                self.schedule_evaluation("presence_off_timeout", delay_sec=0.0)

        self._vacancy_cancel = async_call_later(self.hass, max(0.5, delay_sec), _on_vacancy_timeout)

    def cancel_vacancy_timer(self) -> None:
        """Cancel active vacancy timer."""
        if self._vacancy_cancel:
            self._vacancy_cancel()
            self._vacancy_cancel = None

    def get_vacancy_remaining_sec(self, presence_entities: List[str], timeout_sec: float) -> float:
        """Calculate remaining vacancy countdown based on presence entity last_changed timestamps."""
        if not presence_entities:
            return 0.0

        now = dt_util.utcnow()
        most_recent_off_ts: Optional[datetime] = None

        for ent in presence_entities:
            st = self.hass.states.get(ent)
            if not st:
                continue
            if st.state in ("on", "home", "true", "active"):
                # Room is occupied
                return timeout_sec
            if st.state in ("off", "not_home", "false") and st.last_changed:
                lc = st.last_changed
                if lc.tzinfo is None:
                    lc = dt_util.as_utc(lc)
                if most_recent_off_ts is None or lc > most_recent_off_ts:
                    most_recent_off_ts = lc

        if most_recent_off_ts is not None:
            elapsed = (now - most_recent_off_ts).total_seconds()
            remaining = timeout_sec - elapsed
            return max(0.0, remaining)

        return timeout_sec

    @property
    def freeze_bypass_active(self) -> bool:
        """Return dedicated freeze switch state."""
        return self._freeze_bypass_active

    @property
    def is_simulating_presence(self) -> bool:
        """Check if this room's light is actively simulating presence."""
        light_entity = self.entry_data.get(CONF_LIGHT_ENTITY)
        if self.engine.is_simulating_presence(light_entity):
            return True
        sec_lights = self.entry_data.get(CONF_SECONDARY_LIGHTS, DEFAULT_SECONDARY_LIGHTS) or []
        if isinstance(sec_lights, str):
            sec_lights = [sec_lights]
        return any(self.engine.is_simulating_presence(s) for s in sec_lights if s)

    @property
    def is_holiday_active(self) -> bool:
        """Check if this room's light is actively managed by holiday lighting."""
        light_entity = self.entry_data.get(CONF_LIGHT_ENTITY)
        if self.engine.is_holiday_active(light_entity):
            return True
        sec_lights = self.entry_data.get(CONF_SECONDARY_LIGHTS, DEFAULT_SECONDARY_LIGHTS) or []
        if isinstance(sec_lights, str):
            sec_lights = [sec_lights]
        return any(self.engine.is_holiday_active(s) for s in sec_lights if s)

    def set_freeze_bypass(self, active: bool) -> None:
        """Set dedicated freeze switch state."""
        self._freeze_bypass_active = active
        self.notify_entities()

    @property
    def is_notification_enabled(self) -> bool:
        """Return whether notification light feature is enabled for this room."""
        return bool(self.entry_data.get(CONF_NOTIFICATION_LIGHT_ENABLED, False))

    @property
    def notification_light_entity(self) -> Optional[str]:
        """Return the target notification light entity if configured."""
        return self.entry_data.get(CONF_NOTIFICATION_LIGHT_ENTITY)

    @property
    def notification_trigger_entity(self) -> Optional[str]:
        """Return the notification trigger entity if configured."""
        return self.entry_data.get(CONF_NOTIFICATION_TRIGGER_ENTITY)

    @property
    def notification_dismissed(self) -> bool:
        """Return whether the current active notification trigger has been manually dismissed."""
        return self._notification_dismissed

    def dismiss_notification(self) -> None:
        """Dismiss the current notification until the trigger resets or re-triggers."""
        self._notification_dismissed = True
        self.notify_entities()

    def reset_notification_dismissal(self) -> None:
        """Clear any manual notification dismissal latch."""
        if self._notification_dismissed:
            self._notification_dismissed = False
            self.notify_entities()

    @property
    def is_notification_suppressed(self) -> bool:
        """Check whether visual notification is suppressed by sleep or explicit suppression entities."""
        if self._freeze_bypass_active:
            return True

        suppression_entities = self.entry_data.get(CONF_NOTIFICATION_SUPPRESSION_ENTITIES, [])
        if isinstance(suppression_entities, str):
            suppression_entities = [suppression_entities] if suppression_entities else []

        for ent in suppression_entities:
            st = self.hass.states.get(ent)
            if not st:
                continue
            if st.state in ("on", "true", "active"):
                return True
            if str(st.state).lower() in ("sleep", "pre-sleep", "presleep", "bedtime"):
                return True

        freeze_entities = self.entry_data.get(CONF_BYPASS_FREEZE_ENTITIES, [])
        if isinstance(freeze_entities, str):
            freeze_entities = [freeze_entities] if freeze_entities else []
        for ent in freeze_entities:
            st = self.hass.states.get(ent)
            if not st:
                continue
            if st.state in ("on", "true", "active"):
                return True
            if str(st.state).lower() in ("sleep", "pre-sleep", "presleep", "bedtime"):
                return True

        return False

    @property
    def is_notification_pending(self) -> bool:
        """Check whether the notification trigger entity is active and not suppressed."""
        if not self.is_notification_enabled:
            return False
        trigger_ent = self.entry_data.get(CONF_NOTIFICATION_TRIGGER_ENTITY)
        if not trigger_ent:
            return False
        st = self.hass.states.get(trigger_ent)
        if not st or str(st.state).lower() not in ("on", "true", "active"):
            return False
        if self._notification_dismissed:
            return False
        if self.is_notification_suppressed:
            return False
        return True

    @property
    def is_room_active(self) -> bool:
        """Return True if room is occupied or currently in vacancy timeout countdown."""
        presence_entities = self.entry_data.get(CONF_PRESENCE_ENTITIES, [])
        if isinstance(presence_entities, str):
            presence_entities = [presence_entities] if presence_entities else []
        is_present = self.engine.check_presence(presence_entities) if presence_entities else True
        if is_present:
            return True
        if self._vacancy_cancel is not None:
            return True
        return False

    @property
    def is_notification_showing(self) -> bool:
        """Check whether the visual notification light should be actively displayed right now."""
        if not self.is_notification_pending:
            return False
        presence_gated = self.entry_data.get(CONF_NOTIFICATION_PRESENCE_GATED, DEFAULT_NOTIFICATION_PRESENCE_GATED)
        if presence_gated:
            return self.is_room_active
        return True

    @property
    def notification_presence_gated(self) -> bool:
        """Return whether notification light is gated by presence."""
        return bool(self.entry_data.get(CONF_NOTIFICATION_PRESENCE_GATED, DEFAULT_NOTIFICATION_PRESENCE_GATED))

    def schedule_evaluation(
        self, trigger_id: str, extra_params: Optional[Dict[str, Any]] = None, delay_sec: float = SENSOR_DEBOUNCE_SEC
    ) -> None:
        """Debounce room evaluations by trigger bucket so sensor updates never cancel light_change or vacancy events."""
        if self.engine.is_stopping:
            return
        bucket = (
            "light"
            if trigger_id in ("light_change", "secondary_light_change")
            else ("vacancy" if trigger_id == "presence_off_timeout" else "eval")
        )
        prev_cancel = self._debounce_cancels.pop(bucket, None)
        if prev_cancel:
            prev_cancel()

        @callback
        def _execute(_now: Any) -> None:
            self._debounce_cancels.pop(bucket, None)
            if bucket == "light":
                self._pending_light_params = None
            self.hass.async_create_task(self.async_evaluate(trigger_id, extra_params))

        if delay_sec <= 0:
            _execute(None)
        else:
            self._debounce_cancels[bucket] = async_call_later(self.hass, delay_sec, _execute)

    async def async_start(self) -> None:
        """Start tracking state changes for this room."""
        light_entity = self.entry_data.get(CONF_LIGHT_ENTITY)
        lux_sensor = self.entry_data.get(CONF_LUX_SENSOR)
        presence_entities = self.entry_data.get(CONF_PRESENCE_ENTITIES, [])
        if isinstance(presence_entities, str):
            presence_entities = [presence_entities]
        elif presence_entities is None:
            presence_entities = []

        media_entities = self.entry_data.get(CONF_MEDIA_ENTITIES, [])
        if isinstance(media_entities, str):
            media_entities = [media_entities]
        elif media_entities is None:
            media_entities = []

        manual_override_entity = self.entry_data.get(CONF_MANUAL_OVERRIDE_ENTITY)
        bypasses = list(self.entry_data.get(CONF_BYPASS_FREEZE_ENTITIES) or []) + list(
            self.entry_data.get(CONF_BYPASS_OFF_ENTITIES) or []
        )
        if manual_override_entity and manual_override_entity not in bypasses:
            bypasses.append(manual_override_entity)

        # Track presence changes
        if presence_entities:
            @callback
            def _on_presence_change(evt: Event) -> None:
                new_st = evt.data.get("new_state")
                if not new_st:
                    return
                if new_st.state in ("on", "home", "true", "active"):
                    was_vacant_or_counting = self._vacancy_cancel is not None
                    self.cancel_vacancy_timer()
                    light_st = self.hass.states.get(light_entity) if light_entity else None
                    if was_vacant_or_counting or not light_st or light_st.state != "on":
                        self.engine.clear_lux_history(self.room_id)
                    self.schedule_evaluation("presence_on", delay_sec=0.1)
                elif new_st.state in ("off", "not_home", "false", "unavailable", "unknown"):
                    if not self.engine.check_presence(presence_entities):
                        if not self.is_simulating_presence and not self.is_holiday_active:
                            self.schedule_vacancy_timer()

            self._unsub_listeners.append(
                async_track_state_change_event(self.hass, presence_entities, _on_presence_change)
            )

        scale_entities = self.entry_data.get(CONF_TIMEOUT_SCALE_ENTITIES, DEFAULT_TIMEOUT_SCALE_ENTITIES)
        if isinstance(scale_entities, str):
            scale_entities = [scale_entities] if scale_entities else []
        elif scale_entities is None:
            scale_entities = []

        if scale_entities:
            @callback
            def _on_timeout_scale_change(evt: Event) -> None:
                self.notify_entities()
                if self._vacancy_cancel and not self.engine.check_presence(presence_entities):
                    effective_min = self.engine.get_effective_presence_timeout_min(self.entry_data)
                    timeout_sec = float(effective_min * 60.0)
                    remaining_sec = self.get_vacancy_remaining_sec(presence_entities, timeout_sec)
                    if self.engine.is_timeout_scaling_active(scale_entities):
                        self.schedule_vacancy_timer(
                            delay_sec=remaining_sec if remaining_sec > 0.0 else timeout_sec
                        )
                    elif remaining_sec <= 0.0:
                        self.cancel_vacancy_timer()
                        self.schedule_evaluation("presence_off_timeout", delay_sec=0.0)
                    else:
                        self.schedule_vacancy_timer(delay_sec=remaining_sec)

            self._unsub_listeners.append(
                async_track_state_change_event(self.hass, scale_entities, _on_timeout_scale_change)
            )

        # Track light changes (with context forwarding and color change detection)
        if light_entity:
            @callback
            def _on_light_change(evt: Event) -> None:
                new_st = evt.data.get("new_state")
                old_st = evt.data.get("old_state")
                if not new_st or not old_st:
                    return

                # Ignore transitions when entity was or became unavailable/unknown (e.g. startup / reconnection)
                if old_st.state in ("unavailable", "unknown") or new_st.state in ("unavailable", "unknown"):
                    return

                old_b = old_st.attributes.get("brightness") or 0
                new_b = new_st.attributes.get("brightness") or 0
                color_attrs = ("color_temp_kelvin", "color_temp", "rgb_color", "hs_color", "xy_color", "effect")
                color_changed = any(old_st.attributes.get(k) != new_st.attributes.get(k) for k in color_attrs)

                # Ignore duplicate / no-op events
                if old_st.state == new_st.state and old_b == new_b and not color_changed:
                    return

                if new_st.state == "off":
                    self._pending_light_params = None
                    self._recent_turn_on_ts = 0.0
                    params = {
                        "trigger_id": "light_change",
                        "trigger_from_state": old_st.state,
                        "trigger_from_brightness": old_b,
                        "trigger_color_changed": color_changed,
                        "trigger_within_turn_on_window": False,
                        "context": evt.context,
                    }
                    self.schedule_evaluation("light_change", params, delay_sec=0.05)
                    return

                prev = self._pending_light_params
                if prev is not None:
                    eff_from_state = prev["trigger_from_state"]
                    eff_from_b = prev["trigger_from_brightness"]
                    eff_color_changed = bool(prev.get("trigger_color_changed")) or color_changed
                else:
                    eff_from_state = old_st.state
                    eff_from_b = old_b
                    eff_color_changed = color_changed

                ignore_max_override = bool(
                    self.entry_data.get(
                        CONF_IGNORE_MAX_BRIGHTNESS_OVERRIDE,
                        DEFAULT_IGNORE_MAX_BRIGHTNESS_OVERRIDE,
                    )
                )
                is_engine_ctx = self.engine.is_engine_context(evt.context)
                now_ts = time.time()

                if eff_from_state == "off" and not is_engine_ctx:
                    self._recent_turn_on_ts = now_ts

                member_just_turned_on = False
                if not is_engine_ctx and ignore_max_override:
                    members = get_light_members(self.hass, light_entity)
                    if len(members) > 1:
                        last_cmd_ts = self.engine._last_engine_command.get(self.room_id, 0.0)
                        now_utc = dt_util.utcnow()
                        for m in members:
                            m_st = self.hass.states.get(m)
                            if m_st and m_st.state == "on" and m_st.last_changed:
                                lc_utc = dt_util.as_utc(m_st.last_changed)
                                age_sec = (now_utc - lc_utc).total_seconds()
                                if (
                                    0.0 <= age_sec <= STAGGERED_TURN_ON_WINDOW_SEC
                                    and lc_utc.timestamp() > (last_cmd_ts + 2.0)
                                ):
                                    member_just_turned_on = True
                                    break

                in_turn_on_window = (
                    not is_engine_ctx
                    and ignore_max_override
                    and (
                        eff_from_state == "off"
                        or (now_ts - self._recent_turn_on_ts) <= STAGGERED_TURN_ON_WINDOW_SEC
                        or member_just_turned_on
                        or bool(prev and prev.get("trigger_within_turn_on_window"))
                    )
                )

                params = {
                    "trigger_id": "light_change",
                    "trigger_from_state": eff_from_state,
                    "trigger_from_brightness": eff_from_b,
                    "trigger_color_changed": eff_color_changed,
                    "trigger_within_turn_on_window": in_turn_on_window,
                    "context": evt.context,
                }
                self._pending_light_params = params
                delay_sec = TURN_ON_SETTLE_DEBOUNCE_SEC if in_turn_on_window else 0.05
                self.schedule_evaluation("light_change", params, delay_sec=delay_sec)

            self._unsub_listeners.append(
                async_track_state_change_event(self.hass, [light_entity], _on_light_change)
            )

        # Track secondary lights
        secondary_lights = self.entry_data.get(CONF_SECONDARY_LIGHTS, DEFAULT_SECONDARY_LIGHTS)
        if isinstance(secondary_lights, str):
            secondary_lights = [secondary_lights] if secondary_lights else []
        elif secondary_lights is None:
            secondary_lights = []

        if secondary_lights:
            @callback
            def _on_secondary_light_change(evt: Event) -> None:
                new_st = evt.data.get("new_state")
                old_st = evt.data.get("old_state")
                if not new_st or not old_st:
                    return

                if old_st.state in ("unavailable", "unknown") or new_st.state in ("unavailable", "unknown"):
                    return

                if old_st.state == new_st.state:
                    return

                params = {
                    "trigger_id": "secondary_light_change",
                    "trigger_entity_id": evt.data.get("entity_id"),
                    "trigger_from_state": old_st.state,
                    "trigger_to_state": new_st.state,
                }
                self.schedule_evaluation("secondary_light_change", params, delay_sec=0.05)

            self._unsub_listeners.append(
                async_track_state_change_event(self.hass, secondary_lights, _on_secondary_light_change)
            )

        # Track lux changes (with sensor debounce)
        if lux_sensor:
            @callback
            def _on_lux_change(evt: Event) -> None:
                self.schedule_evaluation("lux_change", delay_sec=SENSOR_DEBOUNCE_SEC)

            self._unsub_listeners.append(
                async_track_state_change_event(self.hass, [lux_sensor], _on_lux_change)
            )

        # Track media changes
        if media_entities:
            @callback
            def _on_media_change(evt: Event) -> None:
                self.schedule_evaluation("media_change", delay_sec=SENSOR_DEBOUNCE_SEC)

            self._unsub_listeners.append(
                async_track_state_change_event(self.hass, media_entities, _on_media_change)
            )

        # Track bypasses (ignoring engine-originated helper sync calls)
        if bypasses:
            @callback
            def _on_bypass_change(evt: Event) -> None:
                if self.engine.is_engine_context(evt.context):
                    return
                self.schedule_evaluation("bypass_change", delay_sec=0.1)

            self._unsub_listeners.append(
                async_track_state_change_event(self.hass, bypasses, _on_bypass_change)
            )

        # Track late night mode entities and scheduled times
        late_night_enabled = bool(self.entry_data.get(CONF_LATE_NIGHT_ENABLED, DEFAULT_LATE_NIGHT_ENABLED))
        if late_night_enabled:
            ln_mode = normalize_late_night_mode(self.entry_data)
            if ln_mode == LATE_NIGHT_MODE_ENTITY_STATE:
                raw_ln_ent = self.entry_data.get("late_night_entity")
                if isinstance(raw_ln_ent, str):
                    ln_entities = [raw_ln_ent.strip()] if raw_ln_ent.strip() else []
                elif isinstance(raw_ln_ent, list):
                    ln_entities = [str(e).strip() for e in raw_ln_ent if e and str(e).strip()]
                else:
                    ln_entities = []
                if ln_entities:
                    @callback
                    def _on_late_night_entity_change(_evt: Event) -> None:
                        self.schedule_evaluation("late_night_change", delay_sec=0.1)

                    self._unsub_listeners.append(
                        async_track_state_change_event(self.hass, ln_entities, _on_late_night_entity_change)
                    )
            elif ln_mode == LATE_NIGHT_MODE_DATETIME_HELPER:
                helper_entities = [
                    str(e).strip()
                    for e in (
                        self.entry_data.get(CONF_LATE_NIGHT_START_ENTITY),
                        self.entry_data.get(CONF_LATE_NIGHT_STOP_ENTITY),
                    )
                    if e and isinstance(e, str) and e.strip()
                ]
                if helper_entities:
                    @callback
                    def _on_late_night_helper_change(_evt: Event) -> None:
                        self._refresh_late_night_time_listeners()
                        self.schedule_evaluation("late_night_change", delay_sec=0.1)

                    self._unsub_listeners.append(
                        async_track_state_change_event(self.hass, helper_entities, _on_late_night_helper_change)
                    )

            self._refresh_late_night_time_listeners()

        # Track power grid entity restoration
        grid_ent = self.entry_data.get(CONF_POWER_GRID_ENTITY)
        if grid_ent and isinstance(grid_ent, str) and grid_ent.strip().lower() != "none":
            @callback
            def _on_grid_change(evt: Event) -> None:
                new_st = evt.data.get("new_state")
                if new_st and str(new_st.state).lower() not in ("off", "unavailable", "unknown"):
                    self.schedule_evaluation("grid_restored", delay_sec=1.0)

            self._unsub_listeners.append(
                async_track_state_change_event(self.hass, [grid_ent.strip()], _on_grid_change)
            )

        # Track notification trigger entity
        notif_trigger = self.entry_data.get(CONF_NOTIFICATION_TRIGGER_ENTITY)
        if notif_trigger:
            @callback
            def _on_notif_trigger_change(evt: Event) -> None:
                new_st = evt.data.get("new_state")
                old_st = evt.data.get("old_state")
                if not new_st or not old_st:
                    return
                if new_st.state == old_st.state:
                    return
                new_active = str(new_st.state).lower() in ("on", "true", "active")
                old_active = str(old_st.state).lower() in ("on", "true", "active")
                if not new_active or (new_active and not old_active):
                    self._notification_dismissed = False
                self.schedule_evaluation("notification_trigger_change", delay_sec=0.05)

            self._unsub_listeners.append(
                async_track_state_change_event(self.hass, [notif_trigger], _on_notif_trigger_change)
            )

        # Track notification suppression entities
        notif_suppressions = self.entry_data.get(CONF_NOTIFICATION_SUPPRESSION_ENTITIES, [])
        if isinstance(notif_suppressions, str):
            notif_suppressions = [notif_suppressions] if notif_suppressions else []
        elif notif_suppressions is None:
            notif_suppressions = []

        if notif_suppressions:
            @callback
            def _on_notif_suppression_change(evt: Event) -> None:
                new_st = evt.data.get("new_state")
                old_st = evt.data.get("old_state")
                if not new_st or not old_st:
                    return
                if new_st.state == old_st.state:
                    return
                self.schedule_evaluation("notification_suppression_change", delay_sec=0.05)

            self._unsub_listeners.append(
                async_track_state_change_event(self.hass, notif_suppressions, _on_notif_suppression_change)
            )

        # Initial evaluation
        await self.async_evaluate("startup")

    async def async_evaluate(self, trigger_id: str, extra_params: Optional[Dict[str, Any]] = None) -> None:
        """Evaluate room state and dispatch to engine."""
        if self.engine.is_stopping:
            return
        if not self._is_enabled:
            self.notify_entities()
            return

        params = dict(self.entry_data)
        params["trigger_id"] = trigger_id
        if extra_params:
            params.update(extra_params)

        # Inject internal freeze bypass state if active
        if self._freeze_bypass_active:
            params["internal_freeze"] = True

        await self.engine.async_handle_engine_cycle(params)
        self.notify_entities()

    def _clear_late_night_time_listeners(self) -> None:
        """Unsubscribe active late-night clock triggers."""
        for unsub in self._late_night_time_unsubs:
            try:
                unsub()
            except Exception:
                pass
        self._late_night_time_unsubs.clear()

    def _refresh_late_night_time_listeners(self) -> None:
        """Schedule clock triggers for fixed-time or input_datetime-backed late night mode."""
        self._clear_late_night_time_listeners()
        if not bool(self.entry_data.get(CONF_LATE_NIGHT_ENABLED, DEFAULT_LATE_NIGHT_ENABLED)):
            return

        ln_mode = normalize_late_night_mode(self.entry_data)
        target_times: List[dtime] = []

        if ln_mode == LATE_NIGHT_MODE_FIXED_TIME:
            target_times.append(
                parse_time_string(
                    self.entry_data.get("late_night_start_time", DEFAULT_LATE_NIGHT_START_TIME),
                    dtime(22, 0),
                )
            )
            target_times.append(
                parse_time_string(
                    self.entry_data.get("late_night_stop_time", DEFAULT_LATE_NIGHT_STOP_TIME),
                    dtime(6, 0),
                )
            )
        elif ln_mode == LATE_NIGHT_MODE_DATETIME_HELPER:
            for ent_key, fallback_t in (
                (CONF_LATE_NIGHT_START_ENTITY, dtime(22, 0)),
                (CONF_LATE_NIGHT_STOP_ENTITY, dtime(6, 0)),
            ):
                ent_id = self.entry_data.get(ent_key)
                raw_val = safe_get_state(self.hass, ent_id, None) if ent_id else None
                target_times.append(parse_time_string(raw_val, fallback_t))

        for target_t in target_times:
            @callback
            def _on_late_night_time(_now: Any) -> None:
                self.schedule_evaluation("late_night_change", delay_sec=0.1)

            self._late_night_time_unsubs.append(
                async_track_time_change(
                    self.hass,
                    _on_late_night_time,
                    hour=target_t.hour,
                    minute=target_t.minute,
                    second=target_t.second,
                )
            )

    async def async_update_config(self, new_data: Dict[str, Any]) -> None:
        """Hot-reload this room controller's configuration without recreating the config entry."""
        self.stop()
        self.entry_data = dict(new_data)
        await self.async_start()
        self.notify_entities()
        self.engine.notify_summary_listeners()

    def stop(self) -> None:
        """Unsubscribe all active listeners and cancel pending timers."""
        self.cancel_vacancy_timer()
        self._clear_late_night_time_listeners()
        self._pending_light_params = None
        for cancel_cb in list(self._debounce_cancels.values()):
            try:
                cancel_cb()
            except Exception:
                pass
        self._debounce_cancels.clear()
        for unsub in self._unsub_listeners:
            try:
                unsub()
            except Exception:
                pass
        self._unsub_listeners.clear()
