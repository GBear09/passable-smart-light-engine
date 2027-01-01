"""Holiday Lighting Coordinator for Passable Adaptive Smart Lighting Controller."""

import asyncio
import copy
from datetime import datetime, time as dtime, timedelta
import json
import logging
import time
from typing import TYPE_CHECKING, Any, Callable, Dict, List, Optional, Set, Tuple

from homeassistant.const import ATTR_ENTITY_ID, CONF_ENTITY_ID, STATE_ON
from homeassistant.core import CALLBACK_TYPE, Context, Event, HomeAssistant, State, callback
from homeassistant.helpers import entity_registry as er
try:
    from homeassistant.helpers.aiohttp_client import async_get_clientsession
except ImportError:  # pragma: no cover - lightweight unit test stubs
    async_get_clientsession = None
from homeassistant.helpers.event import (
    async_call_later,
    async_track_point_in_time,
    async_track_state_change_event,
)
from homeassistant.helpers.storage import Store
import homeassistant.util.dt as dt_util

from .const import (
    ACTIVE_HOLIDAY_SENSOR_ENTITY_ID,
    CONF_DECORATIONS_OFF_TIME,
    CONF_DECORATIONS_OFF_TRIGGER,
    CONF_DECORATIONS_ON_TIME,
    CONF_DECORATIONS_ON_TRIGGER,
    CONF_DECORATIONS_SUNSET_OFFSET_MIN,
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
    CONF_HOLIDAY_SUNRISE_OFFSET_MIN,
    CONF_HOLIDAY_SUNSET_OFFSET_MIN,
    CONF_WLED_AUTO_HEAL_ENABLED,
    DEFAULT_DECORATIONS_OFF_TIME,
    DEFAULT_DECORATIONS_OFF_TRIGGER,
    DEFAULT_DECORATIONS_ON_TIME,
    DEFAULT_DECORATIONS_ON_TRIGGER,
    DEFAULT_DECORATIONS_SUNSET_OFFSET_MIN,
    DEFAULT_EXTERIOR_BASELINE_BRIGHTNESS_PCT,
    DEFAULT_EXTERIOR_BASELINE_KELVIN,
    DEFAULT_EXTERIOR_BASELINE_OVERRIDES,
    DEFAULT_EXTERIOR_DUSK_TO_DAWN_ENABLED,
    DEFAULT_EXTERIOR_LIGHTS,
    DEFAULT_EXTERIOR_OFF_TIME,
    DEFAULT_EXTERIOR_OFF_TRIGGER,
    DEFAULT_EXTERIOR_ON_TIME,
    DEFAULT_EXTERIOR_ON_TRIGGER,
    DEFAULT_EXTERIOR_SUNRISE_OFFSET_MIN,
    DEFAULT_EXTERIOR_SUNSET_OFFSET_MIN,
    DEFAULT_HOLIDAY_DECORATIONS_ENABLED,
    DEFAULT_HOLIDAY_GLOBAL_DECORATIONS,
    DEFAULT_HOLIDAY_GLOBAL_LABEL,
    DEFAULT_HOLIDAY_GLOBAL_LIGHTS,
    DEFAULT_HOLIDAY_HOME_STATE_ENTITY,
    DEFAULT_HOLIDAY_LATE_NIGHT_BEHAVIOR,
    DEFAULT_HOLIDAY_LIGHTING_ENABLED,
    DEFAULT_HOLIDAY_OFF_TIME,
    DEFAULT_HOLIDAY_OFF_TRIGGER,
    DEFAULT_HOLIDAY_RESPECT_PRESENCE_SIMULATION,
    DEFAULT_HOLIDAY_SUNRISE_OFFSET_MIN,
    DEFAULT_HOLIDAY_SUNSET_OFFSET_MIN,
    DEFAULT_HOLIDAYS,
    DEFAULT_WLED_AUTO_HEAL_ENABLED,
    DOMAIN,
    EXTERIOR_LIGHTING_SWITCH_ENTITY_ID,
    HOLIDAY_DECORATIONS_SWITCH_ENTITY_ID,
    HOLIDAY_LIGHTING_MASTER_SWITCH_ENTITY_ID,
    HOLIDAY_STORAGE_KEY,
    HOLIDAY_STORAGE_VERSION,
    LIGHT_MODE_COLOR_TEMP,
    LIGHT_MODE_DEFAULT,
    LIGHT_MODE_EFFECT,
    LIGHT_MODE_HA_SCENE,
    LIGHT_MODE_HUE_SCENE,
    LIGHT_MODE_OFF,
    LIGHT_MODE_RGB,
    LIGHT_MODE_WLED_PRESET,
    MODE_EXTERIOR_BASELINE,
    MODE_HOLIDAY,
    WLED_AUTO_HEAL_COOLDOWN_SEC,
    WLED_AUTO_HEAL_DEBOUNCE_SEC,
    WLED_AUTO_HEAL_MAX_PER_HOUR,
    WLED_AUTO_HEAL_POLL_INTERVAL_SEC,
    WLED_AUTO_HEAL_SETTLE_GRACE_SEC,
    WLED_HOLIDAY_THEMES,
)
from .engine import clamp_kelvin_for_entity, get_light_members

if TYPE_CHECKING:
    from .engine import PassableLightingEngine, RoomController

_LOGGER = logging.getLogger(__name__)


def parse_date_str(date_str: str) -> Tuple[int, int]:
    """Parse 'MM-DD' string into (month, day) integers."""
    try:
        parts = date_str.strip().split("-")
        return int(parts[0]), int(parts[1])
    except Exception:
        return 1, 1


def is_date_in_range(now_m: int, now_d: int, sm: int, sd: int, em: int, ed: int) -> bool:
    """Check if current month and day falls between start and end dates."""
    start = (sm, sd)
    end = (em, ed)
    curr = (now_m, now_d)
    if start <= end:
        return start <= curr <= end
    # Range wraps around the new year (e.g., Dec 31 to Jan 1)
    return curr >= start or curr <= end


def _extract_companions_from_siblings(
    hass: HomeAssistant,
    light_entity_id: str,
    sibling_entries: List[Any],
    light_platform: Optional[str] = None,
) -> Dict[str, Any]:
    """Extract firmware effects and companion WLED/Tuya select/number/switch entities for a light."""
    st = hass.states.get(light_entity_id)
    raw_effects = st.attributes.get("effect_list") if st else None
    effects: List[str] = []
    if isinstance(raw_effects, (list, tuple)):
        for eff in raw_effects:
            if eff and isinstance(eff, str):
                s_eff = eff.strip()
                if s_eff and s_eff.lower() not in ("none", "off"):
                    effects.append(s_eff)

    preset_select: Optional[str] = None
    playlist_select: Optional[str] = None
    scene_select: Optional[str] = None
    palette_select: Optional[str] = None
    speed_number: Optional[str] = None
    intensity_number: Optional[str] = None
    sync_send_switch: Optional[str] = None
    sync_receive_switch: Optional[str] = None
    ip_sensor: Optional[str] = None
    has_wled_sibling = (light_platform or "").lower() == "wled"

    for ent in sibling_entries:
        eid = getattr(ent, "entity_id", None)
        if not eid or getattr(ent, "disabled", False):
            continue
        if (getattr(ent, "platform", None) or "").lower() == "wled":
            has_wled_sibling = True
        dom = getattr(ent, "domain", None) or eid.split(".")[0]
        key_text = f"{eid} {getattr(ent, 'unique_id', '') or ''}".lower()

        if dom == "select":
            if "preset" in key_text and not preset_select:
                preset_select = eid
            elif "playlist" in key_text and not playlist_select:
                playlist_select = eid
            elif ("palette" in key_text or "color_palette" in key_text) and not palette_select:
                palette_select = eid
            elif ("scene" in key_text or "work_mode" in key_text) and not scene_select:
                scene_select = eid
        elif dom == "number":
            if "speed" in key_text and not speed_number:
                speed_number = eid
            elif "intensity" in key_text and not intensity_number:
                intensity_number = eid
        elif dom == "switch":
            if "sync_send" in key_text and not sync_send_switch:
                sync_send_switch = eid
            elif "sync_receive" in key_text and not sync_receive_switch:
                sync_receive_switch = eid
        elif dom == "sensor":
            if (eid.endswith("_ip") or "ip_address" in key_text or key_text.endswith("_ip")) and not ip_sensor:
                ip_sensor = eid

    def _read_options(select_id: Optional[str]) -> List[str]:
        if not select_id:
            return []
        sel_st = hass.states.get(select_id)
        opts = sel_st.attributes.get("options") if sel_st else None
        if not isinstance(opts, (list, tuple)):
            return []
        return [str(o).strip() for o in opts if o is not None and str(o).strip()]

    presets: List[str] = []
    for cand_sel in (preset_select, playlist_select, scene_select):
        for opt in _read_options(cand_sel):
            if opt not in presets:
                presets.append(opt)

    palettes = _read_options(palette_select)
    is_wled = bool(
        has_wled_sibling
        or palette_select
        or (preset_select and (speed_number or intensity_number))
    )

    return {
        "effects": effects,
        "preset_select": preset_select,
        "playlist_select": playlist_select,
        "scene_select": scene_select,
        "presets": presets,
        "palette_select": palette_select,
        "palettes": palettes,
        "speed_number": speed_number,
        "intensity_number": intensity_number,
        "sync_send_switch": sync_send_switch,
        "sync_receive_switch": sync_receive_switch,
        "ip_sensor": ip_sensor,
        "preset_selects": [preset_select] if preset_select else [],
        "playlist_selects": [playlist_select] if playlist_select else [],
        "scene_selects": [scene_select] if scene_select else [],
        "palette_selects": [palette_select] if palette_select else [],
        "speed_numbers": [speed_number] if speed_number else [],
        "intensity_numbers": [intensity_number] if intensity_number else [],
        "sync_send_switches": [sync_send_switch] if sync_send_switch else [],
        "sync_receive_switches": [sync_receive_switch] if sync_receive_switch else [],
        "ip_sensors": [ip_sensor] if ip_sensor else [],
        "is_wled": is_wled,
        "is_group": False,
        "members": [light_entity_id],
    }


def _merge_group_companions(
    light_entity_id: str,
    member_ids: List[str],
    member_infos: List[Dict[str, Any]],
) -> Dict[str, Any]:
    """Merge companion entity metadata across all member lights in a HA light group."""
    effects: List[str] = []
    presets: List[str] = []
    palettes: List[str] = []
    preset_selects: List[str] = []
    playlist_selects: List[str] = []
    scene_selects: List[str] = []
    palette_selects: List[str] = []
    speed_numbers: List[str] = []
    intensity_numbers: List[str] = []
    sync_send_switches: List[str] = []
    sync_receive_switches: List[str] = []
    ip_sensors: List[str] = []
    is_wled = False

    def _add_unique(target: List[str], items: List[str]) -> None:
        for item in items:
            if item and item not in target:
                target.append(item)

    for info in member_infos:
        if info.get("is_wled"):
            is_wled = True
        _add_unique(effects, info.get("effects") or [])
        _add_unique(presets, info.get("presets") or [])
        _add_unique(palettes, info.get("palettes") or [])
        _add_unique(preset_selects, info.get("preset_selects") or [])
        _add_unique(playlist_selects, info.get("playlist_selects") or [])
        _add_unique(scene_selects, info.get("scene_selects") or [])
        _add_unique(palette_selects, info.get("palette_selects") or [])
        _add_unique(speed_numbers, info.get("speed_numbers") or [])
        _add_unique(intensity_numbers, info.get("intensity_numbers") or [])
        _add_unique(sync_send_switches, info.get("sync_send_switches") or [])
        _add_unique(sync_receive_switches, info.get("sync_receive_switches") or [])
        _add_unique(ip_sensors, info.get("ip_sensors") or [])

    return {
        "effects": effects,
        "preset_select": preset_selects[0] if preset_selects else None,
        "playlist_select": playlist_selects[0] if playlist_selects else None,
        "scene_select": scene_selects[0] if scene_selects else None,
        "presets": presets,
        "palette_select": palette_selects[0] if palette_selects else None,
        "palettes": palettes,
        "speed_number": speed_numbers[0] if speed_numbers else None,
        "intensity_number": intensity_numbers[0] if intensity_numbers else None,
        "sync_send_switch": sync_send_switches[0] if sync_send_switches else None,
        "sync_receive_switch": sync_receive_switches[0] if sync_receive_switches else None,
        "ip_sensor": ip_sensors[0] if ip_sensors else None,
        "preset_selects": preset_selects,
        "playlist_selects": playlist_selects,
        "scene_selects": scene_selects,
        "palette_selects": palette_selects,
        "speed_numbers": speed_numbers,
        "intensity_numbers": intensity_numbers,
        "sync_send_switches": sync_send_switches,
        "sync_receive_switches": sync_receive_switches,
        "ip_sensors": ip_sensors,
        "is_wled": is_wled,
        "is_group": len(member_ids) > 1,
        "members": list(member_ids),
    }


def _discover_single_light_companions(
    hass: HomeAssistant,
    light_entity_id: str,
    by_device: Optional[Dict[str, List[Any]]] = None,
    light_to_device: Optional[Dict[str, str]] = None,
    light_to_platform: Optional[Dict[str, str]] = None,
) -> Dict[str, Any]:
    """Discover companions for a single non-group light entity."""
    sibling_entries: List[Any] = []
    platform: Optional[str] = light_to_platform.get(light_entity_id) if light_to_platform else None
    if by_device is not None and light_to_device is not None:
        dev_id = light_to_device.get(light_entity_id)
        sibling_entries = by_device.get(dev_id, []) if dev_id else []
    else:
        try:
            reg = er.async_get(hass)
            if reg and getattr(reg, "entities", None):
                ent_entry = reg.async_get(light_entity_id) if hasattr(reg, "async_get") else None
                if not ent_entry:
                    ent_entry = reg.entities.get(light_entity_id)
                platform = getattr(ent_entry, "platform", None) if ent_entry else None
                dev_id = getattr(ent_entry, "device_id", None) if ent_entry else None
                if dev_id:
                    sibling_entries = [
                        e for e in reg.entities.values() if getattr(e, "device_id", None) == dev_id
                    ]
        except Exception:
            sibling_entries = []

    return _extract_companions_from_siblings(hass, light_entity_id, sibling_entries, platform)


