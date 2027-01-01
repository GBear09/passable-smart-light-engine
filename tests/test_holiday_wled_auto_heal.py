"""Unit tests for Holiday WLED Auto-Heal refresh/apply fixes and calm NYE themes."""

from __future__ import annotations

import asyncio
import datetime as dt_mod
import os
import sys
import time
import types
import unittest
from typing import Any, Callable, Dict, List, Optional


def _ensure_ha_stubs() -> None:
    """Install lightweight Home Assistant stubs without skipping missing submodules."""
    ha = sys.modules.setdefault("homeassistant", types.ModuleType("homeassistant"))
    _ = ha

    if "homeassistant.const" not in sys.modules:
        const_mod = types.ModuleType("homeassistant.const")
        const_mod.ATTR_ENTITY_ID = "entity_id"
        const_mod.CONF_ENTITY_ID = "entity_id"
        const_mod.STATE_ON = "on"
        const_mod.EVENT_HOMEASSISTANT_STARTED = "homeassistant_started"
        const_mod.EVENT_HOMEASSISTANT_STOP = "homeassistant_stop"
        sys.modules["homeassistant.const"] = const_mod

    if "homeassistant.core" not in sys.modules:
        core_mod = types.ModuleType("homeassistant.core")

        class Context:
            _counter = 0

            def __init__(
                self,
                user_id: Optional[str] = None,
                parent_id: Optional[str] = None,
                id: Optional[str] = None,
            ) -> None:
                Context._counter += 1
                self.id = id or f"ctx_{Context._counter}"
                self.user_id = user_id
                self.parent_id = parent_id

        class Event:
            def __init__(
                self,
                event_type: str,
                data: Optional[Dict[str, Any]] = None,
                context: Optional[Context] = None,
            ) -> None:
                self.event_type = event_type
                self.data = data or {}
                self.context = context or Context()

        class State:
            def __init__(
                self,
                entity_id: str,
                state: str,
                attributes: Optional[Dict[str, Any]] = None,
                last_updated: Optional[dt_mod.datetime] = None,
                last_changed: Optional[dt_mod.datetime] = None,
            ) -> None:
                self.entity_id = entity_id
                self.state = state
                self.attributes = dict(attributes or {})
                now = dt_mod.datetime.now(dt_mod.timezone.utc)
                self.last_updated = last_updated or now
                self.last_changed = last_changed or now
                self.last_updated_timestamp = self.last_updated.timestamp()

        core_mod.CALLBACK_TYPE = Callable[[], None]
        core_mod.Context = Context
        core_mod.Event = Event
        core_mod.HomeAssistant = object
        core_mod.State = State
        core_mod.callback = lambda fn: fn
        sys.modules["homeassistant.core"] = core_mod

    if "homeassistant.helpers" not in sys.modules:
        sys.modules["homeassistant.helpers"] = types.ModuleType("homeassistant.helpers")

    if "homeassistant.helpers.event" not in sys.modules:
        event_mod = types.ModuleType("homeassistant.helpers.event")
        event_mod.async_call_later = lambda hass, delay, action: hass._schedule_call_later(delay, action)
        event_mod.async_track_state_change_event = (
            lambda hass, entity_ids, action: hass._register_state_listener(entity_ids, action)
        )
        event_mod.async_track_point_in_time = lambda hass, action, point: (lambda: None)
        event_mod.async_track_time_change = lambda hass, action, **kw: (lambda: None)
        event_mod.async_track_time_interval = lambda hass, action, interval: (lambda: None)
        sys.modules["homeassistant.helpers.event"] = event_mod

    if "homeassistant.helpers.storage" not in sys.modules:
        storage_mod = types.ModuleType("homeassistant.helpers.storage")

        class Store:
            def __init__(self, hass: Any, version: int, key: str) -> None:
                self.hass = hass
                self.version = version
                self.key = key
                self._data: Any = None

            async def async_load(self) -> Any:
                return self._data

            async def async_save(self, data: Any) -> None:
                self._data = data

            def async_delay_save(self, data_func: Callable[[], Any], delay: float = 0.0) -> None:
                self._data = data_func()

        storage_mod.Store = Store
        sys.modules["homeassistant.helpers.storage"] = storage_mod

    if "homeassistant.helpers.entity_registry" not in sys.modules:
        er_mod = types.ModuleType("homeassistant.helpers.entity_registry")

        class _FakeEntityRegistry:
            def __init__(self) -> None:
                self.entities: Dict[str, Any] = {}

            def async_get(self, entity_id: str) -> Any:
                return self.entities.get(entity_id)

        er_mod.async_get = lambda hass: getattr(hass, "_entity_registry", _FakeEntityRegistry())
        sys.modules["homeassistant.helpers.entity_registry"] = er_mod

    if "homeassistant.components" not in sys.modules:
        sys.modules["homeassistant.components"] = types.ModuleType("homeassistant.components")
    if "homeassistant.components.recorder" not in sys.modules:
        recorder_mod = types.ModuleType("homeassistant.components.recorder")
        recorder_mod.get_instance = lambda hass: None
        sys.modules["homeassistant.components.recorder"] = recorder_mod
    if "homeassistant.components.recorder.history" not in sys.modules:
        history_mod = types.ModuleType("homeassistant.components.recorder.history")
        history_mod.get_significant_states = lambda *a, **kw: {}
        sys.modules["homeassistant.components.recorder.history"] = history_mod

    if "homeassistant.util" not in sys.modules:
        sys.modules["homeassistant.util"] = types.ModuleType("homeassistant.util")
    if "homeassistant.util.dt" not in sys.modules:
        dt_util = types.ModuleType("homeassistant.util.dt")
        dt_util.utcnow = lambda: dt_mod.datetime.now(dt_mod.timezone.utc)
        dt_util.now = lambda: dt_mod.datetime.now(dt_mod.timezone.utc)
        dt_util.as_utc = lambda d: d if d.tzinfo else d.replace(tzinfo=dt_mod.timezone.utc)
        dt_util.as_local = lambda d: d if d.tzinfo else d.replace(tzinfo=dt_mod.timezone.utc)
        dt_util.start_of_local_day = lambda d: d.replace(
            hour=0, minute=0, second=0, microsecond=0, tzinfo=dt_mod.timezone.utc
        )
        dt_util.utc_from_timestamp = lambda ts: dt_mod.datetime.fromtimestamp(ts, tz=dt_mod.timezone.utc)

        def _parse_datetime(raw: str) -> Optional[dt_mod.datetime]:
            try:
                return dt_mod.datetime.fromisoformat(str(raw).replace("Z", "+00:00"))
            except Exception:
                return None

        dt_util.parse_datetime = _parse_datetime
        sys.modules["homeassistant.util.dt"] = dt_util


