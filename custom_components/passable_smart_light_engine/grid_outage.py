"""Grid Outage Energy Conservation coordinator for Passable Smart Light Engine."""

from __future__ import annotations

import logging
import time
from typing import TYPE_CHECKING, Any, Dict, List, Optional, Set, Union

from homeassistant.const import ATTR_ENTITY_ID, EVENT_HOMEASSISTANT_STARTED
from homeassistant.core import CALLBACK_TYPE, Context, Event, HomeAssistant, State, callback
from homeassistant.helpers.event import async_call_later, async_track_state_change_event

from .const import (
    CONF_LIGHT_ENTITY,
    CONF_LUX_SENSOR,
    CONF_NOTIFICATION_LIGHT_ENABLED,
    CONF_NOTIFICATION_LIGHT_ENTITY,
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
    CONF_SECONDARY_LIGHTS,
    DEFAULT_OUTAGE_ALLOW_MANUAL_OVERRIDE,
    DEFAULT_OUTAGE_BATTERY_SOC_ENTITY,
    DEFAULT_OUTAGE_DAYTIME_BLOCK_LIGHTS,
    DEFAULT_OUTAGE_DAYTIME_EXCLUDED_LIGHTS,
    DEFAULT_OUTAGE_DAYTIME_LUX_THRESHOLD,
    DEFAULT_OUTAGE_DAYTIME_MIN_SUN_ELEVATION,
    DEFAULT_OUTAGE_ENABLED,
    DEFAULT_OUTAGE_EXCLUDED_LIGHTS,
    DEFAULT_OUTAGE_EXTRA_LIGHTS,
    DEFAULT_OUTAGE_GRID_ENTITY,
    DEFAULT_OUTAGE_MAX_BRIGHTNESS_PCT,
    DEFAULT_OUTAGE_OUTSIDE_LIGHTS,
    DEFAULT_OUTAGE_SOC_HYSTERESIS_PCT,
    DEFAULT_OUTAGE_SOC_TIERS_ENABLED,
    DEFAULT_OUTAGE_TIER1_MAX_BRIGHTNESS_PCT,
    DEFAULT_OUTAGE_TIER1_SOC_PCT,
    DEFAULT_OUTAGE_TIER2_MAX_BRIGHTNESS_PCT,
    DEFAULT_OUTAGE_TIER2_SOC_PCT,
    DEFAULT_OUTAGE_TURN_OFF_OUTSIDE_LIGHTS,
    DEFAULT_SECONDARY_LIGHTS,
    OUTAGE_CLAMP_DEBOUNCE_SEC,
    OUTAGE_CLAMP_TOLERANCE_PCT,
    OUTAGE_DAYTIME_HYSTERESIS_DEG,
    OUTAGE_GRID_RESTORE_DEBOUNCE_SEC,
    OUTAGE_OFFLINE_STATES,
    OUTAGE_RESTORE_SETTLE_SEC,
    OUTAGE_SOC_DWELL_SEC,
)

if TYPE_CHECKING:
    from .engine import PassableLightingEngine, RoomController

_LOGGER = logging.getLogger(__name__)


def is_grid_state_offline(state_val: Any) -> bool:
    """Return True only when the grid status explicitly indicates an outage.

    ``None``, ``"unknown"``, and ``"unavailable"`` intentionally return ``False``
    so Home Assistant restarts or temporary sensor dropouts never trigger false
    outage dimming or shut off exterior lights.
    """
    if state_val is None:
        return False
    normalized = str(state_val).strip().lower()
    if not normalized or normalized in ("unknown", "unavailable", "none"):
        return False
    return normalized in OUTAGE_OFFLINE_STATES


def is_grid_state_transient_unverified(hass: HomeAssistant, state_obj: Optional[State]) -> bool:
    """Return True when a Bayesian grid sensor reports 'on' with zero active observations
    solely because all underlying source sensors are unknown/unavailable.
    """
    if not state_obj or state_obj.state is None:
        return False
    if str(state_obj.state).strip().lower() != "on":
        return False
    attrs = getattr(state_obj, "attributes", None) or {}
    if "observations" not in attrs:
        return False
    occurred = attrs.get("occurred_observation_entities") or []
    if len(occurred) > 0:
        return False
    observations = attrs.get("observations") or []
    if not observations:
        return False
    seen_any = False
    for obs in observations:
        if not isinstance(obs, dict):
            continue
        obs_eid = obs.get("entity_id")
        if not obs_eid:
            continue
        seen_any = True
        obs_st = hass.states.get(obs_eid)
        if obs_st is not None and obs_st.state is not None:
            norm = str(obs_st.state).strip().lower()
            if norm not in ("", "unknown", "unavailable", "none"):
                return False
    return seen_any


def _is_light_group_state(state: Optional[State]) -> bool:
    """Return True if state represents a Home Assistant light group."""
    if not state:
        return False
    attrs = getattr(state, "attributes", None) or {}
    members = attrs.get("entity_id")
    return isinstance(members, (list, tuple)) and len(members) > 0


def is_light_dimmable(state: Optional[State]) -> bool:
    """Return True if an ON light supports brightness dimming."""
    if not state or state.state != "on":
        return False
    attrs = getattr(state, "attributes", None) or {}
    if attrs.get("brightness") is not None:
        return True
    raw_modes = attrs.get("supported_color_modes")
    if isinstance(raw_modes, (list, tuple, set)):
        modes = [str(m).strip().lower() for m in raw_modes if m]
        if modes and any(m != "onoff" for m in modes):
            return True
    return False


def _state_brightness_pct(state: Optional[State]) -> Optional[int]:
    """Return 1..100 brightness % for an ON dimmable light, else None."""
    if not is_light_dimmable(state):
        return None
    attrs = getattr(state, "attributes", None) or {}
    raw_b = attrs.get("brightness")
    if raw_b is None:
        return None
    try:
        val = float(raw_b)
    except (TypeError, ValueError):
        return None
    return max(1, min(100, int(round((val / 255.0) * 100.0))))


def _clean_entity_list(raw: Any) -> List[str]:
    """Normalize a string or sequence of entity IDs into a deduplicated list."""
    if isinstance(raw, str):
        items = [raw]
    elif isinstance(raw, (list, tuple, set)):
        items = list(raw)
    else:
        return []
    result: List[str] = []
    seen: Set[str] = set()
    for item in items:
        if not item:
            continue
        cleaned = str(item).strip()
        if cleaned and cleaned.lower() != "none" and cleaned not in seen:
            seen.add(cleaned)
            result.append(cleaned)
    return result


