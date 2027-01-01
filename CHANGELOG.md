# Changelog

All notable changes to **Passable Smart Light Engine** will be documented in this file.

## [2.25.1] - 2026-12-31

### Fixed
- **Material 3 Expressive Outage Sliders (`passable-lighting-card.js`)**: Upgraded all 8 sliders in the **Grid Outage Saver** settings editor from bare `.room-cfg-range` inputs to full Material 3 Expressive `.slider-track` + `.slider-fill.primary` + `.dimmer-range.primary` sliders with active track fill, `4px` trailing stop indicator dot, and morphing vertical handle.

## [2.25.0] - 2026-12-31

### Added
- **Native Bidirectional Battery-SoC Lighting Conservation Tiers**:
  - `GridOutageCoordinator` now evaluates Powerwall battery SoC directly during outages (`<50% -> 25%`, `<20% -> 15%`) with `+5%` upward solar recovery hysteresis and `120s` dwell, while preserving `base_max_brightness_pct` (`number.grid_outage_max_brightness`) separately so user preferences are never overwritten.
  - Exposes `soc_tiers_enabled` and live tier telemetry attributes on `binary_sensor.grid_outage_energy_saver_active` so external automations yield automatically once v2.25.0 is loaded.
- **Expanded Grid Outage Saver UI (`passable-lighting-card.js`)**:
  - Added live SoC tier badge and configurable Battery-SoC tier controls directly in the **Grid Outage Saver** settings editor.

### Fixed
- **Outage Robustness**: Added `unavailable`-safe level-based SoC evaluation, `15s` grid-restore debounce, and Bayesian `occurred_observation_entities` (`obs=[]`) startup/reload false-`on` guard so sensor blips or restarts never miss a tier crossing or exit outage mode prematurely.

## [2.24.1] - 2026-12-31

### Fixed
- **WLED Auto-Heal Stale-Target Bug on Active Holiday Save/Apply**:
  - Updated `HolidayLightingCoordinator.async_turn_on_holiday_lighting()` with an explicit `is_preview` flag so permanent applies from `passable_smart_light_engine/apply_holiday` and `passable_smart_light_engine.apply_holiday_lighting` cancel any running temporary preview, clear stale `_wled_expected_targets`, and record the newly applied WLED state as the Auto-Heal target (instead of treating explicit `holiday_id` / `holiday_name` applies as previews and snapping back to the previous effect).
  - Added `HolidayLightingCoordinator.async_refresh_after_catalog_change()` and wired `ws_save_holiday`, `ws_delete_holiday`, and Config Flow save/delete/reset handlers to re-actuate immediately when the active holiday changes (or reverts to baseline when deleted/disabled), while leaving unrelated holiday edits untouched.
  - Updated `async_preview_holiday()` revert callback to clear `_is_holiday_active` / `_is_baseline_active` before re-evaluating the schedule so ending a preview reliably restores the scheduled holiday or baseline look.

### Added
- **Calm, Flicker-Free New Year's Eve WLED Themes**: Added 4 smooth NYE themes (`NYE Festive Aurora`, `Champagne Gold & Midnight Waves`, `Soft Champagne Starlight`, and `Pure Gold & Warm White Glide`) to `WLED_HOLIDAY_THEMES` and the bundled card fallback list (and added `Flow` to `CURATED_WLED_EFFECTS`) alongside the existing fireworks/glitter/sparkle options.

## [2.24.0] - 2026-12-29