_ensure_ha_stubs()

REPO_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if REPO_ROOT not in sys.path:
    sys.path.insert(0, REPO_ROOT)

PKG_DIR = os.path.join(REPO_ROOT, "custom_components", "passable_smart_light_engine")
for _pkg_name, _pkg_path in (
    ("custom_components", os.path.join(REPO_ROOT, "custom_components")),
    ("custom_components.passable_smart_light_engine", PKG_DIR),
):
    if _pkg_name not in sys.modules:
        _pkg = types.ModuleType(_pkg_name)
        _pkg.__path__ = [_pkg_path]
        sys.modules[_pkg_name] = _pkg

from homeassistant.core import Context, State
from homeassistant.util import dt as ha_dt

from custom_components.passable_smart_light_engine.const import (
    CONF_EXTERIOR_DUSK_TO_DAWN_ENABLED,
    CONF_EXTERIOR_LIGHTS,
    CONF_HOLIDAY_DECORATIONS_ENABLED,
    CONF_HOLIDAY_GLOBAL_LIGHTS,
    CONF_HOLIDAY_LIGHTING_ENABLED,
    CONF_WLED_AUTO_HEAL_ENABLED,
    LIGHT_MODE_COLOR_TEMP,
    LIGHT_MODE_EFFECT,
    WLED_HOLIDAY_THEMES,
)
from custom_components.passable_smart_light_engine.holiday_lighting import (
    HolidayLightingCoordinator,
    HolidayStore,
)

WLED_GROUP = "light.permanent_outdoor_lights"
WLED_LEFT = "light.light_string_left_side"
WLED_RIGHT = "light.light_string_right_side"


class _FakeRegEntry:
    def __init__(
        self,
        entity_id: str,
        *,
        domain: str,
        platform: str,
        device_id: str,
        unique_id: str = "",
        labels: Optional[List[str]] = None,
    ) -> None:
        self.entity_id = entity_id
        self.domain = domain
        self.platform = platform
        self.device_id = device_id
        self.unique_id = unique_id
        self.disabled = False
        self.labels = set(labels or [])


