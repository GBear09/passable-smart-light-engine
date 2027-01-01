"""Constants for the Passable Smart Light Engine integration."""

from typing import List

DOMAIN = "passable_smart_light_engine"
LEGACY_DOMAIN = "smart_light_engine"

PLATFORMS = ["switch", "sensor", "binary_sensor", "number", "button", "select"]

FRONTEND_URL_PATH = "/passable_smart_light_frontend/passable-lighting-card.js"
SUMMARY_SENSOR_ENTITY_ID = "sensor.passable_smart_light_engine_summary"
SUMMARY_SENSOR_UNIQUE_ID = f"{DOMAIN}_summary"

STORAGE_VERSION = 1
STORAGE_KEY = f"{DOMAIN}_learning_data"
LEGACY_DATA_PATHS = [
    "/config/pyscript/apps/smart_light_engine/learning_data.json",
    "/config/pyscript/apps/passable_smart_light_engine/learning_data.json",
]

# Configuration keys
CONF_ROOM_ID = "room_id"
CONF_ROOM_NAME = "room_name"
CONF_LIGHT_ENTITY = "light_entity"
CONF_SECONDARY_LIGHTS = "secondary_lights"
CONF_SUPPRESS_MAIN_WHEN_SECONDARY_ON = "suppress_main_when_secondary_on"
CONF_PRESENCE_ENTITIES = "presence_entity"
CONF_LUX_SENSOR = "lux_sensor"
CONF_TARGET_LUX = "target_lux"
CONF_DEFAULT_LUX_RATIO = "default_lux_ratio"
CONF_PRESENCE_TIMEOUT_MIN = "presence_timeout_min"
CONF_TIMEOUT_SCALE_ENTITIES = "timeout_scale_entities"
CONF_TIMEOUT_SCALE_FACTOR = "timeout_scale_factor"
CONF_MIN_OCCUPIED_PCT = "min_occupied_pct"

CONF_CIRCADIAN_ENABLED = "circadian_enabled"
CONF_MIN_COLOR_TEMP = "min_color_temp"
CONF_MAX_COLOR_TEMP = "max_color_temp"

CONF_MEDIA_ENTITIES = "media_entities"
CONF_MEDIA_SEED_PCT = "media_seed_pct"
CONF_MEDIA_RESPECT_AMBIENT_LUX = "media_respect_ambient_lux"
CONF_MEDIA_LEARN_PREFS = "media_learn_prefs"

CONF_BYPASS_FREEZE_ENTITIES = "bypass_freeze_entities"
CONF_BYPASS_OFF_ENTITIES = "bypass_off_entities"
CONF_OVERRIDE_TIMEOUT_MIN = "override_timeout_min"
CONF_MANUAL_OVERRIDE_ENTITY = "manual_override_entity"
CONF_CREATE_OVERRIDE_SWITCH = "create_override_switch"
CONF_CREATE_FREEZE_SWITCH = "create_freeze_switch"
CONF_IGNORE_MAX_BRIGHTNESS_OVERRIDE = "ignore_max_brightness_override"

CONF_LATE_NIGHT_ENABLED = "late_night_enabled"
CONF_LATE_NIGHT_PCT = "late_night_pct"
CONF_LATE_NIGHT_CONDITION_TYPE = "late_night_condition_type"
CONF_LATE_NIGHT_ENTITY = "late_night_entity"
CONF_LATE_NIGHT_ENTITY_STATES = "late_night_entity_states"
CONF_LATE_NIGHT_LEARN_PREFS = "late_night_learn_prefs"
CONF_LATE_NIGHT_START_TIME = "late_night_start_time"
CONF_LATE_NIGHT_START_ENTITY = "late_night_start_entity"
CONF_LATE_NIGHT_STOP_TIME = "late_night_stop_time"
CONF_LATE_NIGHT_STOP_ENTITY = "late_night_stop_entity"

LATE_NIGHT_MODE_FIXED_TIME = "fixed_time"
LATE_NIGHT_MODE_DATETIME_HELPER = "datetime_helper"
LATE_NIGHT_MODE_ENTITY_STATE = "entity_state"
LATE_NIGHT_MODES = [
    LATE_NIGHT_MODE_FIXED_TIME,
    LATE_NIGHT_MODE_DATETIME_HELPER,
    LATE_NIGHT_MODE_ENTITY_STATE,
]

CONF_NOTIFICATION_LIGHT_ENABLED = "notification_light_enabled"
CONF_NOTIFICATION_TRIGGER_ENTITY = "notification_trigger_entity"
CONF_NOTIFICATION_LIGHT_ENTITY = "notification_light_entity"
CONF_NOTIFICATION_COLOR = "notification_color"
CONF_NOTIFICATION_BRIGHTNESS_PCT = "notification_brightness_pct"
CONF_NOTIFICATION_PRESENCE_GATED = "notification_presence_gated"
CONF_NOTIFICATION_SUPPRESSION_ENTITIES = "notification_suppression_entities"

CONF_POWER_GRID_ENTITY = "power_grid_entity"
CONF_SETTLING_COOLDOWN_SEC = "settling_cooldown_sec"

# UI Section Identifiers
SECTION_HARDWARE = "hardware_presence"
SECTION_AUXILIARY_TUNING = "auxiliary_tuning"
SECTION_CIRCADIAN = "circadian"
SECTION_LATE_NIGHT = "late_night"
SECTION_MEDIA = "media"
SECTION_BYPASSES = "bypasses"
SECTION_OVERRIDE_BEHAVIOR = "override_behavior"
SECTION_BYPASS_ENTITIES = "bypass_entities"
SECTION_HARDWARE_SAFEGUARDS = "hardware_safeguards"
SECTION_NOTIFICATION_LIGHT = "notification_light"

# Default values
DEFAULT_NOTIFICATION_LIGHT_ENABLED = False
DEFAULT_NOTIFICATION_COLOR = [0, 0, 255]
DEFAULT_NOTIFICATION_BRIGHTNESS_PCT = 100
DEFAULT_NOTIFICATION_PRESENCE_GATED = True
DEFAULT_NOTIFICATION_SUPPRESSION_ENTITIES: List[str] = []
MODE_NOTIFICATION = "notification"

# Default values
DEFAULT_TARGET_LUX = 40
DEFAULT_LUX_RATIO = 0.20
DEFAULT_PRESENCE_TIMEOUT_MIN = 5
DEFAULT_TIMEOUT_SCALE_ENTITIES: List[str] = []
DEFAULT_TIMEOUT_SCALE_FACTOR = 3.0
DEFAULT_MIN_OCCUPIED_PCT = 0
DEFAULT_SETTLING_COOLDOWN_SEC = 45.0
DEFAULT_SECONDARY_LIGHTS: List[str] = []
DEFAULT_SUPPRESS_MAIN_WHEN_SECONDARY_ON = False
MAX_CLOSED_LOOP_TRIM_PCT = 15
SEVERE_LUX_DEFICIT_THRESHOLD = 15.0

DEFAULT_CIRCADIAN_ENABLED = True
DEFAULT_MIN_COLOR_TEMP = 2700
DEFAULT_MAX_COLOR_TEMP = 5500
DEFAULT_CIRCADIAN_UPDATE_INTERVAL_SEC = 60
DEFAULT_CIRCADIAN_MIN_DELTA_KELVIN = 30
DEFAULT_CIRCADIAN_TRANSITION_SEC = 15.0

DEFAULT_MEDIA_SEED_PCT = 20
DEFAULT_MEDIA_RESPECT_AMBIENT_LUX = True
DEFAULT_MEDIA_LEARN_PREFS = True

DEFAULT_OVERRIDE_TIMEOUT_MIN = 60
DEFAULT_IGNORE_MAX_BRIGHTNESS_OVERRIDE = True

DEFAULT_LATE_NIGHT_ENABLED = False
DEFAULT_LATE_NIGHT_PCT = 20
DEFAULT_LATE_NIGHT_CONDITION_TYPE = LATE_NIGHT_MODE_FIXED_TIME
DEFAULT_LATE_NIGHT_ENTITY_STATES = ""
DEFAULT_LATE_NIGHT_ACTIVE_STATES = [
    "on",
    "true",
    "home",
    "active",
    "sleep",
    "bedtime",
    "pre-sleep",
    "presleep",
]
DEFAULT_LATE_NIGHT_LEARN_PREFS = True
DEFAULT_LATE_NIGHT_START_TIME = "22:00:00"
DEFAULT_LATE_NIGHT_STOP_TIME = "06:00:00"