class GridOutageCoordinator:
    """Coordinates house-wide brightness capping and outside light shutoff during grid outages."""

    def __init__(
        self,
        hass: HomeAssistant,
        engine: "PassableLightingEngine",
        options: Optional[Dict[str, Any]] = None,
    ) -> None:
        """Initialize the Grid Outage Energy Conservation coordinator."""
        self.hass = hass
        self.engine = engine
        self._options: Dict[str, Any] = dict(options or {})

        self._is_outage_active: bool = False
        self._is_daytime_latched: bool = False
        self._soc_tier: str = "normal"
        self._pending_soc_tier: Optional[str] = None
        self._grid_restored_at: float = 0.0
        self._clamped_lights: Set[str] = set()
        self._blocked_lights: Set[str] = set()

        self._grid_unsub: Optional[CALLBACK_TYPE] = None
        self._soc_unsub: Optional[CALLBACK_TYPE] = None
        self._light_watch_unsub: Optional[CALLBACK_TYPE] = None
        self._sun_unsub: Optional[CALLBACK_TYPE] = None
        self._started_unsub: Optional[CALLBACK_TYPE] = None
        self._soc_dwell_timer: Optional[CALLBACK_TYPE] = None
        self._restore_debounce_timer: Optional[CALLBACK_TYPE] = None
        self._clamp_timers: Dict[str, CALLBACK_TYPE] = {}

        self._switch_entity: Any = None
        self._binary_sensor_entity: Any = None
        self._number_entity: Any = None
        self._listeners: List[CALLBACK_TYPE] = []

    @property
    def enabled(self) -> bool:
        """Return True if Grid Outage Saver is enabled."""
        return bool(self._options.get(CONF_OUTAGE_ENABLED, DEFAULT_OUTAGE_ENABLED))

    @property
    def grid_entity(self) -> str:
        """Return configured power grid status entity ID (empty string if unset)."""
        raw = self._options.get(CONF_OUTAGE_GRID_ENTITY, DEFAULT_OUTAGE_GRID_ENTITY)
        if raw is None:
            return ""
        cleaned = str(raw).strip()
        return "" if cleaned.lower() == "none" else cleaned

    @property
    def base_max_brightness_pct(self) -> int:
        """Return user-configured base max indoor brightness cap during an outage (5..100)."""
        raw = self._options.get(CONF_OUTAGE_MAX_BRIGHTNESS_PCT, DEFAULT_OUTAGE_MAX_BRIGHTNESS_PCT)
        try:
            val = int(round(float(raw)))
        except (TypeError, ValueError):
            val = DEFAULT_OUTAGE_MAX_BRIGHTNESS_PCT
        return max(5, min(100, val))

    @property
    def battery_soc_entity(self) -> str:
        """Return configured battery SoC entity ID (empty string if unset)."""
        raw = self._options.get(CONF_OUTAGE_BATTERY_SOC_ENTITY, DEFAULT_OUTAGE_BATTERY_SOC_ENTITY)
        if raw is None:
            return ""
        cleaned = str(raw).strip()
        return "" if cleaned.lower() == "none" else cleaned

    @property
    def soc_tiers_enabled(self) -> bool:
        """Return True if bidirectional battery-SoC brightness tiers are enabled."""
        return bool(
            self._options.get(CONF_OUTAGE_SOC_TIERS_ENABLED, DEFAULT_OUTAGE_SOC_TIERS_ENABLED)
        )

    @property
    def tier1_soc_pct(self) -> int:
        """Return Tier 1 (Low Battery) SoC threshold percentage (15..90)."""
        raw = self._options.get(CONF_OUTAGE_TIER1_SOC_PCT, DEFAULT_OUTAGE_TIER1_SOC_PCT)
        try:
            val = int(round(float(raw)))
        except (TypeError, ValueError):
            val = DEFAULT_OUTAGE_TIER1_SOC_PCT
        return max(15, min(90, val))

    @property
    def tier1_max_brightness_pct(self) -> int:
        """Return Tier 1 max brightness percentage (5..100)."""
        raw = self._options.get(
            CONF_OUTAGE_TIER1_MAX_BRIGHTNESS_PCT, DEFAULT_OUTAGE_TIER1_MAX_BRIGHTNESS_PCT
        )
        try:
            val = int(round(float(raw)))
        except (TypeError, ValueError):
            val = DEFAULT_OUTAGE_TIER1_MAX_BRIGHTNESS_PCT
        return max(5, min(100, val))

    @property
    def tier2_soc_pct(self) -> int:
        """Return Tier 2 (Critical Battery) SoC threshold percentage (< tier1_soc_pct)."""
        raw = self._options.get(CONF_OUTAGE_TIER2_SOC_PCT, DEFAULT_OUTAGE_TIER2_SOC_PCT)
        try:
            val = int(round(float(raw)))
        except (TypeError, ValueError):
            val = DEFAULT_OUTAGE_TIER2_SOC_PCT
        return max(5, min(self.tier1_soc_pct - 1, val))

    @property
    def tier2_max_brightness_pct(self) -> int:
        """Return Tier 2 max brightness percentage (5..100)."""
        raw = self._options.get(
            CONF_OUTAGE_TIER2_MAX_BRIGHTNESS_PCT, DEFAULT_OUTAGE_TIER2_MAX_BRIGHTNESS_PCT
        )
        try:
            val = int(round(float(raw)))
        except (TypeError, ValueError):
            val = DEFAULT_OUTAGE_TIER2_MAX_BRIGHTNESS_PCT
        return max(5, min(100, val))

    @property
    def soc_hysteresis_pct(self) -> int:
        """Return upward solar-recharge hysteresis percentage (2..15)."""
        raw = self._options.get(CONF_OUTAGE_SOC_HYSTERESIS_PCT, DEFAULT_OUTAGE_SOC_HYSTERESIS_PCT)
        try:
            val = int(round(float(raw)))
        except (TypeError, ValueError):
            val = DEFAULT_OUTAGE_SOC_HYSTERESIS_PCT
        return max(2, min(15, val))

    @property
    def battery_soc_pct(self) -> Optional[float]:
        """Return live battery SoC % (0..100) or None if unavailable/unset."""
        ent = self.battery_soc_entity
        if not ent:
            return None
        st = self.hass.states.get(ent)
        if not st or st.state is None:
            return None
        norm = str(st.state).strip().lower()
        if not norm or norm in ("unknown", "unavailable", "none"):
            return None
        try:
            val = float(norm)
        except (TypeError, ValueError):
            return None
        return max(0.0, min(100.0, round(val, 1)))

    @property
    def active_soc_tier(self) -> str:
        """Return active battery SoC tier ('inactive', 'normal', 'tier_1', or 'tier_2')."""
        if not self.is_active:
            return "inactive"
        if not self.soc_tiers_enabled:
            return "normal"
        return self._soc_tier

    @property
    def max_brightness_pct(self) -> int:
        """Return effective max indoor brightness cap during an outage (base or SoC tier)."""
        base = self.base_max_brightness_pct
        if not self.is_active or not self.soc_tiers_enabled:
            return base
        if self._soc_tier == "tier_2":
            return min(base, self.tier2_max_brightness_pct)
        if self._soc_tier == "tier_1":
            return min(base, self.tier1_max_brightness_pct)
        return base

    @property
    def allow_manual_override(self) -> bool:
        """Return True when manual raises above the outage brightness cap are allowed."""
        return bool(
            self._options.get(
                CONF_OUTAGE_ALLOW_MANUAL_OVERRIDE, DEFAULT_OUTAGE_ALLOW_MANUAL_OVERRIDE
            )
        )

    @property
    def turn_off_outside_lights(self) -> bool:
        """Return True when outside/exterior/holiday lights should turn off during an outage."""
        return bool(
            self._options.get(
                CONF_OUTAGE_TURN_OFF_OUTSIDE_LIGHTS, DEFAULT_OUTAGE_TURN_OFF_OUTSIDE_LIGHTS
            )
        )

    @property
    def extra_lights(self) -> List[str]:
        """Return configured additional indoor lights/groups subject to the outage cap."""
        return _clean_entity_list(
            self._options.get(CONF_OUTAGE_EXTRA_LIGHTS, DEFAULT_OUTAGE_EXTRA_LIGHTS)
        )

    @property
    def outside_lights(self) -> List[str]:
        """Return configured additional outside lights/groups to shut off during an outage."""
        return _clean_entity_list(
            self._options.get(CONF_OUTAGE_OUTSIDE_LIGHTS, DEFAULT_OUTAGE_OUTSIDE_LIGHTS)
        )

    @property
    def excluded_lights(self) -> List[str]:
        """Return configured lights/groups excluded from outage dimming and shutoff."""
        return _clean_entity_list(
            self._options.get(CONF_OUTAGE_EXCLUDED_LIGHTS, DEFAULT_OUTAGE_EXCLUDED_LIGHTS)
        )

    @property
    def daytime_block_lights(self) -> bool:
        """Return True when indoor lights should be prevented from turning on during daylight outages."""
        return bool(
            self._options.get(
                CONF_OUTAGE_DAYTIME_BLOCK_LIGHTS, DEFAULT_OUTAGE_DAYTIME_BLOCK_LIGHTS
            )
        )

    @property
    def daytime_min_sun_elevation(self) -> float:
        """Return minimum sun elevation (°) treated as sufficient daylight (-6..25)."""
        raw = self._options.get(
            CONF_OUTAGE_DAYTIME_MIN_SUN_ELEVATION, DEFAULT_OUTAGE_DAYTIME_MIN_SUN_ELEVATION
        )
        try:
            val = float(raw)
        except (TypeError, ValueError):
            val = DEFAULT_OUTAGE_DAYTIME_MIN_SUN_ELEVATION
        return max(-6.0, min(25.0, round(val, 1)))

    @property
    def daytime_lux_threshold(self) -> int:
        """Return optional dark-room lux fallback threshold (0 = sun only, 1..150 lx)."""
        raw = self._options.get(
            CONF_OUTAGE_DAYTIME_LUX_THRESHOLD, DEFAULT_OUTAGE_DAYTIME_LUX_THRESHOLD
        )
        try:
            val = int(round(float(raw)))
        except (TypeError, ValueError):
            val = DEFAULT_OUTAGE_DAYTIME_LUX_THRESHOLD
        return max(0, min(150, val))

    @property
    def daytime_excluded_lights(self) -> List[str]:
        """Return lights/groups exempt from daytime shutoff (still capped at nighttime max)."""
        return _clean_entity_list(
            self._options.get(
                CONF_OUTAGE_DAYTIME_EXCLUDED_LIGHTS, DEFAULT_OUTAGE_DAYTIME_EXCLUDED_LIGHTS
            )
        )

    @property
    def sun_elevation(self) -> Optional[float]:
        """Return current sun.sun elevation in degrees, or None if unavailable."""
        sun_st = self.hass.states.get("sun.sun")
        if not sun_st:
            return None
        attrs = getattr(sun_st, "attributes", None) or {}
        raw = attrs.get("elevation")
        if raw is None:
            return None
        try:
            return float(raw)
        except (TypeError, ValueError):
            return None

    @property
    def is_daytime_block_active(self) -> bool:
        """Return True when outage conservation is actively in daytime-blocking mode."""
        return self.is_active and self.daytime_block_lights and self._is_daytime_latched

    @property
    def phase(self) -> str:
        """Return current outage conservation phase."""
        if not self.is_active:
            return "inactive"
        return "daytime_block" if self.is_daytime_block_active else "nighttime_cap"

    @property
    def grid_state_str(self) -> str:
        """Return current raw state string of the configured grid entity."""
        ent = self.grid_entity
        if not ent:
            return "unconfigured"
        st = self.hass.states.get(ent)
        if not st or st.state is None:
            return "unknown"
        return str(st.state)

    @property
    def is_grid_offline(self) -> bool:
        """Return True when the configured grid entity explicitly reports offline."""
        ent = self.grid_entity
        if not ent:
            return False
        st = self.hass.states.get(ent)
        if not st:
            return False
        return is_grid_state_offline(st.state)

    @property
    def is_active(self) -> bool:
        """Return True when Grid Outage Saver is enabled and the grid is offline."""
        return self.enabled and self._is_outage_active

    @property
    def is_outside_shutoff_active(self) -> bool:
        """Return True when outside/holiday lights should be suppressed and kept off."""
        return self.is_active and self.turn_off_outside_lights

    @property
    def is_in_restore_settle_window(self) -> bool:
        """Return True shortly after grid power returns to suppress surge overrides."""
        if self._grid_restored_at <= 0.0:
            return False
        return (time.time() - self._grid_restored_at) < OUTAGE_RESTORE_SETTLE_SEC

    def _expand_entities(self, entities: List[str]) -> List[str]:
        """Expand light group entity IDs into deduplicated leaf light entity IDs."""
        from .engine import get_light_members

        expanded: List[str] = []
        seen: Set[str] = set()
        for ent in entities:
            for member in get_light_members(self.hass, ent):
                if member and member not in seen:
                    seen.add(member)
                    expanded.append(member)
        return expanded

    def resolve_excluded_leaf_lights(self) -> Set[str]:
        """Return expanded set of leaf light entities excluded from outage conservation."""
        return set(self._expand_entities(self.excluded_lights))

    def resolve_daytime_excluded_leaf_lights(self) -> Set[str]:
        """Return expanded set of leaf lights allowed at the nighttime cap during daytime outages."""
        return set(self._expand_entities(self.daytime_excluded_lights))

    def _evaluate_daytime_state(self, *, reset: bool = False) -> bool:
        """Update and return latched daylight state using hysteresis to prevent chatter."""
        if not self.daytime_block_lights:
            self._is_daytime_latched = False
            return False
        elev = self.sun_elevation
        if elev is None:
            self._is_daytime_latched = False
            return False
        thresh = self.daytime_min_sun_elevation
        if reset or not self._is_daytime_latched:
            self._is_daytime_latched = elev >= thresh
        else:
            self._is_daytime_latched = elev >= (thresh - OUTAGE_DAYTIME_HYSTERESIS_DEG)
        return self._is_daytime_latched

    def _get_room_lux_for_light(self, light_id: str) -> Optional[float]:
        """Return smoothed ambient lux for the room owning light_id, if available."""
        ctrl = self._find_room_controller_for_light(light_id)
        if not ctrl:
            return None
        lux_sensor = ctrl.entry_data.get(CONF_LUX_SENSOR)
        if not lux_sensor:
            return None
        try:
            return self.engine.get_smoothed_lux_optional(ctrl.room_id, lux_sensor)
        except Exception:
            return None

    def is_leaf_daytime_blocked(
        self, leaf_id: str, room_lux: Optional[float] = None
    ) -> bool:
        """Return True if a single leaf light should be blocked OFF during daytime outage."""
        if not self.is_daytime_block_active or not leaf_id:
            return False
        if leaf_id in self.resolve_excluded_leaf_lights():
            return False
        if leaf_id in self.resolve_daytime_excluded_leaf_lights():
            return False
        lux_thresh = self.daytime_lux_threshold
        if lux_thresh > 0:
            lux_val = room_lux if room_lux is not None else self._get_room_lux_for_light(leaf_id)
            if lux_val is not None and lux_val < float(lux_thresh):
                return False
        return True

    def is_entity_daytime_blocked(
        self,
        entity_id: Union[str, List[str]],
        room_lux: Optional[float] = None,
    ) -> bool:
        """Return True if all leaf lights represented by entity_id are daytime-blocked."""
        if not self.is_daytime_block_active:
            return False
        raw_list = [entity_id] if isinstance(entity_id, str) else list(entity_id)
        leaves = self._expand_entities(_clean_entity_list(raw_list))
        if not leaves:
            return False
        return all(self.is_leaf_daytime_blocked(leaf, room_lux=room_lux) for leaf in leaves)

    def resolve_outside_leaf_lights(self) -> List[str]:
        """Return expanded list of outside, exterior, and holiday lights to shut off."""
        candidates: List[str] = list(self.outside_lights)
        holiday_coord = getattr(self.engine, "holiday_lighting", None)
        if holiday_coord:
            try:
                candidates.extend(holiday_coord.resolve_exterior_lights())
            except Exception:
                pass
            try:
                active_holiday = holiday_coord.active_holiday
                candidates.extend(holiday_coord.resolve_participating_lights(active_holiday))
            except Exception:
                pass
            try:
                candidates.extend(holiday_coord.active_lights)
            except Exception:
                pass

        excluded = self.resolve_excluded_leaf_lights()
        return [lid for lid in self._expand_entities(candidates) if lid not in excluded]

    def resolve_monitored_indoor_leaf_lights(self) -> List[str]:
        """Return expanded list of indoor lights subject to the outage brightness cap."""
        candidates: List[str] = []
        for ctrl in self.engine.controllers.values():
            entry_data = ctrl.entry_data
            main_light = entry_data.get(CONF_LIGHT_ENTITY)
            if main_light:
                candidates.append(str(main_light))
            sec_lights = entry_data.get(CONF_SECONDARY_LIGHTS, DEFAULT_SECONDARY_LIGHTS)
            candidates.extend(_clean_entity_list(sec_lights))
            if bool(entry_data.get(CONF_NOTIFICATION_LIGHT_ENABLED, False)):
                notif_light = entry_data.get(CONF_NOTIFICATION_LIGHT_ENTITY)
                if notif_light:
                    candidates.append(str(notif_light))

        candidates.extend(self.extra_lights)

        excluded = self.resolve_excluded_leaf_lights()
        outside_set = (
            set(self.resolve_outside_leaf_lights()) if self.turn_off_outside_lights else set()
        )
        return [
            lid
            for lid in self._expand_entities(candidates)
            if lid not in excluded and lid not in outside_set
        ]

    def is_entity_excluded(self, entity_id: Union[str, List[str]]) -> bool:
        """Return True if all leaf lights represented by entity_id are excluded."""
        raw_list = [entity_id] if isinstance(entity_id, str) else list(entity_id)
        leaves = self._expand_entities(_clean_entity_list(raw_list))
        if not leaves:
            return False
        excluded = self.resolve_excluded_leaf_lights()
        return all(leaf in excluded for leaf in leaves)

    def get_effective_max_brightness_pct(
        self, entity_id: Optional[Union[str, List[str]]] = None
    ) -> int:
        """Return the active max brightness percentage (100 when inactive or excluded)."""
        if not self.is_active:
            return 100
        if entity_id is not None and self.is_entity_excluded(entity_id):
            return 100
        return self.max_brightness_pct

    def register_listener(self, cb: CALLBACK_TYPE) -> CALLBACK_TYPE:
        """Register a callback listener for outage coordinator state changes."""
        if cb not in self._listeners:
            self._listeners.append(cb)

        @callback
        def _unsub() -> None:
            if cb in self._listeners:
                self._listeners.remove(cb)

        return _unsub

    def register_switch(self, switch_entity: Any) -> None:
        """Link the outage saver enable switch entity for live state updates."""
        self._switch_entity = switch_entity

    def register_binary_sensor(self, binary_sensor_entity: Any) -> None:
        """Link the outage saver active binary sensor entity for live state updates."""
        self._binary_sensor_entity = binary_sensor_entity

    def register_number(self, number_entity: Any) -> None:
        """Link the outage max brightness number entity for live state updates."""
        self._number_entity = number_entity

    def _notify_state(self) -> None:
        """Push updated coordinator state to linked entities and listeners."""
        if self._switch_entity:
            self._switch_entity.async_write_ha_state()
        if self._binary_sensor_entity:
            self._binary_sensor_entity.async_write_ha_state()
        if self._number_entity:
            self._number_entity.async_write_ha_state()
        for listener in list(self._listeners):
            try:
                listener()
            except Exception as err:
                _LOGGER.debug("GridOutage: Error notifying listener: %s", err)
        if self.engine:
            self.engine.notify_summary_listeners()

    def _find_room_controller_for_light(self, light_id: str) -> Optional["RoomController"]:
        """Locate the RoomController owning a leaf light entity, if any."""
        from .engine import get_light_members

        for ctrl in self.engine.controllers.values():
            main_light = ctrl.entry_data.get(CONF_LIGHT_ENTITY)
            if main_light:
                if main_light == light_id or light_id in get_light_members(self.hass, main_light):
                    return ctrl
            sec_lights = _clean_entity_list(
                ctrl.entry_data.get(CONF_SECONDARY_LIGHTS, DEFAULT_SECONDARY_LIGHTS)
            )
            for sec in sec_lights:
                if sec == light_id or light_id in get_light_members(self.hass, sec):
                    return ctrl
        return None

    def _compute_target_soc_tier(
        self, soc: Optional[float], current_tier: str, *, reset: bool = False
    ) -> str:
        """Compute target SoC tier with bidirectional hysteresis.

        When ``soc`` is ``None`` (sensor briefly unavailable), preserve the
        current tier on incremental updates rather than falsely resetting.
        """
        if not self.soc_tiers_enabled:
            return "normal"
        if soc is None:
            return "normal" if reset else current_tier

        t1 = self.tier1_soc_pct
        t2 = min(self.tier2_soc_pct, t1 - 1)
        h = self.soc_hysteresis_pct

        if reset or current_tier not in ("normal", "tier_1", "tier_2"):
            if soc < t2:
                return "tier_2"
            if soc < t1:
                return "tier_1"
            return "normal"

        if current_tier == "normal":
            if soc < t2:
                return "tier_2"
            if soc < t1:
                return "tier_1"
            return "normal"

        if current_tier == "tier_1":
            if soc < t2:
                return "tier_2"
            if soc >= (t1 + h):
                return "normal"
            return "tier_1"

        # current_tier == "tier_2"
        if soc >= (t1 + h):
            return "normal"
        if soc >= (t2 + h):
            return "tier_1"
        return "tier_2"

    def _cancel_soc_dwell_timer(self) -> None:
        """Cancel any pending SoC tier transition dwell timer."""
        if self._soc_dwell_timer:
            try:
                self._soc_dwell_timer()
            except Exception:
                pass
            self._soc_dwell_timer = None
        self._pending_soc_tier = None

    def _cancel_restore_debounce_timer(self) -> None:
        """Cancel any pending grid restoration debounce timer."""
        if self._restore_debounce_timer:
            try:
                self._restore_debounce_timer()
            except Exception:
                pass
            self._restore_debounce_timer = None

    def _bind_soc_listener(self) -> None:
        """Subscribe to state changes on the configured battery SoC entity."""
        if self._soc_unsub:
            try:
                self._soc_unsub()
            except Exception:
                pass
            self._soc_unsub = None

        ent = self.battery_soc_entity
        if not ent or not self.enabled:
            return
        self._soc_unsub = async_track_state_change_event(
            self.hass, [ent], self._on_soc_state_change
        )

    @callback
    def _on_soc_state_change(self, evt: Event) -> None:
        """Evaluate battery SoC changes with dwell debouncing during an active outage."""
        if not self.is_active or not self.soc_tiers_enabled:
            return
        new_st = evt.data.get("new_state")
        if new_st is None or new_st.state is None:
            return
        raw = str(new_st.state).strip().lower()
        if not raw or raw in ("unknown", "unavailable", "none"):
            return
        try:
            soc_val = max(0.0, min(100.0, float(raw)))
        except (TypeError, ValueError):
            return

        desired = self._compute_target_soc_tier(soc_val, self._soc_tier, reset=False)
        if desired == self._soc_tier:
            if self._pending_soc_tier is not None:
                self._cancel_soc_dwell_timer()
            return

        if desired == self._pending_soc_tier and self._soc_dwell_timer is not None:
            return

        self._cancel_soc_dwell_timer()
        self._pending_soc_tier = desired

        @callback
        def _soc_dwell_fired(_now: Any, expected_tier: str = desired) -> None:
            self._soc_dwell_timer = None
            self._pending_soc_tier = None
            if not self.is_active or not self.soc_tiers_enabled:
                return
            live_soc = self.battery_soc_pct
            final_tier = self._compute_target_soc_tier(live_soc, self._soc_tier, reset=False)
            if final_tier != self._soc_tier:
                self.hass.async_create_task(self._async_apply_soc_tier(final_tier, live_soc))

        self._soc_dwell_timer = async_call_later(
            self.hass, OUTAGE_SOC_DWELL_SEC, _soc_dwell_fired
        )

    async def _async_apply_soc_tier(self, new_tier: str, soc_val: Optional[float]) -> None:
        """Apply a new battery SoC tier and re-enforce brightness caps / room targets."""
        prev_tier = self._soc_tier
        prev_cap = self.max_brightness_pct
        self._soc_tier = new_tier
        new_cap = self.max_brightness_pct
        _LOGGER.info(
            "GridOutage: Battery SoC tier %s -> %s (soc=%s%%, effective cap %d%% -> %d%%, base=%d%%).",
            prev_tier,
            new_tier,
            f"{soc_val:.1f}" if soc_val is not None else "unknown",
            prev_cap,
            new_cap,
            self.base_max_brightness_pct,
        )
        await self._async_enforce_outage_conservation(reason="grid_outage_soc_tier_changed")
        self._notify_state()

    def _bind_grid_listener(self) -> None:
        """Subscribe to state changes on the configured power grid entity."""
        if self._grid_unsub:
            try:
                self._grid_unsub()
            except Exception:
                pass
            self._grid_unsub = None

        ent = self.grid_entity
        if not ent:
            return
        self._grid_unsub = async_track_state_change_event(
            self.hass, [ent], self._on_grid_state_change
        )

    async def async_start(self, options: Optional[Dict[str, Any]] = None) -> None:
        """Start monitoring the configured grid entity and enforce if already in outage."""
        if options is not None:
            self._options.update(options)
        self._bind_grid_listener()
        self._bind_soc_listener()

        if (
            not getattr(self.hass, "is_running", True)
            and self._started_unsub is None
            and hasattr(self.hass, "bus")
            and hasattr(self.hass.bus, "async_listen_once")
        ):
            @callback
            def _on_ha_started(_event: Event) -> None:
                self._started_unsub = None
                self.hass.async_create_task(self._async_on_ha_started())

            self._started_unsub = self.hass.bus.async_listen_once(
                EVENT_HOMEASSISTANT_STARTED, _on_ha_started
            )

        currently_offline = self.is_grid_offline
        if self.enabled and currently_offline:
            await self._async_on_outage_started(initial=True)
        else:
            self._is_outage_active = False
            self._refresh_indoor_light_watchers()
            self._notify_state()

    async def _async_on_ha_started(self) -> None:
        """Re-expand light groups and reconcile outage state after HA finishes starting."""
        if self.is_active:
            self._refresh_indoor_light_watchers()
            await self._async_enforce_outage_conservation(reason="ha_started")
        elif self.enabled and self.is_grid_offline and not self._is_outage_active:
            await self._async_on_outage_started(initial=True)

    def _bind_sun_listener(self) -> None:
        """Subscribe to sun.sun changes while an outage and daytime blocking are active."""
        if self._sun_unsub:
            try:
                self._sun_unsub()
            except Exception:
                pass
            self._sun_unsub = None

        if not (self.is_active and self.daytime_block_lights):
            return
        self._sun_unsub = async_track_state_change_event(
            self.hass, ["sun.sun"], self._on_sun_state_change
        )

    @callback
    def _on_sun_state_change(self, evt: Event) -> None:
        """Transition between daytime blocking and nighttime capping as sun elevation changes."""
        if not self.is_active or not self.daytime_block_lights:
            return
        was_day = self._is_daytime_latched
        now_day = self._evaluate_daytime_state(reset=False)
        if now_day != was_day:
            self.hass.async_create_task(self._async_handle_daytime_transition(now_day))

    async def _async_handle_daytime_transition(self, now_daytime: bool) -> None:
        """Enforce daytime shutoff on sunrise or lift block back to nighttime cap on sunset."""
        elev = self.sun_elevation
        if now_daytime:
            _LOGGER.info(
                "GridOutage: Daylight threshold reached (elev=%s° >= %.1f°); blocking indoor lights.",
                f"{elev:.1f}" if elev is not None else "unknown",
                self.daytime_min_sun_elevation,
            )
            await self._async_enforce_outage_conservation(
                reason="grid_outage_daytime_started"
            )
        else:
            _LOGGER.info(
                "GridOutage: Daylight ended (elev=%s°); transitioning to nighttime brightness cap (%d%%).",
                f"{elev:.1f}" if elev is not None else "unknown",
                self.max_brightness_pct,
            )
            self._blocked_lights.clear()
            for ctrl in self.engine.controllers.values():
                if ctrl.is_enabled:
                    ctrl.schedule_evaluation("grid_outage_daytime_ended", delay_sec=0.5)
        self._notify_state()

    async def async_update_options(self, options: Dict[str, Any]) -> None:
        """Merge updated outage options and reconcile live state immediately."""
        prev_grid_entity = self.grid_entity
        prev_soc_entity = self.battery_soc_entity
        prev_enabled = self.enabled
        was_active = self.is_active
        was_daytime = self.is_daytime_block_active
        was_outside_shutoff = self.is_outside_shutoff_active

        self._options.update(options)

        if self.grid_entity != prev_grid_entity:
            self._bind_grid_listener()
        if self.battery_soc_entity != prev_soc_entity or self.enabled != prev_enabled:
            self._bind_soc_listener()

        grid_offline = self.is_grid_offline
        now_active = self.enabled and grid_offline
        now_outside_shutoff = now_active and self.turn_off_outside_lights

        if now_active:
            self._cancel_restore_debounce_timer()
            self._cancel_soc_dwell_timer()
            self._is_outage_active = True
            self._soc_tier = self._compute_target_soc_tier(
                self.battery_soc_pct, self._soc_tier, reset=True
            )
            self._evaluate_daytime_state(reset=True)
            self._bind_sun_listener()
            now_daytime = self.is_daytime_block_active
            if was_daytime and not now_daytime:
                self._blocked_lights.clear()
            self._refresh_indoor_light_watchers()
            if was_outside_shutoff and not now_outside_shutoff:
                holiday_coord = getattr(self.engine, "holiday_lighting", None)
                if holiday_coord:
                    await holiday_coord.async_handle_grid_outage(False)
            await self._async_enforce_outage_conservation(
                reason="grid_outage_settings_updated"
            )
            self._notify_state()
        elif was_active and not now_active:
            await self._async_on_outage_ended(
                reason="grid_restored" if not grid_offline else "grid_outage_disabled"
            )
        else:
            self._cancel_soc_dwell_timer()
            self._is_outage_active = False
            self._is_daytime_latched = False
            self._soc_tier = "normal"
            self._blocked_lights.clear()
            self._bind_sun_listener()
            self._refresh_indoor_light_watchers()
            self._notify_state()

    async def async_set_enabled(self, enabled: bool) -> None:
        """Enable or disable Grid Outage Energy Conservation."""
        await self.async_update_options({CONF_OUTAGE_ENABLED: bool(enabled)})

    def refresh_watchers_if_active(self) -> None:
        """Refresh indoor light watchers when room controllers change during an outage."""
        if self.is_active:
            self._refresh_indoor_light_watchers()

    @callback
    def _on_grid_state_change(self, evt: Event) -> None:
        """Handle transitions on the configured power grid entity."""
        new_st = evt.data.get("new_state")
        if new_st is None or new_st.state is None:
            return
        new_raw = str(new_st.state).strip().lower()
        if not new_raw or new_raw in ("unknown", "unavailable", "none"):
            _LOGGER.debug(
                "GridOutage: Ignoring transient grid state '%s' on %s",
                new_st.state,
                self.grid_entity,
            )
            return

        if is_grid_state_transient_unverified(self.hass, new_st):
            _LOGGER.debug(
                "GridOutage: Ignoring unverified Bayesian 'on' state (0 active observations) on %s",
                self.grid_entity,
            )
            return

        new_offline = is_grid_state_offline(new_st.state)
        if new_offline:
            self._cancel_restore_debounce_timer()
            if not self._is_outage_active:
                if self.enabled:
                    self.hass.async_create_task(self._async_on_outage_started(initial=False))
                else:
                    self._notify_state()
        elif self._is_outage_active and not new_offline:
            if self._restore_debounce_timer is None:
                @callback
                def _restore_confirmed(_now: Any) -> None:
                    self._restore_debounce_timer = None
                    cur_st = self.hass.states.get(self.grid_entity) if self.grid_entity else None
                    if cur_st is None or cur_st.state is None:
                        return
                    cur_raw = str(cur_st.state).strip().lower()
                    if not cur_raw or cur_raw in ("unknown", "unavailable", "none"):
                        return
                    if is_grid_state_transient_unverified(self.hass, cur_st):
                        return
                    if self._is_outage_active and not is_grid_state_offline(cur_st.state):
                        self.hass.async_create_task(
                            self._async_on_outage_ended(reason="grid_restored")
                        )

                self._restore_debounce_timer = async_call_later(
                    self.hass, OUTAGE_GRID_RESTORE_DEBOUNCE_SEC, _restore_confirmed
                )

    async def _async_on_outage_started(self, initial: bool = False) -> None:
        """Transition into active grid outage energy conservation mode."""
        self._cancel_restore_debounce_timer()
        self._cancel_soc_dwell_timer()
        self._is_outage_active = True
        self._grid_restored_at = 0.0
        self._soc_tier = self._compute_target_soc_tier(
            self.battery_soc_pct, self._soc_tier, reset=True
        )
        self._evaluate_daytime_state(reset=True)
        self._bind_sun_listener()
        self._bind_soc_listener()
        _LOGGER.info(
            "GridOutage: Grid outage %s (entity=%s, phase=%s, tier=%s, cap=%d%%, base=%d%%, allow_manual=%s, outside_off=%s, day_block=%s).",
            "detected on startup" if initial else "started",
            self.grid_entity,
            self.phase,
            self.active_soc_tier,
            self.max_brightness_pct,
            self.base_max_brightness_pct,
            self.allow_manual_override,
            self.turn_off_outside_lights,
            self.daytime_block_lights,
        )
        self._refresh_indoor_light_watchers()
        await self._async_enforce_outage_conservation(reason="grid_outage_started")
        self._notify_state()

    async def _async_enforce_outage_conservation(
        self, reason: str = "grid_outage_started"
    ) -> None:
        """Immediately turn off daytime-blocked lights or cap nighttime indoor lights, and shut off outside lights."""
        cap = self.max_brightness_pct

        # 1. Immediately block (daytime) or dim (nighttime / daytime-excluded) ON indoor leaf lights
        for leaf_id in self.resolve_monitored_indoor_leaf_lights():
            st = self.hass.states.get(leaf_id)
            if not st or st.state != "on" or _is_light_group_state(st):
                continue
            if self.is_leaf_daytime_blocked(leaf_id):
                await self._async_block_daytime_light(leaf_id, immediate=True)
            else:
                live_pct = _state_brightness_pct(st)
                if live_pct is not None and live_pct > (cap + OUTAGE_CLAMP_TOLERANCE_PCT):
                    await self._async_clamp_light(leaf_id, immediate=True)

        # 2. Shut off exterior/holiday lights, decorations, and extra outside lights
        if self.turn_off_outside_lights:
            holiday_coord = getattr(self.engine, "holiday_lighting", None)
            if holiday_coord:
                await holiday_coord.async_handle_grid_outage(True)

            ctx = Context()
            self.engine.register_engine_context(ctx.id, 30.0)
            for out_leaf in self.resolve_outside_leaf_lights():
                st = self.hass.states.get(out_leaf)
                if not st or st.state != "on":
                    continue
                ctrl = self._find_room_controller_for_light(out_leaf)
                if ctrl:
                    start_pct = _state_brightness_pct(st) or 0
                    self.engine.set_echo_guard(ctrl.room_id, 0, start_pct, 1.0)
                try:
                    await self.hass.services.async_call(
                        "light",
                        "turn_off",
                        {ATTR_ENTITY_ID: out_leaf},
                        context=ctx,
                    )
                    _LOGGER.info("GridOutage: Turned off outside light '%s'.", out_leaf)
                except Exception as err:
                    _LOGGER.warning(
                        "GridOutage: Failed to turn off outside light '%s': %s", out_leaf, err
                    )

        # 3. Re-evaluate all enabled room controllers so automation targets update cleanly
        for ctrl in self.engine.controllers.values():
            if ctrl.is_enabled:
                ctrl.schedule_evaluation(reason, delay_sec=0.5)

    def _cancel_clamp_timers(self) -> None:
        """Cancel all pending debounced brightness clamp callbacks."""
        for unsub in self._clamp_timers.values():
            try:
                unsub()
            except Exception:
                pass
        self._clamp_timers.clear()

    def _refresh_indoor_light_watchers(self) -> None:
        """Watch monitored indoor lights during an active outage.

        In strict mode, clamps manual raises above the cap. In permissive mode,
        still catches hardware power-on defaults when a bulb reconnects from
        ``unavailable`` / ``unknown`` (e.g., SPAN releasing a ``soc_threshold`` circuit).
        """
        if self._light_watch_unsub:
            try:
                self._light_watch_unsub()
            except Exception:
                pass
            self._light_watch_unsub = None
        self._cancel_clamp_timers()

        if not self.is_active:
            return

        watched = self.resolve_monitored_indoor_leaf_lights()
        if not watched:
            return

        self._light_watch_unsub = async_track_state_change_event(
            self.hass, watched, self._on_indoor_light_change
        )

    @callback
    def _on_indoor_light_change(self, evt: Event) -> None:
        """Debounce and clamp indoor lights raised above cap or reconnected at power-on default."""
        if not self.is_active:
            return
        if self.engine.is_engine_context(evt.context):
            return

        entity_id = evt.data.get("entity_id")
        old_st = evt.data.get("old_state")
        new_st = evt.data.get("new_state")
        if not entity_id or not new_st or new_st.state != "on":
            return
        if self.is_entity_excluded(entity_id):
            return

        if _is_light_group_state(new_st):
            # A light group finished loading after startup; switch watchers to leaf bulbs
            # and evaluate only already-ON leaf lights (never call turn_on/turn_off on a group).
            self._refresh_indoor_light_watchers()
            group_is_initial = bool(
                old_st is None
                or str(old_st.state).lower() in ("unavailable", "unknown", "none")
            )
            cap = self.max_brightness_pct
            for leaf_id in self._expand_entities([entity_id]):
                if leaf_id == entity_id or self.is_entity_excluded(leaf_id):
                    continue
                leaf_st = self.hass.states.get(leaf_id)
                if not leaf_st or leaf_st.state != "on" or _is_light_group_state(leaf_st):
                    continue
                day_blocked = self.is_leaf_daytime_blocked(leaf_id)
                leaf_pct = _state_brightness_pct(leaf_st)
                should_block_off = day_blocked and (
                    not self.allow_manual_override or group_is_initial
                )
                should_clamp = (
                    leaf_pct is not None
                    and leaf_pct > (cap + OUTAGE_CLAMP_TOLERANCE_PCT)
                    and (not self.allow_manual_override or group_is_initial or day_blocked)
                )
                if not should_block_off and not should_clamp:
                    continue
                prev_cancel = self._clamp_timers.pop(leaf_id, None)
                if prev_cancel:
                    try:
                        prev_cancel()
                    except Exception:
                        pass

                @callback
                def _leaf_action_fired(
                    _now: Any,
                    target_id: str = leaf_id,
                    force_reconnect: bool = group_is_initial,
                    block_off: bool = should_block_off,
                ) -> None:
                    self._clamp_timers.pop(target_id, None)
                    if block_off:
                        self.hass.async_create_task(
                            self._async_block_daytime_light(target_id, immediate=force_reconnect)
                        )
                    else:
                        self.hass.async_create_task(
                            self._async_clamp_light(target_id, immediate=True)
                        )

                self._clamp_timers[leaf_id] = async_call_later(
                    self.hass, OUTAGE_CLAMP_DEBOUNCE_SEC, _leaf_action_fired
                )
            return

        is_reconnect = bool(
            old_st is not None and str(old_st.state).lower() in ("unavailable", "unknown")
        )
        day_blocked = self.is_leaf_daytime_blocked(entity_id)
        if day_blocked:
            if not self.allow_manual_override or is_reconnect:
                prev_cancel = self._clamp_timers.pop(entity_id, None)
                if prev_cancel:
                    try:
                        prev_cancel()
                    except Exception:
                        pass

                @callback
                def _block_fired(
                    _now: Any, target_id: str = entity_id, force_reconnect: bool = is_reconnect
                ) -> None:
                    self._clamp_timers.pop(target_id, None)
                    self.hass.async_create_task(
                        self._async_block_daytime_light(target_id, immediate=force_reconnect)
                    )

                self._clamp_timers[entity_id] = async_call_later(
                    self.hass, OUTAGE_CLAMP_DEBOUNCE_SEC, _block_fired
                )
                return
            # Hybrid mode manual daytime turn-on: allow ON, but still clamp brightness to cap
            live_pct = _state_brightness_pct(new_st)
            cap = self.max_brightness_pct
            if live_pct is None or live_pct <= (cap + OUTAGE_CLAMP_TOLERANCE_PCT):
                return
            prev_cancel = self._clamp_timers.pop(entity_id, None)
            if prev_cancel:
                try:
                    prev_cancel()
                except Exception:
                    pass

            @callback
            def _hybrid_day_clamp_fired(_now: Any, target_id: str = entity_id) -> None:
                self._clamp_timers.pop(target_id, None)
                self.hass.async_create_task(
                    self._async_clamp_light(target_id, immediate=True)
                )

            self._clamp_timers[entity_id] = async_call_later(
                self.hass, OUTAGE_CLAMP_DEBOUNCE_SEC, _hybrid_day_clamp_fired
            )
            return

        if self.allow_manual_override and not is_reconnect:
            return

        live_pct = _state_brightness_pct(new_st)
        cap = self.max_brightness_pct
        if live_pct is None or live_pct <= (cap + OUTAGE_CLAMP_TOLERANCE_PCT):
            return

        prev_cancel = self._clamp_timers.pop(entity_id, None)
        if prev_cancel:
            try:
                prev_cancel()
            except Exception:
                pass

        @callback
        def _clamp_fired(
            _now: Any, target_id: str = entity_id, force_reconnect: bool = is_reconnect
        ) -> None:
            self._clamp_timers.pop(target_id, None)
            self.hass.async_create_task(
                self._async_clamp_light(target_id, immediate=force_reconnect)
            )

        self._clamp_timers[entity_id] = async_call_later(
            self.hass, OUTAGE_CLAMP_DEBOUNCE_SEC, _clamp_fired
        )

    async def _async_clamp_light(self, entity_id: str, immediate: bool = False) -> None:
        """Dim a single ON dimmable light down to the configured outage cap."""
        if not self.is_active:
            return
        if not immediate and self.allow_manual_override:
            return
        if self.is_entity_excluded(entity_id):
            return

        st = self.hass.states.get(entity_id)
        if _is_light_group_state(st):
            _LOGGER.debug(
                "GridOutage: Refusing to call light.turn_on on group '%s'; expanding to ON leaves.",
                entity_id,
            )
            self._refresh_indoor_light_watchers()
            for leaf_id in self._expand_entities([entity_id]):
                if leaf_id == entity_id or self.is_entity_excluded(leaf_id):
                    continue
                leaf_st = self.hass.states.get(leaf_id)
                if leaf_st and leaf_st.state == "on" and not _is_light_group_state(leaf_st):
                    await self._async_clamp_light(leaf_id, immediate=immediate)
            return

        live_pct = _state_brightness_pct(st)
        cap = self.max_brightness_pct
        if live_pct is None or live_pct <= (cap + OUTAGE_CLAMP_TOLERANCE_PCT):
            return

        ctx = Context()
        self.engine.register_engine_context(ctx.id, 30.0)

        ctrl = self._find_room_controller_for_light(entity_id)
        if ctrl:
            self.engine.set_echo_guard(ctrl.room_id, cap, live_pct, 1.0)
            if not self.engine.is_manual_override_active(ctrl.room_id):
                self.engine._last_engine_target[ctrl.room_id] = cap
                self.engine._last_engine_command[ctrl.room_id] = time.time()

        try:
            await self.hass.services.async_call(
                "light",
                "turn_on",
                {
                    ATTR_ENTITY_ID: entity_id,
                    "brightness_pct": cap,
                    "transition": 1.0,
                },
                context=ctx,
            )
            self._clamped_lights.add(entity_id)
            _LOGGER.info(
                "GridOutage: Clamped '%s' from %d%% to %d%% max brightness.",
                entity_id,
                live_pct,
                cap,
            )
        except Exception as err:
            _LOGGER.warning("GridOutage: Failed to clamp '%s' to %d%%: %s", entity_id, cap, err)

    async def _async_block_daytime_light(
        self, entity_id: str, immediate: bool = False
    ) -> None:
        """Turn off a daytime-blocked indoor leaf light during a grid outage."""
        if not self.is_daytime_block_active:
            return
        if not immediate and self.allow_manual_override:
            return
        if self.is_entity_excluded(entity_id):
            return

        st = self.hass.states.get(entity_id)
        if not st or st.state != "on":
            return

        if _is_light_group_state(st):
            _LOGGER.debug(
                "GridOutage: Refusing to call light.turn_off directly on group '%s'; expanding to daytime-blocked ON leaves.",
                entity_id,
            )
            self._refresh_indoor_light_watchers()
            for leaf_id in self._expand_entities([entity_id]):
                if leaf_id == entity_id or self.is_entity_excluded(leaf_id):
                    continue
                leaf_st = self.hass.states.get(leaf_id)
                if (
                    leaf_st
                    and leaf_st.state == "on"
                    and not _is_light_group_state(leaf_st)
                    and self.is_leaf_daytime_blocked(leaf_id)
                ):
                    await self._async_block_daytime_light(leaf_id, immediate=immediate)
            return

        if not self.is_leaf_daytime_blocked(entity_id):
            return

        ctx = Context()
        self.engine.register_engine_context(ctx.id, 30.0)

        ctrl = self._find_room_controller_for_light(entity_id)
        if ctrl:
            start_pct = _state_brightness_pct(st) or 0
            self.engine.set_echo_guard(ctrl.room_id, 0, start_pct, 1.0)
            if not self.engine.is_manual_override_active(ctrl.room_id):
                self.engine._last_engine_target[ctrl.room_id] = 0
                self.engine._last_engine_command[ctrl.room_id] = time.time()

        try:
            await self.hass.services.async_call(
                "light",
                "turn_off",
                {ATTR_ENTITY_ID: entity_id},
                context=ctx,
            )
            self._blocked_lights.add(entity_id)
            _LOGGER.info(
                "GridOutage: Turned off '%s' during daytime outage conservation.",
                entity_id,
            )
        except Exception as err:
            _LOGGER.warning(
                "GridOutage: Failed to turn off daytime-blocked light '%s': %s",
                entity_id,
                err,
            )

    async def _async_on_outage_ended(self, reason: str = "grid_restored") -> None:
        """Exit outage conservation mode and resume normal lighting schedules."""
        self._cancel_restore_debounce_timer()
        self._cancel_soc_dwell_timer()
        self._is_outage_active = False
        self._is_daytime_latched = False
        self._soc_tier = "normal"
        self._cancel_clamp_timers()
        self._clamped_lights.clear()
        self._blocked_lights.clear()
        self._bind_sun_listener()
        self._refresh_indoor_light_watchers()

        if reason == "grid_restored":
            self._grid_restored_at = time.time()

        _LOGGER.info("GridOutage: Exiting outage mode (reason=%s).", reason)

        holiday_coord = getattr(self.engine, "holiday_lighting", None)
        if holiday_coord:
            await holiday_coord.async_handle_grid_outage(False)

        delay = 1.5 if reason == "grid_restored" else 0.5
        for ctrl in self.engine.controllers.values():
            if ctrl.is_enabled:
                ctrl.schedule_evaluation(reason, delay_sec=delay)

        self._notify_state()

    def get_snapshot(self) -> Dict[str, Any]:
        """Return JSON-serializable state snapshot for sensors and WebSocket clients."""
        return {
            "enabled": self.enabled,
            "active": self.is_active,
            "phase": self.phase,
            "grid_entity": self.grid_entity,
            "grid_state": self.grid_state_str,
            "base_max_brightness_pct": self.base_max_brightness_pct,
            "max_brightness_pct": self.max_brightness_pct,
            "soc_tiers_enabled": self.soc_tiers_enabled,
            "battery_soc_entity": self.battery_soc_entity,
            "battery_soc_pct": self.battery_soc_pct,
            "active_soc_tier": self.active_soc_tier,
            "tier1_soc_pct": self.tier1_soc_pct,
            "tier1_max_brightness_pct": self.tier1_max_brightness_pct,
            "tier2_soc_pct": self.tier2_soc_pct,
            "tier2_max_brightness_pct": self.tier2_max_brightness_pct,
            "soc_hysteresis_pct": self.soc_hysteresis_pct,
            "allow_manual_override": self.allow_manual_override,
            "turn_off_outside_lights": self.turn_off_outside_lights,
            "daytime_block_lights": self.daytime_block_lights,
            "daytime_active": self.is_daytime_block_active,
            "sun_elevation": round(self.sun_elevation, 1) if self.sun_elevation is not None else None,
            "daytime_min_sun_elevation": self.daytime_min_sun_elevation,
            "daytime_lux_threshold": self.daytime_lux_threshold,
            "daytime_excluded_lights": self.daytime_excluded_lights,
            "extra_lights": self.extra_lights,
            "outside_lights": self.outside_lights,
            "excluded_lights": self.excluded_lights,
            "monitored_indoor_count": len(self.resolve_monitored_indoor_leaf_lights()),
            "outside_targets_count": len(self.resolve_outside_leaf_lights()),
            "clamped_lights_count": len(self._clamped_lights),
            "blocked_lights_count": len(self._blocked_lights),
            "outside_suppressed": self.is_outside_shutoff_active,
        }

    def stop(self) -> None:
        """Cancel all timers and unsubscribe all listeners."""
        self._cancel_clamp_timers()
        self._cancel_soc_dwell_timer()
        self._cancel_restore_debounce_timer()
        if self._soc_unsub:
            try:
                self._soc_unsub()
            except Exception:
                pass
            self._soc_unsub = None
        if self._sun_unsub:
            try:
                self._sun_unsub()
            except Exception:
                pass
            self._sun_unsub = None
        if self._grid_unsub:
            try:
                self._grid_unsub()
            except Exception:
                pass
            self._grid_unsub = None
        if self._light_watch_unsub:
            try:
                self._light_watch_unsub()
            except Exception:
                pass
            self._light_watch_unsub = None
        if self._started_unsub:
            try:
                self._started_unsub()
            except Exception:
                pass
            self._started_unsub = None