class _FakeEntityRegistry:
    def __init__(self, entries: List[_FakeRegEntry]) -> None:
        self.entities: Dict[str, _FakeRegEntry] = {e.entity_id: e for e in entries}

    def async_get(self, entity_id: str) -> Optional[_FakeRegEntry]:
        return self.entities.get(entity_id)


class _FakeStates:
    def __init__(self, hass: "_FakeHass") -> None:
        self._hass = hass
        self._states: Dict[str, State] = {}

    def get(self, entity_id: str) -> Optional[State]:
        return self._states.get(entity_id)

    def async_all(self, domain: Optional[str] = None) -> List[State]:
        if domain is None:
            return list(self._states.values())
        return [s for eid, s in self._states.items() if eid.startswith(f"{domain}.")]

    def set(self, entity_id: str, state: str, attributes: Optional[Dict[str, Any]] = None) -> State:
        st = State(entity_id, state, attributes or {})
        self._states[entity_id] = st
        return st


class _FakeServices:
    def __init__(self, hass: "_FakeHass") -> None:
        self._hass = hass
        self.calls: List[Dict[str, Any]] = []

    def has_service(self, domain: str, service: str) -> bool:
        return True

    async def async_call(
        self,
        domain: str,
        service: str,
        service_data: Optional[Dict[str, Any]] = None,
        *,
        target: Optional[Dict[str, Any]] = None,
        context: Optional[Context] = None,
    ) -> None:
        data = dict(service_data or {})
        self.calls.append({"domain": domain, "service": service, "data": data, "context": context})
        raw_eid = data.get("entity_id")
        eids = [raw_eid] if isinstance(raw_eid, str) else list(raw_eid or [])
        for eid in eids:
            # Fan out light group calls to member lights to mirror HA's light group behavior
            cur = self._hass.states.get(eid)
            member_ids = cur.attributes.get("entity_id") if cur else None
            targets = list(member_ids) if isinstance(member_ids, list) else [eid]
            for tid in targets:
                tcur = self._hass.states.get(tid)
                attrs = dict(tcur.attributes) if tcur else {}
                if domain == "light" and service == "turn_on":
                    if "brightness_pct" in data:
                        attrs["brightness"] = int(round(float(data["brightness_pct"]) * 2.55))
                    if "effect" in data:
                        attrs["effect"] = data["effect"]
                    if "rgbww_color" in data or "rgb_color" in data:
                        attrs["color_mode"] = "rgbww"
                    elif "color_temp_kelvin" in data:
                        attrs["color_mode"] = "color_temp"
                        attrs["color_temp_kelvin"] = int(data["color_temp_kelvin"])
                    self._hass.states.set(tid, "on", attrs)
                elif domain == "light" and service == "turn_off":
                    self._hass.states.set(tid, "off", attrs)
                elif domain == "select" and service == "select_option":
                    self._hass.states.set(tid, str(data.get("option", "")), attrs)
                elif domain == "number" and service == "set_value":
                    self._hass.states.set(tid, str(data.get("value", "")), attrs)


class _FakeHass:
    def __init__(self, entries: List[_FakeRegEntry]) -> None:
        self.states = _FakeStates(self)
        self.services = _FakeServices(self)
        self._entity_registry = _FakeEntityRegistry(entries)
        self.timers: List[Dict[str, Any]] = []
        self.listeners: List[Callable[[Any], Any]] = []
        self.tasks: List[asyncio.Task[Any]] = []

    def _schedule_call_later(self, delay: float, action: Callable[[Any], Any]) -> Callable[[], None]:
        rec = {"delay": delay, "action": action, "cancelled": False}
        self.timers.append(rec)

        def _cancel() -> None:
            rec["cancelled"] = True

        return _cancel

    def _register_state_listener(self, entity_ids: List[str], action: Callable[[Any], Any]) -> Callable[[], None]:
        self.listeners.append(action)

        def _unsub() -> None:
            if action in self.listeners:
                self.listeners.remove(action)

        return _unsub

    def async_create_task(self, coro: Any) -> asyncio.Task[Any]:
        task = asyncio.get_running_loop().create_task(coro)
        self.tasks.append(task)
        return task