DEFAULT_POWER_GRID_ENTITY = "binary_sensor.power_grid_status"

# Grid Outage Energy Conservation configuration keys
CONF_OUTAGE_ENABLED = "outage_enabled"
CONF_OUTAGE_GRID_ENTITY = "outage_grid_entity"
CONF_OUTAGE_MAX_BRIGHTNESS_PCT = "outage_max_brightness_pct"
CONF_OUTAGE_ALLOW_MANUAL_OVERRIDE = "outage_allow_manual_override"
CONF_OUTAGE_EXTRA_LIGHTS = "outage_extra_lights"
CONF_OUTAGE_EXCLUDED_LIGHTS = "outage_excluded_lights"
CONF_OUTAGE_TURN_OFF_OUTSIDE_LIGHTS = "outage_turn_off_outside_lights"
CONF_OUTAGE_OUTSIDE_LIGHTS = "outage_outside_lights"
CONF_OUTAGE_DAYTIME_BLOCK_LIGHTS = "outage_daytime_block_lights"
CONF_OUTAGE_DAYTIME_MIN_SUN_ELEVATION = "outage_daytime_min_sun_elevation"
CONF_OUTAGE_DAYTIME_LUX_THRESHOLD = "outage_daytime_lux_threshold"
CONF_OUTAGE_DAYTIME_EXCLUDED_LIGHTS = "outage_daytime_excluded_lights"
CONF_OUTAGE_BATTERY_SOC_ENTITY = "outage_battery_soc_entity"
CONF_OUTAGE_SOC_TIERS_ENABLED = "outage_soc_tiers_enabled"
CONF_OUTAGE_TIER1_SOC_PCT = "outage_tier1_soc_pct"
CONF_OUTAGE_TIER1_MAX_BRIGHTNESS_PCT = "outage_tier1_max_brightness_pct"
CONF_OUTAGE_TIER2_SOC_PCT = "outage_tier2_soc_pct"
CONF_OUTAGE_TIER2_MAX_BRIGHTNESS_PCT = "outage_tier2_max_brightness_pct"
CONF_OUTAGE_SOC_HYSTERESIS_PCT = "outage_soc_hysteresis_pct"

# Grid Outage Energy Conservation defaults & tuning
DEFAULT_OUTAGE_ENABLED = True
DEFAULT_OUTAGE_GRID_ENTITY = DEFAULT_POWER_GRID_ENTITY
DEFAULT_OUTAGE_MAX_BRIGHTNESS_PCT = 50
DEFAULT_OUTAGE_ALLOW_MANUAL_OVERRIDE = False
DEFAULT_OUTAGE_EXTRA_LIGHTS: List[str] = []
DEFAULT_OUTAGE_EXCLUDED_LIGHTS: List[str] = []
DEFAULT_OUTAGE_TURN_OFF_OUTSIDE_LIGHTS = True
DEFAULT_OUTAGE_OUTSIDE_LIGHTS: List[str] = []
DEFAULT_OUTAGE_DAYTIME_BLOCK_LIGHTS = True
DEFAULT_OUTAGE_DAYTIME_MIN_SUN_ELEVATION = 5.0
DEFAULT_OUTAGE_DAYTIME_LUX_THRESHOLD = 0
DEFAULT_OUTAGE_DAYTIME_EXCLUDED_LIGHTS: List[str] = []
DEFAULT_OUTAGE_BATTERY_SOC_ENTITY = "sensor.my_home_percentage_charged"
DEFAULT_OUTAGE_SOC_TIERS_ENABLED = True
DEFAULT_OUTAGE_TIER1_SOC_PCT = 50
DEFAULT_OUTAGE_TIER1_MAX_BRIGHTNESS_PCT = 25
DEFAULT_OUTAGE_TIER2_SOC_PCT = 20
DEFAULT_OUTAGE_TIER2_MAX_BRIGHTNESS_PCT = 15
DEFAULT_OUTAGE_SOC_HYSTERESIS_PCT = 5
OUTAGE_DAYTIME_HYSTERESIS_DEG = 1.0
OUTAGE_SOC_DWELL_SEC = 120.0
OUTAGE_GRID_RESTORE_DEBOUNCE_SEC = 15.0

OUTAGE_OFFLINE_STATES = (
    "off",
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
)
OUTAGE_CLAMP_TOLERANCE_PCT = 2
OUTAGE_CLAMP_DEBOUNCE_SEC = 0.75
OUTAGE_RESTORE_SETTLE_SEC = 10.0

# Grid Outage Energy Conservation system entity IDs & unique IDs
OUTAGE_SAVER_SWITCH_ENTITY_ID = "switch.grid_outage_energy_saver"
OUTAGE_SAVER_SWITCH_UNIQUE_ID = f"{DOMAIN}_grid_outage_saver_switch"
OUTAGE_ACTIVE_BINARY_SENSOR_ENTITY_ID = "binary_sensor.grid_outage_energy_saver_active"
OUTAGE_ACTIVE_BINARY_SENSOR_UNIQUE_ID = f"{DOMAIN}_grid_outage_saver_active"
OUTAGE_MAX_BRIGHTNESS_NUMBER_ENTITY_ID = "number.grid_outage_max_brightness"
OUTAGE_MAX_BRIGHTNESS_NUMBER_UNIQUE_ID = f"{DOMAIN}_grid_outage_max_brightness"

MIN_VISIBLE_PCT = 5
ECHO_GUARD_WINDOW_SEC = 30.0
ECHO_GUARD_TOLERANCE_PCT = 8.0

# Mesh, convergence, and arbitration timings
DEFAULT_MESH_SETTLE_SEC = 12.0
ECHO_CONVERGENCE_SETTLE_SEC = 2.5
STARTUP_SETTLE_SEC = 30.0
DWELL_TIME_SEC = 180.0
SENSOR_DEBOUNCE_SEC = 0.5
LUX_ADJUST_RATE_LIMIT_SEC = 25.0
LUX_DEADBAND_PCT = 0.10
MIN_LUX_DEADBAND = 5.0
BRIGHTNESS_HYSTERESIS_PCT = 7
OVERRIDE_FADE_TRANSITION_SEC = 7.0
BRIGHTNESS_SENSOR_DEBOUNCE_SEC = 2.5
BRIGHTNESS_SENSOR_DEADBAND_PCT = 2
TURN_ON_SETTLE_DEBOUNCE_SEC = 1.2
STAGGERED_TURN_ON_WINDOW_SEC = 4.0

# Active states: idle and standby excluded to prevent media lockup
ACTIVE_STATES = ["on", "playing", "true", "home", "paused", "buffering"]

# Event names (for backward compatibility)
EVENT_SMART_LIGHT_ENGINE = "smart_light_engine_event"
EVENT_PASSABLE_SMART_LIGHT_ENGINE = "passable_smart_light_engine_event"

# Services
SERVICE_RESET_LEARNING_DATA = "reset_learning_data"
ATTR_RESET_ROOM_ID = "room_id"
ATTR_RESET_TYPE = "reset_type"
RESET_TYPES = ["all", "user_prefs", "room_curves", "media_prefs", "late_night_prefs"]

SERVICE_CALIBRATE_ROOM_CURVE = "calibrate_room_curve"
ATTR_CALIBRATE_ROOM_ID = "room_id"
ATTR_CALIBRATE_FORCE = "force"

SERVICE_CLEAR_MANUAL_OVERRIDE = "clear_manual_override"
ATTR_OVERRIDE_ROOM_ID = "room_id"

SERVICE_CLEAR_NOTIFICATION = "clear_notification"
ATTR_NOTIFICATION_ROOM_ID = "room_id"

# Presence Simulation configuration keys
CONF_SIMULATION_ENABLED = "simulation_enabled"
CONF_SIMULATION_LABEL = "simulation_label"
CONF_SIMULATION_MODE = "simulation_mode"
CONF_SIMULATION_LOOKBACK_DAYS = "simulation_lookback_days"
CONF_SIMULATION_JITTER_MIN = "simulation_jitter_min"
CONF_SIMULATION_MAX_BRIGHTNESS_PCT = "simulation_max_brightness_pct"
CONF_SIMULATION_ARRIVAL_GRACE_MIN = "simulation_arrival_grace_min"