### Added
- **Daytime vs. Nighttime Grid Outage Conservation**:
  - Extended `GridOutageCoordinator` to monitor `sun.sun` elevation during active outages (with `1.0°` hysteresis) and separate daytime vs. nighttime behavior without removing existing settings.
  - During **daytime outages** (`sun.sun` elevation `>= outage_daytime_min_sun_elevation`, default `5°`), indoor lights are turned off and prevented from turning on automatically across room modes (Media, Late Night, Ambient Lux, Task Floor, and Presence Simulation).
  - During **nighttime outages** (or when `sun.sun` is unavailable), existing brightness-cap conservation (`outage_max_brightness_pct`, default `50%`) continues unchanged.
  - Added optional `outage_daytime_lux_threshold` (default `0 lx`, pure sun elevation; `1–150 lx` falls back to the nighttime cap in dark/stormy rooms) and `outage_daytime_excluded_lights` (default `[]`, for windowless rooms such as basements that stay capped instead of turned off during daytime outages).
  - Reuses the existing `outage_allow_manual_override` toggle for both daytime and nighttime (strict mode turns manual daytime turn-ons back off without locking override; hybrid mode allows manual daytime turn-ons clamped to the max brightness cap while still turning off `unavailable → on` hardware reconnects).
  - Updated `passable-lighting-card.js` summary chip, Engine status bar, and Grid Outage Saver settings subview with a dedicated **Daytime Conservation** section and live sun elevation indicator.
- **Floor Long-Press Safeguard (`passable-lighting-card.js`)**:
  - Cancelled the 450ms floor hold timer if the pointer moves more than `8px`, preventing accidental activation while scrolling.
  - Changed floor long-press (`bento`, `capsules`, `rings` layouts) to only turn floors **OFF**; when all lights on a floor are already off, long-pressing now opens the floor drawer instead of turning on every room on that floor.

## [2.23.1] - 2026-12-28

### Fixed
- **Grid Outage Saver Light-Group Startup Race**: Prevented `GridOutageCoordinator` from ever calling `light.turn_on` on a Home Assistant light group entity (such as `light.interior_lights`), which previously could turn on OFF lights across the house when the `group` integration finished loading after `passable_smart_light_engine` during a startup outage. Both `_on_indoor_light_change()` and `_async_clamp_light()` now detect group states, refresh watchers to leaf bulbs, and only clamp individual already-ON leaf lights. Added a one-shot `EVENT_HOMEASSISTANT_STARTED` listener to re-expand light groups once Home Assistant finishes starting.

## [2.23.0] - 2026-12-28

### Added
- **Grid Outage Energy Conservation ("Grid Outage Saver")**:
  - Added `GridOutageCoordinator` (`grid_outage.py`) monitoring a configurable power grid status entity (default `binary_sensor.power_grid_status`) while safely ignoring `unknown`/`unavailable` startup states.
  - Caps all powered indoor lights (Smart Light Engine rooms + configurable additional indoor lights/groups such as `light.interior_lights`, minus configurable exclusions) to a configurable max brightness (default `50%`) during a grid outage without halting room automation.
  - Supports a hybrid override setting (`outage_allow_manual_override`, default `false`): strict mode actively clamps manual raises above the cap back down; permissive mode dims lights at outage start and caps automated commands while allowing manual raises above the cap.
  - Optionally turns off Exterior Dusk-to-Dawn lights, Holiday lights, outdoor decoration plugs, and configurable additional outside lights/groups (such as `light.outside_lights`) during an outage, suppressing scheduled turn-ons and automatically resuming when grid power returns.
  - Added `switch.grid_outage_energy_saver`, `binary_sensor.grid_outage_energy_saver_active`, `number.grid_outage_max_brightness` (slider `5–100%`, step `5%` for native tiered SoC automations), `passable_smart_light_engine/update_outage_settings` WebSocket command, Config Flow options (`grid_outage_options`), and live card chip + **Grid Outage Saver** status bar & settings subview in the `Engine` tab of `passable-lighting-card.js`.
  - Pauses preference/yield curve learning during active grid outages and suppresses false manual override lockouts during the 10-second post-restoration settle window.

## [2.22.1] - 2026-12-21

### Fixed
- **Bento Pills & Ambient Capsules Tap/Hold Interaction**: Unified `layout: bento` and `layout: capsules` to match `layout: rings` — tapping anywhere on a pill or capsule (including its icon) opens that floor's light controls, and a long press (450ms) toggles all lights on that floor on/off.

## [2.22.0] - 2026-12-21

