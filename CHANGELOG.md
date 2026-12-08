# Changelog

All notable changes to **Passable Smart Light Engine** will be documented in this file.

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