# Presence Simulation modes
SIMULATION_MODE_HYBRID = "hybrid"
SIMULATION_MODE_HISTORY = "history_replay"
SIMULATION_MODE_SYNTHETIC = "synthetic_routine"
SIMULATION_MODES = [SIMULATION_MODE_HYBRID, SIMULATION_MODE_HISTORY, SIMULATION_MODE_SYNTHETIC]

# Presence Simulation defaults
DEFAULT_SIMULATION_ENABLED = True
DEFAULT_SIMULATION_LABEL = "lights_presence_simulation"
DEFAULT_SIMULATION_MODE = SIMULATION_MODE_HYBRID
DEFAULT_SIMULATION_LOOKBACK_DAYS = 7
DEFAULT_SIMULATION_JITTER_MIN = 15
DEFAULT_SIMULATION_MAX_BRIGHTNESS_PCT = 40
DEFAULT_SIMULATION_ARRIVAL_GRACE_MIN = 5

MODE_PRESENCE_SIMULATION = "presence_simulation"

# Presence Simulation services
SERVICE_START_PRESENCE_SIMULATION = "start_presence_simulation"
SERVICE_STOP_PRESENCE_SIMULATION = "stop_presence_simulation"

# Entity IDs & unique IDs for drop-in compatibility
PRESENCE_SIMULATION_SWITCH_ENTITY_ID = "switch.simulate_presence_away_mode"
PRESENCE_SIMULATION_SWITCH_UNIQUE_ID = "switch.simulate_presence__away_mode_"
PRESENCE_SIMULATION_MASTER_SWITCH_ENTITY_ID = "switch.presence_simulation"
PRESENCE_SIMULATION_MASTER_SWITCH_UNIQUE_ID = "passable_presence_simulation_master"

# Holiday Lighting configuration keys
CONF_HOLIDAY_LIGHTING_ENABLED = "holiday_lighting_enabled"
CONF_HOLIDAY_DECORATIONS_ENABLED = "holiday_decorations_enabled"
CONF_HOLIDAY_GLOBAL_LIGHTS = "holiday_global_lights"
CONF_HOLIDAY_GLOBAL_DECORATIONS = "holiday_global_decorations"
CONF_HOLIDAY_GLOBAL_LABEL = "holiday_global_label"
CONF_HOLIDAY_SUNSET_OFFSET_MIN = "holiday_sunset_offset_min"
CONF_HOLIDAY_SUNRISE_OFFSET_MIN = "holiday_sunrise_offset_min"
CONF_HOLIDAY_HOME_STATE_ENTITY = "holiday_home_state_entity"
CONF_HOLIDAY_OFF_TRIGGER = "holiday_off_trigger"
CONF_HOLIDAY_OFF_TIME = "holiday_off_time"
CONF_HOLIDAY_RESPECT_PRESENCE_SIMULATION = "holiday_respect_presence_simulation"
CONF_WLED_AUTO_HEAL_ENABLED = "wled_auto_heal_enabled"

# Dusk-to-Dawn Exterior Lighting configuration keys
CONF_EXTERIOR_DUSK_TO_DAWN_ENABLED = "exterior_dusk_to_dawn_enabled"
CONF_EXTERIOR_LIGHTS = "exterior_lights"
CONF_EXTERIOR_ON_TRIGGER = "exterior_on_trigger"
CONF_EXTERIOR_SUNSET_OFFSET_MIN = "exterior_sunset_offset_min"
CONF_EXTERIOR_ON_TIME = "exterior_on_time"
CONF_EXTERIOR_OFF_TRIGGER = "exterior_off_trigger"
CONF_EXTERIOR_SUNRISE_OFFSET_MIN = "exterior_sunrise_offset_min"
CONF_EXTERIOR_OFF_TIME = "exterior_off_time"
CONF_EXTERIOR_BASELINE_KELVIN = "exterior_baseline_kelvin"
CONF_EXTERIOR_BASELINE_BRIGHTNESS_PCT = "exterior_baseline_brightness_pct"
CONF_EXTERIOR_BASELINE_OVERRIDES = "exterior_baseline_overrides"
CONF_HOLIDAY_LATE_NIGHT_BEHAVIOR = "holiday_late_night_behavior"

# Decoration Plugs configuration keys
CONF_DECORATIONS_ON_TRIGGER = "decorations_on_trigger"
CONF_DECORATIONS_SUNSET_OFFSET_MIN = "decorations_sunset_offset_min"
CONF_DECORATIONS_ON_TIME = "decorations_on_time"
CONF_DECORATIONS_OFF_TRIGGER = "decorations_off_trigger"
CONF_DECORATIONS_OFF_TIME = "decorations_off_time"

# Holiday Lighting defaults
DEFAULT_HOLIDAY_LIGHTING_ENABLED = True
DEFAULT_HOLIDAY_DECORATIONS_ENABLED = True
DEFAULT_HOLIDAY_GLOBAL_LIGHTS = ["light.front_porch"]
DEFAULT_HOLIDAY_GLOBAL_DECORATIONS = []
DEFAULT_HOLIDAY_GLOBAL_LABEL = "holiday_lights"
DEFAULT_HOLIDAY_SUNSET_OFFSET_MIN = -30
DEFAULT_HOLIDAY_SUNRISE_OFFSET_MIN = 30
DEFAULT_HOLIDAY_HOME_STATE_ENTITY = "input_select.home_state"
DEFAULT_HOLIDAY_OFF_TRIGGER = "sleep"
DEFAULT_HOLIDAY_OFF_TIME = "23:00:00"
DEFAULT_HOLIDAY_RESPECT_PRESENCE_SIMULATION = True
DEFAULT_WLED_AUTO_HEAL_ENABLED = True
WLED_AUTO_HEAL_DEBOUNCE_SEC = 4.0
WLED_AUTO_HEAL_SETTLE_GRACE_SEC = 10.0
WLED_AUTO_HEAL_COOLDOWN_SEC = 45.0
WLED_AUTO_HEAL_MAX_PER_HOUR = 6
WLED_AUTO_HEAL_POLL_INTERVAL_SEC = 300.0

# Dusk-to-Dawn Exterior Lighting defaults
DEFAULT_EXTERIOR_DUSK_TO_DAWN_ENABLED = True
DEFAULT_EXTERIOR_LIGHTS = ["light.front_porch"]
DEFAULT_EXTERIOR_ON_TRIGGER = "sunset"
DEFAULT_EXTERIOR_SUNSET_OFFSET_MIN = -30
DEFAULT_EXTERIOR_ON_TIME = "18:00:00"
DEFAULT_EXTERIOR_OFF_TRIGGER = "sunrise"
DEFAULT_EXTERIOR_SUNRISE_OFFSET_MIN = 30
DEFAULT_EXTERIOR_OFF_TIME = "06:00:00"
DEFAULT_EXTERIOR_BASELINE_KELVIN = 2000
DEFAULT_EXTERIOR_BASELINE_BRIGHTNESS_PCT = 100
DEFAULT_EXTERIOR_BASELINE_OVERRIDES: dict = {}
DEFAULT_HOLIDAY_LATE_NIGHT_BEHAVIOR = "all_night"

DEFAULT_DECORATIONS_ON_TRIGGER = "sunset"
DEFAULT_DECORATIONS_SUNSET_OFFSET_MIN = 0
DEFAULT_DECORATIONS_ON_TIME = "18:00:00"
DEFAULT_DECORATIONS_OFF_TRIGGER = "sleep"
DEFAULT_DECORATIONS_OFF_TIME = "23:00:00"

# Holiday Lighting modes & settings
MODE_HOLIDAY = "holiday"
MODE_EXTERIOR_BASELINE = "exterior_baseline"
LIGHT_MODE_HUE_SCENE = "hue_scene"
LIGHT_MODE_EFFECT = "effect"
LIGHT_MODE_WLED_PRESET = "wled_preset"
LIGHT_MODE_HA_SCENE = "ha_scene"
LIGHT_MODE_RGB = "rgb"
LIGHT_MODE_COLOR_TEMP = "color_temp"
LIGHT_MODE_DEFAULT = "default"
LIGHT_MODE_OFF = "off"
LIGHT_MODES = [
    LIGHT_MODE_HUE_SCENE,
    LIGHT_MODE_EFFECT,
    LIGHT_MODE_WLED_PRESET,
    LIGHT_MODE_HA_SCENE,
    LIGHT_MODE_RGB,
    LIGHT_MODE_COLOR_TEMP,
]
PER_LIGHT_MODES = [LIGHT_MODE_DEFAULT, *LIGHT_MODES, LIGHT_MODE_OFF]

