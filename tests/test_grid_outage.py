"""Unit tests for Grid Outage Energy Conservation (GridOutageCoordinator & Engine)."""

from __future__ import annotations

import asyncio
import datetime as dt_mod
import os
import sys
import types
import unittest
from typing import Any, Callable, Dict, List, Optional


def _install_ha_stubs() -> None:
    """Install lightweight Home Assistant stubs so integration modules import standalone."""
    if "homeassistant" in sys.modules:
        return

    ha = types.ModuleType("homeassistant")
    sys.modules["homeassistant"] = ha

    const_mod = types.ModuleType("homeassistant.const")
    const_mod.ATTR_ENTITY_ID = "entity_id"
    const_mod.CONF_ENTITY_ID = "entity_id"
    const_mod.STATE_ON = "on"
    const_mod.EVENT_HOMEASSISTANT_STARTED = "homeassistant_started"
    const_mod.EVENT_HOMEASSISTANT_STOP = "homeassistant_stop"
    sys.modules["homeassistant.const"] = const_mod

    core_mod = types.ModuleType("homeassistant.core")

    class Context:
        _counter = 0

        def __init__(self, user_id: Optional[str] = None, parent_id: Optional[str] = None, id: Optional[str] = None) -> None:
            Context._counter += 1
            self.id = id or f"ctx_{Context._counter}"
            self.user_id = user_id
            self.parent_id = parent_id

    class Event:
        def __init__(self, event_type: str, data: Optional[Dict[str, Any]] = None, context: Optional[Context] = None) -> None:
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

    helpers_mod = types.ModuleType("homeassistant.helpers")
    sys.modules["homeassistant.helpers"] = helpers_mod

    event_mod = types.ModuleType("homeassistant.helpers.event")

    def async_call_later(hass: Any, delay: float, action: Callable[[Any], Any]) -> Callable[[], None]:
        return hass._schedule_call_later(delay, action)

    def async_track_state_change_event(
        hass: Any, entity_ids: List[str], action: Callable[[Event], Any]
    ) -> Callable[[], None]:
        return hass._register_state_listener(entity_ids, action)

    def async_track_point_in_time(hass: Any, action: Callable[[Any], Any], point: Any) -> Callable[[], None]:
        return lambda: None

    def async_track_time_change(hass: Any, action: Callable[[Any], Any], **kwargs: Any) -> Callable[[], None]:
        return lambda: None

    def async_track_time_interval(hass: Any, action: Callable[[Any], Any], interval: Any) -> Callable[[], None]:
        return lambda: None

    event_mod.async_call_later = async_call_later
    event_mod.async_track_state_change_event = async_track_state_change_event
    event_mod.async_track_point_in_time = async_track_point_in_time
    event_mod.async_track_time_change = async_track_time_change
    event_mod.async_track_time_interval = async_track_time_interval
    sys.modules["homeassistant.helpers.event"] = event_mod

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

    er_mod = types.ModuleType("homeassistant.helpers.entity_registry")

    class _FakeEntityRegistry:
        def __init__(self) -> None:
            self.entities: Dict[str, Any] = {}

        def async_get(self, entity_id: str) -> Any:
            return self.entities.get(entity_id)

    er_mod.async_get = lambda hass: getattr(hass, "_entity_registry", _FakeEntityRegistry())
    sys.modules["homeassistant.helpers.entity_registry"] = er_mod

    components_mod = types.ModuleType("homeassistant.components")
    sys.modules["homeassistant.components"] = components_mod
    recorder_mod = types.ModuleType("homeassistant.components.recorder")
    recorder_mod.get_instance = lambda hass: None
    sys.modules["homeassistant.components.recorder"] = recorder_mod
    history_mod = types.ModuleType("homeassistant.components.recorder.history")
    history_mod.get_significant_states = lambda *a, **kw: {}
    sys.modules["homeassistant.components.recorder.history"] = history_mod

    util_mod = types.ModuleType("homeassistant.util")
    sys.modules["homeassistant.util"] = util_mod
    dt_util = types.ModuleType("homeassistant.util.dt")
    dt_util.utcnow = lambda: dt_mod.datetime.now(dt_mod.timezone.utc)
    dt_util.now = lambda: dt_mod.datetime.now(dt_mod.timezone.utc)
    dt_util.as_utc = lambda d: d if d.tzinfo else d.replace(tzinfo=dt_mod.timezone.utc)
    dt_util.as_local = lambda d: d if d.tzinfo else d.replace(tzinfo=dt_mod.timezone.utc)
    dt_util.start_of_local_day = lambda d: d.replace(hour=0, minute=0, second=0, microsecond=0, tzinfo=dt_mod.timezone.utc)
    dt_util.utc_from_timestamp = lambda ts: dt_mod.datetime.fromtimestamp(ts, tz=dt_mod.timezone.utc)

    def _parse_datetime(raw: str) -> Optional[dt_mod.datetime]:
        try:
            return dt_mod.datetime.fromisoformat(str(raw).replace("Z", "+00:00"))
        except Exception:
            return None

    dt_util.parse_datetime = _parse_datetime
    sys.modules["homeassistant.util.dt"] = dt_util


_install_ha_stubs()

REPO_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if REPO_ROOT not in sys.path:
    sys.path.insert(0, REPO_ROOT)

# Register package namespaces without executing __init__.py (which imports full HA setup/voluptuous)
PKG_DIR = os.path.join(REPO_ROOT, "custom_components", "passable_smart_light_engine")
for _pkg_name, _pkg_path in (
    ("custom_components", os.path.join(REPO_ROOT, "custom_components")),
    ("custom_components.passable_smart_light_engine", PKG_DIR),
):
    if _pkg_name not in sys.modules:
        _pkg = types.ModuleType(_pkg_name)
        _pkg.__path__ = [_pkg_path]
        sys.modules[_pkg_name] = _pkg

from homeassistant.core import Context, Event, State

