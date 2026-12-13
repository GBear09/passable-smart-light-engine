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

# Curated WLED Holiday & Everyday Animation Themes (using standard WLED effects & palettes)
WLED_HOLIDAY_THEMES = [
    {
        "id": "christmas_c9_twinkle",
        "name": "Christmas C9 Twinkle",
        "holiday_ids": ["christmas"],
        "icon": "mdi:pine-tree",
        "swatch": "#2e7d32",
        "light_mode": LIGHT_MODE_EFFECT,
        "effect": "Twinklefox",
        "wled_palette": "C9 New",
        "effect_speed": 95,
        "effect_intensity": 165,
        "brightness_pct": 100,
        "description": "Classic multicolored C9 bulbs with gentle holiday twinkle.",
    },
    {
        "id": "christmas_jul_chase",
        "name": "Christmas Red & Green Chase",
        "holiday_ids": ["christmas"],
        "icon": "mdi:string-lights",
        "swatch": "#c62828",
        "light_mode": LIGHT_MODE_EFFECT,
        "effect": "Chase 2",
        "wled_palette": "Jul",
        "effect_speed": 85,
        "effect_intensity": 150,
        "brightness_pct": 100,
        "description": "Festive red and green roofline chase animation.",
    },
    {
        "id": "christmas_candy_waves",
        "name": "Candy Cane Waves",
        "holiday_ids": ["christmas"],
        "icon": "mdi:candycane",
        "swatch": "#d32f2f",
        "light_mode": LIGHT_MODE_EFFECT,
        "effect": "Colorwaves",
        "wled_palette": "Candy2",
        "effect_speed": 80,
        "effect_intensity": 160,
        "brightness_pct": 100,
        "description": "Smooth red-and-white peppermint color waves.",
    },
    {
        "id": "christmas_c9_candle",
        "name": "Cozy C9 Candlelight",
        "holiday_ids": ["christmas"],
        "icon": "mdi:candle",
        "swatch": "#e65100",
        "light_mode": LIGHT_MODE_EFFECT,
        "effect": "Candle Multi",
        "wled_palette": "C9",
        "effect_speed": 90,
        "effect_intensity": 140,
        "brightness_pct": 95,
        "description": "Warm vintage C9 flicker across every pixel.",
    },
    {
        "id": "halloween_fire",
        "name": "Halloween Spooky Fire",
        "holiday_ids": ["halloween"],
        "icon": "mdi:fire",
        "swatch": "#e65100",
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
        "light_mode": LIGHT_MODE_EFFECT,
        "effect": "Halloween Eyes",
        "wled_palette": "Autumn",
        "effect_speed": 110,
        "effect_intensity": 165,
        "brightness_pct": 100,
        "description": "Eerie blinking eyes appearing along the roofline.",
    },
    {
        "id": "halloween_toxic_shadows",
        "name": "Spooky Toxic Shadows",
        "holiday_ids": ["halloween"],
        "icon": "mdi:spider",
        "swatch": "#558b2f",
        "light_mode": LIGHT_MODE_EFFECT,
        "effect": "Dancing Shadows",
        "wled_palette": "Toxy Reaf",
        "effect_speed": 105,
        "effect_intensity": 170,
        "brightness_pct": 100,
        "description": "Haunted green and purple moving shadow pulses.",
    },
    {
        "id": "halloween_lightning",
        "name": "Haunted Storm",
        "holiday_ids": ["halloween"],
        "icon": "mdi:weather-lightning",
        "swatch": "#4527a0",
        "light_mode": LIGHT_MODE_EFFECT,
        "effect": "Lightning",
        "wled_palette": "Orangery",
        "effect_speed": 115,
        "effect_intensity": 160,
        "brightness_pct": 100,
        "description": "Dramatic autumn flashes with stormy lightning bursts.",
    },
    {
        "id": "thanksgiving_autumn_candle",
        "name": "Autumn Harvest Candle",
        "holiday_ids": ["thanksgiving"],
        "icon": "mdi:turkey",
        "swatch": "#bf360c",
        "light_mode": LIGHT_MODE_EFFECT,
        "effect": "Candle Multi",
        "wled_palette": "Autumn",
        "effect_speed": 90,
        "effect_intensity": 150,
        "brightness_pct": 95,
        "description": "Warm amber, gold, and harvest orange candlelight.",
    },
    {
        "id": "thanksgiving_sunset_waves",
        "name": "Harvest Sunset Waves",
        "holiday_ids": ["thanksgiving"],
        "icon": "mdi:weather-sunset",
        "swatch": "#d84315",
        "light_mode": LIGHT_MODE_EFFECT,
        "effect": "Colorwaves",
        "wled_palette": "Orangery",
        "effect_speed": 75,
        "effect_intensity": 145,
        "brightness_pct": 95,
        "description": "Gentle flowing autumn gold and copper waves.",
    },
    {
        "id": "nye_fireworks_party",
        "name": "NYE Fireworks Burst",
        "holiday_ids": ["new_years_eve"],
        "icon": "mdi:firework",
        "swatch": "#f9a825",
        "light_mode": LIGHT_MODE_EFFECT,
        "effect": "Fireworks Starburst",
        "wled_palette": "Party",
        "effect_speed": 140,
        "effect_intensity": 190,
        "brightness_pct": 100,
        "description": "Celebratory sparkling bursts for New Year's Eve.",
    },
    {
        "id": "nye_champagne_glitter",
        "name": "Champagne Gold Glitter",
        "holiday_ids": ["new_years_eve"],
        "icon": "mdi:party-popper",
        "swatch": "#ffd54f",
        "light_mode": LIGHT_MODE_EFFECT,
        "effect": "Glitter",
        "wled_palette": "Yelblu Hot",
        "effect_speed": 110,
        "effect_intensity": 175,
        "brightness_pct": 100,
        "description": "Shimmering gold and white champagne sparkle.",
    },
    {
        "id": "july4_fireworks",
        "name": "Patriotic Fireworks",
        "holiday_ids": ["july_4th"],
        "icon": "mdi:firework",
        "swatch": "#1565c0",
        "light_mode": LIGHT_MODE_EFFECT,
        "effect": "Fireworks Starburst",
        "wled_palette": "Red & Blue",
        "effect_speed": 140,
        "effect_intensity": 195,
        "brightness_pct": 100,
        "description": "Red, white, and blue fireworks starbursts.",
    },
    {
        "id": "patriotic_chase",
        "name": "Red, White & Blue Chase",
        "holiday_ids": ["july_4th", "labor_day"],
        "icon": "mdi:flag-variant",
        "swatch": "#1e3a8a",
        "light_mode": LIGHT_MODE_EFFECT,
        "effect": "Chase 3",
        "wled_palette": "Red & Blue",
        "effect_speed": 95,
        "effect_intensity": 160,
        "brightness_pct": 100,
        "description": "Classic three-color patriotic chase across the eaves.",
    },
    {
        "id": "memorial_day_waves",
        "name": "Patriotic Tribute Waves",
        "holiday_ids": ["memorial_day", "labor_day"],
        "icon": "mdi:flag-variant",
        "swatch": "#1a3a6e",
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
        "light_mode": LIGHT_MODE_EFFECT,
        "effect": "Twinklefox",
        "wled_palette": "Red & Blue",
        "effect_speed": 90,
        "effect_intensity": 150,
        "brightness_pct": 100,
        "description": "Soft patriotic twinkle for late-summer evenings.",
    },
    {
        "id": "valentines_heartbeat",
        "name": "Valentine's Heartbeat",
        "holiday_ids": ["valentines_day"],
        "icon": "mdi:heart-multiple",
        "swatch": "#ad1457",
        "light_mode": LIGHT_MODE_EFFECT,
        "effect": "Heartbeat",
        "wled_palette": "Pink Candy",
        "effect_speed": 95,
        "effect_intensity": 165,
        "brightness_pct": 95,
        "description": "Romantic pulsing rose, magenta, and blush pink.",
    },
    {
        "id": "valentines_sakura_twinkle",
        "name": "Rose & Sakura Twinkle",
        "holiday_ids": ["valentines_day"],
        "icon": "mdi:flower",
        "swatch": "#d81b60",
        "light_mode": LIGHT_MODE_EFFECT,
        "effect": "Twinklefox",
        "wled_palette": "Sakura",
        "effect_speed": 85,
        "effect_intensity": 150,
        "brightness_pct": 95,
        "description": "Soft cherry-blossom pink and warm white sparkle.",
    },
    {
        "id": "st_patricks_emerald",
        "name": "Emerald Clover Waves",
        "holiday_ids": ["st_patricks_day"],
        "icon": "mdi:clover",
        "swatch": "#2e7d32",
        "light_mode": LIGHT_MODE_EFFECT,
        "effect": "Colorwaves",
        "wled_palette": "Forest",
        "effect_speed": 95,
        "effect_intensity": 160,
        "brightness_pct": 100,
        "description": "Lush emerald and Kelly green flowing waves.",
    },
    {
        "id": "st_patricks_rainbow",
        "name": "Pot of Gold Rainbow",
        "holiday_ids": ["st_patricks_day"],
        "icon": "mdi:looks",
        "swatch": "#43a047",
        "light_mode": LIGHT_MODE_EFFECT,
        "effect": "Rainbow",
        "wled_palette": "Rainbow",
        "effect_speed": 90,
        "effect_intensity": 155,
        "brightness_pct": 100,
        "description": "Vibrant rainbow sweep for St. Patrick's Day.",
    },
    {
        "id": "architectural_warm_white",
        "name": "Architectural Warm White",
        "holiday_ids": ["everyday"],
        "icon": "mdi:home-lightbulb-outline",
        "swatch": "#ffb74d",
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