# Holiday Lighting entity IDs & unique IDs
HOLIDAY_LIGHTING_MASTER_SWITCH_ENTITY_ID = "switch.holiday_lighting"
HOLIDAY_LIGHTING_MASTER_SWITCH_UNIQUE_ID = "passable_holiday_lighting_master"
HOLIDAY_DECORATIONS_SWITCH_ENTITY_ID = "switch.holiday_decorations"
HOLIDAY_DECORATIONS_SWITCH_UNIQUE_ID = "passable_holiday_decorations_switch"
EXTERIOR_LIGHTING_SWITCH_ENTITY_ID = "switch.exterior_dusk_to_dawn_lighting"
EXTERIOR_LIGHTING_SWITCH_UNIQUE_ID = "passable_exterior_lighting_switch"
ACTIVE_HOLIDAY_SENSOR_ENTITY_ID = "sensor.active_holiday"
ACTIVE_HOLIDAY_SENSOR_UNIQUE_ID = "passable_active_holiday"

# Holiday Lighting storage
HOLIDAY_STORAGE_KEY = f"{DOMAIN}_holidays"
HOLIDAY_STORAGE_VERSION = 1

# Holiday Lighting services
SERVICE_APPLY_HOLIDAY_LIGHTING = "apply_holiday_lighting"
SERVICE_PREVIEW_HOLIDAY = "preview_holiday"
ATTR_HOLIDAY_NAME = "holiday_name"
ATTR_DURATION_SEC = "duration_sec"

# Default Holiday Catalog
DEFAULT_HOLIDAYS = {
    "halloween": {
        "id": "halloween",
        "name": "Halloween",
        "enabled": True,
        "start_date": "10-01",
        "end_date": "10-31",
        "icon": "mdi:ghost",
        "phrase": "Spooky Season is Here!",
        "theme_color": "#9c4600",
        "rgb_color": [156, 70, 0],
        "color_temp_kelvin": 2000,
        "brightness_pct": 100,
        "light_mode": LIGHT_MODE_HUE_SCENE,
        "hue_scene": "scene.front_porch_spooky",
        "dynamic_scene": True,
        "fallback_effect": "fire",
        "decorations_on": True,
        "participating_lights": [],
        "participating_decorations": [],
        "light_overrides": {},
    },
    "christmas": {
        "id": "christmas",
        "name": "Christmas",
        "enabled": True,
        "start_date": "12-01",
        "end_date": "12-25",
        "icon": "mdi:pine-tree",
        "phrase": "Merry Christmas!",
        "theme_color": "#2e5c3e",
        "rgb_color": [46, 92, 62],
        "color_temp_kelvin": 2000,
        "brightness_pct": 100,
        "light_mode": LIGHT_MODE_HUE_SCENE,
        "hue_scene": "scene.front_porch_christmas",
        "dynamic_scene": True,
        "fallback_effect": "prism",
        "decorations_on": True,
        "participating_lights": [],
        "participating_decorations": [],
        "light_overrides": {},
    },
    "thanksgiving": {
        "id": "thanksgiving",
        "name": "Thanksgiving",
        "enabled": True,
        "start_date": "11-15",
        "end_date": "11-30",
        "icon": "mdi:turkey",
        "phrase": "Happy Thanksgiving!",
        "theme_color": "#b45f06",
        "rgb_color": [255, 140, 0],
        "color_temp_kelvin": 2200,
        "brightness_pct": 100,
        "light_mode": LIGHT_MODE_RGB,
        "hue_scene": "",
        "dynamic_scene": False,
        "fallback_effect": "",
        "decorations_on": True,
        "participating_lights": [],
        "participating_decorations": [],
        "light_overrides": {},
    },
    "new_years_eve": {
        "id": "new_years_eve",
        "name": "New Year's Eve",
        "enabled": True,
        "start_date": "12-31",
        "end_date": "01-01",
        "icon": "mdi:party-popper",
        "phrase": "Happy New Year!",
        "theme_color": "#FFD700",
        "rgb_color": [255, 215, 0],
        "color_temp_kelvin": 2500,
        "brightness_pct": 100,
        "light_mode": LIGHT_MODE_RGB,
        "hue_scene": "",
        "dynamic_scene": False,
        "fallback_effect": "",
        "decorations_on": True,
        "participating_lights": [],
        "participating_decorations": [],
        "light_overrides": {},
    },
    "july_4th": {
        "id": "july_4th",
        "name": "July 4th",
        "enabled": True,
        "start_date": "07-01",
        "end_date": "07-05",
        "icon": "mdi:firework",
        "phrase": "Happy Independence Day!",
        "theme_color": "#1a3a6e",
        "rgb_color": [26, 58, 110],
        "color_temp_kelvin": 3000,
        "brightness_pct": 100,
        "light_mode": LIGHT_MODE_RGB,
        "hue_scene": "",
        "dynamic_scene": False,
        "fallback_effect": "",
        "decorations_on": False,
        "participating_lights": [],
        "participating_decorations": [],
        "light_overrides": {},
    },
    "memorial_day": {
        "id": "memorial_day",
        "name": "Memorial Day",
        "enabled": True,
        "start_date": "05-24",
        "end_date": "05-31",
        "icon": "mdi:flag-variant",
        "phrase": "Honoring Our Heroes",
        "theme_color": "#1a3a6e",
        "rgb_color": [26, 58, 110],
        "color_temp_kelvin": 3000,
        "brightness_pct": 100,
        "light_mode": LIGHT_MODE_RGB,
        "hue_scene": "",
        "dynamic_scene": False,
        "fallback_effect": "",
        "decorations_on": False,
        "participating_lights": [],
        "participating_decorations": [],
        "light_overrides": {},
    },
    "labor_day": {
        "id": "labor_day",
        "name": "Labor Day",
        "enabled": True,
        "start_date": "09-01",
        "end_date": "09-07",
        "icon": "mdi:flag-variant",
        "phrase": "Happy Labor Day!",
        "theme_color": "#1a3a6e",
        "rgb_color": [26, 58, 110],
        "color_temp_kelvin": 3000,
        "brightness_pct": 100,
        "light_mode": LIGHT_MODE_RGB,
        "hue_scene": "",
        "dynamic_scene": False,
        "fallback_effect": "",
        "decorations_on": False,
        "participating_lights": [],
        "participating_decorations": [],
        "light_overrides": {},
    },
    "valentines_day": {
        "id": "valentines_day",
        "name": "Valentine's Day",
        "enabled": True,
        "start_date": "02-07",
        "end_date": "02-14",
        "icon": "mdi:heart-multiple",
        "phrase": "Love is in the Air!",
        "theme_color": "#8a1c2e",
        "rgb_color": [138, 28, 46],
        "color_temp_kelvin": 2200,
        "brightness_pct": 100,
        "light_mode": LIGHT_MODE_RGB,
        "hue_scene": "",
        "dynamic_scene": False,
        "fallback_effect": "",
        "decorations_on": False,
        "participating_lights": [],
        "participating_decorations": [],
        "light_overrides": {},
    },
    "st_patricks_day": {
        "id": "st_patricks_day",
        "name": "St. Patrick's Day",
        "enabled": True,
        "start_date": "03-10",
        "end_date": "03-17",
        "icon": "mdi:clover",
        "phrase": "Feeling Lucky?",
        "theme_color": "#51f569",
        "rgb_color": [81, 245, 105],
        "color_temp_kelvin": 3000,
        "brightness_pct": 100,
        "light_mode": LIGHT_MODE_RGB,
        "hue_scene": "",
        "dynamic_scene": False,
        "fallback_effect": "",
        "decorations_on": False,
        "participating_lights": [],
        "participating_decorations": [],
        "light_overrides": {},
    },
}