### Added
- **Slim Bento Pills (`layout: bento`) & Ambient Level Capsules (`layout: capsules`) Floor Layouts**: Added two compact Material 3 floor summary layouts alongside existing `tiles`, `rings`, and `rows` options in both the visual card editor and YAML:
  - `bento`: Balanced 6-column bento pill grid (3+2 for 5 floors, 2-column responsive fallback at narrow widths) with 1-tap icon floor toggles, `on/total · pct%` readouts, and bottom brightness hairlines.
  - `capsules`: Single-row 5-across vertical capsules with a bottom-up amber fill reflecting active-light coverage (`on/total`) and 1-tap icon toggles.

### Changed
- **Single-Line Footer Strip**: Updated `.engine-footer-strip` to stay on a single horizontal row (`flex-wrap: nowrap`) with horizontally scrollable chips and a compact right-pinned `Engine ›` link (preventing `Command Center →` from wrapping onto a second line).

## [2.21.2] - 2026-12-20

### Fixed
- **WLED Light Group Palette & Preset Fan-Out**:
  - Added `_resolve_wled_companion_selects()` in `holiday_lighting.py` so applying an effect palette or WLED preset/playlist on a Light Group fans out to **every** member controller even when a legacy saved override contains only the first member's `wled_palette_entity` or `wled_preset_entity` (while still preserving genuine external entity overrides).
  - Updated `_build_wled_target_record()` / `_record_wled_targets_for_light()` and `_detect_wled_drift()` so WLED Auto-Heal stores and checks each leaf controller's own palette/preset/playlist select entity rather than copying the first member's entity across all leaves.
  - Stopped `passable-lighting-card.js` and `config_flow.py` from pre-filling single-member `wled_palette_entity` / `wled_preset_entity` values on Light Groups, clearing legacy single-member values when overrides are edited/saved.

## [2.21.1] - 2026-12-16

### Fixed
- **Manual Override Persistence & Expiry Across Home Assistant Restarts**:
  - `PassableLightingEngine.stop()` now stops `RoomController` listeners, blocks shutdown-phase evaluations, and cancels override timer callbacks without clearing `_override_timers`, preserving active override state and remaining time for Home Assistant's shutdown `RestoreEntity` snapshot.
  - Added exact `expires_at` (ISO-8601 UTC) tracking and `async_restore_manual_override()` so `PassableLightingOverrideBinarySensor` and `PassableLightingOverrideSwitch` restore only the true remaining duration (and clear expired overrides + linked `manual_override_entity` helpers if they expired during downtime, without re-locking on startup).
  - `PassableLightingRoomSwitch.async_added_to_hass()` now restores the room's enabled state without triggering an early `enabled_toggle` evaluation before `binary_sensor` / `switch` override entities finish restoring.

## [2.21.0] - 2026-12-16

### Added
- **WLED Auto-Heal (`wled_auto_heal_enabled`)**: `HolidayLightingCoordinator` now tracks the expected per-controller WLED state (effect, color palette, speed, intensity, color slots, preset, Kelvin/RGB, and on/off) across single lights and WLED Light Groups while exterior/holiday lighting is active. If an individual WLED controller reboots (e.g., into a boot preset or `off`) or drifts without an HA user/automation context, Auto-Heal automatically restores only the affected controller after a 4s debounce while respecting manual HA user overrides, presence simulation, a 10s settle grace window, 45s cooldown, and a 6/hour loop-protection cap.
- **Settings & Telemetry**: Exposed `wled_auto_heal_enabled`, `wled_auto_heal_count`, and `wled_last_healed` in the WebSocket snapshot, and added the **WLED Auto-Heal** toggle to both the Options Flow and the in-card **Exterior & Holiday Settings** editor.

## [2.20.0] - 2026-12-13