class _FakeEngine:
    def __init__(self) -> None:
        self.contexts: set[str] = set()
        self.is_outage_outside_shutoff_active = False

    def register_engine_context(self, ctx_id: str, ttl_sec: float = 30.0) -> None:
        self.contexts.add(ctx_id)

    def is_engine_context(self, ctx: Any) -> bool:
        return bool(ctx and ctx.id in self.contexts)

    def is_simulating_presence(self, entity_id: str) -> bool:
        return False

    def notify_summary_listeners(self) -> None:
        pass


def _make_nye_holiday(
    *,
    effect: str,
    palette: str,
    speed: float,
    intensity: float,
    start_date: str = "12-31",
    end_date: str = "01-01",
    enabled: bool = True,
) -> Dict[str, Any]:
    return {
        "id": "new_years_eve",
        "name": "New Year's Eve",
        "enabled": enabled,
        "start_date": start_date,
        "end_date": end_date,
        "icon": "mdi:party-popper",
        "phrase": "Happy New Year!",
        "theme_color": "#FFD700",
        "light_mode": "rgb",
        "rgb_color": [255, 215, 0],
        "color_temp_kelvin": 2500,
        "brightness_pct": 100,
        "decorations_on": False,
        "participating_lights": [],
        "participating_decorations": [],
        "light_overrides": {
            WLED_GROUP: {
                "light_mode": LIGHT_MODE_EFFECT,
                "effect": effect,
                "wled_palette": palette,
                "effect_speed": speed,
                "effect_intensity": intensity,
                "brightness_pct": 100,
                "rgb_color": [255, 215, 0],
            }
        },
    }


def _build_coordinator_env() -> tuple[_FakeHass, HolidayStore, HolidayLightingCoordinator]:
    entries = [
        _FakeRegEntry(WLED_LEFT, domain="light", platform="wled", device_id="dev_left", unique_id="left_0"),
        _FakeRegEntry(
            "select.light_string_left_side_color_palette",
            domain="select",
            platform="wled",
            device_id="dev_left",
            unique_id="left_palette_0",
        ),
        _FakeRegEntry(
            "number.light_string_left_side_speed",
            domain="number",
            platform="wled",
            device_id="dev_left",
            unique_id="left_speed_0",
        ),
        _FakeRegEntry(
            "number.light_string_left_side_intensity",
            domain="number",
            platform="wled",
            device_id="dev_left",
            unique_id="left_intensity_0",
        ),
        _FakeRegEntry(WLED_RIGHT, domain="light", platform="wled", device_id="dev_right", unique_id="right_0"),
        _FakeRegEntry(
            "select.light_string_right_side_color_palette",
            domain="select",
            platform="wled",
            device_id="dev_right",
            unique_id="right_palette_0",
        ),
        _FakeRegEntry(
            "number.light_string_right_side_speed",
            domain="number",
            platform="wled",
            device_id="dev_right",
            unique_id="right_speed_0",
        ),
        _FakeRegEntry(
            "number.light_string_right_side_intensity",
            domain="number",
            platform="wled",
            device_id="dev_right",
            unique_id="right_intensity_0",
        ),
    ]
    hass = _FakeHass(entries)
    hass.states.set("sun.sun", "below_horizon")
    hass.states.set(
        WLED_GROUP,
        "on",
        {
            "entity_id": [WLED_LEFT, WLED_RIGHT],
            "supported_color_modes": ["color_temp", "rgbww"],
            "color_mode": "rgbww",
            "brightness": 255,
            "effect": "Solid",
            "effect_list": ["Solid", "Aurora", "Colorwaves", "Twinklefox", "Flow", "Fireworks Starburst", "Glitter"],
        },
    )
    for lid in (WLED_LEFT, WLED_RIGHT):
        hass.states.set(
            lid,
            "on",
            {
                "supported_color_modes": ["color_temp", "rgbww"],
                "color_mode": "rgbww",
                "brightness": 255,
                "effect": "Solid",
                "effect_list": ["Solid", "Aurora", "Colorwaves", "Twinklefox", "Flow", "Fireworks Starburst", "Glitter"],
            },
        )
    for side in ("left", "right"):
        hass.states.set(
            f"select.light_string_{side}_color_palette",
            "Default",
            {"options": ["Default", "Party", "Yelblu Hot", "Vintage", "* Colors 1&2"]},
        )
        hass.states.set(f"number.light_string_{side}_speed", "128")
        hass.states.set(f"number.light_string_{side}_intensity", "128")

    store = HolidayStore(hass)
    store.update_options(
        {
            CONF_EXTERIOR_DUSK_TO_DAWN_ENABLED: True,
            CONF_EXTERIOR_LIGHTS: [WLED_GROUP],
            CONF_HOLIDAY_GLOBAL_LIGHTS: [WLED_GROUP],
            CONF_HOLIDAY_LIGHTING_ENABLED: True,
            CONF_HOLIDAY_DECORATIONS_ENABLED: False,
            CONF_WLED_AUTO_HEAL_ENABLED: True,
        }
    )
    store._data["holidays"] = {
        "new_years_eve": _make_nye_holiday(
            effect="Fireworks Starburst", palette="Party", speed=140.0, intensity=190.0
        ),
        "halloween": {
            "id": "halloween",
            "name": "Halloween",
            "enabled": True,
            "start_date": "10-01",
            "end_date": "10-31",
            "light_mode": LIGHT_MODE_EFFECT,
            "effect": "Fire 2012",
            "wled_palette": "Fire",
            "brightness_pct": 100,
            "decorations_on": False,
            "participating_lights": [],
            "participating_decorations": [],
            "light_overrides": {},
        },
    }
    coord = HolidayLightingCoordinator(hass, _FakeEngine(), store)
    coord._active_holiday = store.holidays["new_years_eve"]
    return hass, store, coord