# Curated WLED Holiday & Everyday Animation Themes (using standard WLED effects, palettes & color slots)
WLED_HOLIDAY_THEMES = [
    # --- Christmas & Winter ---
    {
        "id": "christmas_pure_red_green_chase",
        "name": "Pure Red & Green Chase",
        "holiday_ids": ["christmas"],
        "icon": "mdi:string-lights",
        "swatch": "#d50000",
        "colors": ["#ff0000", "#00dc00", "#ff0000", "#00dc00"],
        "rgb_color": [255, 0, 0],
        "wled_colors": [[255, 0, 0], [0, 220, 0], [0, 0, 0]],
        "light_mode": LIGHT_MODE_EFFECT,
        "effect": "Chase 2",
        "wled_palette": "* Colors 1&2",
        "effect_speed": 90,
        "effect_intensity": 155,
        "brightness_pct": 100,
        "description": "Strictly pure red and pure green chasing cleanly along the eaves (zero yellow or gold).",
    },
    {
        "id": "christmas_pure_red_green_twinkle",
        "name": "Pure Red & Green Twinkle",
        "holiday_ids": ["christmas"],
        "icon": "mdi:pine-tree",
        "swatch": "#c62828",
        "colors": ["#ff0000", "#00dc00", "#ff0000", "#00dc00"],
        "rgb_color": [255, 0, 0],
        "wled_colors": [[255, 0, 0], [0, 220, 0], [0, 0, 0]],
        "light_mode": LIGHT_MODE_EFFECT,
        "effect": "Twinklefox",
        "wled_palette": "* Colors Only",
        "effect_speed": 85,
        "effect_intensity": 165,
        "brightness_pct": 100,
        "description": "Strictly pure red and holly green twinkling smoothly with zero yellow/orange bleed.",
    },
    {
        "id": "christmas_pure_red_green_white",
        "name": "Pure Red, Green & White Chase",
        "holiday_ids": ["christmas"],
        "icon": "mdi:string-lights",
        "swatch": "#2e7d32",
        "colors": ["#ff0000", "#00dc00", "#fff0d8"],
        "rgb_color": [255, 0, 0],
        "wled_colors": [[255, 0, 0], [0, 220, 0], [255, 235, 200]],
        "light_mode": LIGHT_MODE_EFFECT,
        "effect": "Chase 3",
        "wled_palette": "* Colors Only",
        "effect_speed": 85,
        "effect_intensity": 155,
        "brightness_pct": 100,
        "description": "Crisp 3-color alternating pure red, holly green, and warm white chase.",
    },
    {
        "id": "christmas_pure_candy_cane",
        "name": "Pure Candy Cane Chase",
        "holiday_ids": ["christmas"],
        "icon": "mdi:candycane",
        "swatch": "#e53935",
        "colors": ["#ff0000", "#ffffff", "#ff0000", "#ffffff"],
        "rgb_color": [255, 0, 0],
        "wled_colors": [[255, 0, 0], [255, 245, 240], [0, 0, 0]],
        "light_mode": LIGHT_MODE_EFFECT,
        "effect": "Chase 2",
        "wled_palette": "* Colors 1&2",
        "effect_speed": 90,
        "effect_intensity": 150,
        "brightness_pct": 100,
        "description": "Strictly peppermint red and crisp white stripes chasing along the roofline.",
    },
    {
        "id": "christmas_red_green_twinkle",
        "name": "Christmas Red, Green & Gold Twinkle",
        "holiday_ids": ["christmas"],
        "icon": "mdi:pine-tree",
        "swatch": "#c62828",
        "colors": ["#d50000", "#1b5e20", "#ffca28", "#b71c1c", "#2e7d32"],
        "light_mode": LIGHT_MODE_EFFECT,
        "effect": "Twinklefox",
        "wled_palette": "Jul",
        "effect_speed": 90,
        "effect_intensity": 165,
        "brightness_pct": 100,
        "description": "Nordic Jul palette: crimson, holly green, and warm golden amber twinkling gently.",
    },
    {
        "id": "christmas_jul_chase",
        "name": "Christmas Red, Green & Gold Stream",
        "holiday_ids": ["christmas"],
        "icon": "mdi:string-lights",
        "swatch": "#b71c1c",
        "colors": ["#d50000", "#2e7d32", "#ffca28", "#c62828"],
        "rgb_color": [220, 20, 20],
        "light_mode": LIGHT_MODE_EFFECT,
        "effect": "Stream 2",
        "wled_palette": "Jul",
        "effect_speed": 85,
        "effect_intensity": 150,
        "brightness_pct": 100,
        "description": "Nordic Jul palette: crimson, holly green, and warm golden bands streaming smoothly.",
    },
    {
        "id": "christmas_c9_twinkle",
        "name": "Christmas C9 Twinkle",
        "holiday_ids": ["christmas"],
        "icon": "mdi:pine-tree",
        "swatch": "#2e7d32",
        "colors": ["#ff1e00", "#ff8c00", "#fff4d2", "#00c853", "#1565ff"],
        "light_mode": LIGHT_MODE_EFFECT,
        "effect": "Twinklefox",
        "wled_palette": "C9 New",
        "effect_speed": 95,
        "effect_intensity": 165,
        "brightness_pct": 100,
        "description": "Classic multicolored C9 bulbs (red, amber, warm white, green, blue) with gentle twinkle.",
    },
    {
        "id": "christmas_warm_white_sparkle",
        "name": "Warm White Christmas Sparkle",
        "holiday_ids": ["christmas", "everyday"],
        "icon": "mdi:sparkles",
        "swatch": "#ffca28",
        "colors": ["#ffe0b2", "#fff8e1", "#ffca28", "#ffffff"],
        "rgb_color": [255, 205, 130],
        "light_mode": LIGHT_MODE_EFFECT,
        "effect": "Glitter",
        "wled_palette": "Vintage",
        "effect_speed": 85,
        "effect_intensity": 140,
        "brightness_pct": 95,
        "description": "Elegant warm-golden roofline with subtle twinkling white diamond sparkles.",
    },
    {
        "id": "christmas_candy_waves",
        "name": "Candy Cane Waves",
        "holiday_ids": ["christmas"],
        "icon": "mdi:candycane",
        "swatch": "#e53935",
        "colors": ["#e53935", "#ffffff", "#ff5252", "#ffffff"],
        "light_mode": LIGHT_MODE_EFFECT,
        "effect": "Colorwaves",
        "wled_palette": "Candy2",
        "effect_speed": 80,
        "effect_intensity": 160,
        "brightness_pct": 100,
        "description": "Smooth peppermint red-and-white color waves flowing across the eaves.",
    },
    {
        "id": "christmas_candy_chase",
        "name": "Candy Cane Running Chase",
        "holiday_ids": ["christmas"],
        "icon": "mdi:candycane",
        "swatch": "#d50000",
        "colors": ["#ff1744", "#ffffff", "#d50000", "#fff0f3"],
        "rgb_color": [235, 20, 40],
        "light_mode": LIGHT_MODE_EFFECT,
        "effect": "Stream",
        "wled_palette": "Candy",
        "effect_speed": 95,
        "effect_intensity": 150,
        "brightness_pct": 100,
        "description": "Crisp red and snow-white candy cane stripes gliding along the roofline.",
    },
    {
        "id": "christmas_winter_wonderland",
        "name": "Winter Wonderland Frost",
        "holiday_ids": ["christmas"],
        "icon": "mdi:snowflake",
        "swatch": "#29b6f6",
        "colors": ["#0288d1", "#4fc3f7", "#e1f5fe", "#ffffff"],
        "light_mode": LIGHT_MODE_EFFECT,
        "effect": "Fairytwinkle",
        "wled_palette": "Breeze",
        "effect_speed": 80,
        "effect_intensity": 155,
        "brightness_pct": 100,
        "description": "Icy blue, frost cyan, and snow-white fairy sparkles for a crisp winter look.",
    },
    {
        "id": "christmas_snowfall_drift",
        "name": "Snowfall Drift",
        "holiday_ids": ["christmas"],
        "icon": "mdi:weather-snowy",
        "swatch": "#81d4fa",
        "colors": ["#ffffff", "#b3e5fc", "#4fc3f7", "#e1f5fe"],
        "light_mode": LIGHT_MODE_EFFECT,
        "effect": "Twinklecat",
        "wled_palette": "Cloud",
        "effect_speed": 85,
        "effect_intensity": 170,
        "brightness_pct": 95,
        "description": "Soft falling snow-white and pale sky-blue droplets.",
    },
    {
        "id": "christmas_vintage_c9",
        "name": "Vintage C9 Glow",
        "holiday_ids": ["christmas"],
        "icon": "mdi:lightbulb-on-outline",
        "swatch": "#f57c00",
        "colors": ["#d32f2f", "#ff8f00", "#ffd54f", "#2e7d32", "#1976d2"],
        "light_mode": LIGHT_MODE_EFFECT,
        "effect": "Colortwinkles",
        "wled_palette": "C9 2",
        "effect_speed": 75,
        "effect_intensity": 150,
        "brightness_pct": 100,
        "description": "Nostalgic saturated C9 bulbs gently breathing in and out.",
    },
    {
        "id": "christmas_fairy_c9",
        "name": "Merry C9 Fairy Lights",
        "holiday_ids": ["christmas"],
        "icon": "mdi:star-four-points",
        "swatch": "#ef6c00",
        "colors": ["#ff1e00", "#ff8c00", "#fff4d2", "#00c853", "#1565ff"],
        "light_mode": LIGHT_MODE_EFFECT,
        "effect": "Fairy",
        "wled_palette": "C9 New",
        "effect_speed": 80,
        "effect_intensity": 160,
        "brightness_pct": 100,
        "description": "Cozy classic multicolor fairy lights with relaxed shimmer.",
    },
    {
        "id": "christmas_evergreen_shimmer",
        "name": "Evergreen & Snow Shimmer",
        "holiday_ids": ["christmas"],
        "icon": "mdi:pine-tree-variant",
        "swatch": "#1b5e20",
        "colors": ["#0b3d0b", "#1b5e20", "#43a047", "#ffffff"],
        "light_mode": LIGHT_MODE_EFFECT,
        "effect": "Glitter",
        "wled_palette": "Forest",
        "effect_speed": 90,
        "effect_intensity": 150,
        "brightness_pct": 100,
        "description": "Deep pine and emerald green with sparkling snow-white glints.",
    },
    {
        "id": "christmas_northern_lights",
        "name": "Northern Lights Aurora",
        "holiday_ids": ["christmas"],
        "icon": "mdi:aurora",
        "swatch": "#00bfa5",
        "colors": ["#00e676", "#00bcd4", "#3f51b5", "#8e24aa"],
        "light_mode": LIGHT_MODE_EFFECT,
        "effect": "Aurora",
        "wled_palette": "Aurora",
        "effect_speed": 75,
        "effect_intensity": 155,
        "brightness_pct": 100,
        "description": "Flowing winter emerald, arctic teal, and twilight violet aurora curtains.",
    },
    {
        "id": "christmas_c9_candle",
        "name": "Cozy C9 Candlelight",
        "holiday_ids": ["christmas"],
        "icon": "mdi:candle",
        "swatch": "#e65100",
        "colors": ["#e53935", "#fb8c00", "#fdd835", "#43a047", "#1e88e5"],
        "rgb_color": [255, 130, 30],
        "light_mode": LIGHT_MODE_EFFECT,
        "effect": "Fairytwinkle",
        "wled_palette": "C9",
        "effect_speed": 85,
        "effect_intensity": 140,
        "brightness_pct": 95,
        "description": "Warm vintage C9 shimmer gently flickering across every pixel.",
    },
    {
        "id": "christmas_grintage_whimsy",
        "name": "Whimsical Vintage Holiday",
        "holiday_ids": ["christmas"],
        "icon": "mdi:gift",
        "swatch": "#8d6e63",
        "colors": ["#c62828", "#ffb300", "#2e7d32", "#8d6e63"],
        "light_mode": LIGHT_MODE_EFFECT,
        "effect": "Twinklefox",
        "wled_palette": "Grintage",
        "effect_speed": 95,
        "effect_intensity": 160,
        "brightness_pct": 100,
        "description": "Warm antique gold, muted holly green, and ruby red vintage sparkle.",
    },
    {
        "id": "christmas_hearth_fire",
        "name": "Cozy Hearth Glow",
        "holiday_ids": ["christmas", "thanksgiving"],
        "icon": "mdi:fireplace",
        "swatch": "#d84315",
        "colors": ["#bf360c", "#ff6d00", "#ffab00", "#ffe082"],
        "rgb_color": [255, 110, 20],
        "light_mode": LIGHT_MODE_EFFECT,
        "effect": "Fire 2012",
        "wled_palette": "Fire",
        "effect_speed": 65,
        "effect_intensity": 125,
        "brightness_pct": 90,
        "description": "Gentle warm amber and glowing ember fireplace flicker for cold winter evenings.",
    },
    # --- Halloween ---
    {
        "id": "halloween_pure_orange_purple",
        "name": "Pure Orange & Purple Chase",
        "holiday_ids": ["halloween"],
        "icon": "mdi:pumpkin",
        "swatch": "#ff6d00",
        "colors": ["#ff4b00", "#9b00ff", "#ff4b00", "#9b00ff"],
        "rgb_color": [255, 75, 0],
        "wled_colors": [[255, 75, 0], [155, 0, 255], [0, 0, 0]],
        "light_mode": LIGHT_MODE_EFFECT,
        "effect": "Chase 2",
        "wled_palette": "* Colors 1&2",
        "effect_speed": 90,
        "effect_intensity": 155,
        "brightness_pct": 100,
        "description": "Strictly pumpkin orange and spooky purple chasing cleanly with zero muddy blends.",
    },
    {
        "id": "halloween_pure_spooky_trio",
        "name": "Pure Orange, Purple & Slime Green",
        "holiday_ids": ["halloween"],
        "icon": "mdi:spider",
        "swatch": "#7b1fa2",
        "colors": ["#ff4b00", "#9b00ff", "#28ff00"],
        "rgb_color": [255, 75, 0],
        "wled_colors": [[255, 75, 0], [155, 0, 255], [40, 255, 0]],
        "light_mode": LIGHT_MODE_EFFECT,
        "effect": "Chase 3",
        "wled_palette": "* Colors Only",
        "effect_speed": 90,
        "effect_intensity": 155,
        "brightness_pct": 100,
        "description": "Classic 3-color Halloween chase in pure orange, violet, and toxic green.",
    },
    {
        "id": "halloween_fire",
        "name": "Halloween Spooky Fire",
        "holiday_ids": ["halloween"],
        "icon": "mdi:fire",
        "swatch": "#e65100",
        "colors": ["#4a0000", "#d50000", "#ff6d00", "#ffca28"],
        "light_mode": LIGHT_MODE_EFFECT,
        "effect": "Fire 2012",
        "wled_palette": "Fire",
        "effect_speed": 120,
        "effect_intensity": 180,
        "brightness_pct": 100,
        "description": "Flickering orange and crimson cauldron flame glow.",
    },
    {
        "id": "halloween_eyes",
        "name": "Halloween Eyes",
        "holiday_ids": ["halloween"],
        "icon": "mdi:ghost",
        "swatch": "#6a1b9a",
        "colors": ["#ff6f00", "#e65100", "#8e24aa", "#ffab00"],
        "rgb_color": [255, 95, 0],
        "light_mode": LIGHT_MODE_EFFECT,
        "effect": "Halloween Eyes",
        "wled_palette": "Autumn",
        "effect_speed": 110,
        "effect_intensity": 165,
        "brightness_pct": 100,
        "description": "Eerie blinking pairs of orange eyes appearing along the dark roofline.",
    },
    {
        "id": "halloween_toxic_shadows",
        "name": "Spooky Toxic Shadows",
        "holiday_ids": ["halloween"],
        "icon": "mdi:spider",
        "swatch": "#558b2f",
        "colors": ["#76ff03", "#2e7d32", "#7b1fa2", "#1a237e"],
        "light_mode": LIGHT_MODE_EFFECT,
        "effect": "Dancing Shadows",
        "wled_palette": "Toxy Reaf",
        "effect_speed": 105,
        "effect_intensity": 170,
        "brightness_pct": 100,
        "description": "Haunted toxic slime-green and eerie purple moving shadow pulses.",
    },
    {
        "id": "halloween_lightning",
        "name": "Haunted Storm",
        "holiday_ids": ["halloween"],
        "icon": "mdi:weather-lightning",
        "swatch": "#4527a0",
        "colors": ["#ff6d00", "#bf360c", "#ffffff", "#5e35b1"],
        "rgb_color": [255, 100, 0],
        "light_mode": LIGHT_MODE_EFFECT,
        "effect": "Lightning",
        "wled_palette": "Orangery",
        "effect_speed": 115,
        "effect_intensity": 160,
        "brightness_pct": 100,
        "description": "Dramatic pumpkin-orange base with sudden stormy lightning flashes.",
    },
    {
        "id": "halloween_wicked_twinkle",
        "name": "Wicked Purple & Orange",
        "holiday_ids": ["halloween"],
        "icon": "mdi:wizard-hat",
        "swatch": "#7b1fa2",
        "colors": ["#ff6d00", "#9c27b0", "#ff9100", "#4a148c"],
        "light_mode": LIGHT_MODE_EFFECT,
        "effect": "Twinklefox",
        "wled_palette": "Sunset 2",
        "effect_speed": 95,
        "effect_intensity": 165,
        "brightness_pct": 100,
        "description": "Rich pumpkin orange and witchy violet twilight twinkle.",
    },
    # --- Thanksgiving & Fall ---
    {
        "id": "thanksgiving_autumn_candle",
        "name": "Autumn Harvest Glow",
        "holiday_ids": ["thanksgiving"],
        "icon": "mdi:turkey",
        "swatch": "#bf360c",
        "colors": ["#8d2b0b", "#d84315", "#ff8f00", "#ffd54f"],
        "rgb_color": [255, 130, 10],
        "light_mode": LIGHT_MODE_EFFECT,
        "effect": "Fire 2012",
        "wled_palette": "Autumn",
        "effect_speed": 70,
        "effect_intensity": 135,
        "brightness_pct": 95,
        "description": "Gentle flickering harvest amber, rust, and autumn gold glow.",
    },
    {
        "id": "thanksgiving_sunset_waves",
        "name": "Harvest Sunset Waves",
        "holiday_ids": ["thanksgiving"],
        "icon": "mdi:weather-sunset",
        "swatch": "#d84315",
        "colors": ["#bf360c", "#ef6c00", "#ffa726", "#ffe0b2"],
        "light_mode": LIGHT_MODE_EFFECT,
        "effect": "Colorwaves",
        "wled_palette": "Orangery",
        "effect_speed": 75,
        "effect_intensity": 145,
        "brightness_pct": 95,
        "description": "Gentle flowing autumn gold, rust, and copper waves.",
    },
    {
        "id": "thanksgiving_maple_twinkle",
        "name": "Golden Maple Twinkle",
        "holiday_ids": ["thanksgiving"],
        "icon": "mdi:leaf-maple",
        "swatch": "#f57f17",
        "colors": ["#c62828", "#ef6c00", "#fbc02d", "#ff8a65"],
        "light_mode": LIGHT_MODE_EFFECT,
        "effect": "Twinklefox",
        "wled_palette": "Sunset",
        "effect_speed": 80,
        "effect_intensity": 150,
        "brightness_pct": 95,
        "description": "Calm twinkling fall foliage in burnt red, amber, and harvest gold.",
    },
    # --- New Year's Eve ---
    {
        "id": "nye_festive_aurora",
        "name": "NYE Festive Aurora",
        "holiday_ids": ["new_years_eve"],
        "icon": "mdi:aurora",
        "swatch": "#d500f9",
        "colors": ["#ff1744", "#ffea00", "#00e5ff", "#d500f9"],
        "rgb_color": [255, 215, 0],
        "light_mode": LIGHT_MODE_EFFECT,
        "effect": "Aurora",
        "wled_palette": "Party",
        "effect_speed": 65,
        "effect_intensity": 140,
        "brightness_pct": 100,
        "description": "Smooth, slow-drifting festive aurora ribbons with zero harsh flicker.",
    },
    {
        "id": "nye_champagne_midnight_waves",
        "name": "Champagne Gold & Midnight Waves",
        "holiday_ids": ["new_years_eve"],
        "icon": "mdi:waves",
        "swatch": "#ffd54f",
        "colors": ["#fff8e1", "#ffd54f", "#ffb300", "#1e88e5"],
        "rgb_color": [255, 215, 0],
        "light_mode": LIGHT_MODE_EFFECT,
        "effect": "Colorwaves",
        "wled_palette": "Yelblu Hot",
        "effect_speed": 65,
        "effect_intensity": 130,
        "brightness_pct": 100,
        "description": "Silky, flicker-free liquid waves of champagne gold, warm white, and midnight blue.",
    },
    {
        "id": "nye_soft_champagne_starlight",
        "name": "Soft Champagne Starlight",
        "holiday_ids": ["new_years_eve"],
        "icon": "mdi:star-four-points",
        "swatch": "#ffca28",
        "colors": ["#ffe0b2", "#ffca28", "#fff8e1", "#8d6e63"],
        "rgb_color": [255, 215, 0],
        "light_mode": LIGHT_MODE_EFFECT,
        "effect": "Twinklefox",
        "wled_palette": "Vintage",
        "effect_speed": 55,
        "effect_intensity": 135,
        "brightness_pct": 100,
        "description": "Gentle, slow fade-in and fade-out champagne starlight without harsh strobing.",
    },
    {
        "id": "nye_gold_warm_white_glide",
        "name": "Pure Gold & Warm White Glide",
        "holiday_ids": ["new_years_eve"],
        "icon": "mdi:shimmer",
        "swatch": "#ffc300",
        "colors": ["#ffc300", "#fff0d2", "#ffc300", "#fff0d2"],
        "rgb_color": [255, 195, 0],
        "wled_colors": [[255, 195, 0], [255, 240, 210], [0, 0, 0]],
        "light_mode": LIGHT_MODE_EFFECT,
        "effect": "Flow",
        "wled_palette": "* Colors 1&2",
        "effect_speed": 60,
        "effect_intensity": 140,
        "brightness_pct": 100,
        "description": "Calm, classy river of pure champagne gold and warm white gliding smoothly.",
    },
    {
        "id": "nye_fireworks_party",
        "name": "NYE Fireworks Burst",
        "holiday_ids": ["new_years_eve"],
        "icon": "mdi:firework",
        "swatch": "#f9a825",
        "colors": ["#ff1744", "#ffea00", "#00e5ff", "#d500f9"],
        "light_mode": LIGHT_MODE_EFFECT,
        "effect": "Fireworks Starburst",
        "wled_palette": "Party",
        "effect_speed": 140,
        "effect_intensity": 190,
        "brightness_pct": 100,
        "description": "Vibrant multicolored fireworks starbursts for New Year's Eve.",
    },
    {
        "id": "nye_champagne_glitter",
        "name": "Champagne Gold Glitter",
        "holiday_ids": ["new_years_eve"],
        "icon": "mdi:party-popper",
        "swatch": "#ffd54f",
        "colors": ["#fff8e1", "#ffd54f", "#ffb300", "#42a5f5"],
        "light_mode": LIGHT_MODE_EFFECT,
        "effect": "Glitter",
        "wled_palette": "Yelblu Hot",
        "effect_speed": 110,
        "effect_intensity": 175,
        "brightness_pct": 100,
        "description": "Shimmering champagne gold, sparkling white, and midnight blue.",
    },
    {
        "id": "nye_midnight_sparkle",
        "name": "Midnight Celebration Sparkle",
        "holiday_ids": ["new_years_eve"],
        "icon": "mdi:sparkles",
        "swatch": "#ab47bc",
        "colors": ["#ff4081", "#ffd740", "#40c4ff", "#e040fb"],
        "light_mode": LIGHT_MODE_EFFECT,
        "effect": "Sparkle+",
        "wled_palette": "Party",
        "effect_speed": 125,
        "effect_intensity": 180,
        "brightness_pct": 100,
        "description": "Lively rapid confetti sparkles across the whole roofline.",
    },
    # --- Patriotic (July 4th, Memorial Day, Labor Day) ---
    {
        "id": "july4_fireworks",
        "name": "Patriotic Fireworks",
        "holiday_ids": ["july_4th"],
        "icon": "mdi:firework",
        "swatch": "#1565c0",
        "colors": ["#d50000", "#ffffff", "#1565c0", "#ff1744"],
        "light_mode": LIGHT_MODE_EFFECT,
        "effect": "Fireworks Starburst",
        "wled_palette": "Red & Blue",
        "effect_speed": 140,
        "effect_intensity": 195,
        "brightness_pct": 100,
        "description": "Energetic red, white, and blue fireworks starbursts.",
    },
    {
        "id": "patriotic_chase",
        "name": "Pure Red, White & Blue Chase",
        "holiday_ids": ["july_4th", "labor_day", "memorial_day"],
        "icon": "mdi:flag-variant",
        "swatch": "#1e3a8a",
        "colors": ["#ff0000", "#ffffff", "#0032ff"],
        "rgb_color": [255, 0, 0],
        "wled_colors": [[255, 0, 0], [255, 255, 255], [0, 50, 255]],
        "light_mode": LIGHT_MODE_EFFECT,
        "effect": "Chase 3",
        "wled_palette": "* Colors Only",
        "effect_speed": 95,
        "effect_intensity": 160,
        "brightness_pct": 100,
        "description": "Strictly crisp red, pure white, and royal blue bands chasing evenly.",
    },
    {
        "id": "memorial_day_waves",
        "name": "Patriotic Tribute Waves",
        "holiday_ids": ["memorial_day", "labor_day"],
        "icon": "mdi:flag-variant",
        "swatch": "#1a3a6e",
        "colors": ["#b71c1c", "#ffffff", "#0d47a1"],
        "light_mode": LIGHT_MODE_EFFECT,
        "effect": "Colorwaves",
        "wled_palette": "Red & Blue",
        "effect_speed": 75,
        "effect_intensity": 145,
        "brightness_pct": 100,
        "description": "Dignified slow-moving red, white, and blue waves.",
    },
    {
        "id": "labor_day_twinkle",
        "name": "Stars & Stripes Twinkle",
        "holiday_ids": ["labor_day", "july_4th", "memorial_day"],
        "icon": "mdi:star-four-points",
        "swatch": "#283593",
        "colors": ["#d50000", "#ffffff", "#1565c0"],
        "light_mode": LIGHT_MODE_EFFECT,
        "effect": "Twinklefox",
        "wled_palette": "Red & Blue",
        "effect_speed": 90,
        "effect_intensity": 150,
        "brightness_pct": 100,
        "description": "Soft patriotic red, white, and blue starlight twinkle.",
    },
    # --- Valentine's Day ---
    {
        "id": "valentines_heartbeat",
        "name": "Valentine's Heartbeat",
        "holiday_ids": ["valentines_day"],
        "icon": "mdi:heart-multiple",
        "swatch": "#ad1457",
        "colors": ["#d81b60", "#ff80ab", "#fce4ec", "#c2185b"],
        "rgb_color": [225, 25, 95],
        "light_mode": LIGHT_MODE_EFFECT,
        "effect": "Bpm",
        "wled_palette": "Pink Candy",
        "effect_speed": 75,
        "effect_intensity": 150,
        "brightness_pct": 95,
        "description": "Romantic pulsing waves of rose, magenta, and blush pink.",
    },
    {
        "id": "valentines_sakura_twinkle",
        "name": "Rose & Sakura Twinkle",
        "holiday_ids": ["valentines_day"],
        "icon": "mdi:flower",
        "swatch": "#d81b60",
        "colors": ["#f48fb1", "#fce4ec", "#ec407a", "#ffffff"],
        "light_mode": LIGHT_MODE_EFFECT,
        "effect": "Twinklefox",
        "wled_palette": "Sakura",
        "effect_speed": 85,
        "effect_intensity": 150,
        "brightness_pct": 95,
        "description": "Soft cherry-blossom pink and warm white sparkle.",
    },
    {
        "id": "valentines_crimson_waves",
        "name": "Velvet Rose Waves",
        "holiday_ids": ["valentines_day"],
        "icon": "mdi:heart",
        "swatch": "#880e4f",
        "colors": ["#880e4f", "#d81b60", "#ff4081", "#ff80ab"],
        "light_mode": LIGHT_MODE_EFFECT,
        "effect": "Colorwaves",
        "wled_palette": "Magenta",
        "effect_speed": 75,
        "effect_intensity": 145,
        "brightness_pct": 95,
        "description": "Smooth romantic waves of deep ruby, velvet rose, and magenta.",
    },
    # --- St. Patrick's Day ---
    {
        "id": "st_patricks_pure_green_gold",
        "name": "Pure Emerald & Gold Chase",
        "holiday_ids": ["st_patricks_day"],
        "icon": "mdi:clover",
        "swatch": "#00c853",
        "colors": ["#00dc28", "#ffc300", "#00dc28", "#ffc300"],
        "rgb_color": [0, 220, 40],
        "wled_colors": [[0, 220, 40], [255, 195, 0], [0, 0, 0]],
        "light_mode": LIGHT_MODE_EFFECT,
        "effect": "Chase 2",
        "wled_palette": "* Colors 1&2",
        "effect_speed": 90,
        "effect_intensity": 150,
        "brightness_pct": 100,
        "description": "Strictly shamrock green and Irish gold chasing cleanly.",
    },
    {
        "id": "st_patricks_emerald",
        "name": "Emerald Clover Waves",
        "holiday_ids": ["st_patricks_day"],
        "icon": "mdi:clover",
        "swatch": "#2e7d32",
        "colors": ["#0b3d0b", "#1b5e20", "#43a047", "#81c784"],
        "light_mode": LIGHT_MODE_EFFECT,
        "effect": "Colorwaves",
        "wled_palette": "Forest",
        "effect_speed": 95,
        "effect_intensity": 160,
        "brightness_pct": 100,
        "description": "Lush emerald and Kelly green flowing clover waves.",
    },
    {
        "id": "st_patricks_rainbow",
        "name": "Pot of Gold Rainbow",
        "holiday_ids": ["st_patricks_day"],
        "icon": "mdi:looks",
        "swatch": "#43a047",
        "colors": ["#ff1744", "#ff9100", "#ffea00", "#00e676", "#2979ff", "#d500f9"],
        "light_mode": LIGHT_MODE_EFFECT,
        "effect": "Rainbow",
        "wled_palette": "Rainbow",
        "effect_speed": 90,
        "effect_intensity": 155,
        "brightness_pct": 100,
        "description": "Vibrant full-spectrum rainbow sweep for St. Patrick's Day.",
    },
    {
        "id": "st_patricks_shamrock_twinkle",
        "name": "Lucky Shamrock Sparkle",
        "holiday_ids": ["st_patricks_day"],
        "icon": "mdi:clover",
        "swatch": "#00c853",
        "colors": ["#1b5e20", "#00c853", "#a5d6a7", "#ffd54f"],
        "light_mode": LIGHT_MODE_EFFECT,
        "effect": "Twinklefox",
        "wled_palette": "Rivendell",
        "effect_speed": 90,
        "effect_intensity": 160,
        "brightness_pct": 100,
        "description": "Twinkling woodland greens with soft golden highlights.",
    },
    # --- Seasonal & Everyday Architectural ---
    {
        "id": "winter_blue_white",
        "name": "Winter Blue & White",
        "holiday_ids": ["christmas", "everyday"],
        "icon": "mdi:snowflake-variant",
        "swatch": "#0277bd",
        "colors": ["#0d47a1", "#1976d2", "#81d4fa", "#ffffff"],
        "light_mode": LIGHT_MODE_EFFECT,
        "effect": "Twinklefox",
        "wled_palette": "Ocean",
        "effect_speed": 80,
        "effect_intensity": 150,
        "brightness_pct": 95,
        "description": "Calm royal blue, icy azure, and pure white winter/Hanukkah twinkle.",
    },
    {
        "id": "spring_easter_pastels",
        "name": "Spring & Easter Pastels",
        "holiday_ids": ["everyday"],
        "icon": "mdi:flower-tulip",
        "swatch": "#f48fb1",
        "colors": ["#f8bbd0", "#fff59d", "#b2dfdb", "#d1c4e9"],
        "light_mode": LIGHT_MODE_EFFECT,
        "effect": "Twinklefox",
        "wled_palette": "Pastel",
        "effect_speed": 75,
        "effect_intensity": 145,
        "brightness_pct": 90,
        "description": "Soft blush pink, buttercup yellow, mint, and lavender spring pastels.",
    },
    {
        "id": "architectural_warm_white",
        "name": "Architectural Warm White",
        "holiday_ids": ["everyday"],
        "icon": "mdi:home-lightbulb-outline",
        "swatch": "#ffb74d",
        "colors": ["#ffcc80", "#ffe0b2", "#fff3e0"],
        "light_mode": LIGHT_MODE_COLOR_TEMP,
        "effect": "Solid",
        "wled_palette": "Default",
        "color_temp_kelvin": 2700,
        "brightness_pct": 65,
        "description": "Clean 2700K architectural accent glow for non-holiday nights.",
    },
    {
        "id": "architectural_soft_candle",
        "name": "Warm Architectural Candle",
        "holiday_ids": ["everyday"],
        "icon": "mdi:candle",
        "swatch": "#ffa726",
        "colors": ["#ff9800", "#ffcc80", "#ffe0b2"],
        "light_mode": LIGHT_MODE_EFFECT,
        "effect": "Candle",
        "wled_palette": "Default",
        "rgb_color": [255, 195, 130],
        "effect_speed": 65,
        "effect_intensity": 110,
        "brightness_pct": 65,
        "description": "Subtle warm amber architectural flicker.",
    },
]