from custom_components.passable_smart_light_engine.const import (
    CONF_CIRCADIAN_ENABLED,
    CONF_LATE_NIGHT_CONDITION_TYPE,
    CONF_LATE_NIGHT_ENABLED,
    CONF_LATE_NIGHT_PCT,
    CONF_LATE_NIGHT_START_TIME,
    CONF_LATE_NIGHT_STOP_TIME,
    CONF_LIGHT_ENTITY,
    CONF_LUX_SENSOR,
    CONF_MEDIA_ENTITIES,
    CONF_MEDIA_RESPECT_AMBIENT_LUX,
    CONF_MEDIA_SEED_PCT,
    CONF_NOTIFICATION_LIGHT_ENABLED,
    CONF_NOTIFICATION_LIGHT_ENTITY,
    CONF_OUTAGE_ALLOW_MANUAL_OVERRIDE,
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
    CONF_OUTAGE_TURN_OFF_OUTSIDE_LIGHTS,
    CONF_POWER_GRID_ENTITY,
    CONF_PRESENCE_ENTITIES,
    CONF_ROOM_ID,
    CONF_SECONDARY_LIGHTS,
    CONF_TARGET_LUX,
    LATE_NIGHT_MODE_FIXED_TIME,
)
from custom_components.passable_smart_light_engine.engine import (
    PassableLightingEngine,
    RoomController,
    compute_engine_summary,
)
from custom_components.passable_smart_light_engine.grid_outage import (
    GridOutageCoordinator,
    is_grid_state_offline,
    is_light_dimmable,
)
from custom_components.passable_smart_light_engine.holiday_lighting import (
    HolidayLightingCoordinator,
    HolidayStore,
)
from custom_components.passable_smart_light_engine.presence_simulation import (
    PresenceSimulationCoordinator,
    SimulationEvent,
)
from custom_components.passable_smart_light_engine.storage import LearningDataStore


class FakeStates:
    def __init__(self, hass: "FakeHass") -> None:
        self._hass = hass
        self._states: Dict[str, State] = {}

    def get(self, entity_id: str) -> Optional[State]:
        return self._states.get(entity_id)

    def async_all(self, domain: Optional[str] = None) -> List[State]:
        if domain is None:
            return list(self._states.values())
        return [s for eid, s in self._states.items() if eid.startswith(f"{domain}.")]

    def set(
        self,
        entity_id: str,
        state: str,
        attributes: Optional[Dict[str, Any]] = None,
        *,
        context: Optional[Context] = None,
        fire: bool = False,
    ) -> State:
        old = self._states.get(entity_id)
        new = State(entity_id, state, attributes or {})
        self._states[entity_id] = new
        if fire:
            evt = Event(
                "state_changed",
                {"entity_id": entity_id, "old_state": old, "new_state": new},
                context=context or Context(),
            )
            self._hass._dispatch_state_event(entity_id, evt)
        return new


class FakeServices:
    def __init__(self, hass: "FakeHass") -> None:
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
        self.calls.append(
            {
                "domain": domain,
                "service": service,
                "data": data,
                "target": target,
                "context": context,
            }
        )
        # Reflect light/switch changes in FakeStates so follow-up checks see updated state
        raw_eid = data.get("entity_id")
        eids = [raw_eid] if isinstance(raw_eid, str) else list(raw_eid or [])
        for eid in eids:
            cur = self._hass.states.get(eid)
            attrs = dict(cur.attributes) if cur else {}
            if domain == "light" and service == "turn_on":
                if "brightness_pct" in data:
                    attrs["brightness"] = int(round((float(data["brightness_pct"]) / 100.0) * 255.0))
                elif "brightness" in data:
                    attrs["brightness"] = int(data["brightness"])
                if "color_temp_kelvin" in data:
                    attrs["color_temp_kelvin"] = int(data["color_temp_kelvin"])
                if "rgb_color" in data:
                    attrs["rgb_color"] = list(data["rgb_color"])
                self._hass.states.set(eid, "on", attrs, context=context)
            elif domain in ("light", "homeassistant", "switch") and service == "turn_off":
                if cur and cur.state == "on":
                    self._hass.states.set(eid, "off", attrs, context=context)


class FakeHass:
    def __init__(self) -> None:
        self.states = FakeStates(self)
        self.services = FakeServices(self)
        self.data: Dict[str, Any] = {}
        self._listeners: Dict[str, List[Callable[[Event], Any]]] = {}
        self._scheduled: List[Callable[[Any], Any]] = []
        self._tasks: List[asyncio.Task[Any]] = []
        self._entity_registry = types.SimpleNamespace(entities={}, async_get=lambda eid: None)

    def _register_state_listener(
        self, entity_ids: List[str], cb: Callable[[Event], Any]
    ) -> Callable[[], None]:
        for eid in entity_ids:
            self._listeners.setdefault(eid, []).append(cb)

        def _unsub() -> None:
            for eid in entity_ids:
                lst = self._listeners.get(eid)
                if lst and cb in lst:
                    lst.remove(cb)

        return _unsub

    def _dispatch_state_event(self, entity_id: str, evt: Event) -> None:
        for cb in list(self._listeners.get(entity_id, [])):
            cb(evt)

    def _schedule_call_later(self, delay: float, action: Callable[[Any], Any]) -> Callable[[], None]:
        self._scheduled.append(action)

        def _cancel() -> None:
            if action in self._scheduled:
                self._scheduled.remove(action)

        return _cancel

    async def flush_scheduled(self) -> None:
        """Fire all currently queued call_later callbacks and await created tasks."""
        callbacks = list(self._scheduled)
        self._scheduled.clear()
        for cb in callbacks:
            cb(None)
        await self.drain_tasks()

    def async_create_task(self, coro: Any) -> asyncio.Task[Any]:
        task = asyncio.create_task(coro)
        self._tasks.append(task)
        return task

    async def drain_tasks(self) -> None:
        while self._tasks:
            pending = list(self._tasks)
            self._tasks.clear()
            await asyncio.gather(*pending)

    async def async_add_executor_job(self, func: Callable[..., Any], *args: Any) -> Any:
        return func(*args)


def _brightness_for_pct(pct: int) -> int:
    return int(round((pct / 100.0) * 255.0))


class TestGridOutageHelpers(unittest.TestCase):
    def test_is_grid_state_offline(self) -> None:
        for offline in (
            "off",
            "OFF",
            "false",
            "0",
            "offline",
            "outage",
            "islanded",
            "off_grid",
            "off-grid",
            "off_grid_unintentional",
            "off_grid_intentional",
            "down",
            "disconnected",
            "grid_down",
            "dsm_grid_down",
            "dsm_off_grid",
            "panel_off_grid",
            "panel_backup",
            "backup",
        ):
            self.assertTrue(is_grid_state_offline(offline), f"Expected offline for {offline!r}")

        for online_or_invalid in ("on", "on_grid", "dsm_grid_up", "unknown", "unavailable", "", "none", None):
            self.assertFalse(
                is_grid_state_offline(online_or_invalid),
                f"Expected NOT offline for {online_or_invalid!r}",
            )

    def test_is_light_dimmable(self) -> None:
        self.assertTrue(
            is_light_dimmable(
                State("light.a", "on", {"brightness": 200, "supported_color_modes": ["brightness"]})
            )
        )
        self.assertTrue(
            is_light_dimmable(
                State("light.b", "on", {"supported_color_modes": ["color_temp"]})
            )
        )
        self.assertFalse(
            is_light_dimmable(
                State("light.c", "on", {"supported_color_modes": ["onoff"]})
            )
        )
        self.assertFalse(
            is_light_dimmable(
                State("light.d", "off", {"brightness": 200, "supported_color_modes": ["brightness"]})
            )
        )


