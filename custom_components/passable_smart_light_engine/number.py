"""Number platform for Passable Adaptive Smart Lighting Controller."""

from typing import Optional

from homeassistant.components.number import NumberEntity, NumberMode
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity import DeviceInfo
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .const import (
    CONF_OUTAGE_MAX_BRIGHTNESS_PCT,
    CONF_ROOM_ID,
    CONF_ROOM_NAME,
    CONF_TARGET_LUX,
    DEFAULT_TARGET_LUX,
    DOMAIN,
    OUTAGE_MAX_BRIGHTNESS_NUMBER_ENTITY_ID,
    OUTAGE_MAX_BRIGHTNESS_NUMBER_UNIQUE_ID,
)
from .engine import RoomController
from .grid_outage import GridOutageCoordinator


async def async_setup_entry(
    hass: HomeAssistant, entry: ConfigEntry, async_add_entities: AddEntitiesCallback
) -> None:
    """Set up number entities for the system entry or a room config entry."""
    data = hass.data[DOMAIN]
    entry_type = entry.data.get("entry_type")

    if entry_type == "system":
        outage_coord: Optional[GridOutageCoordinator] = data.get("outage_coordinator")
        if outage_coord:
            async_add_entities(
                [PassableGridOutageMaxBrightnessNumber(entry, outage_coord)]
            )
        return

    if entry_type in ("presence_simulation", "holiday_lighting"):
        return

    controllers = data["controllers"]
    controller: RoomController = controllers[entry.entry_id]

    async_add_entities([PassableLightingTargetLuxNumber(entry, controller)])


class PassableLightingTargetLuxNumber(NumberEntity):
    """Interactive number entity to adjust baseline target lux directly from dashboard."""

    _attr_should_poll = False

    def __init__(self, entry: ConfigEntry, controller: RoomController) -> None:
        """Initialize number entity."""
        self._entry = entry
        self._controller = controller
        self._room_id = entry.data[CONF_ROOM_ID]
        self._room_title = (
            str(entry.data.get(CONF_ROOM_NAME) or "").strip()
            or self._room_id.replace("_", " ").title()
        )

        self._attr_unique_id = f"{DOMAIN}_{self._room_id}_target_lux_number"
        self._attr_name = f"{self._room_title} Target Lux Setting"
        self._attr_native_min_value = 0
        self._attr_native_max_value = 1000
        self._attr_native_step = 5
        self._attr_native_unit_of_measurement = "lx"
        self._attr_mode = NumberMode.BOX
        self._attr_icon = "mdi:tune"

    async def async_added_to_hass(self) -> None:
        """Register room controller listener for state updates."""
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
            sw_version="2.8.0",
        )

    @property
    def native_value(self) -> float:
        """Return current configured target lux."""
        return float(self._controller.entry_data.get(CONF_TARGET_LUX, DEFAULT_TARGET_LUX))

    async def async_set_native_value(self, value: float) -> None:
        """Update target lux setting in config entry and trigger re-evaluation."""
        new_data = {**self._controller.entry_data, CONF_TARGET_LUX: int(value)}
        self._controller.entry_data = new_data
        self.hass.data.setdefault(DOMAIN, {}).setdefault(
            "skip_reload_entries", set()
        ).add(self._entry.entry_id)
        self.hass.config_entries.async_update_entry(self._entry, data=new_data)
        self.async_write_ha_state()
        await self._controller.async_evaluate("target_lux_adjusted")


class PassableGridOutageMaxBrightnessNumber(NumberEntity):
    """Interactive number entity controlling indoor max brightness cap during a grid outage."""

    _attr_should_poll = False

    def __init__(self, entry: ConfigEntry, coordinator: GridOutageCoordinator) -> None:
        """Initialize the Grid Outage Max Brightness number entity."""
        self._entry = entry
        self._coordinator = coordinator
        self.entity_id = OUTAGE_MAX_BRIGHTNESS_NUMBER_ENTITY_ID
        self._attr_unique_id = OUTAGE_MAX_BRIGHTNESS_NUMBER_UNIQUE_ID
        self._attr_name = "Grid Outage Max Brightness"
        self._attr_native_min_value = 5
        self._attr_native_max_value = 100
        self._attr_native_step = 5
        self._attr_native_unit_of_measurement = "%"
        self._attr_mode = NumberMode.SLIDER
        self._attr_icon = "mdi:brightness-percent"

    async def async_added_to_hass(self) -> None:
        """Link this number entity to the outage coordinator for live updates."""
        self._coordinator.register_number(self)

    async def async_will_remove_from_hass(self) -> None:
        """Unlink this number entity from the outage coordinator."""
        self._coordinator.register_number(None)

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
    def native_value(self) -> float:
        """Return current configured base outage max brightness cap (preserved across SoC tiers)."""
        return float(self._coordinator.base_max_brightness_pct)

    async def async_set_native_value(self, value: float) -> None:
        """Persist outage max brightness cap and immediately re-evaluate active outage clamping."""
        clamped = max(5, min(100, int(round(value))))
        new_data = {**self._entry.data, CONF_OUTAGE_MAX_BRIGHTNESS_PCT: clamped}
        self.hass.data.setdefault(DOMAIN, {}).setdefault(
            "skip_reload_entries", set()
        ).add(self._entry.entry_id)
        self.hass.config_entries.async_update_entry(self._entry, data=new_data)
        await self._coordinator.async_update_options(
            {CONF_OUTAGE_MAX_BRIGHTNESS_PCT: clamped}
        )