class TestHolidayWledAutoHeal(unittest.IsolatedAsyncioTestCase):
    def setUp(self) -> None:
        self._orig_now = ha_dt.now
        ha_dt.now = lambda: dt_mod.datetime(2026, 12, 31, 22, 0, 0, tzinfo=dt_mod.timezone.utc)

    def tearDown(self) -> None:
        ha_dt.now = self._orig_now

    async def test_refresh_after_active_holiday_edit_updates_auto_heal_targets(self) -> None:
        hass, store, coord = _build_coordinator_env()
        await coord.async_turn_on_holiday_lighting()

        self.assertEqual(coord._wled_expected_targets[WLED_LEFT]["expected_effect"], "Fireworks Starburst")
        self.assertEqual(coord._wled_expected_targets[WLED_RIGHT]["expected_effect"], "Fireworks Starburst")

        # User edits active New Year's Eve holiday to Festive Aurora and refreshes
        store.set_holiday(
            "new_years_eve",
            _make_nye_holiday(effect="Aurora", palette="Party", speed=65.0, intensity=140.0),
        )
        await coord.async_refresh_after_catalog_change(changed_holiday_id="new_years_eve")

        for lid in (WLED_LEFT, WLED_RIGHT):
            target = coord._wled_expected_targets[lid]
            self.assertEqual(target["expected_effect"], "Aurora")
            self.assertEqual(target["expected_palette"], "Party")
            self.assertEqual(target["expected_speed"], 65.0)
            self.assertEqual(target["expected_intensity"], 140.0)
            # Bypass settle grace and verify Aurora shows NO drift
            target["applied_at"] = time.monotonic() - 30.0
            self.assertFalse(await coord._async_check_and_heal_wled_leaf(lid))

        # Simulate right-side WLED rebooting to Solid; Auto-Heal restores Aurora, NOT Fireworks Starburst
        hass.services.calls.clear()
        hass.states.set(
            WLED_RIGHT,
            "on",
            {
                **hass.states.get(WLED_RIGHT).attributes,
                "effect": "Solid",
                "color_mode": "color_temp",
            },
        )
        healed = await coord._async_check_and_heal_wled_leaf(WLED_RIGHT)
        self.assertTrue(healed)
        self.assertEqual(hass.states.get(WLED_RIGHT).attributes["effect"], "Aurora")
        self.assertEqual(hass.states.get("number.light_string_right_side_speed").state, "65.0")
        self.assertEqual(hass.states.get("number.light_string_right_side_intensity").state, "140.0")

    async def test_apply_holiday_with_explicit_object_is_permanent_and_ends_preview(self) -> None:
        hass, store, coord = _build_coordinator_env()
        await coord.async_turn_on_holiday_lighting()

        # Start a temporary 60s preview first
        await coord.async_preview_holiday("halloween", duration_sec=60)
        self.assertIsNotNone(coord._preview_holiday)
        self.assertIsNotNone(coord._preview_unsub)
        preview_timer = hass.timers[-1]
        self.assertEqual(coord._wled_expected_targets[WLED_RIGHT]["expected_effect"], "Fireworks Starburst")

        # Now permanently apply a holiday object (matching ws_apply_holiday / apply_holiday_lighting)
        aurora_holiday = _make_nye_holiday(effect="Aurora", palette="Party", speed=65.0, intensity=140.0)
        store.set_holiday("new_years_eve", aurora_holiday)
        await coord.async_turn_on_holiday_lighting(preview_holiday=aurora_holiday, is_preview=False)

        self.assertIsNone(coord._preview_holiday)
        self.assertIsNone(coord._preview_unsub)
        self.assertTrue(preview_timer["cancelled"])
        self.assertEqual(coord._wled_expected_targets[WLED_LEFT]["expected_effect"], "Aurora")
        self.assertEqual(coord._wled_expected_targets[WLED_RIGHT]["expected_effect"], "Aurora")
        self.assertEqual(coord._wled_expected_targets[WLED_RIGHT]["expected_speed"], 65.0)
        self.assertEqual(coord._wled_expected_targets[WLED_RIGHT]["expected_intensity"], 140.0)

    async def test_preview_holiday_preserves_expected_targets_and_revert_reactuates(self) -> None:
        hass, store, coord = _build_coordinator_env()
        await coord.async_turn_on_holiday_lighting()

        await coord.async_preview_holiday("halloween", duration_sec=60)
        self.assertEqual(coord._wled_expected_targets[WLED_LEFT]["expected_effect"], "Fireworks Starburst")
        self.assertEqual(hass.states.get(WLED_LEFT).attributes["effect"], "Fire 2012")

        # Trigger preview revert callback
        revert_timer = hass.timers[-1]
        revert_timer["action"](None)
        if hass.tasks:
            await asyncio.gather(*hass.tasks)
            hass.tasks.clear()

        self.assertIsNone(coord._preview_holiday)
        self.assertEqual(hass.states.get(WLED_LEFT).attributes["effect"], "Fireworks Starburst")
        self.assertEqual(hass.states.get(WLED_RIGHT).attributes["effect"], "Fireworks Starburst")

    async def test_unrelated_holiday_edit_does_not_reactuate_active_lights(self) -> None:
        hass, store, coord = _build_coordinator_env()
        await coord.async_turn_on_holiday_lighting()
        hass.services.calls.clear()

        updated_halloween = dict(store.holidays["halloween"], effect="Lightning")
        store.set_holiday("halloween", updated_halloween)
        await coord.async_refresh_after_catalog_change(changed_holiday_id="halloween")

        self.assertEqual(hass.services.calls, [])
        self.assertEqual(coord._wled_expected_targets[WLED_LEFT]["expected_effect"], "Fireworks Starburst")

    async def test_deleting_active_holiday_reverts_to_baseline_and_updates_auto_heal(self) -> None:
        hass, store, coord = _build_coordinator_env()
        await coord.async_turn_on_holiday_lighting()

        store.delete_holiday("new_years_eve")
        await coord.async_refresh_after_catalog_change(changed_holiday_id="new_years_eve")

        self.assertTrue(coord.is_baseline_active)
        self.assertFalse(coord.is_holiday_active_now)
        self.assertEqual(coord._wled_expected_targets[WLED_LEFT]["mode"], LIGHT_MODE_COLOR_TEMP)
        self.assertEqual(coord._wled_expected_targets[WLED_LEFT]["expected_effect"], "Solid")

    def test_calm_nye_themes_present_in_catalog(self) -> None:
        by_id = {t["id"]: t for t in WLED_HOLIDAY_THEMES}
        expected = {
            "nye_festive_aurora": ("Aurora", "Party", 65, 140),
            "nye_champagne_midnight_waves": ("Colorwaves", "Yelblu Hot", 65, 130),
            "nye_soft_champagne_starlight": ("Twinklefox", "Vintage", 55, 135),
            "nye_gold_warm_white_glide": ("Flow", "* Colors 1&2", 60, 140),
        }
        for tid, (eff, pal, spd, inten) in expected.items():
            self.assertIn(tid, by_id)
            theme = by_id[tid]
            self.assertIn("new_years_eve", theme["holiday_ids"])
            self.assertEqual(theme["light_mode"], LIGHT_MODE_EFFECT)
            self.assertEqual(theme["effect"], eff)
            self.assertEqual(theme["wled_palette"], pal)
            self.assertEqual(theme["effect_speed"], spd)
            self.assertEqual(theme["effect_intensity"], inten)


if __name__ == "__main__":
    unittest.main()