def discover_light_companions(hass: HomeAssistant, light_entity_id: str) -> Dict[str, Any]:
    """Discover firmware effects and sibling WLED/Tuya companion entities (including across light groups)."""
    members = get_light_members(hass, light_entity_id)
    if len(members) > 1:
        member_infos = [_discover_single_light_companions(hass, m) for m in members]
        return _merge_group_companions(light_entity_id, members, member_infos)
    return _discover_single_light_companions(hass, light_entity_id)


def _resolve_wled_companion_selects(
    companions: Dict[str, Any], explicit_entity: str, kind: str
) -> List[str]:
    """Resolve palette or preset select entities, fanning out legacy single-member group values."""
    clean_explicit = str(explicit_entity or "").strip()
    is_group = bool(companions.get("is_group"))

    if kind == "palette":
        discovered = list(companions.get("palette_selects") or [])
        if not clean_explicit:
            return discovered
        if is_group and clean_explicit in discovered:
            return discovered
        return [clean_explicit]

    if kind == "preset":
        preset_list = list(companions.get("preset_selects") or [])
        playlist_list = list(companions.get("playlist_selects") or [])
        scene_list = list(companions.get("scene_selects") or [])
        if not clean_explicit:
            return preset_list or playlist_list or scene_list
        if is_group:
            if clean_explicit in preset_list:
                return preset_list
            if clean_explicit in playlist_list:
                return playlist_list
            if clean_explicit in scene_list:
                return scene_list
        return [clean_explicit]

    return [clean_explicit] if clean_explicit else []


def build_light_capabilities_map(hass: HomeAssistant) -> Dict[str, Dict[str, Any]]:
    """Build capability & companion entity map across all light entities (and light groups) in Home Assistant."""
    by_device: Dict[str, List[Any]] = {}
    light_to_device: Dict[str, str] = {}
    light_to_platform: Dict[str, str] = {}
    try:
        reg = er.async_get(hass)
        if reg and getattr(reg, "entities", None):
            for ent in reg.entities.values():
                if getattr(ent, "disabled", False):
                    continue
                if getattr(ent, "domain", None) == "light":
                    if getattr(ent, "platform", None):
                        light_to_platform[ent.entity_id] = str(ent.platform)
                dev_id = getattr(ent, "device_id", None)
                if not dev_id:
                    continue
                by_device.setdefault(dev_id, []).append(ent)
                if getattr(ent, "domain", None) == "light":
                    light_to_device[ent.entity_id] = dev_id
    except Exception:
        pass

    all_light_ids: Set[str] = set(light_to_device.keys())
    try:
        for st in hass.states.async_all("light"):
            if st and getattr(st, "entity_id", None):
                all_light_ids.add(st.entity_id)
    except Exception:
        pass

    single_cache: Dict[str, Dict[str, Any]] = {}

    def _get_single(lid: str) -> Dict[str, Any]:
        if lid not in single_cache:
            single_cache[lid] = _discover_single_light_companions(
                hass, lid, by_device, light_to_device, light_to_platform
            )
        return single_cache[lid]

    capabilities: Dict[str, Dict[str, Any]] = {}
    for lid in sorted(all_light_ids):
        members = get_light_members(hass, lid)
        if len(members) > 1:
            info = _merge_group_companions(lid, members, [_get_single(m) for m in members])
        else:
            info = _get_single(lid)
        if (
            info["effects"]
            or info["preset_select"]
            or info["playlist_select"]
            or info["scene_select"]
            or info["palette_select"]
            or info["is_wled"]
        ):
            capabilities[lid] = info
    return capabilities


class HolidayStore:
    """Manages asynchronous persistence for Holiday Lighting configurations and catalog."""

    def __init__(self, hass: HomeAssistant) -> None:
        """Initialize holiday store."""
        self.hass = hass
        self._store = Store(hass, HOLIDAY_STORAGE_VERSION, HOLIDAY_STORAGE_KEY)
        self._data: Dict[str, Any] = {
            "options": {
                CONF_HOLIDAY_LIGHTING_ENABLED: DEFAULT_HOLIDAY_LIGHTING_ENABLED,
                CONF_HOLIDAY_DECORATIONS_ENABLED: DEFAULT_HOLIDAY_DECORATIONS_ENABLED,
                CONF_HOLIDAY_GLOBAL_LIGHTS: copy.deepcopy(DEFAULT_HOLIDAY_GLOBAL_LIGHTS),
                CONF_HOLIDAY_GLOBAL_DECORATIONS: copy.deepcopy(DEFAULT_HOLIDAY_GLOBAL_DECORATIONS),
                CONF_HOLIDAY_GLOBAL_LABEL: DEFAULT_HOLIDAY_GLOBAL_LABEL,
                CONF_HOLIDAY_SUNSET_OFFSET_MIN: DEFAULT_HOLIDAY_SUNSET_OFFSET_MIN,
                CONF_HOLIDAY_SUNRISE_OFFSET_MIN: DEFAULT_HOLIDAY_SUNRISE_OFFSET_MIN,
                CONF_HOLIDAY_HOME_STATE_ENTITY: DEFAULT_HOLIDAY_HOME_STATE_ENTITY,
                CONF_HOLIDAY_OFF_TRIGGER: DEFAULT_HOLIDAY_OFF_TRIGGER,
                CONF_HOLIDAY_OFF_TIME: DEFAULT_HOLIDAY_OFF_TIME,
                CONF_HOLIDAY_RESPECT_PRESENCE_SIMULATION: DEFAULT_HOLIDAY_RESPECT_PRESENCE_SIMULATION,
                CONF_WLED_AUTO_HEAL_ENABLED: DEFAULT_WLED_AUTO_HEAL_ENABLED,
                # Dusk-to-Dawn Exterior Settings
                CONF_EXTERIOR_DUSK_TO_DAWN_ENABLED: DEFAULT_EXTERIOR_DUSK_TO_DAWN_ENABLED,
                CONF_EXTERIOR_LIGHTS: copy.deepcopy(DEFAULT_EXTERIOR_LIGHTS),
                CONF_EXTERIOR_ON_TRIGGER: DEFAULT_EXTERIOR_ON_TRIGGER,
                CONF_EXTERIOR_SUNSET_OFFSET_MIN: DEFAULT_EXTERIOR_SUNSET_OFFSET_MIN,
                CONF_EXTERIOR_ON_TIME: DEFAULT_EXTERIOR_ON_TIME,
                CONF_EXTERIOR_OFF_TRIGGER: DEFAULT_EXTERIOR_OFF_TRIGGER,
                CONF_EXTERIOR_SUNRISE_OFFSET_MIN: DEFAULT_EXTERIOR_SUNRISE_OFFSET_MIN,
                CONF_EXTERIOR_OFF_TIME: DEFAULT_EXTERIOR_OFF_TIME,
                CONF_EXTERIOR_BASELINE_KELVIN: DEFAULT_EXTERIOR_BASELINE_KELVIN,
                CONF_EXTERIOR_BASELINE_BRIGHTNESS_PCT: DEFAULT_EXTERIOR_BASELINE_BRIGHTNESS_PCT,
                CONF_EXTERIOR_BASELINE_OVERRIDES: copy.deepcopy(DEFAULT_EXTERIOR_BASELINE_OVERRIDES),
                CONF_HOLIDAY_LATE_NIGHT_BEHAVIOR: DEFAULT_HOLIDAY_LATE_NIGHT_BEHAVIOR,
                # Decoration Plugs Schedule
                CONF_DECORATIONS_ON_TRIGGER: DEFAULT_DECORATIONS_ON_TRIGGER,
                CONF_DECORATIONS_SUNSET_OFFSET_MIN: DEFAULT_DECORATIONS_SUNSET_OFFSET_MIN,
                CONF_DECORATIONS_ON_TIME: DEFAULT_DECORATIONS_ON_TIME,
                CONF_DECORATIONS_OFF_TRIGGER: DEFAULT_DECORATIONS_OFF_TRIGGER,
                CONF_DECORATIONS_OFF_TIME: DEFAULT_DECORATIONS_OFF_TIME,
            },
            "holidays": copy.deepcopy(DEFAULT_HOLIDAYS),
        }
        self._update_listeners: List[Callable[[], None]] = []

    @property
    def options(self) -> Dict[str, Any]:
        """Return global options dictionary."""
        return self._data.get("options", {})

    @property
    def holidays(self) -> Dict[str, Any]:
        """Return all holiday definitions."""
        return self._data.get("holidays", {})

    def register_update_listener(self, listener: Callable[[], None]) -> Callable[[], None]:
        """Register a callback for storage changes and return an unsubscribe callable."""
        if listener not in self._update_listeners:
            self._update_listeners.append(listener)

        def _unsub() -> None:
            if listener in self._update_listeners:
                self._update_listeners.remove(listener)

        return _unsub

    def _notify_listeners(self) -> None:
        """Notify registered listeners."""
        for listener in list(self._update_listeners):
            try:
                listener()
            except Exception as err:
                _LOGGER.error("PassableSmartLighting: Error notifying holiday store listener: %s", err)

    async def async_load(self) -> None:
        """Load stored holiday catalog and settings."""
        stored = await self._store.async_load()
        if stored and isinstance(stored, dict):
            # Merge with defaults to ensure any new keys exist
            saved_options = stored.get("options", {})
            for k, v in self._data["options"].items():
                if k not in saved_options:
                    saved_options[k] = v
            if not isinstance(saved_options.get(CONF_EXTERIOR_BASELINE_OVERRIDES), dict):
                saved_options[CONF_EXTERIOR_BASELINE_OVERRIDES] = {}
            self._data["options"] = saved_options

            saved_holidays = stored.get("holidays", {})
            if not saved_holidays:
                self._data["holidays"] = copy.deepcopy(DEFAULT_HOLIDAYS)
            else:
                for h_obj in saved_holidays.values():
                    if isinstance(h_obj, dict) and not isinstance(h_obj.get("light_overrides"), dict):
                        h_obj["light_overrides"] = {}
                self._data["holidays"] = saved_holidays

            _LOGGER.info(
                "PassableSmartLighting: Loaded %d holiday definitions from storage.",
                len(self._data["holidays"]),
            )
        else:
            _LOGGER.info("PassableSmartLighting: Initialized default holiday catalog.")
            await self.async_save()

        self._notify_listeners()

    async def async_save(self) -> None:
        """Persist current holiday settings to storage."""
        await self._store.async_save(self._data)
        self._notify_listeners()

    def update_options(self, new_options: Dict[str, Any]) -> None:
        """Update global options."""
        self._data["options"].update(new_options)

    def set_holiday(self, holiday_id: str, holiday_data: Dict[str, Any]) -> None:
        """Add or update a holiday definition."""
        self._data["holidays"][holiday_id] = holiday_data

    def delete_holiday(self, holiday_id: str) -> None:
        """Remove a holiday definition."""
        self._data["holidays"].pop(holiday_id, None)

    def reset_defaults(self) -> None:
        """Reset holiday catalog to factory defaults."""
        self._data["holidays"] = copy.deepcopy(DEFAULT_HOLIDAYS)