### Added
- **Native WLED Color Slot 1 / 2 / 3 Support (`wled_colors`)**: `holiday_lighting.py` now discovers sibling WLED `sensor.*_ip` entities across single lights and WLED Light Groups and pushes exact 2-color and 3-color segment recipes via WLED's local `/json/state` API (automatically zeroing CW/WW white channels on RGBWW strips).
- **Strictly Pure Multi-Color Holiday Themes (Zero Yellow/Orange Bleed)**: Added **Pure Red & Green Chase**, **Pure Red & Green Twinkle**, **Pure Red, Green & White Chase**, **Pure Candy Cane Chase**, **Pure Orange & Purple Chase**, **Pure Orange, Purple & Slime Green**, **Pure Red, White & Blue Chase**, and **Pure Emerald & Gold Chase**, and renamed the Nordic `Jul` themes accurately to **Christmas Red, Green & Gold Twinkle** and **Christmas Red, Green & Gold Stream**.
- **Color 1 / Color 2 / Color 3 Pickers in `passable-lighting-card`**: Added interactive 3-slot color pickers (with an Optional 3rd Color toggle for strict 2-color looks) and exact slot-color pixel rendering in the Live Look Preview card.

## [2.19.1] - 2026-12-13

### Fixed
- **RGBWW White-Channel Reset on WLED Animations**: When switching an RGBWW/RGBW WLED controller from `color_temp` warm/cool white to an animated effect, `holiday_lighting.py` now cleanly exits `color_temp` mode and zeros out the dedicated white diodes (`rgbww_color: [R, G, B, 0, 0]`) so colors are never washed out in white.
- **100% Palette-Driven Holiday Chase & Sparkle Themes**: Replaced slot-color-only effects (`Chase 2`, `Chase 3`, `Running Dual`, `Solid Glitter`, `Candle Multi`, `Heartbeat`, `Fire Flicker`) in curated WLED holiday themes with palette-driven equivalents (`Stream 2`, `Stream`, `Glitter`, `Fairytwinkle`, `Fire 2012`, `Bpm`) and labeled slot-color-only effects with a `Color Slot` badge in `passable-lighting-card`.

## [2.19.0] - 2026-12-13

### Added
- **Visual WLED Color & Animation Previews**:
  - Added multi-color gradient swatches and color descriptions for all 72 WLED palettes directly inside palette chips and preview cards.
  - Added plain-English descriptions and motion-style badges (`Twinkle`, `Wave`, `Chase`, `Flicker`, `Sparkle`, `Burst`, `Calm`, `Sweep`) across WLED firmware animations.
  - Added a **Live Animated Look Preview** card in both the WLED Studio Tray and Holiday/Baseline Editor displaying virtual LED pixels animated with the chosen palette colors and effect motion style (with `prefers-reduced-motion` support) plus Speed pacing labels (`Calm`, `Balanced`, `Lively`).
  - Upgraded Holiday Editor Quick WLED Theme buttons into rich visual cards with multi-color gradient bars, effect/palette subtitles, and descriptions.
- **Expanded WLED Holiday Theme Catalog (40 Themes)**: Added 18 additional popular holiday & seasonal presets—including 11 new Christmas & Winter themes (`Classic Red & Green Twinkle`, `Warm White Christmas Sparkle`, `Winter Wonderland Frost`, `Snowfall Drift`, `Vintage C9 Glow`, `Merry C9 Fairy Lights`, `Candy Cane Running Chase`, `Evergreen & Snow Shimmer`, `Northern Lights Aurora`, `Whimsical Vintage Holiday`, `Cozy Hearth Glow`), plus extra Halloween, Thanksgiving, New Year's Eve, Valentine's Day, St. Patrick's Day, Winter Blue & White, and Spring/Easter Pastel themes.

## [2.18.0] - 2026-12-13

