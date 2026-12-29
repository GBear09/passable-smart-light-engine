"""Binary sensor platform for Passable Adaptive Smart Lighting Controller."""

from typing import Any, Dict

from homeassistant.components.binary_sensor import (
    BinarySensorDeviceClass,
    BinarySensorEntity,
)
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity import DeviceInfo
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.restore_state import RestoreEntity

from .const import (
    CONF_PRESENCE_ENTITIES,
    CONF_ROOM_ID,
    CONF_ROOM_NAME,
    DOMAIN,
    OUTAGE_ACTIVE_BINARY_SENSOR_ENTITY_ID,
    OUTAGE_ACTIVE_BINARY_SENSOR_UNIQUE_ID,
)
from .engine import PassableLightingEngine, RoomController


async def async_setup_entry(
    hass: HomeAssistant, entry: ConfigEntry, async_add_entities: AddEntitiesCallback
) -> None:
    """Set up binary sensors for a room or unified system config entry."""
    data = hass.data[DOMAIN]
    if entry.data.get("entry_type") == "system":
        outage_coord = data.get("outage_coordinator")
        if outage_coord:
            sensor = PassableGridOutageActiveBinarySensor(outage_coord)
            outage_coord.register_binary_sensor(sensor)
            async_add_entities([sensor])
        return
    if entry.data.get("entry_type") in ("presence_simulation", "holiday_lighting"):
        return

    engine: PassableLightingEngine = data["engine"]
    controllers = data["controllers"]
    controller: RoomController = controllers[entry.entry_id]

    entities = [
        PassableLightingPresenceBinarySensor(entry, controller, engine),
        PassableLightingOverrideBinarySensor(entry, controller, engine),
    ]

    async_add_entities(entities)


class PassableLightingBaseBinarySensor(BinarySensorEntity):
    """Base class for room binary sensors."""

    _attr_should_poll = False

    def __init__(self, entry: ConfigEntry, controller: RoomController, engine: PassableLightingEngine) -> None:
        """Initialize binary sensor."""
        self._entry = entry
        self._controller = controller
        self._engine = engine
        self._room_id = entry.data[CONF_ROOM_ID]
        self._room_title = (
            str(entry.data.get(CONF_ROOM_NAME) or "").strip()
            or self._room_id.replace("_", " ").title()
        )

    async def async_added_to_hass(self) -> None:
        """Subscribe to room controller state updates."""
        await super().async_added_to_hass()
        self.async_on_remove(
            self._controller.register_entity_listener(self.async_write_ha_state)
        )

    @property
    def device_info(self) -> DeviceInfo:
        """Return device info linking this entity to the room device."""
        return DeviceInfo(
            identifiers={(DOMAIN, self._room_id)},
            name=f"Smart Lighting - {self._room_title}",
            manufacturer="Passable",
            model="Smart Lighting Engine v2",
            sw_version="2.7.0",
        )


class PassableLightingPresenceBinarySensor(PassableLightingBaseBinarySensor):
    """Composite presence binary sensor for the room."""

    def __init__(self, entry: ConfigEntry, controller: RoomController, engine: PassableLightingEngine) -> None:
        """Initialize presence binary sensor."""
        super().__init__(entry, controller, engine)
        self._attr_unique_id = f"{DOMAIN}_{self._room_id}_composite_presence"
        self._attr_name = f"{self._room_title} Room Presence"
        self._attr_device_class = BinarySensorDeviceClass.OCCUPANCY

    @property
    def is_on(self) -> bool:
        """Return True if any configured presence sensor is on."""
        presence_entities = self._controller.entry_data.get(CONF_PRESENCE_ENTITIES, [])
        if isinstance(presence_entities, str):
            presence_entities = [presence_entities]
        return self._engine.check_presence(presence_entities)


class PassableLightingOverrideBinarySensor(PassableLightingBaseBinarySensor, RestoreEntity):
    """Binary sensor indicating active manual override."""

    def __init__(self, entry: ConfigEntry, controller: RoomController, engine: PassableLightingEngine) -> None:
        """Initialize override binary sensor."""
        super().__init__(entry, controller, engine)
        self._attr_unique_id = f"{DOMAIN}_{self._room_id}_override_active"
        self._attr_name = f"{self._room_title} Manual Override Active"
        self._attr_icon = "mdi:lock-outline"

    async def async_added_to_hass(self) -> None:
        """Restore active manual override across restarts."""
        await super().async_added_to_hass()
        last_state = await self.async_get_last_state()
        timeout_m = int(self._controller.entry_data.get("override_timeout_min", 60))
        manual_override_entity = self._controller.entry_data.get("manual_override_entity")
        await self._engine.async_restore_manual_override(
            self._room_id, last_state, timeout_m, manual_override_entity
        )

    @property
    def is_on(self) -> bool:
        """Return True if manual override is currently active."""
        return self._engine.is_manual_override_active(self._room_id)

    @property
    def extra_state_attributes(self) -> Dict[str, Any]:
        """Return override details."""
        return {
            "remaining_seconds": self._engine.get_override_remaining_sec(self._room_id),
            "expires_at": self._engine.get_override_expires_at_iso(self._room_id),
            "timeout_minutes": int(self._controller.entry_data.get("override_timeout_min", 60)),
        }


class PassableGridOutageActiveBinarySensor(BinarySensorEntity):
    """Binary sensor reporting when Grid Outage Energy Saver is actively enforcing."""

    _attr_should_poll = False

    def __init__(self, coordinator: Any) -> None:
        """Initialize the active outage binary sensor."""
        self._coordinator = coordinator
        self.entity_id = OUTAGE_ACTIVE_BINARY_SENSOR_ENTITY_ID
        self._attr_unique_id = OUTAGE_ACTIVE_BINARY_SENSOR_UNIQUE_ID
        self._attr_name = "Grid Outage Energy Saver Active"

    @property
    def device_info(self) -> DeviceInfo:
        """Return system hub device info."""
        return DeviceInfo(
            identifiers={(DOMAIN, "system_hub")},
            name="Passable Smart Light Engine",
            manufacturer="Passable",
            model="Smart Lighting Engine Hub",
            sw_version="2.23.0",
        )

    @property
    def icon(self) -> str:
        """Return icon reflecting live grid outage status."""
        return (
            "mdi:transmission-tower-off"
            if self._coordinator.is_active
            else "mdi:transmission-tower"
        )

    @property
    def is_on(self) -> bool:
        """Return True when Grid Outage Saver is actively conserving energy."""
        return bool(self._coordinator.is_active)

    @property
    def extra_state_attributes(self) -> Dict[str, Any]:
        """Expose outage saver diagnostics and configuration snapshot."""
        return self._coordinator.get_snapshot()