class TestGridOutageCoordinator(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self) -> None:
        self.hass = FakeHass()
        self.store = LearningDataStore(self.hass)
        self.engine = PassableLightingEngine(self.hass, self.store)

        self.holiday_store = HolidayStore(self.hass)
        self.holiday_store.update_options(
            {
                "exterior_dusk_to_dawn_enabled": True,
                "exterior_lights": ["light.front_porch"],
                "holiday_lighting_enabled": False,
                "holiday_decorations_enabled": True,
                "holiday_global_decorations": ["switch.holiday_plug"],
            }
        )
        self.holiday_coord = HolidayLightingCoordinator(
            self.hass, self.engine, self.holiday_store
        )
        self.engine.holiday_lighting = self.holiday_coord

        self.sim_coord = PresenceSimulationCoordinator(self.hass, self.engine, {"simulation_enabled": True})
        self.engine.presence_simulation = self.sim_coord

        self.hass.states.set("sun.sun", "below_horizon", {"elevation": -15.0, "azimuth": 270.0})
        self.hass.states.set("binary_sensor.power_grid_status", "on")

        self.hass.states.set("light.kitchen", "on", {"brightness": _brightness_for_pct(90), "supported_color_modes": ["color_temp"], "min_color_temp_kelvin": 2700, "max_color_temp_kelvin": 6500})
        self.hass.states.set("light.hall_lamp", "on", {"brightness": _brightness_for_pct(85), "supported_color_modes": ["brightness"]})
        self.hass.states.set("light.low_lamp", "on", {"brightness": _brightness_for_pct(30), "supported_color_modes": ["brightness"]})
        self.hass.states.set("light.off_lamp", "off", {"brightness": _brightness_for_pct(100), "supported_color_modes": ["brightness"]})
        self.hass.states.set("light.relay_switch", "on", {"supported_color_modes": ["onoff"]})
        self.hass.states.set("light.safety_exit", "on", {"brightness": _brightness_for_pct(100), "supported_color_modes": ["brightness"]})
        self.hass.states.set("light.interior_lights", "on", {"entity_id": ["light.hall_lamp", "light.low_lamp", "light.off_lamp", "light.relay_switch", "light.safety_exit"]})

        self.hass.states.set("light.front_porch", "on", {"brightness": _brightness_for_pct(100), "supported_color_modes": ["color_temp"]})
        self.hass.states.set("light.back_deck", "on", {"brightness": _brightness_for_pct(100), "supported_color_modes": ["brightness"]})
        self.hass.states.set("light.outside_lights", "on", {"entity_id": ["light.front_porch", "light.back_deck"]})
        self.hass.states.set("switch.holiday_plug", "on")

        self.hass.states.set("binary_sensor.kitchen_motion", "on")
        self.hass.states.set("sensor.kitchen_lux", "5")
        self.hass.states.set("media_player.kitchen_tv", "idle")

        self.room_entry = {
            CONF_ROOM_ID: "kitchen",
            CONF_LIGHT_ENTITY: "light.kitchen",
            CONF_SECONDARY_LIGHTS: [],
            CONF_PRESENCE_ENTITIES: ["binary_sensor.kitchen_motion"],
            CONF_LUX_SENSOR: "sensor.kitchen_lux",
            CONF_TARGET_LUX: 60,
            CONF_CIRCADIAN_ENABLED: True,
            CONF_POWER_GRID_ENTITY: "binary_sensor.power_grid_status",
            CONF_MEDIA_ENTITIES: ["media_player.kitchen_tv"],
            CONF_MEDIA_SEED_PCT: 80,
            CONF_MEDIA_RESPECT_AMBIENT_LUX: False,
            CONF_LATE_NIGHT_ENABLED: False,
            CONF_LATE_NIGHT_CONDITION_TYPE: LATE_NIGHT_MODE_FIXED_TIME,
            CONF_LATE_NIGHT_PCT: 75,
            CONF_LATE_NIGHT_START_TIME: "00:00:00",
            CONF_LATE_NIGHT_STOP_TIME: "23:59:59",
        }
        self.ctrl = RoomController(self.hass, self.engine, self.room_entry)
        self.ctrl.started_at = 0.0
        self.engine.register_controller("kitchen", self.ctrl)

        self.outage = GridOutageCoordinator(
            self.hass,
            self.engine,
            {
                CONF_OUTAGE_ENABLED: True,
                CONF_OUTAGE_GRID_ENTITY: "binary_sensor.power_grid_status",
                CONF_OUTAGE_MAX_BRIGHTNESS_PCT: 50,
                CONF_OUTAGE_ALLOW_MANUAL_OVERRIDE: False,
                CONF_OUTAGE_EXTRA_LIGHTS: ["light.interior_lights"],
                CONF_OUTAGE_EXCLUDED_LIGHTS: ["light.safety_exit"],
                CONF_OUTAGE_TURN_OFF_OUTSIDE_LIGHTS: True,
                CONF_OUTAGE_OUTSIDE_LIGHTS: ["light.outside_lights"],
            },
        )
        self.engine.grid_outage = self.outage
        await self.outage.async_start()

    async def test_startup_unknown_does_not_trigger_outage(self) -> None:
        self.hass.states.set("binary_sensor.power_grid_status", "unknown", fire=True)
        await self.hass.drain_tasks()
        self.assertFalse(self.outage.is_active)
        self.hass.states.set("binary_sensor.power_grid_status", "unavailable", fire=True)
        await self.hass.drain_tasks()
        self.assertFalse(self.outage.is_active)
        self.assertEqual(self.hass.services.calls, [])

    async def test_outage_dims_indoor_skips_excluded_and_nondimmable_and_turns_off_outside(self) -> None:
        self.holiday_coord._is_active = True
        self.holiday_coord._is_exterior_active = True
        self.holiday_coord._is_baseline_active = True
        self.holiday_coord._active_lights = {"light.front_porch"}
        self.holiday_coord._active_decorations = {"switch.holiday_plug"}

        self.hass.states.set("binary_sensor.power_grid_status", "off", fire=True)
        await self.hass.drain_tasks()

        self.assertTrue(self.outage.is_active)
        self.assertTrue(self.outage.is_outside_shutoff_active)

        summary = compute_engine_summary(self.hass, self.engine)
        self.assertTrue(summary["grid_outage_active"])
        self.assertEqual(summary["grid_outage_max_brightness_pct"], 50)

        turn_on_by_eid = {
            c["data"]["entity_id"]: c["data"]
            for c in self.hass.services.calls
            if c["domain"] == "light" and c["service"] == "turn_on"
        }
        turn_off_eids = {
            c["data"]["entity_id"]
            for c in self.hass.services.calls
            if c["domain"] in ("light", "homeassistant") and c["service"] == "turn_off"
        }

        self.assertEqual(turn_on_by_eid["light.kitchen"]["brightness_pct"], 50)
        self.assertEqual(turn_on_by_eid["light.hall_lamp"]["brightness_pct"], 50)
        self.assertNotIn("light.low_lamp", turn_on_by_eid)
        self.assertNotIn("light.off_lamp", turn_on_by_eid)
        self.assertNotIn("light.relay_switch", turn_on_by_eid)
        self.assertNotIn("light.safety_exit", turn_on_by_eid)

        self.assertIn("light.front_porch", turn_off_eids)
        self.assertIn("light.back_deck", turn_off_eids)
        self.assertIn("switch.holiday_plug", turn_off_eids)
        self.assertFalse(self.holiday_coord.is_exterior_active)
        self.assertFalse(self.holiday_coord.is_active)

    async def test_strict_mode_clamps_manual_raise_on_room_and_extra_light(self) -> None:
        self.hass.states.set("binary_sensor.power_grid_status", "off", fire=True)
        await self.hass.drain_tasks()
        self.hass.services.calls.clear()

        # Raise extra indoor light manually above 50%
        self.hass.states.set(
            "light.hall_lamp",
            "on",
            {"brightness": _brightness_for_pct(95), "supported_color_modes": ["brightness"]},
            context=Context(user_id="user_1"),
            fire=True,
        )
        await self.hass.flush_scheduled()
        hall_calls = [
            c for c in self.hass.services.calls if c["data"].get("entity_id") == "light.hall_lamp"
        ]
        self.assertTrue(hall_calls)
        self.assertEqual(hall_calls[-1]["data"]["brightness_pct"], 50)

        # Raise engine room light manually above 50% via engine cycle (after initial echo guard settles)
        self.hass.services.calls.clear()
        self.engine._echo_guards.clear()
        self.hass.states.set(
            "light.kitchen",
            "on",
            {"brightness": _brightness_for_pct(90), "supported_color_modes": ["color_temp"]},
        )
        await self.engine.async_handle_engine_cycle(
            {
                **self.room_entry,
                "trigger_id": "light_change",
                "trigger_from_state": "on",
                "trigger_from_brightness": _brightness_for_pct(50),
                "context": Context(user_id="user_1"),
            }
        )
        kitchen_calls = [
            c for c in self.hass.services.calls if c["data"].get("entity_id") == "light.kitchen"
        ]
        self.assertTrue(kitchen_calls)
        self.assertEqual(kitchen_calls[-1]["data"]["brightness_pct"], 50)
        # Learning must be paused during outage
        self.assertNotIn("kitchen", self.engine._pending_learning_handles)

    async def test_hybrid_mode_allows_manual_raise_while_capping_automation(self) -> None:
        await self.outage.async_update_options({CONF_OUTAGE_ALLOW_MANUAL_OVERRIDE: True})
        self.hass.states.set("binary_sensor.power_grid_status", "off", fire=True)
        await self.hass.drain_tasks()

        # Initial outage sweep still dimmed hall_lamp from 85% -> 50%
        self.assertEqual(self.hass.states.get("light.hall_lamp").attributes["brightness"], _brightness_for_pct(50))

        # Manual raise on hall_lamp should NOT be clamped back down
        self.hass.services.calls.clear()
        self.hass.states.set(
            "light.hall_lamp",
            "on",
            {"brightness": _brightness_for_pct(90), "supported_color_modes": ["brightness"]},
            context=Context(user_id="user_1"),
            fire=True,
        )
        await self.hass.flush_scheduled()
        self.assertEqual(
            [c for c in self.hass.services.calls if c["data"].get("entity_id") == "light.hall_lamp"],
            [],
        )

        # Automated room engine commands (e.g. Media seed 80% / Lux) remain capped at 50%
        self.hass.states.set("media_player.kitchen_tv", "playing")
        self.hass.states.set("light.kitchen", "off", {"supported_color_modes": ["color_temp"]})
        self.engine.clear_manual_override("kitchen")
        await self.engine.async_handle_engine_cycle({**self.room_entry, "trigger_id": "media_change"})
        kitchen_calls = [
            c for c in self.hass.services.calls if c["data"].get("entity_id") == "light.kitchen"
        ]
        self.assertTrue(kitchen_calls)
        self.assertEqual(kitchen_calls[-1]["data"]["brightness_pct"], 50)

    async def test_automation_modes_capped_and_late_night_and_lux_do_not_halt(self) -> None:
        self.hass.states.set("binary_sensor.power_grid_status", "off", fire=True)
        await self.hass.drain_tasks()
        self.hass.services.calls.clear()

        # Occupied Lux targeting should run (NOT halt) and cap at 50%
        self.hass.states.set("light.kitchen", "off", {"supported_color_modes": ["color_temp"]})
        await self.engine.async_handle_engine_cycle({**self.room_entry, "trigger_id": "presence_on"})
        calls = [c for c in self.hass.services.calls if c["data"].get("entity_id") == "light.kitchen"]
        self.assertTrue(calls)
        self.assertLessEqual(calls[-1]["data"]["brightness_pct"], 50)

        # Late night seed 75% capped at 50%
        self.hass.services.calls.clear()
        self.hass.states.set("light.kitchen", "on", {"brightness": _brightness_for_pct(15), "supported_color_modes": ["color_temp"]})
        await self.engine.async_handle_engine_cycle(
            {**self.room_entry, CONF_LATE_NIGHT_ENABLED: True, "trigger_id": "late_night_change"}
        )
        calls = [c for c in self.hass.services.calls if c["data"].get("entity_id") == "light.kitchen"]
        self.assertTrue(calls)
        self.assertEqual(calls[-1]["data"]["brightness_pct"], 50)

        # Circadian transition caps target_pct at 50%
        self.hass.services.calls.clear()
        self.engine._last_engine_target["kitchen"] = 90
        self.hass.states.set(
            "light.kitchen",
            "on",
            {"brightness": _brightness_for_pct(50), "color_temp_kelvin": 5000, "supported_color_modes": ["color_temp"]},
        )
        await self.engine.async_apply_circadian_to_entity("kitchen", "light.kitchen", 2700)
        calls = [c for c in self.hass.services.calls if c["data"].get("entity_id") == "light.kitchen"]
        self.assertTrue(calls)
        self.assertEqual(calls[-1]["data"]["brightness_pct"], 50)

        # Notification bulb caps brightness at 50%
        self.hass.services.calls.clear()
        await self.engine.async_set_notification_light("kitchen", "light.hall_lamp", [255, 0, 0], 100)
        notif_calls = [c for c in self.hass.services.calls if c["data"].get("entity_id") == "light.hall_lamp"]
        self.assertTrue(notif_calls)
        self.assertEqual(notif_calls[-1]["data"]["brightness_pct"], 50)

        # Presence simulation skips outside light and caps indoor light
        self.hass.services.calls.clear()
        self.sim_coord._is_on = True
        await self.sim_coord._async_execute_event(
            SimulationEvent(dt_mod.datetime.now(dt_mod.timezone.utc), "light.front_porch", "on", 80)
        )
        self.assertEqual(self.hass.services.calls, [])
        await self.sim_coord._async_execute_event(
            SimulationEvent(dt_mod.datetime.now(dt_mod.timezone.utc), "light.hall_lamp", "on", 80)
        )
        self.assertEqual(self.hass.services.calls[-1]["data"]["brightness_pct"], 50)

    async def test_mid_outage_cap_update_and_outside_toggle_and_restore(self) -> None:
        self.hass.states.set("binary_sensor.power_grid_status", "off", fire=True)
        await self.hass.drain_tasks()
        self.hass.services.calls.clear()

        # Lower max brightness mid-outage from 50% -> 30%
        await self.outage.async_update_options({CONF_OUTAGE_MAX_BRIGHTNESS_PCT: 30})
        turn_on_by_eid = {
            c["data"]["entity_id"]: c["data"]["brightness_pct"]
            for c in self.hass.services.calls
            if c["domain"] == "light" and c["service"] == "turn_on"
        }
        self.assertEqual(turn_on_by_eid["light.kitchen"], 30)
        self.assertEqual(turn_on_by_eid["light.hall_lamp"], 30)

        # Disabling outside shutoff mid-outage resumes exterior baseline
        self.hass.services.calls.clear()
        await self.outage.async_update_options({CONF_OUTAGE_TURN_OFF_OUTSIDE_LIGHTS: False})
        self.assertFalse(self.outage.is_outside_shutoff_active)
        self.assertTrue(self.holiday_coord.is_exterior_active)

        # Re-enable outside shutoff then restore grid power
        await self.outage.async_update_options({CONF_OUTAGE_TURN_OFF_OUTSIDE_LIGHTS: True})
        self.assertFalse(self.holiday_coord.is_exterior_active)

        # During outage, exterior baseline turn-on is suppressed
        self.hass.services.calls.clear()
        await self.holiday_coord._async_turn_on_exterior_baseline()
        self.assertEqual(self.hass.services.calls, [])

        # Restore grid -> debounce elapses -> resumes exterior baseline and sets restore settle window
        self.hass.states.set("binary_sensor.power_grid_status", "on", fire=True)
        await self.hass.flush_scheduled()
        await self.hass.drain_tasks()
        self.assertFalse(self.outage.is_active)
        self.assertTrue(self.outage.is_in_restore_settle_window)
        self.assertTrue(self.holiday_coord.is_exterior_active)

        # Light surge during restore settle window must NOT lock manual override
        await self.engine.async_handle_engine_cycle(
            {
                **self.room_entry,
                "trigger_id": "light_change",
                "trigger_from_state": "off",
                "trigger_from_brightness": 0,
                "context": Context(),
            }
        )
        self.assertFalse(self.engine.is_manual_override_active("kitchen"))

    async def test_notification_bulb_and_reconnect_clamp_in_hybrid_mode(self) -> None:
        # Dedicated notification bulb sits outside light.interior_lights and room is vacant
        self.hass.states.set(
            "light.status_indicator",
            "on",
            {"brightness": _brightness_for_pct(100), "supported_color_modes": ["rgb"]},
        )
        self.hass.states.set("binary_sensor.kitchen_motion", "off")
        self.ctrl.entry_data = {
            **self.ctrl.entry_data,
            CONF_NOTIFICATION_LIGHT_ENABLED: True,
            CONF_NOTIFICATION_LIGHT_ENTITY: "light.status_indicator",
        }
        self.assertIn("light.status_indicator", self.outage.resolve_monitored_indoor_leaf_lights())

        # Enable hybrid permissive mode (manual raises allowed above cap)
        await self.outage.async_update_options({CONF_OUTAGE_ALLOW_MANUAL_OVERRIDE: True})
        self.hass.states.set("binary_sensor.power_grid_status", "off", fire=True)
        await self.hass.drain_tasks()

        # Dedicated notification bulb must still be capped on outage start even while room is vacant
        status_calls = [
            c for c in self.hass.services.calls if c["data"].get("entity_id") == "light.status_indicator"
        ]
        self.assertTrue(status_calls)
        self.assertEqual(status_calls[-1]["data"]["brightness_pct"], 50)

        # Manual raise from on(50%) -> on(90%) is ALLOWED in hybrid mode
        self.hass.services.calls.clear()
        self.hass.states.set(
            "light.hall_lamp",
            "on",
            {"brightness": _brightness_for_pct(90), "supported_color_modes": ["brightness"]},
            context=Context(user_id="user_1"),
            fire=True,
        )
        await self.hass.flush_scheduled()
        self.assertEqual(
            [c for c in self.hass.services.calls if c["data"].get("entity_id") == "light.hall_lamp"],
            [],
        )

        # Hardware reconnect from unavailable -> on(100%) (e.g. SPAN soc_threshold release)
        # MUST be clamped back to 50% even in hybrid mode
        self.hass.services.calls.clear()
        self.hass.states.set("light.reconnect_bulb", "unavailable")
        await self.outage.async_update_options(
            {CONF_OUTAGE_EXTRA_LIGHTS: ["light.interior_lights", "light.reconnect_bulb"]}
        )
        self.hass.states.set(
            "light.reconnect_bulb",
            "on",
            {"brightness": _brightness_for_pct(100), "supported_color_modes": ["brightness"]},
            context=Context(),
            fire=True,
        )
        await self.hass.flush_scheduled()
        reconnect_calls = [
            c for c in self.hass.services.calls if c["data"].get("entity_id") == "light.reconnect_bulb"
        ]
        self.assertTrue(reconnect_calls)
        self.assertEqual(reconnect_calls[-1]["data"]["brightness_pct"], 50)

    async def test_number_entity_callback_and_tiered_cap_reclamp(self) -> None:
        """register_number receives callbacks and lowering cap re-clamps lit indoor lights."""
        writes: List[int] = []

        class _FakeNumber:
            def async_write_ha_state(self) -> None:
                writes.append(self._cap())

            def _cap(self) -> int:
                return self_outer.outage.max_brightness_pct

        self_outer = self
        self.outage.register_number(_FakeNumber())

        self.hass.states.set(
            "light.hall_lamp",
            "on",
            {"brightness": _brightness_for_pct(80), "supported_color_modes": ["brightness"]},
        )
        self.hass.states.set("binary_sensor.power_grid_status", "off", fire=True)
        await self.hass.drain_tasks()
        self.assertIn(50, writes)

        # Simulate lamp at 50%, then tiered automation lowers cap to 25% -> 15%
        self.hass.states.set(
            "light.hall_lamp",
            "on",
            {"brightness": _brightness_for_pct(50), "supported_color_modes": ["brightness"]},
        )
        self.hass.services.calls.clear()
        await self.outage.async_update_options({CONF_OUTAGE_MAX_BRIGHTNESS_PCT: 25})
        await self.hass.drain_tasks()
        calls_25 = [
            c for c in self.hass.services.calls if c["data"].get("entity_id") == "light.hall_lamp"
        ]
        self.assertTrue(calls_25)
        self.assertEqual(calls_25[-1]["data"]["brightness_pct"], 25)
        self.assertIn(25, writes)

        self.hass.states.set(
            "light.hall_lamp",
            "on",
            {"brightness": _brightness_for_pct(25), "supported_color_modes": ["brightness"]},
        )
        self.hass.services.calls.clear()
        await self.outage.async_update_options({CONF_OUTAGE_MAX_BRIGHTNESS_PCT: 15})
        await self.hass.drain_tasks()
        calls_15 = [
            c for c in self.hass.services.calls if c["data"].get("entity_id") == "light.hall_lamp"
        ]
        self.assertTrue(calls_15)
        self.assertEqual(calls_15[-1]["data"]["brightness_pct"], 15)
        self.assertIn(15, writes)

    async def test_group_startup_race_never_turns_on_off_lights_in_group(self) -> None:
        """Group loading after outage start must never turn on OFF bulbs inside the group."""
        # Start fresh outage while light.interior_lights does NOT exist in hass.states yet
        self.hass.states._states.pop("light.interior_lights", None)
        await self.outage.async_update_options(
            {
                CONF_OUTAGE_EXTRA_LIGHTS: ["light.interior_lights"],
                CONF_OUTAGE_ALLOW_MANUAL_OVERRIDE: False,
            }
        )
        self.hass.states.set("binary_sensor.power_grid_status", "off", fire=True)
        await self.hass.drain_tasks()
        self.assertTrue(self.outage.is_active)
        self.hass.services.calls.clear()

        # Simulate group integration finishing startup 11s later with nested group + OFF bulbs
        self.hass.states.set(
            "light.basement_stairs",
            "on",
            {"brightness": _brightness_for_pct(80), "supported_color_modes": ["brightness"]},
        )
        self.hass.states.set("light.bedroom_1", "off", {"supported_color_modes": ["brightness"]})
        self.hass.states.set("light.bedroom_2", "off", {"supported_color_modes": ["brightness"]})
        self.hass.states.set(
            "light.downstairs_group",
            "on",
            {
                "brightness": _brightness_for_pct(80),
                "supported_color_modes": ["brightness"],
                "entity_id": ["light.basement_stairs", "light.bedroom_1"],
            },
        )
        self.hass.states.set(
            "light.interior_lights",
            "on",
            {
                "brightness": _brightness_for_pct(67),
                "supported_color_modes": ["brightness"],
                "entity_id": ["light.downstairs_group", "light.bedroom_2"],
            },
            fire=True,
        )
        await self.hass.flush_scheduled()
        await self.hass.drain_tasks()

        called_entities = [c["data"].get("entity_id") for c in self.hass.services.calls]
        self.assertNotIn("light.interior_lights", called_entities)
        self.assertNotIn("light.downstairs_group", called_entities)
        self.assertNotIn("light.bedroom_1", called_entities)
        self.assertNotIn("light.bedroom_2", called_entities)
        stair_calls = [
            c for c in self.hass.services.calls if c["data"].get("entity_id") == "light.basement_stairs"
        ]
        self.assertTrue(stair_calls)
        self.assertEqual(stair_calls[-1]["data"]["brightness_pct"], 50)

    async def test_clamp_light_direct_on_group_expands_only_on_leaves(self) -> None:
        """Direct _async_clamp_light on a group must expand and clamp only already-ON leaves."""
        self.hass.states.set("binary_sensor.power_grid_status", "off", fire=True)
        await self.hass.drain_tasks()
        self.hass.states.set(
            "light.leaf_on",
            "on",
            {"brightness": _brightness_for_pct(90), "supported_color_modes": ["brightness"]},
        )
        self.hass.states.set("light.leaf_off", "off", {"supported_color_modes": ["brightness"]})
        self.hass.states.set(
            "light.interior_lights",
            "on",
            {
                "brightness": _brightness_for_pct(90),
                "supported_color_modes": ["brightness"],
                "entity_id": ["light.leaf_on", "light.leaf_off"],
            },
        )
        self.hass.services.calls.clear()

        await self.outage._async_clamp_light("light.interior_lights", immediate=True)

        called_entities = [c["data"].get("entity_id") for c in self.hass.services.calls]
        self.assertNotIn("light.interior_lights", called_entities)
        self.assertNotIn("light.leaf_off", called_entities)
        on_calls = [
            c for c in self.hass.services.calls if c["data"].get("entity_id") == "light.leaf_on"
        ]
        self.assertTrue(on_calls)
        self.assertEqual(on_calls[-1]["data"]["brightness_pct"], 50)

    async def test_daytime_outage_turns_off_and_blocks_automation_and_sim(self) -> None:
        """During daytime outages (sun >= 5°), lit rooms turn off and Mode A/B/C & sim are blocked."""
        self.hass.states.set("sun.sun", "above_horizon", {"elevation": 20.0, "azimuth": 180.0})
        self.hass.states.set("binary_sensor.kitchen_motion", "on")
        self.hass.states.set("sensor.kitchen_lux", "5")
        self.hass.states.set("binary_sensor.power_grid_status", "off", fire=True)
        await self.hass.drain_tasks()

        self.assertTrue(self.outage.is_daytime_block_active)
        self.assertEqual(self.outage.phase, "daytime_block")

        kitchen_offs = [
            c
            for c in self.hass.services.calls
            if c["service"] == "turn_off" and c["data"].get("entity_id") == "light.kitchen"
        ]
        hall_offs = [
            c
            for c in self.hass.services.calls
            if c["service"] == "turn_off" and c["data"].get("entity_id") == "light.hall_lamp"
        ]
        self.assertTrue(kitchen_offs)
        self.assertTrue(hall_offs)
        # Never calls turn_off directly on a group entity
        self.assertNotIn(
            "light.interior_lights",
            [c["data"].get("entity_id") for c in self.hass.services.calls],
        )

        # Simulate room lights now off and verify Mode C / Late Night / Media / Sim stay suppressed
        self.hass.states.set("light.kitchen", "off")
        self.hass.services.calls.clear()
        await self.engine.async_handle_engine_cycle(
            {**self.room_entry, "trigger_id": "presence_change"}
        )
        self.assertEqual(
            [c for c in self.hass.services.calls if c["service"] == "turn_on"],
            [],
        )

        # Presence simulation indoor turn-on must also be skipped
        await self.sim_coord._async_execute_event(
            SimulationEvent(
                entity_id="light.hall_lamp",
                state="on",
                target_time=dt_mod.datetime.now(dt_mod.timezone.utc),
                brightness_pct=80,
            )
        )
        self.assertEqual(
            [c for c in self.hass.services.calls if c["service"] == "turn_on"],
            [],
        )

    async def test_daytime_sunset_sunrise_transitions_and_hysteresis(self) -> None:
        """Sun crossing threshold transitions smoothly between nighttime cap and daytime block with 1° hysteresis."""
        # Start outage at night (2°)
        self.hass.states.set("sun.sun", "above_horizon", {"elevation": 2.0, "azimuth": 90.0})
        self.hass.states.set("binary_sensor.power_grid_status", "off", fire=True)
        await self.hass.drain_tasks()
        self.assertFalse(self.outage.is_daytime_block_active)
        self.assertEqual(self.outage.phase, "nighttime_cap")

        # Cross up past 5° -> daytime block turns off lit indoor lights
        self.hass.services.calls.clear()
        self.hass.states.set(
            "sun.sun", "above_horizon", {"elevation": 6.0, "azimuth": 100.0}, fire=True
        )
        await self.hass.drain_tasks()
        self.assertTrue(self.outage.is_daytime_block_active)
        self.assertTrue(
            any(
                c["service"] == "turn_off" and c["data"].get("entity_id") == "light.kitchen"
                for c in self.hass.services.calls
            )
        )

        # Dip to 4.5° (within 1° hysteresis of 5°) -> MUST stay daytime
        self.hass.states.set(
            "sun.sun", "above_horizon", {"elevation": 4.5, "azimuth": 250.0}, fire=True
        )
        await self.hass.drain_tasks()
        self.assertTrue(self.outage.is_daytime_block_active)

        # Drop below 4.0° (to 3.5°) -> transitions back to nighttime cap
        self.hass.states.set(
            "sun.sun", "above_horizon", {"elevation": 3.5, "azimuth": 260.0}, fire=True
        )
        await self.hass.drain_tasks()
        self.assertFalse(self.outage.is_daytime_block_active)
        self.assertEqual(self.outage.phase, "nighttime_cap")

    async def test_daytime_excluded_and_lux_fallback(self) -> None:
        """Daytime-excluded (windowless) lights stay capped; optional lux threshold enables dark-room fallback."""
        self.hass.states.set("sun.sun", "above_horizon", {"elevation": 25.0, "azimuth": 180.0})
        self.hass.states.set("sensor.kitchen_lux", "10")
        await self.outage.async_update_options(
            {
                CONF_OUTAGE_DAYTIME_EXCLUDED_LIGHTS: ["light.hall_lamp"],
                CONF_OUTAGE_DAYTIME_LUX_THRESHOLD: 0,
            }
        )
        self.hass.states.set("binary_sensor.power_grid_status", "off", fire=True)
        await self.hass.drain_tasks()

        # Default 0 lx blocks kitchen even at 10 lx, while hall_lamp (daytime-excluded) stays ON capped at 50%
        self.assertTrue(
            any(
                c["service"] == "turn_off" and c["data"].get("entity_id") == "light.kitchen"
                for c in self.hass.services.calls
            )
        )
        hall_on_calls = [
            c
            for c in self.hass.services.calls
            if c["service"] == "turn_on" and c["data"].get("entity_id") == "light.hall_lamp"
        ]
        self.assertTrue(hall_on_calls)
        self.assertEqual(hall_on_calls[-1]["data"]["brightness_pct"], 50)
        self.assertFalse(
            any(
                c["service"] == "turn_off" and c["data"].get("entity_id") == "light.hall_lamp"
                for c in self.hass.services.calls
            )
        )

        # Now enable dark-room lux fallback at 15 lx -> kitchen (10 lx < 15 lx) is no longer blocked
        await self.outage.async_update_options({CONF_OUTAGE_DAYTIME_LUX_THRESHOLD: 15})
        self.assertFalse(self.engine.is_outage_daytime_blocked("light.kitchen", room_id="kitchen"))
        self.assertTrue(self.outage.is_leaf_daytime_blocked("light.low_lamp"))

    async def test_daytime_strict_vs_hybrid_manual_override(self) -> None:
        """Strict mode turns manual daytime turn-on OFF; hybrid mode allows it capped at 50% and blocks reconnects."""
        self.hass.states.set("sun.sun", "above_horizon", {"elevation": 20.0, "azimuth": 180.0})
        self.hass.states.set("light.hall_lamp", "off")
        self.hass.states.set("binary_sensor.power_grid_status", "off", fire=True)
        await self.hass.drain_tasks()

        # Strict mode: manual turn-on is turned back OFF
        self.hass.services.calls.clear()
        self.hass.states.set(
            "light.hall_lamp",
            "on",
            {"brightness": _brightness_for_pct(100), "supported_color_modes": ["brightness"]},
            context=Context(user_id="user_1"),
            fire=True,
        )
        await self.hass.flush_scheduled()
        await self.hass.drain_tasks()
        self.assertTrue(
            any(
                c["service"] == "turn_off" and c["data"].get("entity_id") == "light.hall_lamp"
                for c in self.hass.services.calls
            )
        )

        # Hybrid mode: manual turn-on stays ON, clamped to 50%
        await self.outage.async_update_options({CONF_OUTAGE_ALLOW_MANUAL_OVERRIDE: True})
        self.hass.services.calls.clear()
        self.hass.states.set("light.hall_lamp", "off")
        self.hass.states.set(
            "light.hall_lamp",
            "on",
            {"brightness": _brightness_for_pct(100), "supported_color_modes": ["brightness"]},
            context=Context(user_id="user_1"),
            fire=True,
        )
        await self.hass.flush_scheduled()
        await self.hass.drain_tasks()
        self.assertFalse(
            any(
                c["service"] == "turn_off" and c["data"].get("entity_id") == "light.hall_lamp"
                for c in self.hass.services.calls
            )
        )
        on_calls = [
            c
            for c in self.hass.services.calls
            if c["service"] == "turn_on" and c["data"].get("entity_id") == "light.hall_lamp"
        ]
        self.assertTrue(on_calls)
        self.assertEqual(on_calls[-1]["data"]["brightness_pct"], 50)

        # Hybrid mode: hardware reconnect (unavailable -> on) is STILL turned OFF during daytime
        self.hass.services.calls.clear()
        self.hass.states.set("light.hall_lamp", "unavailable")
        self.hass.states.set(
            "light.hall_lamp",
            "on",
            {"brightness": _brightness_for_pct(100), "supported_color_modes": ["brightness"]},
            context=Context(),
            fire=True,
        )
        await self.hass.flush_scheduled()
        await self.hass.drain_tasks()
        self.assertTrue(
            any(
                c["service"] == "turn_off" and c["data"].get("entity_id") == "light.hall_lamp"
                for c in self.hass.services.calls
            )
        )

    async def test_daytime_block_disabled_preserves_nighttime_cap_behavior(self) -> None:
        """Setting outage_daytime_block_lights=False keeps v2.23.1 cap-only behavior during daylight."""
        self.hass.states.set("sun.sun", "above_horizon", {"elevation": 35.0, "azimuth": 180.0})
        await self.outage.async_update_options({CONF_OUTAGE_DAYTIME_BLOCK_LIGHTS: False})
        self.hass.states.set("binary_sensor.power_grid_status", "off", fire=True)
        await self.hass.drain_tasks()

        self.assertFalse(self.outage.is_daytime_block_active)
        self.assertEqual(self.outage.phase, "nighttime_cap")
        self.assertFalse(
            any(
                c["service"] == "turn_off" and c["data"].get("entity_id") == "light.kitchen"
                for c in self.hass.services.calls
            )
        )
        kitchen_on = [
            c
            for c in self.hass.services.calls
            if c["service"] == "turn_on" and c["data"].get("entity_id") == "light.kitchen"
        ]
        self.assertTrue(kitchen_on)
        self.assertEqual(kitchen_on[-1]["data"]["brightness_pct"], 50)

    async def test_soc_tiers_step_down_and_recover_with_hysteresis(self) -> None:
        """SoC tiers step down (<50% -> 25%, <20% -> 15%) and recover up (>=25%, >=55%) preserving base cap."""
        self.hass.states.set("sun.sun", "below_horizon", {"elevation": -15.0, "azimuth": 270.0})
        self.hass.states.set("sensor.my_home_percentage_charged", "80")
        await self.outage.async_update_options(
            {
                "outage_soc_tiers_enabled": True,
                "outage_battery_soc_entity": "sensor.my_home_percentage_charged",
                "outage_tier1_soc_pct": 50,
                "outage_tier1_max_brightness_pct": 25,
                "outage_tier2_soc_pct": 20,
                "outage_tier2_max_brightness_pct": 15,
                "outage_soc_hysteresis_pct": 5,
            }
        )
        self.hass.states.set("binary_sensor.power_grid_status", "off", fire=True)
        await self.hass.drain_tasks()

        self.assertEqual(self.outage.base_max_brightness_pct, 50)
        self.assertEqual(self.outage.active_soc_tier, "normal")
        self.assertEqual(self.outage.max_brightness_pct, 50)

        # Drop below 50% -> Tier 1 (25%) after dwell
        self.hass.states.set("sensor.my_home_percentage_charged", "49", fire=True)
        await self.hass.flush_scheduled()
        await self.hass.drain_tasks()
        self.assertEqual(self.outage.active_soc_tier, "tier_1")
        self.assertEqual(self.outage.max_brightness_pct, 25)
        self.assertEqual(self.outage.base_max_brightness_pct, 50)

        # Drop below 20% -> Tier 2 (15%) after dwell
        self.hass.states.set("sensor.my_home_percentage_charged", "18", fire=True)
        await self.hass.flush_scheduled()
        await self.hass.drain_tasks()
        self.assertEqual(self.outage.active_soc_tier, "tier_2")
        self.assertEqual(self.outage.max_brightness_pct, 15)
        self.assertEqual(self.outage.base_max_brightness_pct, 50)

        # Unavailable blip must NOT clear active tier_2
        self.hass.states.set("sensor.my_home_percentage_charged", "unavailable", fire=True)
        await self.hass.flush_scheduled()
        await self.hass.drain_tasks()
        self.assertEqual(self.outage.active_soc_tier, "tier_2")
        self.assertEqual(self.outage.max_brightness_pct, 15)

        # Solar recharge to 22% (inside hysteresis band 20..25) stays tier_2
        self.hass.states.set("sensor.my_home_percentage_charged", "22", fire=True)
        await self.hass.flush_scheduled()
        await self.hass.drain_tasks()
        self.assertEqual(self.outage.active_soc_tier, "tier_2")

        # Solar recharge to 26% (>= 25%) recovers to tier_1 (25%)
        self.hass.states.set("sensor.my_home_percentage_charged", "26", fire=True)
        await self.hass.flush_scheduled()
        await self.hass.drain_tasks()
        self.assertEqual(self.outage.active_soc_tier, "tier_1")
        self.assertEqual(self.outage.max_brightness_pct, 25)

        # Solar recharge to 56% (>= 55%) recovers to normal (50% base cap)
        self.hass.states.set("sensor.my_home_percentage_charged", "56", fire=True)
        await self.hass.flush_scheduled()
        await self.hass.drain_tasks()
        self.assertEqual(self.outage.active_soc_tier, "normal")
        self.assertEqual(self.outage.max_brightness_pct, 50)

    async def test_soc_tier_unavailable_crossing_still_triggers(self) -> None:
        """Going unavailable above 20% and returning at 12% must trigger tier_2."""
        self.hass.states.set("sun.sun", "below_horizon", {"elevation": -15.0, "azimuth": 270.0})
        self.hass.states.set("sensor.my_home_percentage_charged", "30")
        self.hass.states.set("binary_sensor.power_grid_status", "off", fire=True)
        await self.hass.drain_tasks()
        self.assertEqual(self.outage.active_soc_tier, "tier_1")

        self.hass.states.set("sensor.my_home_percentage_charged", "unavailable", fire=True)
        self.hass.states.set("sensor.my_home_percentage_charged", "12", fire=True)
        await self.hass.flush_scheduled()
        await self.hass.drain_tasks()
        self.assertEqual(self.outage.active_soc_tier, "tier_2")
        self.assertEqual(self.outage.max_brightness_pct, 15)

    async def test_bayesian_unverified_on_does_not_end_outage(self) -> None:
        """A Bayesian 'on' state with 0 active observations and all unavailable sources is ignored."""
        self.hass.states.set("sun.sun", "below_horizon", {"elevation": -15.0, "azimuth": 270.0})
        self.hass.states.set("sensor.span_panel_dsm_state", "unavailable")
        self.hass.states.set("sensor.my_home_grid_status", "unavailable")
        self.hass.states.set("binary_sensor.power_grid_status", "off", fire=True)
        await self.hass.drain_tasks()
        self.assertTrue(self.outage.is_active)

        self.hass.states.set(
            "binary_sensor.power_grid_status",
            "on",
            {
                "occurred_observation_entities": [],
                "observations": [
                    {"entity_id": "sensor.span_panel_dsm_state", "to_state": "dsm_on_grid"},
                    {"entity_id": "sensor.my_home_grid_status", "to_state": "on_grid"},
                ],
            },
            fire=True,
        )
        await self.hass.flush_scheduled()
        await self.hass.drain_tasks()
        self.assertTrue(self.outage.is_active)


if __name__ == "__main__":
    unittest.main()