### Added
- **WLED Permanent Outdoor Lights & Group Companion Support**: `discover_light_companions()`, `build_light_capabilities_map()`, and holiday/baseline actuation now expand HA Light Groups via `get_light_members()`, fanning out WLED color palettes, presets, effect speed, effect intensity, and `Solid` / `Default` palette resets across every underlying WLED controller.
- **Curated WLED Holiday & Architectural Theme Library**: Added 22 curated WLED themes covering Christmas, Halloween, Thanksgiving, New Year's Eve, July 4th, Memorial Day, Labor Day, Valentine's Day, St. Patrick's Day, and Everyday Architectural Warm White.
- **WLED Studio Control Tray in `passable-lighting-card`**: Expanding `✨ WLED` on any WLED light or WLED light group reveals 1-tap Holiday & Architectural Theme chips, quick Kelvin presets (`2200K`–`4000K` + `Solid`), searchable pickers for all 200+ firmware animations and 70+ color palettes, device presets/playlists, live Speed & Intensity sliders, and UDP Sync status badges.
- **In-Card Exterior & Holiday Settings Editor + Per-Light Non-Holiday Baselines**: Added `passable_smart_light_engine/update_holiday_options` and `passable_smart_light_engine/apply_wled_theme` WebSocket APIs plus a full **Settings** view inside the **Holiday & Ext** tab to configure Exterior Dusk-to-Dawn lights, default Holiday lights, decoration plugs, schedules, and independent per-light non-holiday baselines (e.g., architectural 2700K glow on permanent outdoor lights separate from Front Porch).

### Fixed
- **WLED `"Solid"` Effect Handling**: Treated WLED `"Solid"` as the static/off effect in live light rows so WLED fixtures no longer display a false active-effect warning chip and cleanly reset animations back to static white/color.
- **Holiday Editor Truncation & Speed/Intensity Persistence**: Replaced truncated 24-effect / 16-palette chip lists with searchable pickers, added a `Test Live on Fixture` preview button, and preserved `effect_speed` and `effect_intensity` in `_serialize_holiday()`.

## [2.17.1] - 2026-12-07

### Fixed
- **UTF-8 Character Encoding**: Restored clean UTF-8 symbols (degree signs, bullets, dashes, arrows, and icons) after a double-encoding regression in the previous release.

## [2.17.0] - 2026-12-07

### Changed
- **Single-Line Summary Strip & detail_mode-Aware Alerts (`alert_layout`)**: Locked `.summary-strip-main` to a single non-wrapping line with a circular glowing `All Off` power button pinned right alongside Stats and Settings, moving overflow alert chips to a conditional `.summary-alert-substrip` in `expand` mode and capping at 1 priority chip + `+N` (with narrow `.icon-corner-badge` fallback) in `popup` mode. Applied matching `alert_layout` behavior to floor rows.

## [2.16.0] - 2026-12-04

### ✨ Room Card Runtime Embedding Support
- Added `display_mode: "room_embed"` to `passable-lighting-card` (rendering a borderless `.room-embed-list` of `_renderLightRow()` items for `embed_entities`, complete with engine room overrides, notifications, and `✨ Scenes` chips).
- Exposed `PassableLightingCard.supportsRoomEmbed = true` so `passable-room-card` can embed `passable-lighting-card` directly at runtime with zero UI drift.

## [2.13.0] - 2026-12-01

### ✨ Material 3 Expressive (M3E) Design Overhaul
- **M3E Token & Surface Hierarchy**: Added full Material 3 Expressive `--m3-*` design tokens (`--m3-surface-low` through `--m3-surface-highest`, accent roles, harmonized semantic/amber/circadian tones via `color-mix()`, shape scale, spring motion curves, state layers, and focus rings) with `ha-card` adopting `--m3-radius-card` and `--m3-surface-low`.
- **Theme-Adaptive Light & Dark Surfaces**: Replaced `--secondary-background-color` on neutral tiles, tracks, and pills and removed `#1c1c1e` / `#1e1e1e` dark-only fallbacks across both the card and Visual Editor.
- **Leading-Left Dialog Close Button**: Moved the `40×40px` circular `.close-button` to the leading left of both the **Lighting Command Center** and **Light Stats** modal headers, matching M3 dialog anatomy.
- **Expressive Motion, Shape Morphing & Accessibility**: Added `getGridOptions()` for Sections dashboards, upgraded icon/power touch targets to `34–40px`, added `:active` corner-radius morphing with spring easing (`--m3-spatial-fast`), `--ha-font-family-heading` + `--md-sys-typescale-*` typography, `:focus-visible` focus rings, mobile `28px 28px 0 0` bottom sheet with `32×4px` drag handle, and `@media (prefers-reduced-motion: reduce)` support.