class HolidayLightingCoordinator:
    """Central coordinator for dynamic, multi-light holiday lighting and effects."""

    def __init__(self, hass: HomeAssistant, engine: "PassableLightingEngine", store: HolidayStore) -> None:
        """Initialize the holiday coordinator."""
        self.hass = hass
        self.engine = engine
        self.store = store

        self._is_active: bool = False
        self._is_exterior_active: bool = False
        self._is_baseline_active: bool = False
        self._is_holiday_active: bool = False
        self._active_holiday: Optional[Dict[str, Any]] = None
        self._preview_holiday: Optional[Dict[str, Any]] = None
        self._active_lights: Set[str] = set()
        self._active_decorations: Set[str] = set()
        self._unsub_listeners: List[CALLBACK_TYPE] = []
        self._midnight_unsub: Optional[CALLBACK_TYPE] = None
        self._solar_unsub: Optional[CALLBACK_TYPE] = None
        self._preview_unsub: Optional[CALLBACK_TYPE] = None

        self._master_switch_entity: Any = None
        self._decorations_switch_entity: Any = None
        self._exterior_switch_entity: Any = None
        self._sensor_entity: Any = None

        # WLED Auto-Heal state
        self._wled_expected_targets: Dict[str, Dict[str, Any]] = {}
        self._wled_manually_overridden: Set[str] = set()
        self._wled_was_unavailable: Set[str] = set()
        self._wled_watch_unsubs: List[CALLBACK_TYPE] = []
        self._wled_heal_timers: Dict[str, CALLBACK_TYPE] = {}
        self._wled_heal_poll_unsub: Optional[CALLBACK_TYPE] = None
        self._wled_heal_history: Dict[str, List[float]] = {}
        self._wled_auto_heal_count: int = 0
        self._wled_last_healed: Optional[Dict[str, Any]] = None

    @property
    def home_state_entity(self) -> str:
        """Return configured home state entity ID."""
        return str(self.store.options.get(CONF_HOLIDAY_HOME_STATE_ENTITY, DEFAULT_HOLIDAY_HOME_STATE_ENTITY))

    @property
    def enabled(self) -> bool:
        """Return True if holiday lighting master feature is enabled."""
        return bool(self.store.options.get(CONF_HOLIDAY_LIGHTING_ENABLED, DEFAULT_HOLIDAY_LIGHTING_ENABLED))

    async def async_set_enabled(self, enabled: bool) -> None:
        """Enable or disable master holiday lighting feature."""
        if self.enabled == enabled:
            return
        self.store.update_options({CONF_HOLIDAY_LIGHTING_ENABLED: enabled})
        await self.store.async_save()
        _LOGGER.info("PassableSmartLighting: Holiday lighting enabled changed to %s", enabled)
        await self._async_evaluate_schedule_trigger()
        self._update_entities()

    @property
    def exterior_enabled(self) -> bool:
        """Return True if exterior dusk-to-dawn lighting feature is enabled."""
        return bool(self.store.options.get(CONF_EXTERIOR_DUSK_TO_DAWN_ENABLED, DEFAULT_EXTERIOR_DUSK_TO_DAWN_ENABLED))

    async def async_set_exterior_enabled(self, enabled: bool) -> None:
        """Enable or disable exterior dusk-to-dawn lighting."""
        if self.exterior_enabled == enabled:
            return
        self.store.update_options({CONF_EXTERIOR_DUSK_TO_DAWN_ENABLED: enabled})
        await self.store.async_save()
        _LOGGER.info("PassableSmartLighting: Exterior dusk-to-dawn enabled changed to %s", enabled)
        await self._async_evaluate_schedule_trigger()
        self._update_entities()

    @property
    def decorations_enabled(self) -> bool:
        """Return True if holiday decoration plugs feature is enabled."""
        return bool(self.store.options.get(CONF_HOLIDAY_DECORATIONS_ENABLED, DEFAULT_HOLIDAY_DECORATIONS_ENABLED))

    @property
    def wled_auto_heal_enabled(self) -> bool:
        """Return True if WLED auto-heal is enabled."""
        return bool(self.store.options.get(CONF_WLED_AUTO_HEAL_ENABLED, DEFAULT_WLED_AUTO_HEAL_ENABLED))

    @property
    def wled_auto_heal_count(self) -> int:
        """Return total number of WLED auto-heals performed since startup."""
        return self._wled_auto_heal_count

    @property
    def wled_last_healed(self) -> Optional[Dict[str, Any]]:
        """Return metadata about the most recent WLED auto-heal event."""
        return dict(self._wled_last_healed) if self._wled_last_healed else None

    async def async_set_decorations_enabled(self, enabled: bool) -> None:
        """Enable or disable holiday decorations plugs."""
        if self.decorations_enabled == enabled:
            return
        self.store.update_options({CONF_HOLIDAY_DECORATIONS_ENABLED: enabled})
        await self.store.async_save()
        _LOGGER.info("PassableSmartLighting: Holiday decorations enabled changed to %s", enabled)
        await self._async_evaluate_schedule_trigger()
        self._update_entities()

    @property
    def is_active(self) -> bool:
        """Return True if holiday or exterior lighting is currently active."""
        return self._is_active

    @property
    def is_exterior_active(self) -> bool:
        """Return True if dusk-to-dawn exterior lighting is currently on."""
        return self._is_exterior_active

    @property
    def is_baseline_active(self) -> bool:
        """Return True if non-holiday baseline warm-white lighting is active."""
        return self._is_baseline_active

    @property
    def is_holiday_active_now(self) -> bool:
        """Return True if a holiday dynamic scene/effect is currently active."""
        return self._is_holiday_active

    @property
    def active_holiday(self) -> Optional[Dict[str, Any]]:
        """Return current active or preview holiday definition."""
        return self._preview_holiday or self._active_holiday

    @property
    def active_lights(self) -> List[str]:
        """Return list of light entities currently controlled by holiday or exterior lighting."""
        return sorted(list(self._active_lights))

    @property
    def active_decorations(self) -> List[str]:
        """Return list of decoration entities currently controlled by holiday lighting."""
        return sorted(list(self._active_decorations))

    def is_light_active(self, entity_id: Optional[str]) -> bool:
        """Check if an entity is currently actively controlled by holiday or exterior lighting."""
        if not entity_id or not self._is_active:
            return False
        return entity_id in self._active_lights

    def register_entities(
        self,
        master_switch: Any = None,
        decor_switch: Any = None,
        sensor: Any = None,
        exterior_switch: Any = None,
    ) -> None:
        """Link entity objects for live state updates."""
        if master_switch:
            self._master_switch_entity = master_switch
        if decor_switch:
            self._decorations_switch_entity = decor_switch
        if sensor:
            self._sensor_entity = sensor
        if exterior_switch:
            self._exterior_switch_entity = exterior_switch

    def _update_entities(self) -> None:
        """Notify registered entities to refresh HA state."""
        if self._master_switch_entity:
            self._master_switch_entity.async_write_ha_state()
        if self._decorations_switch_entity:
            self._decorations_switch_entity.async_write_ha_state()
        if self._exterior_switch_entity:
            self._exterior_switch_entity.async_write_ha_state()
        if self._sensor_entity:
            self._sensor_entity.async_write_ha_state()
        if self.engine:
            self.engine.notify_summary_listeners()

    def evaluate_active_holiday(self, target_dt: Optional[datetime] = None) -> Optional[Dict[str, Any]]:
        """Determine which holiday is active based on calendar date."""
        now = target_dt or dt_util.now()
        now_m = now.month
        now_d = now.day

        holidays = self.store.holidays
        matching_holidays: List[Dict[str, Any]] = []

        for h in holidays.values():
            if not h.get("enabled", True):
                continue
            start_str = h.get("start_date", "")
            end_str = h.get("end_date", "")
            if not start_str or not end_str:
                continue
            sm, sd = parse_date_str(start_str)
            em, ed = parse_date_str(end_str)
            if is_date_in_range(now_m, now_d, sm, sd, em, ed):
                matching_holidays.append(h)

        if not matching_holidays:
            return None

        # If multiple match, pick the one with the narrower active window (most specific)
        def _duration_days(h: Dict[str, Any]) -> int:
            sm, sd = parse_date_str(h["start_date"])
            em, ed = parse_date_str(h["end_date"])
            if (sm, sd) <= (em, ed):
                return (em - sm) * 31 + (ed - sd)
            return (12 - sm + em) * 31 + (ed - sd)

        matching_holidays.sort(key=_duration_days)
        return matching_holidays[0]

    async def async_start(self) -> None:
        """Start holiday coordinator listeners and evaluate initial state."""
        self.stop()
        self._active_holiday = self.evaluate_active_holiday()
        _LOGGER.info(
            "PassableSmartLighting: Holiday coordinator started. Active Holiday: %s",
            self._active_holiday["name"] if self._active_holiday else "None",
        )

        # 1. Listen to sun elevation changes
        @callback
        def _handle_sun_change(event: Event) -> None:
            self.hass.async_create_task(self._async_evaluate_schedule_trigger())

        self._unsub_listeners.append(
            async_track_state_change_event(self.hass, ["sun.sun"], _handle_sun_change)
        )

        # 2. Listen to home state changes (Sleep, Morning, Night, Pre-Sleep)
        home_state_entity = self.store.options.get(CONF_HOLIDAY_HOME_STATE_ENTITY, DEFAULT_HOLIDAY_HOME_STATE_ENTITY)
        if home_state_entity:
            @callback
            def _handle_home_state_change(event: Event) -> None:
                self.hass.async_create_task(self._async_evaluate_schedule_trigger())

            self._unsub_listeners.append(
                async_track_state_change_event(self.hass, [home_state_entity], _handle_home_state_change)
            )

        # 3. Schedule midnight date check
        self._schedule_midnight_check()

        # Initial schedule check
        await self._async_evaluate_schedule_trigger()

    def _schedule_midnight_check(self) -> None:
        """Schedule check shortly past midnight to advance holidays."""
        now = dt_util.now()
        next_midnight = (now + timedelta(days=1)).replace(hour=0, minute=1, second=0, microsecond=0)
        delay = (next_midnight - now).total_seconds()

        @callback
        def _midnight_fired(_now: Any) -> None:
            self._active_holiday = self.evaluate_active_holiday()
            self._update_entities()
            self.hass.async_create_task(self._async_evaluate_schedule_trigger())
            self._schedule_midnight_check()

        self._midnight_unsub = async_call_later(self.hass, max(5.0, delay), _midnight_fired)

    def resolve_exterior_lights(self) -> List[str]:
        """Resolve participating exterior dusk-to-dawn lights."""
        lights = self.store.options.get(CONF_EXTERIOR_LIGHTS, DEFAULT_EXTERIOR_LIGHTS)
        if isinstance(lights, str):
            lights = [lights]
        resolved: Set[str] = set()
        for item in lights or []:
            if item and isinstance(item, str):
                resolved.add(item.strip())
        return sorted(list(resolved))

    def resolve_participating_lights(self, holiday: Optional[Dict[str, Any]] = None) -> List[str]:
        """Resolve all participating lights for a given holiday, expanding groups if members are overridden."""
        lights = (holiday.get("participating_lights") if holiday else None) or self.store.options.get(
            CONF_HOLIDAY_GLOBAL_LIGHTS, DEFAULT_HOLIDAY_GLOBAL_LIGHTS
        )
        if isinstance(lights, str):
            lights = [lights]

        resolved: Set[str] = set()
        for item in lights or []:
            if item and isinstance(item, str):
                resolved.add(item.strip())

        # Also resolve any light tagged with global label
        target_label = self.store.options.get(CONF_HOLIDAY_GLOBAL_LABEL, DEFAULT_HOLIDAY_GLOBAL_LABEL)
        if target_label:
            reg = er.async_get(self.hass)
            if reg and getattr(reg, "entities", None):
                for entry in reg.entities.values():
                    if entry.domain == "light" and not entry.disabled and target_label in entry.labels:
                        resolved.add(entry.entity_id)

        # Fallback to exterior lights if no custom lights were set
        if not resolved:
            for ext in self.resolve_exterior_lights():
                resolved.add(ext)

        overrides = holiday.get("light_overrides") if isinstance(holiday, dict) else None
        active_override_keys: Set[str] = set()
        if isinstance(overrides, dict):
            for ov_id, ov_cfg in overrides.items():
                if (
                    isinstance(ov_id, str)
                    and ov_id.strip()
                    and isinstance(ov_cfg, dict)
                    and ov_cfg.get("light_mode", LIGHT_MODE_DEFAULT) != LIGHT_MODE_DEFAULT
                ):
                    clean_id = ov_id.strip()
                    active_override_keys.add(clean_id)
                    resolved.add(clean_id)

        # Disaggregate any light group whose leaf member has an independent per-light override
        if active_override_keys:
            expanded_resolved: Set[str] = set()
            for lid in resolved:
                members = get_light_members(self.hass, lid)
                if len(members) > 1 and any(m in active_override_keys for m in members):
                    expanded_resolved.update(members)
                else:
                    expanded_resolved.add(lid)
            resolved = expanded_resolved

        return sorted(list(resolved))

    def resolve_participating_decorations(self, holiday: Optional[Dict[str, Any]] = None) -> List[str]:
        """Resolve all participating decoration switches/plugs."""
        decorations = (holiday.get("participating_decorations") if holiday else None) or self.store.options.get(
            CONF_HOLIDAY_GLOBAL_DECORATIONS, DEFAULT_HOLIDAY_GLOBAL_DECORATIONS
        )
        if isinstance(decorations, str):
            decorations = [decorations]

        resolved: Set[str] = set()
        for item in decorations or []:
            if item and isinstance(item, str):
                resolved.add(item.strip())

        target_label = self.store.options.get(CONF_HOLIDAY_GLOBAL_LABEL, DEFAULT_HOLIDAY_GLOBAL_LABEL)
        if target_label:
            reg = er.async_get(self.hass)
            for entry in reg.entities.values():
                if entry.domain == "switch" and not entry.disabled and target_label in entry.labels:
                    resolved.add(entry.entity_id)

        return sorted(list(resolved))

    def _is_solar_interval_active(
        self,
        now_dt: datetime,
        sunset_offset_min: int,
        sunrise_offset_min: int = 0,
    ) -> bool:
        """Evaluate if now_dt is within the dusk-to-dawn interval defined by sun and offsets."""
        sun_state = self.hass.states.get("sun.sun")
        if not sun_state:
            return False

        next_setting_str = sun_state.attributes.get("next_setting")
        next_rising_str = sun_state.attributes.get("next_rising")
        next_setting = dt_util.parse_datetime(next_setting_str) if next_setting_str else None
        next_rising = dt_util.parse_datetime(next_rising_str) if next_rising_str else None

        if not next_setting or not next_rising:
            return sun_state.state == "below_horizon"

        # next_setting is always the upcoming sunset; previous sunset was ~1 day ago
        upcoming_sunset = next_setting
        recent_sunset = next_setting - timedelta(days=1)

        # next_rising is always the upcoming sunrise; previous sunrise was ~1 day ago
        upcoming_sunrise = next_rising
        recent_sunrise = next_rising - timedelta(days=1)

        # Determine the sunrise that bounds the night starting at recent_sunset:
        # If next_setting < next_rising, today's sunrise has already occurred (daytime).
        # Therefore, the sunrise ending last night was recent_sunrise (this morning).
        # If next_rising < next_setting, we are in the night before upcoming_sunrise.
        if next_setting < next_rising:
            night_cutoff = recent_sunrise + timedelta(minutes=sunrise_offset_min)
        else:
            night_cutoff = upcoming_sunrise + timedelta(minutes=sunrise_offset_min)

        # Check Window A: The night that began with recent_sunset
        night_start = recent_sunset + timedelta(minutes=sunset_offset_min)
        if night_start <= now_dt < night_cutoff:
            return True

        # Check Window B: The upcoming night beginning with upcoming_sunset
        upcoming_dusk_start = upcoming_sunset + timedelta(minutes=sunset_offset_min)
        if now_dt >= upcoming_dusk_start:
            return True

        return False

    def _parse_local_time(self, time_str: Any, fallback: dtime) -> dtime:
        """Parse an HH:MM[:SS] string into a local time object."""
        if not time_str or not isinstance(time_str, str):
            return fallback
        cleaned = time_str.strip().split()[-1]
        if "T" in cleaned:
            cleaned = cleaned.split("T")[-1]
        try:
            parts = [int(p) for p in cleaned.split(":")]
            hr = parts[0] if len(parts) >= 1 else fallback.hour
            mn = parts[1] if len(parts) >= 2 else fallback.minute
            sc = parts[2] if len(parts) >= 3 else 0
            return dtime(hr, mn, sc)
        except Exception:
            return fallback

    def _is_schedule_window_active(
        self,
        now_dt: datetime,
        on_trigger: str,
        sunset_offset_min: int,
        on_time_str: str,
        off_trigger: str,
        sunrise_offset_min: int,
        off_time_str: str,
        check_sleep: bool = False,
    ) -> bool:
        """Evaluate if now_dt falls within a schedule window across any solar/fixed-time/sleep combination."""
        if check_sleep and off_trigger == "sleep":
            home_state_entity = self.store.options.get(
                CONF_HOLIDAY_HOME_STATE_ENTITY, DEFAULT_HOLIDAY_HOME_STATE_ENTITY
            )
            if home_state_entity:
                st = self.hass.states.get(home_state_entity)
                if st and str(st.state).strip().lower() == "sleep":
                    return False

        sun_state = self.hass.states.get("sun.sun")
        next_setting_str = sun_state.attributes.get("next_setting") if sun_state else None
        next_rising_str = sun_state.attributes.get("next_rising") if sun_state else None
        next_setting = dt_util.parse_datetime(next_setting_str) if next_setting_str else None
        next_rising = dt_util.parse_datetime(next_rising_str) if next_rising_str else None

        candidate_starts: List[datetime] = []
        if on_trigger == "sunset":
            if not next_setting:
                return bool(sun_state and sun_state.state == "below_horizon")
            upcoming_sunset = next_setting + timedelta(minutes=sunset_offset_min)
            recent_sunset = upcoming_sunset - timedelta(days=1)
            candidate_starts = [recent_sunset, upcoming_sunset]
        else:
            t_on = self._parse_local_time(on_time_str, dtime(18, 0))
            today_on = now_dt.replace(
                hour=t_on.hour, minute=t_on.minute, second=t_on.second, microsecond=0
            )
            candidate_starts = [today_on - timedelta(days=1), today_on]

        for start_dt in candidate_starts:
            if start_dt > now_dt:
                continue

            if off_trigger in ("sunrise", "sleep"):
                eff_sunrise_offset = sunrise_offset_min if off_trigger == "sunrise" else 0
                if next_rising:
                    upcoming_rise = next_rising + timedelta(minutes=eff_sunrise_offset)
                    recent_rise = upcoming_rise - timedelta(days=1)
                    if recent_rise > start_dt:
                        end_dt = recent_rise
                    elif upcoming_rise > start_dt:
                        end_dt = upcoming_rise
                    else:
                        end_dt = upcoming_rise + timedelta(days=1)
                else:
                    end_dt = start_dt + timedelta(hours=12)
            else:
                t_off = self._parse_local_time(off_time_str, dtime(6, 0))
                end_dt = start_dt.replace(
                    hour=t_off.hour, minute=t_off.minute, second=t_off.second, microsecond=0
                )
                if end_dt <= start_dt:
                    end_dt += timedelta(days=1)

            if start_dt <= now_dt < end_dt:
                return True

        return False

    def _is_exterior_window_active(self, now: Optional[datetime] = None) -> bool:
        """Determine if the exterior dusk-to-dawn lighting window is currently active."""
        if not self.exterior_enabled:
            return False

        now_dt = now or dt_util.now()
        on_trigger = self.store.options.get(CONF_EXTERIOR_ON_TRIGGER, DEFAULT_EXTERIOR_ON_TRIGGER)
        off_trigger = self.store.options.get(CONF_EXTERIOR_OFF_TRIGGER, DEFAULT_EXTERIOR_OFF_TRIGGER)
        sunset_offset = int(self.store.options.get(CONF_EXTERIOR_SUNSET_OFFSET_MIN, DEFAULT_EXTERIOR_SUNSET_OFFSET_MIN))
        sunrise_offset = int(self.store.options.get(CONF_EXTERIOR_SUNRISE_OFFSET_MIN, DEFAULT_EXTERIOR_SUNRISE_OFFSET_MIN))
        on_time_str = str(self.store.options.get(CONF_EXTERIOR_ON_TIME, DEFAULT_EXTERIOR_ON_TIME))
        off_time_str = str(self.store.options.get(CONF_EXTERIOR_OFF_TIME, DEFAULT_EXTERIOR_OFF_TIME))

        return self._is_schedule_window_active(
            now_dt,
            on_trigger,
            sunset_offset,
            on_time_str,
            off_trigger,
            sunrise_offset,
            off_time_str,
            check_sleep=False,
        )

    def _is_decorations_window_active(self, now: Optional[datetime] = None) -> bool:
        """Determine if the holiday outdoor decorations window is currently active."""
        if not self.decorations_enabled:
            return False
        if not self.enabled:
            return False
        if not self.active_holiday:
            return False

        now_dt = now or dt_util.now()
        on_trigger = self.store.options.get(CONF_DECORATIONS_ON_TRIGGER, DEFAULT_DECORATIONS_ON_TRIGGER)
        off_trigger = self.store.options.get(CONF_DECORATIONS_OFF_TRIGGER, DEFAULT_DECORATIONS_OFF_TRIGGER)
        sunset_offset = int(self.store.options.get(CONF_DECORATIONS_SUNSET_OFFSET_MIN, DEFAULT_DECORATIONS_SUNSET_OFFSET_MIN))
        on_time_str = str(self.store.options.get(CONF_DECORATIONS_ON_TIME, DEFAULT_DECORATIONS_ON_TIME))
        off_time_str = str(self.store.options.get(CONF_DECORATIONS_OFF_TIME, DEFAULT_DECORATIONS_OFF_TIME))

        return self._is_schedule_window_active(
            now_dt,
            on_trigger,
            sunset_offset,
            on_time_str,
            off_trigger,
            0,
            off_time_str,
            check_sleep=True,
        )

    def _schedule_next_solar_events(self) -> None:
        """Schedule timer for next upcoming solar or fixed-time transition point."""
        if self._solar_unsub:
            try:
                self._solar_unsub()
            except Exception:
                pass
            self._solar_unsub = None

        now = dt_util.now()
        candidate_times: List[datetime] = []

        # Include fixed-time triggers (today and tomorrow) so fixed-time schedules fire on time
        for time_key, default_t in (
            (CONF_EXTERIOR_ON_TIME, DEFAULT_EXTERIOR_ON_TIME),
            (CONF_EXTERIOR_OFF_TIME, DEFAULT_EXTERIOR_OFF_TIME),
            (CONF_DECORATIONS_ON_TIME, DEFAULT_DECORATIONS_ON_TIME),
            (CONF_DECORATIONS_OFF_TIME, DEFAULT_DECORATIONS_OFF_TIME),
            (CONF_HOLIDAY_OFF_TIME, DEFAULT_HOLIDAY_OFF_TIME),
        ):
            t_str = self.store.options.get(time_key, default_t)
            if t_str and isinstance(t_str, str):
                try:
                    parts = [int(p) for p in t_str.strip().split(":")]
                    hr = parts[0] if len(parts) >= 1 else 0
                    mn = parts[1] if len(parts) >= 2 else 0
                    sc = parts[2] if len(parts) >= 3 else 0
                    today_dt = now.replace(hour=hr, minute=mn, second=sc, microsecond=0)
                    candidate_times.append(today_dt)
                    candidate_times.append(today_dt + timedelta(days=1))
                except Exception:
                    pass

        sun_state = self.hass.states.get("sun.sun")
        if sun_state:
            next_setting_str = sun_state.attributes.get("next_setting")
            next_rising_str = sun_state.attributes.get("next_rising")
            next_setting = dt_util.parse_datetime(next_setting_str) if next_setting_str else None
            next_rising = dt_util.parse_datetime(next_rising_str) if next_rising_str else None

            ext_sunset_offset = int(
                self.store.options.get(CONF_EXTERIOR_SUNSET_OFFSET_MIN, DEFAULT_EXTERIOR_SUNSET_OFFSET_MIN)
            )
            ext_sunrise_offset = int(
                self.store.options.get(CONF_EXTERIOR_SUNRISE_OFFSET_MIN, DEFAULT_EXTERIOR_SUNRISE_OFFSET_MIN)
            )
            dec_sunset_offset = int(
                self.store.options.get(CONF_DECORATIONS_SUNSET_OFFSET_MIN, DEFAULT_DECORATIONS_SUNSET_OFFSET_MIN)
            )

            if next_setting:
                candidate_times.append(next_setting + timedelta(minutes=ext_sunset_offset))
                candidate_times.append(next_setting + timedelta(minutes=dec_sunset_offset))
                candidate_times.append(next_setting)
            if next_rising:
                candidate_times.append(next_rising + timedelta(minutes=ext_sunrise_offset))
                candidate_times.append(next_rising)

            # Also consider today's recent solar events if their offsets extend into the future
            recent_setting = next_setting - timedelta(days=1) if next_setting else None
            recent_rising = next_rising - timedelta(days=1) if next_rising else None
            if recent_setting:
                candidate_times.append(recent_setting + timedelta(minutes=ext_sunset_offset))
                candidate_times.append(recent_setting + timedelta(minutes=dec_sunset_offset))
            if recent_rising:
                candidate_times.append(recent_rising + timedelta(minutes=ext_sunrise_offset))

        future_times = [t for t in candidate_times if t > now]
        if not future_times:
            return

        next_event = min(future_times)
        delay = (next_event - now).total_seconds()
        _LOGGER.debug(
            "PassableSmartLighting: Next exterior/decorations schedule event in %.1fs (at %s)",
            delay,
            next_event.isoformat(),
        )

        @callback
        def _solar_fired(_now: Any) -> None:
            self.hass.async_create_task(self._async_evaluate_schedule_trigger())

        self._solar_unsub = async_call_later(self.hass, max(2.0, delay), _solar_fired)

    def _inject_solid_reset_if_needed(self, light_id: str, svc_data: Dict[str, Any]) -> None:
        """Reset animated WLED/bulb effects back to Solid/None when applying static white or RGB."""
        candidates = [light_id] + [m for m in get_light_members(self.hass, light_id) if m != light_id]
        needs_reset = False
        eff_lists: List[Any] = []
        for cid in candidates:
            st = self.hass.states.get(cid)
            if not st:
                continue
            curr_eff = str(st.attributes.get("effect") or "").strip()
            if curr_eff and curr_eff.lower() not in ("none", "off", "solid"):
                needs_reset = True
            elist = st.attributes.get("effect_list")
            if isinstance(elist, (list, tuple)):
                eff_lists.append(elist)
        if not needs_reset:
            return
        for eff_list in eff_lists:
            for item in eff_list:
                if isinstance(item, str) and item.strip().lower() == "solid":
                    svc_data["effect"] = item.strip()
                    return
        for eff_list in eff_lists:
            for item in eff_list:
                if isinstance(item, str) and item.strip().lower() in ("none", "off"):
                    svc_data["effect"] = item.strip()
                    return

    async def _async_reset_wled_palette_if_needed(self, light_id: str, ctx: Context) -> None:
        """Reset WLED color palette(s) back to Default when switching to static white or RGB."""
        companions = discover_light_companions(self.hass, light_id)
        for pal_ent in companions.get("palette_selects") or []:
            st = self.hass.states.get(pal_ent)
            if not st:
                continue
            curr = str(st.state or "").strip()
            opts = st.attributes.get("options") or []
            if curr and curr.lower() != "default":
                default_opt = next(
                    (str(o).strip() for o in opts if isinstance(o, str) and o.strip().lower() == "default"),
                    None,
                )
                if default_opt:
                    try:
                        await self.hass.services.async_call(
                            "select",
                            "select_option",
                            {ATTR_ENTITY_ID: pal_ent, "option": default_opt},
                            context=ctx,
                        )
                    except Exception as err:
                        _LOGGER.debug(
                            "PassableSmartLighting: Could not reset palette on '%s': %s", pal_ent, err
                        )

    async def _async_apply_wled_preset_to_light(
        self, light_id: str, cfg: Dict[str, Any], brightness_pct: int, ctx: Context
    ) -> bool:
        """Apply a WLED preset/playlist across a light or every member controller of a WLED group."""
        companions = discover_light_companions(self.hass, light_id)
        explicit_ent = str(cfg.get("wled_preset_entity") or "").strip()
        preset_ents = _resolve_wled_companion_selects(companions, explicit_ent, "preset")
        preset_val = str(cfg.get("wled_preset") or "").strip()
        if not preset_ents or not preset_val:
            return False

        applied_any = False
        for pent in preset_ents:
            try:
                await self.hass.services.async_call(
                    "select",
                    "select_option",
                    {ATTR_ENTITY_ID: pent, "option": preset_val},
                    context=ctx,
                )
                applied_any = True
            except Exception as err:
                _LOGGER.warning(
                    "PassableSmartLighting: Failed to apply WLED preset '%s' on '%s': %s.",
                    preset_val,
                    pent,
                    err,
                )
        if not applied_any:
            return False

        try:
            await self.hass.services.async_call(
                "light",
                "turn_on",
                {ATTR_ENTITY_ID: light_id, "brightness_pct": brightness_pct},
                context=ctx,
            )
        except Exception as err:
            _LOGGER.warning(
                "PassableSmartLighting: Failed to set brightness after preset '%s' on '%s': %s.",
                preset_val,
                light_id,
                err,
            )
        return True

    async def _async_set_wled_segment_colors(
        self,
        light_id: str,
        wled_colors: Any,
        companions: Dict[str, Any],
        supported_modes: Set[str],
    ) -> bool:
        """Push WLED Color Slots 1, 2, and 3 via WLED's official local /json/state API."""
        if not isinstance(wled_colors, (list, tuple)) or not wled_colors:
            return False
        if async_get_clientsession is None:
            return False

        clean_slots: List[List[int]] = []
        for slot in list(wled_colors)[:3]:
            if isinstance(slot, (list, tuple)) and len(slot) >= 3:
                try:
                    r = max(0, min(255, int(slot[0])))
                    g = max(0, min(255, int(slot[1])))
                    b = max(0, min(255, int(slot[2])))
                    if "rgbww" in supported_modes:
                        clean_slots.append([r, g, b, 0, 0])
                    elif "rgbw" in supported_modes:
                        clean_slots.append([r, g, b, 0])
                    else:
                        clean_slots.append([r, g, b])
                except (TypeError, ValueError):
                    continue
        if not clean_slots:
            return False
        # Pad remaining slots (up to 3) with black/off so stale Color 2/3 never leaks
        zero_slot = [0, 0, 0, 0, 0] if "rgbww" in supported_modes else ([0, 0, 0, 0] if "rgbw" in supported_modes else [0, 0, 0])
        while len(clean_slots) < 3:
            clean_slots.append(list(zero_slot))

        ips: List[str] = []
        for ip_ent in companions.get("ip_sensors") or []:
            st = self.hass.states.get(ip_ent)
            if not st:
                continue
            val = str(st.state or "").strip()
            if val and val.lower() not in ("unknown", "unavailable", "none") and val not in ips:
                ips.append(val)
        if not ips:
            return False

        session = async_get_clientsession(self.hass)
        payload = {"seg": [{"id": 0, "col": clean_slots}]}
        any_ok = False
        for ip in ips:
            url = f"http://{ip}/json/state"
            try:
                async with asyncio.timeout(4.0):
                    async with session.post(url, json=payload) as resp:
                        if 200 <= resp.status < 300:
                            any_ok = True
                        else:
                            _LOGGER.warning(
                                "PassableSmartLighting: WLED color slot POST to %s returned HTTP %s",
                                url,
                                resp.status,
                            )
            except Exception as err:
                _LOGGER.warning(
                    "PassableSmartLighting: Could not push WLED color slots to %s for '%s': %s",
                    url,
                    light_id,
                    err,
                )
        return any_ok

    async def _async_apply_effect_to_light(
        self, light_id: str, effect_name: str, cfg: Dict[str, Any], brightness_pct: int, ctx: Context
    ) -> bool:
        """Apply a firmware/WLED effect, palette, speed, and intensity across a light or WLED group."""
        clean_eff = str(effect_name or "").strip()
        if not clean_eff or clean_eff.lower() in ("none", "off"):
            return False

        companions = discover_light_companions(self.hass, light_id)
        pal_val = str(cfg.get("wled_palette") or "").strip()
        explicit_pal_ent = str(cfg.get("wled_palette_entity") or "").strip()
        pal_ents = _resolve_wled_companion_selects(companions, explicit_pal_ent, "palette")

        if pal_val and pal_ents:
            for pent in pal_ents:
                try:
                    await self.hass.services.async_call(
                        "select",
                        "select_option",
                        {ATTR_ENTITY_ID: pent, "option": pal_val},
                        context=ctx,
                    )
                except Exception as err:
                    _LOGGER.debug(
                        "PassableSmartLighting: Could not set palette '%s' on '%s': %s",
                        pal_val,
                        pent,
                        err,
                    )

        svc_data: Dict[str, Any] = {
            ATTR_ENTITY_ID: light_id,
            "effect": clean_eff,
            "brightness_pct": brightness_pct,
        }
        # On RGBWW/RGBW strips, exit color_temp mode and zero out white diodes so colors are never washed out
        light_st = self.hass.states.get(light_id)
        supported_modes = set(
            str(m).lower() for m in ((light_st.attributes.get("supported_color_modes") or []) if light_st else [])
        )
        curr_color_mode = str(light_st.attributes.get("color_mode") or "").lower() if light_st else ""

        raw_wled_colors = cfg.get("wled_colors")
        raw_rgb = cfg.get("rgb_color")
        if (
            not (isinstance(raw_rgb, (list, tuple)) and len(raw_rgb) >= 3)
            and isinstance(raw_wled_colors, (list, tuple))
            and raw_wled_colors
            and isinstance(raw_wled_colors[0], (list, tuple))
            and len(raw_wled_colors[0]) >= 3
        ):
            raw_rgb = raw_wled_colors[0]
        if not (isinstance(raw_rgb, (list, tuple)) and len(raw_rgb) >= 3):
            # Derive a sensible non-white primary color from theme swatch/colors if exiting color_temp
            colors_list = cfg.get("colors")
            swatch_hex = (
                colors_list[0]
                if isinstance(colors_list, (list, tuple)) and colors_list
                else cfg.get("swatch")
            )
            if isinstance(swatch_hex, str) and swatch_hex.startswith("#") and len(swatch_hex) == 7:
                try:
                    raw_rgb = [
                        int(swatch_hex[1:3], 16),
                        int(swatch_hex[3:5], 16),
                        int(swatch_hex[5:7], 16),
                    ]
                except ValueError:
                    raw_rgb = None

        palette_uses_primary = (
            not pal_val
            or pal_val.lower() == "default"
            or pal_val.startswith("*")
            or bool(cfg.get("use_effect_rgb"))
        )
        needs_exit_white = curr_color_mode == "color_temp" and (
            "rgbww" in supported_modes or "rgbw" in supported_modes or companions.get("is_wled")
        )
        should_send_color = (
            companions.get("is_wled")
            and (
                needs_exit_white
                or palette_uses_primary
                or (isinstance(raw_rgb, (list, tuple)) and len(raw_rgb) >= 3 and cfg.get("rgb_color") is not None)
            )
        ) or (bool(cfg.get("use_effect_rgb")) and isinstance(raw_rgb, (list, tuple)) and len(raw_rgb) >= 3)

        if should_send_color:
            rgb_triplet = (
                [int(raw_rgb[0]), int(raw_rgb[1]), int(raw_rgb[2])]
                if isinstance(raw_rgb, (list, tuple)) and len(raw_rgb) >= 3
                else [255, 140, 20]
            )
            if "rgbww" in supported_modes:
                svc_data["rgbww_color"] = [rgb_triplet[0], rgb_triplet[1], rgb_triplet[2], 0, 0]
            elif "rgbw" in supported_modes:
                svc_data["rgbw_color"] = [rgb_triplet[0], rgb_triplet[1], rgb_triplet[2], 0]
            else:
                svc_data["rgb_color"] = rgb_triplet

        try:
            await self.hass.services.async_call(
                "light",
                "turn_on",
                svc_data,
                context=ctx,
            )
        except Exception as err:
            _LOGGER.warning(
                "PassableSmartLighting: Failed to apply effect '%s' to '%s': %s",
                clean_eff,
                light_id,
                err,
            )
            return False

        if isinstance(raw_wled_colors, (list, tuple)) and raw_wled_colors:
            await self._async_set_wled_segment_colors(
                light_id, raw_wled_colors, companions, supported_modes
            )

        for num_key, comp_key in (
            ("effect_speed", "speed_numbers"),
            ("effect_intensity", "intensity_numbers"),
        ):
            num_ents = companions.get(comp_key) or []
            if cfg.get(num_key) is not None and num_ents:
                for nent in num_ents:
                    try:
                        await self.hass.services.async_call(
                            "number",
                            "set_value",
                            {ATTR_ENTITY_ID: nent, "value": float(cfg[num_key])},
                            context=ctx,
                        )
                    except Exception:
                        pass

        _LOGGER.debug(
            "PassableSmartLighting: Applied effect '%s' (palette='%s') to '%s'.",
            clean_eff,
            pal_val or "default",
            light_id,
        )
        return True

    async def async_apply_wled_theme(
        self,
        light_id: str,
        theme_cfg: Dict[str, Any],
        context: Optional[Context] = None,
        record_expected: bool = True,
    ) -> Dict[str, Any]:
        """Immediately apply a WLED animation, preset, warm white, or RGB look to a light or WLED group."""
        ctx = context or Context()
        self.engine.register_engine_context(ctx.id, ttl_sec=30.0)

        mode = str(theme_cfg.get("light_mode") or LIGHT_MODE_EFFECT).strip()
        brightness_pct = max(1, min(100, int(theme_cfg.get("brightness_pct", 100))))

        def _maybe_record(resolved_mode: str) -> None:
            if record_expected and self._is_exterior_active and self._preview_holiday is None:
                self._record_wled_targets_for_light(light_id, resolved_mode, theme_cfg, brightness_pct)
                self._refresh_wled_watchers()

        if mode == LIGHT_MODE_OFF:
            await self.hass.services.async_call("light", "turn_off", {ATTR_ENTITY_ID: light_id}, context=ctx)
            _maybe_record(LIGHT_MODE_OFF)
            return {"success": True, "light_id": light_id, "light_mode": mode}

        if mode == LIGHT_MODE_WLED_PRESET:
            ok = await self._async_apply_wled_preset_to_light(light_id, theme_cfg, brightness_pct, ctx)
            if ok:
                _maybe_record(LIGHT_MODE_WLED_PRESET)
            return {"success": ok, "light_id": light_id, "light_mode": mode}

        if mode == LIGHT_MODE_EFFECT and str(theme_cfg.get("effect") or "").strip().lower() not in ("", "solid", "none", "off"):
            ok = await self._async_apply_effect_to_light(
                light_id, str(theme_cfg.get("effect") or ""), theme_cfg, brightness_pct, ctx
            )
            if ok:
                _maybe_record(LIGHT_MODE_EFFECT)
            return {"success": ok, "light_id": light_id, "light_mode": mode}

        if mode == LIGHT_MODE_COLOR_TEMP or (
            mode == LIGHT_MODE_EFFECT and str(theme_cfg.get("effect") or "").strip().lower() == "solid" and theme_cfg.get("color_temp_kelvin")
        ):
            kelvin = int(theme_cfg.get("color_temp_kelvin", 2700))
            await self._async_reset_wled_palette_if_needed(light_id, ctx)
            svc_data: Dict[str, Any] = {
                ATTR_ENTITY_ID: light_id,
                "brightness_pct": brightness_pct,
            }
            self._inject_solid_reset_if_needed(light_id, svc_data)
            clamped_k = clamp_kelvin_for_entity(self.hass, light_id, kelvin)
            if clamped_k is not None:
                svc_data["color_temp_kelvin"] = clamped_k
            await self.hass.services.async_call("light", "turn_on", svc_data, context=ctx)
            _maybe_record(LIGHT_MODE_COLOR_TEMP)
            return {"success": True, "light_id": light_id, "light_mode": LIGHT_MODE_COLOR_TEMP}

        rgb = theme_cfg.get("rgb_color") or [255, 209, 163]
        await self._async_reset_wled_palette_if_needed(light_id, ctx)
        svc_data = {
            ATTR_ENTITY_ID: light_id,
            "rgb_color": [int(rgb[0]), int(rgb[1]), int(rgb[2])],
            "brightness_pct": brightness_pct,
        }
        self._inject_solid_reset_if_needed(light_id, svc_data)
        await self.hass.services.async_call("light", "turn_on", svc_data, context=ctx)
        _maybe_record(LIGHT_MODE_RGB)
        return {"success": True, "light_id": light_id, "light_mode": LIGHT_MODE_RGB}

    async def _async_turn_on_exterior_baseline(
        self, lights: Optional[List[str]] = None, context: Optional[Context] = None
    ) -> None:
        """Actuate participating exterior lights with global baseline warm white and optional per-light overrides."""
        if self.engine and getattr(self.engine, "is_outage_outside_shutoff_active", False):
            _LOGGER.debug(
                "PassableSmartLighting: Grid outage outside shutoff active; skipping exterior baseline turn-on."
            )
            return
        raw_lights = list(lights or self.resolve_exterior_lights())
        if not raw_lights:
            return

        ctx = context or Context()
        self.engine.register_engine_context(ctx.id, ttl_sec=30.0)

        kelvin = int(self.store.options.get(CONF_EXTERIOR_BASELINE_KELVIN, DEFAULT_EXTERIOR_BASELINE_KELVIN))
        brightness_pct = int(
            self.store.options.get(CONF_EXTERIOR_BASELINE_BRIGHTNESS_PCT, DEFAULT_EXTERIOR_BASELINE_BRIGHTNESS_PCT)
        )
        raw_overrides = self.store.options.get(CONF_EXTERIOR_BASELINE_OVERRIDES)
        overrides: Dict[str, Dict[str, Any]] = raw_overrides if isinstance(raw_overrides, dict) else {}

        active_override_keys = {
            str(k).strip()
            for k, v in overrides.items()
            if isinstance(k, str)
            and k.strip()
            and isinstance(v, dict)
            and v.get("light_mode", LIGHT_MODE_DEFAULT) != LIGHT_MODE_DEFAULT
        }
        expanded_lights: List[str] = []
        for lid in raw_lights:
            members = get_light_members(self.hass, lid)
            if len(members) > 1 and lid not in active_override_keys and any(m in active_override_keys for m in members):
                for m in members:
                    if m not in expanded_lights:
                        expanded_lights.append(m)
            elif lid not in expanded_lights:
                expanded_lights.append(lid)

        _LOGGER.info(
            "PassableSmartLighting: Actuating exterior baseline (Kelvin=%d, Brightness=%d%%, %d override(s)) across %d light(s).",
            kelvin,
            brightness_pct,
            len(active_override_keys),
            len(expanded_lights),
        )

        self._clear_wled_auto_heal_state()

        for light_id in expanded_lights:
            if self.store.options.get(CONF_HOLIDAY_RESPECT_PRESENCE_SIMULATION, True):
                if self.engine.is_simulating_presence(light_id):
                    _LOGGER.debug(
                        "PassableSmartLighting: Light '%s' is simulating presence; skipping baseline actuation.",
                        light_id,
                    )
                    continue

            self._active_lights.add(light_id)
            ov = overrides.get(light_id) if isinstance(overrides.get(light_id), dict) else None
            ov_mode = str(ov.get("light_mode", LIGHT_MODE_DEFAULT)).strip() if ov else LIGHT_MODE_DEFAULT

            if ov and ov_mode != LIGHT_MODE_DEFAULT:
                try:
                    res = await self.async_apply_wled_theme(
                        light_id, ov, context=ctx, record_expected=False
                    )
                    resolved_mode = str(res.get("light_mode") or ov_mode)
                    ov_bri = max(1, min(100, int(ov.get("brightness_pct", brightness_pct))))
                    self._record_wled_targets_for_light(light_id, resolved_mode, ov, ov_bri)
                except Exception as err:
                    _LOGGER.error(
                        "PassableSmartLighting: Failed to apply exterior baseline override on '%s': %s",
                        light_id,
                        err,
                    )
                continue

            await self._async_reset_wled_palette_if_needed(light_id, ctx)
            svc_data: Dict[str, Any] = {
                ATTR_ENTITY_ID: light_id,
                "brightness_pct": brightness_pct,
            }
            self._inject_solid_reset_if_needed(light_id, svc_data)
            clamped_k = clamp_kelvin_for_entity(self.hass, light_id, kelvin)
            if clamped_k is not None:
                svc_data["color_temp_kelvin"] = clamped_k
            try:
                await self.hass.services.async_call(
                    "light",
                    "turn_on",
                    svc_data,
                    context=ctx,
                )
                self._record_wled_targets_for_light(
                    light_id,
                    LIGHT_MODE_COLOR_TEMP,
                    {
                        "light_mode": LIGHT_MODE_COLOR_TEMP,
                        "color_temp_kelvin": kelvin,
                        "brightness_pct": brightness_pct,
                    },
                    brightness_pct,
                )
            except Exception as err:
                _LOGGER.error("PassableSmartLighting: Failed to set exterior baseline on '%s': %s", light_id, err)

        self._is_exterior_active = True
        self._is_baseline_active = True
        self._is_holiday_active = False
        self._is_active = True
        self._refresh_wled_watchers()
        self._update_entities()

    async def async_handle_grid_outage(self, is_outage: bool) -> None:
        """Shut off exterior/holiday lights & decorations on outage; resume schedule on restoration."""
        if is_outage:
            _LOGGER.info(
                "PassableSmartLighting: Grid outage active — turning off exterior/holiday lights and decorations."
            )
            self._clear_wled_auto_heal_state()
            ctx = Context()
            self.engine.register_engine_context(ctx.id, ttl_sec=30.0)

            outage_coord = getattr(self.engine, "grid_outage", None)
            excluded: Set[str] = (
                outage_coord.resolve_excluded_leaf_lights() if outage_coord else set()
            )

            candidate_lights: Set[str] = set(self._active_lights)
            candidate_lights.update(self.resolve_exterior_lights())
            curr_holiday = self.active_holiday
            if curr_holiday:
                candidate_lights.update(self.resolve_participating_lights(curr_holiday))

            for raw_lid in sorted(candidate_lights):
                for leaf_id in get_light_members(self.hass, raw_lid):
                    if leaf_id in excluded:
                        continue
                    st = self.hass.states.get(leaf_id)
                    if (st and st.state == "on") or raw_lid in self._active_lights:
                        try:
                            await self.hass.services.async_call(
                                "light",
                                "turn_off",
                                {ATTR_ENTITY_ID: leaf_id},
                                context=ctx,
                            )
                        except Exception as err:
                            _LOGGER.debug(
                                "PassableSmartLighting: Error turning off exterior light '%s' during outage: %s",
                                leaf_id,
                                err,
                            )

            # Also turn off any active or currently-on participating holiday decorations
            candidate_decos: Set[str] = set(self._active_decorations)
            if curr_holiday:
                candidate_decos.update(self.resolve_participating_decorations(curr_holiday))
            for dec_id in sorted(candidate_decos):
                st = self.hass.states.get(dec_id)
                if (st and st.state == "on") or dec_id in self._active_decorations:
                    try:
                        await self.hass.services.async_call(
                            "homeassistant",
                            "turn_off",
                            {ATTR_ENTITY_ID: dec_id},
                            context=ctx,
                        )
                    except Exception as err:
                        _LOGGER.debug(
                            "PassableSmartLighting: Error turning off decoration '%s' during outage: %s",
                            dec_id,
                            err,
                        )

            self._active_lights.clear()
            self._active_decorations.clear()
            self._is_exterior_active = False
            self._is_baseline_active = False
            self._is_holiday_active = False
            self._is_active = False
            self._update_entities()
        else:
            _LOGGER.info(
                "PassableSmartLighting: Grid power restored (or outside shutoff disabled) — resuming exterior/holiday schedule."
            )
            await self._async_evaluate_schedule_trigger()

    async def _async_evaluate_schedule_trigger(self) -> None:
        """Evaluate exterior dusk-to-dawn lighting and holiday decorations independently."""
        self._schedule_next_solar_events()

        if self._preview_holiday is not None:
            _LOGGER.debug("PassableSmartLighting: Holiday preview currently active; skipping schedule evaluation.")
            return

        if self.engine and getattr(self.engine, "is_outage_outside_shutoff_active", False):
            if (
                self._is_exterior_active
                or self._is_holiday_active
                or self._is_baseline_active
                or self._active_lights
                or self._active_decorations
            ):
                await self.async_handle_grid_outage(True)
            return

        now = dt_util.now()
        exterior_active = self._is_exterior_window_active(now)
        decorations_active = self._is_decorations_window_active(now)

        current_holiday = self.active_holiday
        holiday_engine_enabled = self.enabled

        # Track A: Exterior Dusk-to-Dawn Lighting
        if exterior_active:
            # Exterior lights should be ON
            home_state_entity = self.store.options.get(CONF_HOLIDAY_HOME_STATE_ENTITY, DEFAULT_HOLIDAY_HOME_STATE_ENTITY)
            is_sleeping = False
            if home_state_entity:
                st = self.hass.states.get(home_state_entity)
                if st and str(st.state).lower() == "sleep":
                    is_sleeping = True

            late_night_behavior = self.store.options.get(
                CONF_HOLIDAY_LATE_NIGHT_BEHAVIOR, DEFAULT_HOLIDAY_LATE_NIGHT_BEHAVIOR
            )

            should_run_holiday = (
                holiday_engine_enabled
                and current_holiday is not None
                and not (is_sleeping and late_night_behavior == "revert_to_baseline_at_sleep")
            )

            if should_run_holiday:
                if not self._is_holiday_active:
                    _LOGGER.info(
                        "PassableSmartLighting: Exterior schedule activating Holiday '%s'.",
                        current_holiday["name"],
                    )
                    await self.async_turn_on_holiday_lighting()
            else:
                if not self._is_baseline_active:
                    _LOGGER.info("PassableSmartLighting: Exterior schedule activating Baseline Warm White.")
                    await self._async_turn_on_exterior_baseline()
        else:
            # Exterior lights should be OFF
            if self._is_exterior_active or self._active_lights:
                _LOGGER.info("PassableSmartLighting: Exterior schedule window ended. Turning off exterior lights.")
                self._clear_wled_auto_heal_state()
                ctx = Context()
                self.engine.register_engine_context(ctx.id, ttl_sec=30.0)
                for light_id in list(self._active_lights):
                    try:
                        await self.hass.services.async_call("light", "turn_off", {ATTR_ENTITY_ID: light_id}, context=ctx)
                    except Exception as err:
                        _LOGGER.debug("PassableSmartLighting: Error turning off light '%s': %s", light_id, err)
                self._active_lights.clear()
                self._is_exterior_active = False
                self._is_baseline_active = False
                self._is_holiday_active = False

        # Track B: Holiday Outdoor Decorations
        if decorations_active:
            if not self._active_decorations:
                _LOGGER.info("PassableSmartLighting: Decorations schedule window active. Turning on decorations.")
                await self._async_turn_on_decorations()
        else:
            if self._active_decorations:
                _LOGGER.info("PassableSmartLighting: Decorations schedule window ended. Turning off decorations.")
                await self._async_turn_off_decorations()

        self._is_active = self._is_exterior_active or bool(self._active_decorations)
        self._update_entities()


    async def async_turn_on_holiday_lighting(
        self,
        preview_holiday: Optional[Dict[str, Any]] = None,
        *,
        is_preview: Optional[bool] = None,
    ) -> None:
        """Actuate lights and decorations for the active or preview holiday with per-light override support."""
        treat_as_preview = (preview_holiday is not None) if is_preview is None else bool(is_preview)
        if (
            not treat_as_preview
            and self.engine
            and getattr(self.engine, "is_outage_outside_shutoff_active", False)
        ):
            _LOGGER.debug(
                "PassableSmartLighting: Grid outage outside shutoff active; skipping holiday lighting turn-on."
            )
            return
        holiday = preview_holiday or self.active_holiday
        if not holiday:
            _LOGGER.debug("PassableSmartLighting: No active holiday to turn on.")
            return

        ctx = Context()
        self.engine.register_engine_context(ctx.id, ttl_sec=30.0)

        target_lights = self.resolve_participating_lights(holiday)
        overrides = holiday.get("light_overrides") if isinstance(holiday.get("light_overrides"), dict) else {}

        def _effective_light_cfg(lid: str) -> Dict[str, Any]:
            ov = overrides.get(lid) if overrides else None
            if isinstance(ov, dict) and ov.get("light_mode", LIGHT_MODE_DEFAULT) != LIGHT_MODE_DEFAULT:
                return {**holiday, **ov}
            return holiday

        # Two-pass actuation: run room/area scenes first so per-light overrides in Pass 2 win cleanly
        scene_modes = (LIGHT_MODE_HUE_SCENE, LIGHT_MODE_HA_SCENE)
        ordered_lights = sorted(
            target_lights,
            key=lambda lid: (0 if _effective_light_cfg(lid).get("light_mode", LIGHT_MODE_RGB) in scene_modes else 1, lid),
        )

        _LOGGER.info(
            "PassableSmartLighting: Actuating holiday '%s' across %d light(s) (default mode '%s', %d per-light override(s)).",
            holiday["name"],
            len(ordered_lights),
            holiday.get("light_mode", LIGHT_MODE_RGB),
            len([v for v in overrides.values() if isinstance(v, dict) and v.get("light_mode", LIGHT_MODE_DEFAULT) != LIGHT_MODE_DEFAULT]),
        )

        activated_scenes: Set[str] = set()
        if not treat_as_preview:
            if self._preview_unsub:
                try:
                    self._preview_unsub()
                except Exception:
                    pass
                self._preview_unsub = None
            self._preview_holiday = None
            self._clear_wled_auto_heal_state()

        for light_id in ordered_lights:
            # Check presence simulation arbitration
            if self.store.options.get(CONF_HOLIDAY_RESPECT_PRESENCE_SIMULATION, True):
                if self.engine.is_simulating_presence(light_id):
                    _LOGGER.debug(
                        "PassableSmartLighting: Light '%s' is simulating presence; skipping holiday actuation.",
                        light_id,
                    )
                    continue

            self._active_lights.add(light_id)
            eff_cfg = _effective_light_cfg(light_id)
            mode = eff_cfg.get("light_mode", LIGHT_MODE_RGB)
            brightness_pct = int(eff_cfg.get("brightness_pct", holiday.get("brightness_pct", 100)))
            success = False
            applied_mode: Optional[str] = None
            applied_cfg: Dict[str, Any] = eff_cfg

            # Mode 0: Explicitly Keep Off for this holiday
            if mode == LIGHT_MODE_OFF:
                try:
                    await self.hass.services.async_call(
                        "light",
                        "turn_off",
                        {ATTR_ENTITY_ID: light_id},
                        context=ctx,
                    )
                    if not treat_as_preview:
                        self._record_wled_targets_for_light(light_id, LIGHT_MODE_OFF, eff_cfg, brightness_pct)
                except Exception as err:
                    _LOGGER.warning("PassableSmartLighting: Failed to turn off overridden light '%s': %s", light_id, err)
                continue

            # Mode 1: Hue Dynamic Scene (activated once per unique scene entity)
            if mode == LIGHT_MODE_HUE_SCENE and eff_cfg.get("hue_scene"):
                scene_id = str(eff_cfg["hue_scene"]).strip()
                if scene_id in activated_scenes:
                    success = True
                else:
                    scene_state = self.hass.states.get(scene_id)
                    if scene_state:
                        try:
                            if self.hass.services.has_service("hue", "activate_scene"):
                                await self.hass.services.async_call(
                                    "hue",
                                    "activate_scene",
                                    {"dynamic": bool(eff_cfg.get("dynamic_scene", True))},
                                    target={"entity_id": scene_id},
                                    context=ctx,
                                )
                            else:
                                await self.hass.services.async_call(
                                    "scene", "turn_on", target={"entity_id": scene_id}, context=ctx
                                )
                            activated_scenes.add(scene_id)
                            success = True
                            _LOGGER.debug("PassableSmartLighting: Activated Hue scene '%s'.", scene_id)
                        except Exception as err:
                            _LOGGER.warning(
                                "PassableSmartLighting: Failed to activate Hue scene '%s': %s. Falling back.",
                                scene_id,
                                err,
                            )

            # Mode 1B: Home Assistant Scene / Tuya Tap-to-Run / Script
            if not success and mode == LIGHT_MODE_HA_SCENE and eff_cfg.get("ha_scene"):
                target_scene = str(eff_cfg["ha_scene"]).strip()
                if target_scene in activated_scenes:
                    success = True
                else:
                    try:
                        if target_scene.startswith("script."):
                            await self.hass.services.async_call(
                                "script", "turn_on", {ATTR_ENTITY_ID: target_scene}, context=ctx
                            )
                        else:
                            await self.hass.services.async_call(
                                "scene", "turn_on", {ATTR_ENTITY_ID: target_scene}, context=ctx
                            )
                        activated_scenes.add(target_scene)
                        success = True
                        _LOGGER.debug("PassableSmartLighting: Activated HA scene/script '%s'.", target_scene)
                    except Exception as err:
                        _LOGGER.warning(
                            "PassableSmartLighting: Failed to activate HA scene/script '%s': %s. Falling back.",
                            target_scene,
                            err,
                        )

            # Mode 1C: WLED / Soffit Preset or Playlist (single controller or WLED light group)
            if not success and mode == LIGHT_MODE_WLED_PRESET:
                success = await self._async_apply_wled_preset_to_light(
                    light_id, eff_cfg, brightness_pct, ctx
                )
                if success:
                    applied_mode = LIGHT_MODE_WLED_PRESET

            # Mode 2: Hardware Bulb / WLED Firmware Effect (e.g. Twinklefox, Fire 2012, fire, candle)
            if not success and (
                mode == LIGHT_MODE_EFFECT
                or (mode == LIGHT_MODE_HUE_SCENE and eff_cfg.get("fallback_effect"))
            ):
                effect_name = eff_cfg.get("effect") if mode == LIGHT_MODE_EFFECT else eff_cfg.get("fallback_effect")
                if not effect_name and mode == LIGHT_MODE_EFFECT:
                    effect_name = eff_cfg.get("fallback_effect")
                if effect_name and str(effect_name).strip().lower() not in ("none", "off", ""):
                    success = await self._async_apply_effect_to_light(
                        light_id, str(effect_name).strip(), eff_cfg, brightness_pct, ctx
                    )
                    if success:
                        applied_mode = LIGHT_MODE_EFFECT
                        if eff_cfg.get("effect") != str(effect_name).strip():
                            applied_cfg = {**eff_cfg, "effect": str(effect_name).strip()}

            # Mode 3: Color Temp (Kelvin)
            if not success and mode == LIGHT_MODE_COLOR_TEMP:
                kelvin = int(eff_cfg.get("color_temp_kelvin", 2000))
                clamped_k = clamp_kelvin_for_entity(self.hass, light_id, kelvin)
                await self._async_reset_wled_palette_if_needed(light_id, ctx)
                svc_data: Dict[str, Any] = {
                    ATTR_ENTITY_ID: light_id,
                    "brightness_pct": brightness_pct,
                }
                self._inject_solid_reset_if_needed(light_id, svc_data)
                if clamped_k is not None:
                    svc_data["color_temp_kelvin"] = clamped_k
                try:
                    await self.hass.services.async_call(
                        "light",
                        "turn_on",
                        svc_data,
                        context=ctx,
                    )
                    success = True
                    applied_mode = LIGHT_MODE_COLOR_TEMP
                except Exception as err:
                    _LOGGER.warning("PassableSmartLighting: Failed to set kelvin on '%s': %s", light_id, err)

            # Mode 4: Standard RGB Color (Default fallback)
            if not success:
                rgb = eff_cfg.get("rgb_color", [255, 209, 163])
                await self._async_reset_wled_palette_if_needed(light_id, ctx)
                svc_data = {
                    ATTR_ENTITY_ID: light_id,
                    "rgb_color": rgb,
                    "brightness_pct": brightness_pct,
                }
                self._inject_solid_reset_if_needed(light_id, svc_data)
                try:
                    await self.hass.services.async_call(
                        "light",
                        "turn_on",
                        svc_data,
                        context=ctx,
                    )
                    applied_mode = LIGHT_MODE_RGB
                except Exception as err:
                    _LOGGER.error("PassableSmartLighting: Failed to turn on light '%s': %s", light_id, err)

            if not treat_as_preview and applied_mode is not None:
                self._record_wled_targets_for_light(light_id, applied_mode, applied_cfg, brightness_pct)

        # Actuate decoration plugs if enabled
        if self.decorations_enabled and holiday.get("decorations_on", True):
            await self._async_turn_on_decorations(ctx)

        self._is_exterior_active = True
        self._is_holiday_active = True
        self._is_baseline_active = False
        self._is_active = True
        if not treat_as_preview:
            self._refresh_wled_watchers()
        self._update_entities()

    async def _async_turn_on_decorations(self, context: Optional[Context] = None) -> None:
        """Turn on all participating decoration plugs."""
        holiday = self.active_holiday
        if not holiday:
            return
        ctx = context or Context()
        self.engine.register_engine_context(ctx.id, ttl_sec=30.0)

        decorations = self.resolve_participating_decorations(holiday)
        for dec_id in decorations:
            self._active_decorations.add(dec_id)
            try:
                await self.hass.services.async_call(
                    "homeassistant", "turn_on", {ATTR_ENTITY_ID: dec_id}, context=ctx
                )
            except Exception as err:
                _LOGGER.error("PassableSmartLighting: Failed to turn on decoration '%s': %s", dec_id, err)

    async def _async_turn_off_decorations(self, context: Optional[Context] = None) -> None:
        """Turn off all active decoration plugs."""
        ctx = context or Context()
        self.engine.register_engine_context(ctx.id, ttl_sec=30.0)

        for dec_id in list(self._active_decorations):
            try:
                await self.hass.services.async_call(
                    "homeassistant", "turn_off", {ATTR_ENTITY_ID: dec_id}, context=ctx
                )
            except Exception as err:
                _LOGGER.debug("PassableSmartLighting: Failed to turn off decoration '%s': %s", dec_id, err)
        self._active_decorations.clear()

    async def async_turn_off_holiday_lighting(self) -> None:
        """Turn off all active holiday lights and decorations."""
        self._clear_wled_auto_heal_state()
        if self._preview_unsub:
            try:
                self._preview_unsub()
            except Exception:
                pass
            self._preview_unsub = None

        ctx = Context()
        self.engine.register_engine_context(ctx.id, ttl_sec=30.0)

        _LOGGER.info(
            "PassableSmartLighting: Turning off holiday lighting for %d light(s) and %d decoration(s).",
            len(self._active_lights),
            len(self._active_decorations),
        )

        for light_id in list(self._active_lights):
            try:
                await self.hass.services.async_call("light", "turn_off", {ATTR_ENTITY_ID: light_id}, context=ctx)
            except Exception as err:
                _LOGGER.debug("PassableSmartLighting: Error turning off holiday light '%s': %s", light_id, err)

        self._active_lights.clear()
        await self._async_turn_off_decorations(ctx)

        self._is_active = False
        self._is_exterior_active = False
        self._is_baseline_active = False
        self._is_holiday_active = False
        self._preview_holiday = None
        self._update_entities()

    async def async_preview_holiday(self, holiday_id: str, duration_sec: int = 60) -> None:
        """Preview a holiday configuration for a temporary period."""
        holiday = self.store.holidays.get(holiday_id)
        if not holiday:
            _LOGGER.warning("PassableSmartLighting: Holiday '%s' not found for preview.", holiday_id)
            return

        if self._preview_unsub:
            try:
                self._preview_unsub()
            except Exception:
                pass
            self._preview_unsub = None

        _LOGGER.info("PassableSmartLighting: Previewing holiday '%s' for %ds.", holiday["name"], duration_sec)
        self._preview_holiday = holiday
        await self.async_turn_on_holiday_lighting(preview_holiday=holiday, is_preview=True)

        @callback
        def _revert(_now: Any) -> None:
            self._preview_unsub = None
            self._preview_holiday = None
            self._is_holiday_active = False
            self._is_baseline_active = False
            self.hass.async_create_task(self._async_evaluate_schedule_trigger())

        self._preview_unsub = async_call_later(self.hass, max(5, duration_sec), _revert)

    async def async_refresh_after_catalog_change(
        self, changed_holiday_id: Optional[str] = None
    ) -> None:
        """Re-evaluate active holiday after catalog edits and re-actuate if the active look changed."""
        prev_active_id = (
            self._active_holiday.get("id")
            if isinstance(self._active_holiday, dict)
            else None
        )
        self._active_holiday = self.evaluate_active_holiday()
        new_active_id = (
            self._active_holiday.get("id")
            if isinstance(self._active_holiday, dict)
            else None
        )

        affects_active = (
            changed_holiday_id is None
            or changed_holiday_id == prev_active_id
            or changed_holiday_id == new_active_id
            or prev_active_id != new_active_id
        )
        was_holiday = self._is_holiday_active
        was_baseline = self._is_baseline_active
        if affects_active:
            if was_holiday:
                self._is_holiday_active = False
            if was_baseline and new_active_id is not None:
                self._is_baseline_active = False

        await self._async_evaluate_schedule_trigger()
        if not (was_holiday or was_baseline):
            self._update_entities()

    def get_legacy_sensor_attributes(self) -> Dict[str, Any]:
        """Generate attributes matching the legacy template sensor for 100% backward compatibility."""
        holidays = self.store.holidays
        legacy_data: Dict[str, Any] = {}

        for h in holidays.values():
            legacy_data[h["name"]] = {
                "rgb": h.get("rgb_color", [255, 209, 163]),
                "icon": h.get("icon", "mdi:calendar-star"),
                "phrase": h.get("phrase", ""),
                "theme_color": h.get("theme_color", "#555555"),
                "decorations_on": bool(h.get("decorations_on", True)),
            }

        curr = self.active_holiday
        if curr:
            rgb = curr.get("rgb_color", [255, 209, 163])
            icon = curr.get("icon", "mdi:calendar-star")
            phrase = curr.get("phrase", "")
            theme = curr.get("theme_color", "#555555")
            decorations_active = "true" if (self._active_decorations or curr.get("decorations_on")) else "false"
            scene = curr.get("hue_scene", "")
            effect = curr.get("effect", "") or curr.get("fallback_effect", "")
            dynamic_active = bool(curr.get("dynamic_scene", False))
        else:
            rgb = [255, 209, 163]
            icon = "mdi:home"
            phrase = "Normal Mode"
            theme = "#555555"
            decorations_active = "false"
            scene = ""
            effect = ""
            dynamic_active = False

        return {
            "holiday_data": json.dumps(legacy_data, indent=2),
            "current_rgb": rgb,
            "current_icon": icon,
            "current_phrase": phrase,
            "current_theme": theme,
            "decorations_active": decorations_active,
            "current_scene": scene,
            "current_effect": effect,
            "dynamic_active": dynamic_active,
            "participating_lights": self.resolve_participating_lights(curr) if curr else [],
            "active_decorations": list(self._active_decorations),
            "exterior_active": "true" if self._is_exterior_active else "false",
            "baseline_active": "true" if self._is_baseline_active else "false",
            "holiday_active": "true" if self._is_holiday_active else "false",
            "exterior_lights": self.resolve_exterior_lights(),
            "friendly_name": "Active Holiday",
            "icon": icon,
        }

    def _discover_wled_uptime_sensor(self, leaf_id: str) -> Optional[str]:
        """Find an enabled sibling uptime sensor on the same WLED device, if any."""
        try:
            reg = er.async_get(self.hass)
            if not reg or not getattr(reg, "entities", None):
                return None
            ent_entry = reg.async_get(leaf_id) if hasattr(reg, "async_get") else reg.entities.get(leaf_id)
            dev_id = getattr(ent_entry, "device_id", None) if ent_entry else None
            if not dev_id:
                return None
            for entry in reg.entities.values():
                if getattr(entry, "device_id", None) != dev_id or getattr(entry, "disabled", False):
                    continue
                eid = getattr(entry, "entity_id", None)
                if not eid or not eid.startswith("sensor."):
                    continue
                key_text = f"{eid} {getattr(entry, 'unique_id', '') or ''} {getattr(entry, 'translation_key', '') or ''}".lower()
                if "uptime" in key_text:
                    return eid
        except Exception:
            pass
        return None

    def _build_wled_target_record(
        self,
        leaf_id: str,
        source_light_id: str,
        mode: str,
        cfg: Dict[str, Any],
        brightness_pct: int,
        companions: Dict[str, Any],
        group_companions: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        """Build a normalized per-leaf expected WLED state record for auto-heal."""
        cfg_copy = copy.deepcopy(cfg) if isinstance(cfg, dict) else {}
        cfg_copy["light_mode"] = mode
        cfg_copy["brightness_pct"] = int(brightness_pct)
        if source_light_id != leaf_id and group_companions:
            explicit_pal = str(cfg_copy.get("wled_palette_entity") or "").strip()
            if explicit_pal and explicit_pal in (group_companions.get("palette_selects") or []):
                cfg_copy["wled_palette_entity"] = ""
            explicit_pre = str(cfg_copy.get("wled_preset_entity") or "").strip()
            if explicit_pre:
                if explicit_pre in (group_companions.get("playlist_selects") or []):
                    cfg_copy["wled_preset_entity"] = str(companions.get("playlist_select") or "")
                elif explicit_pre in (group_companions.get("preset_selects") or []):
                    cfg_copy["wled_preset_entity"] = str(companions.get("preset_select") or "")
                elif explicit_pre in (group_companions.get("scene_selects") or []):
                    cfg_copy["wled_preset_entity"] = str(companions.get("scene_select") or "")

        if mode == LIGHT_MODE_EFFECT:
            expected_effect = str(cfg.get("effect") or "").strip()
            expected_palette = str(cfg.get("wled_palette") or "").strip()
            expected_speed = cfg.get("effect_speed")
            expected_intensity = cfg.get("effect_intensity")
        elif mode in (LIGHT_MODE_COLOR_TEMP, LIGHT_MODE_RGB):
            expected_effect = "Solid"
            expected_palette = "Default"
            expected_speed = None
            expected_intensity = None
        else:
            expected_effect = ""
            expected_palette = ""
            expected_speed = None
            expected_intensity = None

        expected_preset = (
            str(cfg.get("wled_preset") or "").strip()
            if mode == LIGHT_MODE_WLED_PRESET
            else ""
        )
        expected_kelvin = (
            clamp_kelvin_for_entity(self.hass, leaf_id, int(cfg.get("color_temp_kelvin", 2700)))
            if mode == LIGHT_MODE_COLOR_TEMP
            else None
        )

        return {
            "leaf_id": leaf_id,
            "source_light_id": source_light_id,
            "mode": mode,
            "cfg": cfg_copy,
            "brightness_pct": int(brightness_pct),
            "expected_effect": expected_effect,
            "expected_palette": expected_palette,
            "expected_preset": expected_preset,
            "expected_speed": expected_speed,
            "expected_intensity": expected_intensity,
            "expected_kelvin": expected_kelvin,
            "companions": companions,
            "uptime_sensor": self._discover_wled_uptime_sensor(leaf_id),
            "applied_at": time.monotonic(),
        }

    def _record_wled_targets_for_light(
        self, light_id: str, mode: str, cfg: Dict[str, Any], brightness_pct: int
    ) -> None:
        """Record expected WLED state for each leaf WLED controller behind light_id."""
        members = get_light_members(self.hass, light_id)
        group_companions = discover_light_companions(self.hass, light_id) if len(members) > 1 else None
        for leaf_id in members:
            companions = _discover_single_light_companions(self.hass, leaf_id)
            if not companions.get("is_wled"):
                continue
            self._wled_expected_targets[leaf_id] = self._build_wled_target_record(
                leaf_id, light_id, mode, cfg, brightness_pct, companions, group_companions=group_companions
            )
            self._wled_manually_overridden.discard(leaf_id)
            self._wled_was_unavailable.discard(leaf_id)

    def _clear_wled_auto_heal_state(self) -> None:
        """Cancel all WLED auto-heal timers/watchers and clear expected targets."""
        for unsub in self._wled_heal_timers.values():
            try:
                unsub()
            except Exception:
                pass
        self._wled_heal_timers.clear()
        for unsub in self._wled_watch_unsubs:
            try:
                unsub()
            except Exception:
                pass
        self._wled_watch_unsubs.clear()
        if self._wled_heal_poll_unsub:
            try:
                self._wled_heal_poll_unsub()
            except Exception:
                pass
            self._wled_heal_poll_unsub = None
        self._wled_expected_targets.clear()
        self._wled_manually_overridden.clear()
        self._wled_was_unavailable.clear()

    def _schedule_wled_heal_poll(self) -> None:
        """Schedule periodic safety-net drift check across tracked WLED leaves."""
        if self._wled_heal_poll_unsub:
            try:
                self._wled_heal_poll_unsub()
            except Exception:
                pass
            self._wled_heal_poll_unsub = None

        if not self.wled_auto_heal_enabled or not self._wled_expected_targets or not self._is_exterior_active:
            return

        @callback
        def _poll_fired(_now: Any) -> None:
            self._wled_heal_poll_unsub = None
            if not self.wled_auto_heal_enabled or not self._is_exterior_active or self._preview_holiday is not None:
                return
            for leaf_id in list(self._wled_expected_targets.keys()):
                self.hass.async_create_task(self._async_check_and_heal_wled_leaf(leaf_id))
            self._schedule_wled_heal_poll()

        self._wled_heal_poll_unsub = async_call_later(
            self.hass, WLED_AUTO_HEAL_POLL_INTERVAL_SEC, _poll_fired
        )

    def _schedule_wled_leaf_check(self, leaf_id: str, delay_sec: float = WLED_AUTO_HEAL_DEBOUNCE_SEC) -> None:
        """Debounce a drift check for a single WLED leaf controller."""
        existing = self._wled_heal_timers.pop(leaf_id, None)
        if existing:
            try:
                existing()
            except Exception:
                pass

        @callback
        def _check_fired(_now: Any) -> None:
            self._wled_heal_timers.pop(leaf_id, None)
            self.hass.async_create_task(self._async_check_and_heal_wled_leaf(leaf_id))

        self._wled_heal_timers[leaf_id] = async_call_later(self.hass, max(0.1, delay_sec), _check_fired)

    def _refresh_wled_watchers(self) -> None:
        """Subscribe to state changes on tracked WLED leaf lights and their companion entities."""
        for unsub in self._wled_watch_unsubs:
            try:
                unsub()
            except Exception:
                pass
        self._wled_watch_unsubs.clear()
        if self._wled_heal_poll_unsub:
            try:
                self._wled_heal_poll_unsub()
            except Exception:
                pass
            self._wled_heal_poll_unsub = None

        if not self.wled_auto_heal_enabled or not self._wled_expected_targets or not self._is_exterior_active:
            return

        watched_to_leaf: Dict[str, str] = {}
        for leaf_id, target in self._wled_expected_targets.items():
            watched_to_leaf[leaf_id] = leaf_id
            comps = target.get("companions") or {}
            for key in ("palette_select", "speed_number", "intensity_number", "preset_select", "playlist_select"):
                ent = comps.get(key)
                if ent:
                    watched_to_leaf[ent] = leaf_id
            uptime_ent = target.get("uptime_sensor")
            if uptime_ent:
                watched_to_leaf[uptime_ent] = leaf_id

        @callback
        def _handle_wled_state_change(event: Event) -> None:
            if (
                self._preview_holiday is not None
                or not self._is_exterior_active
                or not self.wled_auto_heal_enabled
            ):
                return
            entity_id = event.data.get("entity_id")
            if not entity_id or entity_id not in watched_to_leaf:
                return
            leaf_id = watched_to_leaf[entity_id]
            target = self._wled_expected_targets.get(leaf_id)
            if not target:
                return
            if self.engine.is_engine_context(event.context):
                return

            ctx = event.context
            is_user_or_external_ha = bool(ctx and (ctx.user_id is not None or ctx.parent_id is not None))

            # Ignore device-originated echoes (e.g. /json/state WebSocket updates) during settle grace
            if not is_user_or_external_ha:
                if time.monotonic() - target["applied_at"] < WLED_AUTO_HEAL_SETTLE_GRACE_SEC:
                    return

            if is_user_or_external_ha:
                self._wled_manually_overridden.add(leaf_id)
                pending = self._wled_heal_timers.pop(leaf_id, None)
                if pending:
                    try:
                        pending()
                    except Exception:
                        pass
                _LOGGER.info(
                    "PassableSmartLighting: WLED Auto-Heal pausing for '%s' (manual/external HA change).",
                    leaf_id,
                )
                return

            new_st = event.data.get("new_state")
            old_st = event.data.get("old_state")
            if new_st is None or new_st.state in ("unavailable", "unknown"):
                if entity_id == leaf_id and (new_st is None or new_st.state == "unavailable"):
                    self._wled_was_unavailable.add(leaf_id)
                return
            if old_st is not None and old_st.state == "unavailable" and entity_id == leaf_id:
                self._wled_was_unavailable.add(leaf_id)

            self._schedule_wled_leaf_check(leaf_id, delay_sec=WLED_AUTO_HEAL_DEBOUNCE_SEC)

        self._wled_watch_unsubs.append(
            async_track_state_change_event(self.hass, sorted(watched_to_leaf.keys()), _handle_wled_state_change)
        )
        self._schedule_wled_heal_poll()

    def _detect_wled_drift(self, leaf_id: str, target: Dict[str, Any]) -> Optional[str]:
        """Return a human-readable drift reason if leaf_id no longer matches target, else None."""
        if leaf_id in self._wled_manually_overridden:
            return None
        if self.store.options.get(CONF_HOLIDAY_RESPECT_PRESENCE_SIMULATION, True):
            if self.engine.is_simulating_presence(leaf_id):
                return None

        light_st = self.hass.states.get(leaf_id)
        if not light_st or light_st.state in ("unavailable", "unknown"):
            return None

        mode = target.get("mode")
        if mode == LIGHT_MODE_OFF:
            if light_st.state == "on":
                return "state='on' (expected 'off')"
            return None

        if light_st.state != "on":
            return f"state='{light_st.state}' (expected 'on')"

        mismatches: List[str] = []
        if target.get("brightness_pct"):
            curr_bri = light_st.attributes.get("brightness")
            exp_bri = max(1, min(255, int(round(int(target["brightness_pct"]) * 2.55))))
            if curr_bri is not None:
                try:
                    if abs(int(curr_bri) - exp_bri) > 20:
                        mismatches.append(f"brightness={curr_bri} (expected ~{exp_bri})")
                except (TypeError, ValueError):
                    pass

        curr_eff = str(light_st.attributes.get("effect") or "").strip()
        curr_color_mode = str(light_st.attributes.get("color_mode") or "").lower()
        comps = target.get("companions") or {}

        if mode == LIGHT_MODE_EFFECT:
            exp_eff = str(target.get("expected_effect") or "").strip()
            if exp_eff and curr_eff.lower() != exp_eff.lower():
                mismatches.append(f"effect='{curr_eff}' (expected '{exp_eff}')")
            if exp_eff.lower() not in ("", "solid", "none", "off") and curr_color_mode == "color_temp":
                mismatches.append("color_mode='color_temp' (expected RGB/effect)")

            pal_ent = comps.get("palette_select")
            exp_pal = str(target.get("expected_palette") or "").strip()
            if exp_pal and pal_ent:
                pal_st = self.hass.states.get(pal_ent)
                if pal_st and pal_st.state not in ("unavailable", "unknown"):
                    if str(pal_st.state).strip().lower() != exp_pal.lower():
                        mismatches.append(f"palette='{pal_st.state}' (expected '{exp_pal}')")

            for num_key, comp_key, label in (
                ("expected_speed", "speed_number", "speed"),
                ("expected_intensity", "intensity_number", "intensity"),
            ):
                exp_val = target.get(num_key)
                num_ent = comps.get(comp_key)
                if exp_val is not None and num_ent:
                    num_st = self.hass.states.get(num_ent)
                    if num_st and num_st.state not in ("unavailable", "unknown"):
                        try:
                            if abs(float(num_st.state) - float(exp_val)) > 2.0:
                                mismatches.append(f"{label}={num_st.state} (expected {exp_val})")
                        except (TypeError, ValueError):
                            pass

        elif mode == LIGHT_MODE_WLED_PRESET:
            exp_preset = str(target.get("expected_preset") or "").strip()
            preset_ent = (
                str((target.get("cfg") or {}).get("wled_preset_entity") or "").strip()
                or comps.get("preset_select")
                or comps.get("playlist_select")
            )
            if exp_preset and preset_ent:
                pst = self.hass.states.get(preset_ent)
                if pst and pst.state not in ("unavailable", "unknown"):
                    if str(pst.state).strip().lower() != exp_preset.lower():
                        mismatches.append(f"preset='{pst.state}' (expected '{exp_preset}')")
            if not mismatches and leaf_id in self._wled_was_unavailable:
                mismatches.append("reconnected after unavailable (restoring preset)")

        elif mode == LIGHT_MODE_COLOR_TEMP:
            if curr_eff and curr_eff.lower() not in ("solid", "none", "off"):
                mismatches.append(f"effect='{curr_eff}' (expected 'Solid')")
            supported_modes = {
                str(m).lower() for m in (light_st.attributes.get("supported_color_modes") or [])
            }
            if "color_temp" in supported_modes and curr_color_mode != "color_temp":
                mismatches.append(f"color_mode='{curr_color_mode}' (expected 'color_temp')")
            exp_kelvin = target.get("expected_kelvin")
            curr_k = light_st.attributes.get("color_temp_kelvin")
            if exp_kelvin is not None and curr_k is not None:
                try:
                    if abs(int(curr_k) - int(exp_kelvin)) > 250:
                        mismatches.append(f"color_temp_kelvin={curr_k} (expected ~{exp_kelvin})")
                except (TypeError, ValueError):
                    pass

        elif mode == LIGHT_MODE_RGB:
            if curr_eff and curr_eff.lower() not in ("solid", "none", "off"):
                mismatches.append(f"effect='{curr_eff}' (expected 'Solid')")
            if curr_color_mode == "color_temp":
                mismatches.append("color_mode='color_temp' (expected RGB)")

        if mismatches:
            return ", ".join(mismatches)
        if leaf_id in self._wled_was_unavailable and (target.get("cfg") or {}).get("wled_colors"):
            return "reconnected after unavailable (restoring WLED color slots)"
        return None

    async def _async_check_and_heal_wled_leaf(self, leaf_id: str) -> bool:
        """Check a single WLED leaf controller for drift and re-apply its expected look if needed."""
        if not self._is_exterior_active or self._preview_holiday is not None or not self.wled_auto_heal_enabled:
            return False
        target = self._wled_expected_targets.get(leaf_id)
        if not target or leaf_id in self._wled_manually_overridden:
            return False

        now_mono = time.monotonic()
        if now_mono - target["applied_at"] < WLED_AUTO_HEAL_SETTLE_GRACE_SEC:
            return False

        light_st = self.hass.states.get(leaf_id)
        if not light_st or light_st.state in ("unavailable", "unknown"):
            return False

        reason = self._detect_wled_drift(leaf_id, target)
        self._wled_was_unavailable.discard(leaf_id)
        if not reason:
            return False

        history = [ts for ts in self._wled_heal_history.get(leaf_id, []) if now_mono - ts < 3600.0]
        self._wled_heal_history[leaf_id] = history
        if history and (now_mono - history[-1]) < WLED_AUTO_HEAL_COOLDOWN_SEC:
            _LOGGER.debug(
                "PassableSmartLighting: WLED Auto-Heal cooldown active for '%s'; skipping (%s).",
                leaf_id,
                reason,
            )
            return False
        if len(history) >= WLED_AUTO_HEAL_MAX_PER_HOUR:
            _LOGGER.warning(
                "PassableSmartLighting: WLED Auto-Heal reached %d heals/hour cap for '%s' (controller may be reboot-looping); pausing auto-heal.",
                WLED_AUTO_HEAL_MAX_PER_HOUR,
                leaf_id,
            )
            return False

        target["applied_at"] = now_mono
        ctx = Context()
        self.engine.register_engine_context(ctx.id, ttl_sec=30.0)
        _LOGGER.info(
            "PassableSmartLighting: WLED Auto-Heal restoring '%s' (%s).",
            leaf_id,
            reason,
        )
        res = await self.async_apply_wled_theme(
            leaf_id, target["cfg"], context=ctx, record_expected=False
        )
        if not res.get("success", True):
            return False

        history.append(now_mono)
        self._wled_heal_history[leaf_id] = history
        self._wled_auto_heal_count += 1
        self._wled_last_healed = {
            "entity_id": leaf_id,
            "reason": reason,
            "timestamp": dt_util.now().isoformat(),
        }
        self._update_entities()
        return True

    def stop(self) -> None:
        """Clean up listeners on unload."""
        self._clear_wled_auto_heal_state()
        for unsub in self._unsub_listeners:
            try:
                unsub()
            except Exception:
                pass
        self._unsub_listeners.clear()
        if self._midnight_unsub:
            try:
                self._midnight_unsub()
            except Exception:
                pass
            self._midnight_unsub = None
        if self._solar_unsub:
            try:
                self._solar_unsub()
            except Exception:
                pass
            self._solar_unsub = None
        if self._preview_unsub:
            try:
                self._preview_unsub()
            except Exception:
                pass
            self._preview_unsub = None
