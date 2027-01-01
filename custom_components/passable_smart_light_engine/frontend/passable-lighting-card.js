/**
 * Passable Lighting Card
 * Bundled companion card for Passable Smart Light Engine
 * https://github.com/GBear09/passable-smart-light-engine
 */

const CARD_VERSION = "2.25.0";
const ENGINE_DOMAIN = "passable_smart_light_engine";

const LitElement = Object.getPrototypeOf(
  customElements.get("ha-panel-lovelace") ||
    customElements.get("hui-entities-card") ||
    customElements.get("hui-masonry-view") ||
    customElements.get("hc-main")
);
const html = LitElement.prototype.html;
const css = LitElement.prototype.css;
const svg =
  LitElement.prototype.svg ||
  ((strings, ...values) => {
    const result = html(strings, ...values);
    if (result && typeof result === "object") {
      return Object.assign({}, result, { _$litType$: 2, type: "svg" });
    }
    return result;
  });

console.info(
  `%c PASSABLE-LIGHTING-CARD %c v${CARD_VERSION} IS LOADED `,
  "color: #ffffff; background: #d97706; font-weight: bold; padding: 2px 6px; border-radius: 4px 0 0 4px;",
  "color: #b45309; background: #fef3c7; font-weight: bold; padding: 2px 6px; border-radius: 0 4px 4px 0;"
);

const MODE_LABELS = {
  occupied: "Occupied",
  vacant: "Vacant",
  manual_override: "Override",
  disabled: "Auto Off",
  holiday: "Holiday",
  presence_simulation: "Away Sim",
  forced_off: "Forced Off",
  frozen: "Frozen",
  notification: "Notify",
  media: "Media",
  late_night: "Late Night",
  secondary_active: "Task Light",
  grid_outage: "Grid Outage",
};

const RESET_TYPE_OPTIONS = [
  { value: "all", label: "All Datasets" },
  { value: "user_prefs", label: "User Sun Prefs" },
  { value: "room_curves", label: "Lux Yield Curves" },
  { value: "media_prefs", label: "Media Presets" },
  { value: "late_night_prefs", label: "Late Night Presets" },
];

const CURATED_WLED_EFFECTS = [
  "Twinklefox",
  "Chase 2",
  "Chase 3",
  "Stream 2",
  "Stream",
  "Palette",
  "Colorwaves",
  "Fairytwinkle",
  "Glitter",
  "Colortwinkles",
  "Twinklecat",
  "Fairy",
  "Aurora",
  "Flow",
  "Fire 2012",
  "Fireworks Starburst",
  "Fireworks 1D",
  "Bpm",
  "Dancing Shadows",
  "Sparkle+",
  "Rainbow",
  "Breathe",
  "Shimmer",
  "Meteor",
  "Pacifica",
  "Juggle",
  "Halloween Eyes",
  "Lightning",
  "Candle",
];

const CURATED_WLED_PALETTES = [
  "* Colors 1&2",
  "* Colors Only",
  "* Color Gradient",
  "C9 New",
  "C9 2",
  "C9",
  "Jul",
  "Candy",
  "Candy2",
  "Breeze",
  "Cloud",
  "Ocean",
  "Forest",
  "Vintage",
  "Grintage",
  "Aurora",
  "Fire",
  "Autumn",
  "Lava",
  "Orangery",
  "Toxy Reaf",
  "Sunset",
  "Sunset 2",
  "Party",
  "Yelblu Hot",
  "Red & Blue",
  "Rewhi",
  "Pink Candy",
  "Sakura",
  "Magenta",
  "Rivendell",
  "Rainbow",
  "Pastel",
  "Default",
  "* Color 1",
];

const WLED_PALETTE_META = {
  "default": { colors: ["#ffab40", "#ffe082", "#ffffff"], desc: "Controller default primary color(s)" },
  "* color 1": { colors: ["#ff9800", "#ffb74d", "#ff9800"], desc: "Uses your selected primary RGB color only" },
  "* colors 1&2": { colors: ["#ff5252", "#448aff"], desc: "Alternates between your primary & secondary RGB colors" },
  "* color gradient": { colors: ["#ff5252", "#ffab40", "#448aff"], desc: "Smooth gradient across your chosen RGB colors" },
  "* colors only": { colors: ["#ff5252", "#69f0ae", "#448aff"], desc: "Uses only your custom 1–3 RGB slots" },
  "* random cycle": { colors: ["#ff1744", "#ffea00", "#00e676", "#2979ff", "#d500f9"], desc: "Continuously cycles through random palettes" },
  "jul": { colors: ["#d50000", "#1b5e20", "#ffca28", "#b71c1c", "#2e7d32"], desc: "Nordic Christmas: red, green & warm gold/yellow transitions" },
  "c9 new": { colors: ["#ff1e00", "#ff8c00", "#fff4d2", "#00c853", "#1565ff"], desc: "Classic multicolor C9 bulbs: red, amber, warm white, green & blue" },
  "c9": { colors: ["#e53935", "#fb8c00", "#fdd835", "#43a047", "#1e88e5"], desc: "Traditional saturated C9 Christmas bulbs" },
  "c9 2": { colors: ["#d32f2f", "#ff8f00", "#ffd54f", "#2e7d32", "#1976d2"], desc: "Rich vintage C9 Christmas multicolor" },
  "candy": { colors: ["#ff1744", "#ffffff", "#d50000", "#fff0f3"], desc: "Crisp peppermint red and snow white" },
  "candy2": { colors: ["#e53935", "#ffffff", "#ff5252", "#f1f8e9"], desc: "Bold candy-cane crimson, bright white & soft mint" },
  "forest": { colors: ["#0b3d0b", "#1b5e20", "#2e7d32", "#66bb6a", "#a5d6a7"], desc: "Deep pine, evergreen, and emerald holly greens" },
  "breeze": { colors: ["#0288d1", "#4fc3f7", "#e1f5fe", "#ffffff"], desc: "Icy winter sky blue, frost cyan & snow white" },
  "cloud": { colors: ["#ffffff", "#b3e5fc", "#4fc3f7", "#e1f5fe"], desc: "Soft snow white and pale winter sky blue" },
  "ocean": { colors: ["#0d47a1", "#1976d2", "#4fc3f7", "#e0f7fa"], desc: "Deep royal blue, ocean azure & crisp white foam" },
  "atlantica": { colors: ["#006064", "#00acc1", "#4dd0e1", "#b2ebf2"], desc: "Arctic teal, glacier blue & seafoam" },
  "aurora": { colors: ["#00e676", "#00bcd4", "#3f51b5", "#8e24aa"], desc: "Northern lights emerald, arctic teal & twilight violet" },
  "aurora 2": { colors: ["#1de9b6", "#00b0ff", "#651fff", "#d500f9"], desc: "Vivid polar teal, electric blue & aurora magenta" },
  "icefire": { colors: ["#0d47a1", "#29b6f6", "#ffffff", "#ff8f00", "#d50000"], desc: "Frosty icy blue & snow white contrasted with fiery amber" },
  "vintage": { colors: ["#ffe0b2", "#ffca28", "#ff8a65", "#8d6e63"], desc: "Warm antique gold, soft candle amber & creamy white" },
  "grintage": { colors: ["#c62828", "#ffb300", "#2e7d32", "#8d6e63"], desc: "Whimsical vintage holiday reds, antique gold & muted green" },
  "fire": { colors: ["#3e0000", "#d50000", "#ff6d00", "#ffca28", "#fff8e1"], desc: "Flickering cauldron crimson, bright flame orange & yellow" },
  "lava": { colors: ["#1a0000", "#b71c1c", "#ff3d00", "#ff9100", "#ffd54f"], desc: "Deep molten red, volcanic orange & hot ember gold" },
  "autumn": { colors: ["#8d2b0b", "#d84315", "#ff8f00", "#ffd54f", "#5d4037"], desc: "Rich harvest rust, pumpkin orange & warm golden amber" },
  "orangery": { colors: ["#bf360c", "#ef6c00", "#ffa726", "#ffe0b2"], desc: "Warm tangerine, copper & sunlit harvest orange" },
  "sunset": { colors: ["#4a148c", "#c62828", "#ef6c00", "#fbc02d"], desc: "Twilight purple fading into crimson, orange & gold" },
  "sunset 2": { colors: ["#311b92", "#9c27b0", "#ff6d00", "#ffab00"], desc: "Witchy twilight violet, deep purple & pumpkin orange" },
  "toxy reaf": { colors: ["#76ff03", "#2e7d32", "#7b1fa2", "#1a237e"], desc: "Spooky toxic slime green & haunted midnight purple" },
  "party": { colors: ["#ff1744", "#ffea00", "#00e5ff", "#d500f9", "#ff6d00"], desc: "Energetic celebration magenta, electric cyan, gold & red" },
  "rainbow": { colors: ["#ff1744", "#ff9100", "#ffea00", "#00e676", "#2979ff", "#d500f9"], desc: "Full vivid rainbow spectrum" },
  "rainbow bands": { colors: ["#ff1744", "#ffea00", "#00e676", "#2979ff", "#d500f9"], desc: "Stepped rainbow stripes with dark separation" },
  "yelblu hot": { colors: ["#fff8e1", "#ffd54f", "#ffb300", "#1e88e5"], desc: "Champagne gold, sparkling white & midnight blue" },
  "yelblu": { colors: ["#ffeb3b", "#fbc02d", "#1e88e5", "#0d47a1"], desc: "Bright sunny yellow and bold royal blue" },
  "yelmag": { colors: ["#ffea00", "#ff9100", "#e91e63", "#880e4f"], desc: "Golden yellow blending into rich magenta" },
  "yellowout": { colors: ["#fffde7", "#ffee58", "#fbc02d", "#f57f17"], desc: "Luminous sunlit gold and warm yellow" },
  "red & blue": { colors: ["#d50000", "#ffffff", "#1565c0"], desc: "Patriotic crimson red, crisp white & royal blue" },
  "rewhi": { colors: ["#d50000", "#ffffff", "#ff5252", "#ffffff"], desc: "Classic red and crisp white contrast" },
  "red tide": { colors: ["#b71c1c", "#ff5252", "#ffffff", "#1976d2"], desc: "Deep crimson waves with white and blue accents" },
  "red flash": { colors: ["#d50000", "#ff1744", "#ff8a80", "#ffffff"], desc: "High-energy crimson and bright white flashes" },
  "red shift": { colors: ["#4a001f", "#b71c1c", "#ff1744", "#ff80ab"], desc: "Deep burgundy shifting through vivid red to rose" },
  "red reaf": { colors: ["#880e4f", "#d81b60", "#ff5252", "#ffab91"], desc: "Coral red, ruby & warm rose tones" },
  "blink red": { colors: ["#d50000", "#212121", "#ff1744"], desc: "Bold red pulses with dark contrast" },
  "pink candy": { colors: ["#d81b60", "#ff80ab", "#fce4ec", "#c2185b"], desc: "Romantic rose pink, blush & rich berry" },
  "sakura": { colors: ["#f48fb1", "#fce4ec", "#ec407a", "#ffffff"], desc: "Delicate cherry-blossom pink & warm white" },
  "light pink": { colors: ["#fce4ec", "#f8bbd0", "#f48fb1", "#ffffff"], desc: "Soft pastel blush pink & snow white" },
  "magenta": { colors: ["#6a1b9a", "#ad1457", "#e91e63", "#ff80ab"], desc: "Velvet magenta, fuchsia & deep violet" },
  "magred": { colors: ["#880e4f", "#c2185b", "#d50000", "#ff5252"], desc: "Rich magenta blending into ruby crimson" },
  "pastel": { colors: ["#f8bbd0", "#fff59d", "#b2dfdb", "#d1c4e9"], desc: "Soft Easter/spring pink, buttercup, mint & lavender" },
  "sherbet": { colors: ["#ffab91", "#ffcc80", "#f48fb1", "#ce93d8"], desc: "Sweet peach, creamsicle orange & berry sorbet" },
  "rivendell": { colors: ["#1b5e20", "#43a047", "#a5d6a7", "#ffe082"], desc: "Woodland emerald, sage green & soft sunlit gold" },
  "beech": { colors: ["#2e7d32", "#7cb342", "#dce775", "#ffb74d"], desc: "Leafy spring green, lime & warm golden amber" },
  "landscape": { colors: ["#1b5e20", "#66bb6a", "#81d4fa", "#fff59d"], desc: "Meadow green, sky blue & sunlit cream" },
  "departure": { colors: ["#263238", "#00897b", "#80cbc4", "#e0f2f1"], desc: "Deep forest slate to serene seafoam teal" },
  "april night": { colors: ["#0d1b2a", "#1b4965", "#5fa8d3", "#cae9ff"], desc: "Cool spring midnight blue & moonlit frost" },
  "aqua flash": { colors: ["#006064", "#00e5ff", "#e0f7fa", "#ffffff"], desc: "Electric aqua cyan with bright white glints" },
  "beach": { colors: ["#ffe082", "#4fc3f7", "#00acc1", "#fff8e1"], desc: "Warm golden sand and tropical turquoise" },
  "cyane": { colors: ["#006064", "#00bcd4", "#18ffff", "#84ffff"], desc: "Pure luminous cyan and turquoise" },
  "drywet": { colors: ["#8d6e63", "#ffb74d", "#4fc3f7", "#0288d1"], desc: "Earthy desert amber meeting cool ocean blue" },
  "fairy reaf": { colors: ["#00bfa5", "#64ffda", "#ea80fc", "#ff80ab"], desc: "Magical mint teal, fairy lilac & soft pink" },
  "hult": { colors: ["#7b1fa2", "#e91e63", "#00bcd4", "#64ffda"], desc: "Vibrant neon synthwave violet, pink & cyan" },
  "hult 64": { colors: ["#6a1b9a", "#f50057", "#00e5ff", "#ffd600"], desc: "High-contrast retro neon magenta, cyan & gold" },
  "lite light": { colors: ["#fffde7", "#e1f5fe", "#fce4ec", "#ffffff"], desc: "Airy bright whites with whisper-soft tints" },
  "orange & teal": { colors: ["#ff6d00", "#ffab40", "#00897b", "#00e5ff"], desc: "Cinematic warm amber orange & cool teal" },
  "retro clown": { colors: ["#ff1744", "#ffea00", "#00e676", "#00b0ff", "#ff4081"], desc: "Playful carnival primary colors" },
  "semi blue": { colors: ["#0d47a1", "#42a5f5", "#e3f2fd", "#ffffff"], desc: "Clean sapphire blue and bright ice white" },
  "splash": { colors: ["#00e5ff", "#76ff03", "#ffea00", "#ff4081"], desc: "Bright summery pool splash hues" },
  "temperature": { colors: ["#1565c0", "#29b6f6", "#ffca28", "#ff6d00", "#d50000"], desc: "Cool blue transitioning through amber to warm red" },
  "tertiary": { colors: ["#ff6d00", "#76ff03", "#651fff"], desc: "Bold orange, chartreuse green & deep violet" },
  "tiamat": { colors: ["#d50000", "#00e676", "#2979ff", "#ffd600", "#aa00ff"], desc: "Dramatic jewel-toned multicolor spectrum" },
  "traffic light": { colors: ["#d50000", "#ffea00", "#00c853"], desc: "Bold red, yellow & green blocks" },
  "analogous": { colors: ["#ff5252", "#ff9100", "#ffd740", "#ff4081"], desc: "Harmonious neighboring warm sunset tones" },
};

const WLED_EFFECT_META = {
  "solid": { motion: "solid", tag: "Static", desc: "Steady non-animated architectural light (ideal for warm white)." },
  "twinklefox": { motion: "twinkle", tag: "Twinkle", desc: "Soft random stars smoothly fading in and out across the roofline." },
  "twinklecat": { motion: "twinkle", tag: "Twinkle", desc: "Crisp falling/twinkling starlight droplets with dark sky contrast." },
  "colortwinkles": { motion: "twinkle", tag: "Twinkle", desc: "Individual bulbs gently brightening and fading in vintage rhythm." },
  "fairy": { motion: "twinkle", tag: "Twinkle", desc: "Nostalgic fairy-light shimmer cycling softly through palette colors." },
  "fairytwinkle": { motion: "twinkle", tag: "Twinkle", desc: "Delicate twinkling fairy lights with gentle warm sparkle." },
  "twinkle": { motion: "twinkle", tag: "Twinkle", desc: "Random individual LEDs blinking on and off like holiday lights." },
  "twinkleup": { motion: "twinkle", tag: "Twinkle", desc: "Sparkling twinkles that brighten rapidly then fade gently." },
  "stream": { motion: "chase", tag: "Chase", desc: "Smooth continuous bands of your Color Palette gliding along the eaves." },
  "stream 2": { motion: "chase", tag: "Chase", desc: "Crisp repeating bands of your Color Palette chasing smoothly along the roofline." },
  "palette": { motion: "chase", tag: "Palette", desc: "Continuously scrolls the entire Color Palette across every pixel." },
  "chase 2": { motion: "chase", tag: "Color Slot", desc: "Chases Primary & Secondary RGB slots only (ignores Color Palette)." },
  "chase 3": { motion: "chase", tag: "Color Slot", desc: "Chases Primary, Secondary & Tertiary RGB slots only (ignores Color Palette)." },
  "chase": { motion: "chase", tag: "Color Slot", desc: "Classic marquee chase using Primary RGB color slot." },
  "chase rainbow": { motion: "chase", tag: "Chase", desc: "Running chase cycling smoothly through rainbow colors." },
  "running dual": { motion: "chase", tag: "Color Slot", desc: "Dual sine waves using Primary/Tertiary RGB slots (ignores Color Palette)." },
  "running": { motion: "chase", tag: "Chase", desc: "Smooth sine-wave stripes running steadily down the roofline." },
  "theater": { motion: "chase", tag: "Color Slot", desc: "Classic theater-marquee chasing dots using Primary RGB slot." },
  "colorwaves": { motion: "wave", tag: "Wave", desc: "Silky, slow-rolling waves of blended palette colors." },
  "aurora": { motion: "wave", tag: "Wave", desc: "Flowing northern-lights curtains drifting gently across the eaves." },
  "pacifica": { motion: "wave", tag: "Wave", desc: "Calm, layered ocean waves rising and falling smoothly." },
  "gradient": { motion: "wave", tag: "Wave", desc: "Smooth color gradient slowly drifting across the roofline." },
  "rainbow": { motion: "wave", tag: "Wave", desc: "Continuous full-spectrum rainbow sweep." },
  "pride 2015": { motion: "wave", tag: "Wave", desc: "Rich, ever-shifting saturated ribbons of color." },
  "lake": { motion: "wave", tag: "Wave", desc: "Gentle shimmering water reflections." },
  "flow": { motion: "wave", tag: "Wave", desc: "Smooth continuous river of palette colors." },
  "solid glitter": { motion: "sparkle", tag: "Color Slot", desc: "Solid Primary RGB color overlaid with white glitter (ignores Color Palette)." },
  "glitter": { motion: "sparkle", tag: "Sparkle", desc: "Rich Color Palette backdrop overlaid with crisp white diamond sparkles." },
  "sparkle": { motion: "sparkle", tag: "Sparkle", desc: "Individual bright sparks flashing randomly along the roofline." },
  "sparkle+": { motion: "sparkle", tag: "Sparkle", desc: "Lively dense celebratory sparkles across the strip." },
  "sparkle dark": { motion: "sparkle", tag: "Sparkle", desc: "Bright flashes emerging cleanly from a dark backdrop." },
  "shimmer": { motion: "sparkle", tag: "Sparkle", desc: "Soft pearlescent shimmer gently undulating across pixels." },
  "candle": { motion: "flicker", tag: "Flicker", desc: "Subtle single-flame warm candlelight flicker." },
  "candle multi": { motion: "flicker", tag: "Flicker", desc: "Independent cozy candle flicker on every pixel across the palette." },
  "fire 2012": { motion: "flicker", tag: "Flame", desc: "Realistic dancing cauldron / fireplace flames rising and flickering." },
  "fire flicker": { motion: "flicker", tag: "Flame", desc: "Gentle warm hearth embers softly flickering without harsh flashes." },
  "halloween eyes": { motion: "flicker", tag: "Spooky", desc: "Pairs of eerie glowing eyes blinking on and off along the dark eaves." },
  "lightning": { motion: "burst", tag: "Burst", desc: "Moody base glow punctuated by dramatic stormy lightning flashes." },
  "dancing shadows": { motion: "wave", tag: "Spooky", desc: "Haunted dark shadows drifting and pulsing across lit pixels." },
  "fireworks starburst": { motion: "burst", tag: "Burst", desc: "Exploding celebratory firework bursts fading into glowing embers." },
  "fireworks 1d": { motion: "burst", tag: "Burst", desc: "Crisp one-dimensional firework pops bursting outward along the eaves." },
  "fireworks": { motion: "burst", tag: "Burst", desc: "Random sparkling firework flashes across the strip." },
  "popcorn": { motion: "burst", tag: "Burst", desc: "Playful bright pops launching and settling softly." },
  "heartbeat": { motion: "breathe", tag: "Pulse", desc: "Romantic rhythmic double-beat pulse across the roofline." },
  "breathe": { motion: "breathe", tag: "Calm", desc: "Slow, peaceful inhale/exhale brightness fade." },
  "fade": { motion: "breathe", tag: "Calm", desc: "Smooth gentle crossfade through the entire palette." },
  "meteor": { motion: "sweep", tag: "Sweep", desc: "Bright shooting-star meteors streaking with glowing trails." },
  "scanner": { motion: "sweep", tag: "Sweep", desc: "Glowing beam sweeping smoothly back and forth." },
  "sinelon": { motion: "sweep", tag: "Sweep", desc: "Smooth gliding dot leaving a soft fading comet trail." },
  "bouncing balls": { motion: "sweep", tag: "Playful", desc: "Playful colorful orbs bouncing with gravity across the strip." },
  "ripple": { motion: "burst", tag: "Ripple", desc: "Expanding circular ripples spreading outward from random drops." },
  "bpm": { motion: "wave", tag: "Energetic", desc: "Rhythmic pulsing color bands cycling to a steady beat." },
  "juggle": { motion: "sweep", tag: "Playful", desc: "Multiple weaving colored light dots crossing smoothly in and out." },
};

const DEFAULT_WLED_HOLIDAY_THEMES = [
  {
    id: "christmas_pure_red_green_chase",
    name: "Pure Red & Green Chase",
    holiday_ids: ["christmas"],
    icon: "mdi:string-lights",
    swatch: "#d50000",
    colors: ["#ff0000", "#00dc00", "#ff0000", "#00dc00"],
    rgb_color: [255, 0, 0],
    wled_colors: [[255, 0, 0], [0, 220, 0], [0, 0, 0]],
    light_mode: "effect",
    effect: "Chase 2",
    wled_palette: "* Colors 1&2",
    effect_speed: 90,
    effect_intensity: 155,
    brightness_pct: 100,
    description: "Strictly pure red and pure green chasing cleanly (zero yellow or gold).",
  },
  {
    id: "christmas_pure_red_green_twinkle",
    name: "Pure Red & Green Twinkle",
    holiday_ids: ["christmas"],
    icon: "mdi:pine-tree",
    swatch: "#c62828",
    colors: ["#ff0000", "#00dc00", "#ff0000", "#00dc00"],
    rgb_color: [255, 0, 0],
    wled_colors: [[255, 0, 0], [0, 220, 0], [0, 0, 0]],
    light_mode: "effect",
    effect: "Twinklefox",
    wled_palette: "* Colors Only",
    effect_speed: 85,
    effect_intensity: 165,
    brightness_pct: 100,
    description: "Strictly pure red and holly green twinkling smoothly (zero yellow/orange bleed).",
  },
  {
    id: "christmas_pure_red_green_white",
    name: "Pure Red, Green & White Chase",
    holiday_ids: ["christmas"],
    icon: "mdi:string-lights",
    swatch: "#2e7d32",
    colors: ["#ff0000", "#00dc00", "#fff0d8"],
    rgb_color: [255, 0, 0],
    wled_colors: [[255, 0, 0], [0, 220, 0], [255, 235, 200]],
    light_mode: "effect",
    effect: "Chase 3",
    wled_palette: "* Colors Only",
    effect_speed: 85,
    effect_intensity: 155,
    brightness_pct: 100,
    description: "Crisp 3-color alternating pure red, holly green, and warm white chase.",
  },
  {
    id: "christmas_pure_candy_cane",
    name: "Pure Candy Cane Chase",
    holiday_ids: ["christmas"],
    icon: "mdi:candycane",
    swatch: "#e53935",
    colors: ["#ff0000", "#ffffff", "#ff0000", "#ffffff"],
    rgb_color: [255, 0, 0],
    wled_colors: [[255, 0, 0], [255, 245, 240], [0, 0, 0]],
    light_mode: "effect",
    effect: "Chase 2",
    wled_palette: "* Colors 1&2",
    effect_speed: 90,
    effect_intensity: 150,
    brightness_pct: 100,
    description: "Strictly peppermint red and crisp white stripes chasing along the roofline.",
  },
  {
    id: "christmas_c9_twinkle",
    name: "Christmas C9 Twinkle",
    holiday_ids: ["christmas"],
    icon: "mdi:pine-tree",
    swatch: "#2e7d32",
    colors: ["#ff1e00", "#ff8c00", "#fff4d2", "#00c853", "#1565ff"],
    light_mode: "effect",
    effect: "Twinklefox",
    wled_palette: "C9 New",
    effect_speed: 95,
    effect_intensity: 165,
    brightness_pct: 100,
    description: "Classic multicolored C9 bulbs twinkling softly.",
  },
  {
    id: "christmas_warm_white_sparkle",
    name: "Warm White Christmas Sparkle",
    holiday_ids: ["christmas", "everyday"],
    icon: "mdi:sparkles",
    swatch: "#ffca28",
    colors: ["#ffe0b2", "#fff8e1", "#ffca28", "#ffffff"],
    rgb_color: [255, 205, 130],
    light_mode: "effect",
    effect: "Glitter",
    wled_palette: "Vintage",
    effect_speed: 85,
    effect_intensity: 140,
    brightness_pct: 95,
    description: "Warm-golden roofline with twinkling white diamond sparkles.",
  },
  {
    id: "christmas_winter_wonderland",
    name: "Winter Wonderland Frost",
    holiday_ids: ["christmas"],
    icon: "mdi:snowflake",
    swatch: "#29b6f6",
    colors: ["#0288d1", "#4fc3f7", "#e1f5fe", "#ffffff"],
    light_mode: "effect",
    effect: "Fairytwinkle",
    wled_palette: "Breeze",
    effect_speed: 80,
    effect_intensity: 155,
    brightness_pct: 100,
    description: "Icy blue, frost cyan, and snow-white fairy sparkles.",
  },
  {
    id: "halloween_fire",
    name: "Halloween Spooky Fire",
    holiday_ids: ["halloween"],
    icon: "mdi:fire",
    swatch: "#e65100",
    colors: ["#4a0000", "#d50000", "#ff6d00", "#ffca28"],
    light_mode: "effect",
    effect: "Fire 2012",
    wled_palette: "Fire",
    effect_speed: 120,
    effect_intensity: 180,
    brightness_pct: 100,
    description: "Flickering orange and crimson cauldron flame glow.",
  },
  {
    id: "thanksgiving_autumn_candle",
    name: "Autumn Harvest Candle",
    holiday_ids: ["thanksgiving"],
    icon: "mdi:turkey",
    swatch: "#bf360c",
    colors: ["#8d2b0b", "#d84315", "#ff8f00", "#ffd54f"],
    light_mode: "effect",
    effect: "Candle Multi",
    wled_palette: "Autumn",
    effect_speed: 90,
    effect_intensity: 150,
    brightness_pct: 95,
    description: "Warm amber, gold, and harvest orange candlelight.",
  },
  {
    id: "nye_festive_aurora",
    name: "NYE Festive Aurora",
    holiday_ids: ["new_years_eve"],
    icon: "mdi:aurora",
    swatch: "#d500f9",
    colors: ["#ff1744", "#ffea00", "#00e5ff", "#d500f9"],
    rgb_color: [255, 215, 0],
    light_mode: "effect",
    effect: "Aurora",
    wled_palette: "Party",
    effect_speed: 65,
    effect_intensity: 140,
    brightness_pct: 100,
    description: "Smooth, slow-drifting festive aurora ribbons with zero harsh flicker.",
  },
  {
    id: "nye_champagne_midnight_waves",
    name: "Champagne Gold & Midnight Waves",
    holiday_ids: ["new_years_eve"],
    icon: "mdi:waves",
    swatch: "#ffd54f",
    colors: ["#fff8e1", "#ffd54f", "#ffb300", "#1e88e5"],
    rgb_color: [255, 215, 0],
    light_mode: "effect",
    effect: "Colorwaves",
    wled_palette: "Yelblu Hot",
    effect_speed: 65,
    effect_intensity: 130,
    brightness_pct: 100,
    description: "Silky, flicker-free liquid waves of champagne gold, warm white, and midnight blue.",
  },
  {
    id: "nye_soft_champagne_starlight",
    name: "Soft Champagne Starlight",
    holiday_ids: ["new_years_eve"],
    icon: "mdi:star-four-points",
    swatch: "#ffca28",
    colors: ["#ffe0b2", "#ffca28", "#fff8e1", "#8d6e63"],
    rgb_color: [255, 215, 0],
    light_mode: "effect",
    effect: "Twinklefox",
    wled_palette: "Vintage",
    effect_speed: 55,
    effect_intensity: 135,
    brightness_pct: 100,
    description: "Gentle, slow fade-in and fade-out champagne starlight without harsh strobing.",
  },
  {
    id: "nye_gold_warm_white_glide",
    name: "Pure Gold & Warm White Glide",
    holiday_ids: ["new_years_eve"],
    icon: "mdi:shimmer",
    swatch: "#ffc300",
    colors: ["#ffc300", "#fff0d2", "#ffc300", "#fff0d2"],
    rgb_color: [255, 195, 0],
    wled_colors: [[255, 195, 0], [255, 240, 210], [0, 0, 0]],
    light_mode: "effect",
    effect: "Flow",
    wled_palette: "* Colors 1&2",
    effect_speed: 60,
    effect_intensity: 140,
    brightness_pct: 100,
    description: "Calm, classy river of pure champagne gold and warm white gliding smoothly.",
  },
  {
    id: "nye_fireworks_party",
    name: "NYE Fireworks Burst",
    holiday_ids: ["new_years_eve"],
    icon: "mdi:firework",
    swatch: "#f9a825",
    colors: ["#ff1744", "#ffea00", "#00e5ff", "#d500f9"],
    light_mode: "effect",
    effect: "Fireworks Starburst",
    wled_palette: "Party",
    effect_speed: 140,
    effect_intensity: 190,
    brightness_pct: 100,
    description: "Vibrant multicolored fireworks starbursts.",
  },
  {
    id: "nye_champagne_glitter",
    name: "Champagne Gold Glitter",
    holiday_ids: ["new_years_eve"],
    icon: "mdi:party-popper",
    swatch: "#ffd54f",
    colors: ["#fff8e1", "#ffd54f", "#ffb300", "#42a5f5"],
    light_mode: "effect",
    effect: "Glitter",
    wled_palette: "Yelblu Hot",
    effect_speed: 110,
    effect_intensity: 175,
    brightness_pct: 100,
    description: "Shimmering champagne gold, sparkling white, and midnight blue.",
  },
  {
    id: "nye_midnight_sparkle",
    name: "Midnight Celebration Sparkle",
    holiday_ids: ["new_years_eve"],
    icon: "mdi:sparkles",
    swatch: "#ab47bc",
    colors: ["#ff4081", "#ffd740", "#40c4ff", "#e040fb"],
    light_mode: "effect",
    effect: "Sparkle+",
    wled_palette: "Party",
    effect_speed: 125,
    effect_intensity: 180,
    brightness_pct: 100,
    description: "Lively rapid confetti sparkles across the whole roofline.",
  },
  {
    id: "july4_fireworks",
    name: "Patriotic Fireworks",
    holiday_ids: ["july_4th"],
    icon: "mdi:firework",
    swatch: "#1565c0",
    colors: ["#d50000", "#ffffff", "#1565c0"],
    light_mode: "effect",
    effect: "Fireworks Starburst",
    wled_palette: "Red & Blue",
    effect_speed: 140,
    effect_intensity: 195,
    brightness_pct: 100,
    description: "Red, white, and blue fireworks starbursts.",
  },
  {
    id: "valentines_heartbeat",
    name: "Valentine's Heartbeat",
    holiday_ids: ["valentines_day"],
    icon: "mdi:heart-multiple",
    swatch: "#ad1457",
    colors: ["#d81b60", "#ff80ab", "#fce4ec", "#c2185b"],
    light_mode: "effect",
    effect: "Heartbeat",
    wled_palette: "Pink Candy",
    effect_speed: 95,
    effect_intensity: 165,
    brightness_pct: 95,
    description: "Romantic pulsing rose, magenta, and blush pink.",
  },
  {
    id: "st_patricks_emerald",
    name: "Emerald Clover Waves",
    holiday_ids: ["st_patricks_day"],
    icon: "mdi:clover",
    swatch: "#2e7d32",
    colors: ["#0b3d0b", "#1b5e20", "#43a047", "#81c784"],
    light_mode: "effect",
    effect: "Colorwaves",
    wled_palette: "Forest",
    effect_speed: 95,
    effect_intensity: 160,
    brightness_pct: 100,
    description: "Lush emerald and Kelly green flowing waves.",
  },
  {
    id: "architectural_warm_white",
    name: "Architectural Warm White",
    holiday_ids: ["everyday"],
    icon: "mdi:home-lightbulb-outline",
    swatch: "#ffb74d",
    colors: ["#ffcc80", "#ffe0b2", "#fff3e0"],
    light_mode: "color_temp",
    effect: "Solid",
    wled_palette: "Default",
    color_temp_kelvin: 2700,
    brightness_pct: 65,
    description: "Clean 2700K architectural accent glow for non-holiday nights.",
  },
];

const STATS_SERIES_COLORS = [
  "#f59e0b",
  "#38bdf8",
  "#10b981",
  "#a855f7",
  "#f43f5e",
  "#eab308",
  "#06b6d4",
  "#fb923c",
  "#818cf8",
  "#2dd4bf",
];

const STATS_MODE_COLORS = {
  occupied: "#22c55e",
  manual_override: "#f59e0b",
  media: "#a855f7",
  late_night: "#6366f1",
  holiday: "#ec4899",
  presence_simulation: "#06b6d4",
  secondary_active: "#14b8a6",
  notification: "#ef4444",
  frozen: "#64748b",
  disabled: "#64748b",
  forced_off: "#475569",
  vacant: "rgba(148,163,184,0.16)",
};

const STATS_USAGE_MODE_ORDER = [
  "occupied",
  "manual_override",
  "media",
  "late_night",
  "holiday",
  "presence_simulation",
  "secondary_active",
];

const STATS_INSPECTOR_MODE_ORDER = [
  "occupied",
  "manual_override",
  "media",
  "late_night",
  "secondary_active",
  "holiday",
  "presence_simulation",
  "notification",
  "frozen",
  "disabled",
  "forced_off",
  "vacant",
];

class PassableLightingCard extends LitElement {
  static getConfigElement() {
    return document.createElement("passable-lighting-card-editor");
  }

  static getStubConfig() {
    return {
      title: "Lighting",
      show_header: false,
      layout: "tiles",
      detail_mode: "expand",
      alert_layout: "auto",
      master_light: "light.all_lights",
      show_summary_strip: true,
      show_holiday_banner: false,
      show_master_dimmer: false,
      show_engine_footer: true,
      show_stats_button: true,
      default_expanded_floor: "",
      stats_navigation_path: "",
      stats_tap_action: null,
      exclude_entities: [],
      alerts: [],
      floors: [],
    };
  }

  static get properties() {
    return {
      hass: { attribute: false },
      config: { state: true },
      _wsData: { state: true },
      _wsError: { state: true },
      _drawerMode: { state: true },
      _drawerOnOnly: { state: true },
      _modalOpen: { state: true },
      _modalTab: { state: true },
      _modalFloorFilter: { state: true },
      _showModalDimmer: { state: true },
      _expandedScenesEntity: { state: true },
      _expandedEngineRoom: { state: true },
      _resetTargetByRoom: { state: true },
      _confirmResetRoom: { state: true },
      _calibratingRoom: { state: true },
      _draggingSliders: { state: true },
      _toastMsg: { state: true },
      _tickNow: { state: true },
      _statsModalOpen: { state: true },
      _statsTab: { state: true },
      _statsHours: { state: true },
      _statsData: { state: true },
      _statsLoading: { state: true },
      _statsError: { state: true },
      _statsSelectedRoom: { state: true },
      _statsCompareFloor: { state: true },
      _statsCompareScale: { state: true },
      _statsHiddenRooms: { state: true },
      _statsUsageSort: { state: true },
      _statsHoverIdx: { state: true },
      _editingRoomId: { state: true },
      _editingRoomDraft: { state: true },
      _editingEntitySearch: { state: true },
      _openEntityPickerKey: { state: true },
      _savingRoomConfig: { state: true },
      _roomConfigError: { state: true },
      _editingHolidayId: { state: true },
      _editingHolidayDraft: { state: true },
      _expandedHolidayLightOverride: { state: true },
      _savingHoliday: { state: true },
      _holidayConfigError: { state: true },
      _confirmDeleteHoliday: { state: true },
      _holidayPickerSearch: { state: true },
      _wledEffectSearch: { state: true },
      _wledPaletteSearch: { state: true },
      _showAllWledThemes: { state: true },
      _editingExteriorSettings: { state: true },
      _exteriorSettingsDraft: { state: true },
      _expandedBaselineOverride: { state: true },
      _savingExteriorSettings: { state: true },
      _exteriorSettingsError: { state: true },
      _editingOutageSettings: { state: true },
      _outageSettingsDraft: { state: true },
      _savingOutageSettings: { state: true },
      _outageSettingsError: { state: true },
    };
  }

  constructor() {
    super();
    this._wsData = null;
    this._wsError = null;
    this._wsUnsub = null;
    this._wsSubscribing = false;
    this._wsSnapshotAt = Date.now();
    this._drawerMode = null;
    this._drawerInitialized = false;
    this._drawerOnOnly = false;
    this._modalOpen = false;
    this._modalTab = "lights";
    this._modalFloorFilter = "active";
    this._showModalDimmer = false;
    this._expandedScenesEntity = null;
    this._expandedEngineRoom = null;
    this._resetTargetByRoom = {};
    this._confirmResetRoom = null;
    this._calibratingRoom = null;
    this._draggingSliders = {};
    this._toastMsg = null;
    this._tickNow = Date.now();
    this._statsModalOpen = false;
    this._statsTab = "inspector";
    this._statsHours = 24;
    this._statsData = null;
    this._statsLoading = false;
    this._statsError = null;
    this._statsSelectedRoom = null;
    this._statsCompareFloor = "all";
    this._statsCompareScale = "raw";
    this._statsHiddenRooms = {};
    this._statsUsageSort = "lit";
    this._statsHoverIdx = {};
    this._statsCache = {};
    this._editingRoomId = null;
    this._editingRoomDraft = null;
    this._editingEntitySearch = {};
    this._openEntityPickerKey = null;
    this._savingRoomConfig = false;
    this._roomConfigError = null;
    this._returnModalTab = null;
    this._editingHolidayId = null;
    this._editingHolidayDraft = null;
    this._expandedHolidayLightOverride = null;
    this._savingHoliday = false;
    this._holidayConfigError = null;
    this._confirmDeleteHoliday = false;
    this._holidayPickerSearch = "";
    this._wledEffectSearch = {};
    this._wledPaletteSearch = {};
    this._showAllWledThemes = {};
    this._editingExteriorSettings = false;
    this._exteriorSettingsDraft = null;
    this._expandedBaselineOverride = null;
    this._savingExteriorSettings = false;
    this._exteriorSettingsError = null;
    this._editingOutageSettings = false;
    this._outageSettingsDraft = null;
    this._savingOutageSettings = false;
    this._outageSettingsError = null;
    this._countdownInterval = null;
    this._closeModalTimer = null;
    this._toastTimer = null;
    this._confirmResetTimer = null;
    this._ringHoldTimer = null;
    this._ringHoldFired = false;
    this._touchStartY = undefined;
    this._touchStartX = undefined;
    this._touchCurrentY = undefined;
    this._touchTarget = null;
    this._touchInScroll = false;
    this._touchDragging = false;
    this._touchLockedHorizontal = false;
    this._swipeResetTimer = null;
    this._scrollLockedElements = null;
    this._scrollGuardOverlay = null;
    this._guardTouchY = 0;
    this._guardTouchX = 0;
    this._onOverlayWheel = this._onOverlayWheel.bind(this);
    this._onOverlayTouchStart = this._onOverlayTouchStart.bind(this);
    this._onOverlayTouchMove = this._onOverlayTouchMove.bind(this);
    this._onKeyDown = (ev) => {
      if (ev.key === "Escape") {
        if (this._modalOpen) this._closeModal();
        if (this._statsModalOpen) this._closeStatsModal();
      }
    };
  }

  setConfig(config) {
    if (!config) {
      throw new Error("Invalid configuration");
    }
    this.config = {
      title: "Lighting",
      show_header: false,
      layout: "tiles",
      detail_mode: "expand",
      alert_layout: "auto",
      master_light: "light.all_lights",
      show_summary_strip: true,
      show_holiday_banner: false,
      show_master_dimmer: false,
      show_engine_footer: true,
      show_stats_button: true,
      default_expanded_floor: "",
      stats_navigation_path: "",
      stats_tap_action: null,
      exclude_entities: [],
      alerts: [],
      floors: [],
      ...config,
      alert_layout: ["auto", "strip", "compact", "badge"].includes(String(config.alert_layout || "auto").toLowerCase())
        ? String(config.alert_layout || "auto").toLowerCase()
        : "auto",
    };

    if (this.config.detail_mode === "popup") {
      this._drawerMode = null;
    } else if (!this._drawerInitialized && this.config.default_expanded_floor) {
      this._drawerMode = this.config.default_expanded_floor;
    }
    this._drawerInitialized = true;
  }

  _resolveAlertLayout() {
    const mode = String(this.config?.alert_layout || "auto").toLowerCase();
    if (mode === "strip" || mode === "compact" || mode === "badge") return mode;
    return this.config?.detail_mode === "popup" ? "compact" : "strip";
  }

  getCardSize() {
    const layout = this.config?.layout || "tiles";
    if (layout === "rings" || layout === "bento" || layout === "capsules") return 3;
    if (layout === "rows") return 5;
    return 4;
  }

  getGridOptions() {
    return {
      columns: 12,
      min_columns: 6,
      rows: "auto",
      min_rows: 2,
    };
  }

  connectedCallback() {
    super.connectedCallback();
    window.addEventListener("keydown", this._onKeyDown);
    if (this.hass && !this._wsUnsub && !this._wsSubscribing) {
      this._subscribeEngine();
    }
    this._syncCountdownTimer();
  }

  disconnectedCallback() {
    super.disconnectedCallback();
    window.removeEventListener("keydown", this._onKeyDown);
    this._detachOverlayScrollGuard();
    this._unlockBackgroundScroll();
    this._unsubscribeEngine();
    clearInterval(this._countdownInterval);
    this._countdownInterval = null;
    clearTimeout(this._closeModalTimer);
    clearTimeout(this._toastTimer);
    clearTimeout(this._confirmResetTimer);
    clearTimeout(this._ringHoldTimer);
    clearTimeout(this._swipeResetTimer);
  }

  updated(changedProps) {
    super.updated(changedProps);
    if (changedProps.has("hass") && this.hass && !this._wsUnsub && !this._wsSubscribing && !this._wsData) {
      this._subscribeEngine();
    }
    if (this._modalOpen || this._statsModalOpen) {
      this._attachOverlayScrollGuard();
    } else {
      this._detachOverlayScrollGuard();
    }
  }

  shouldUpdate(changedProps) {
    if (!changedProps.has("hass")) return true;
    for (const key of changedProps.keys()) {
      if (key !== "hass") return true;
    }
    const oldHass = changedProps.get("hass");
    const newHass = this.hass;
    if (!oldHass || !newHass || !oldHass.states || !newHass.states) return true;
    return this._hasRelevantHassStateChange(oldHass, newHass);
  }

  _hasRelevantHassStateChange(oldHass, newHass) {
    const oldStates = oldHass.states;
    const newStates = newHass.states;

    const watched = new Set([
      "sensor.passable_smart_light_engine_summary",
      "sensor.passable_smart_light_engine_ready",
      "sensor.active_holiday",
      "switch.holiday_lighting",
      "switch.holiday_decorations",
      "switch.exterior_dusk_to_dawn_lighting",
      "switch.simulate_presence_away_mode",
      "switch.presence_simulation",
      "sensor.presence_simulation_status",
      "sensor.passable_smart_light_engine_presence_simulation_presence_simulation_status",
      "sun.sun",
    ]);

    if (this.config?.master_light) {
      watched.add(this.config.master_light);
    }
    if (Array.isArray(this.config?.embed_entities)) {
      this.config.embed_entities.forEach((eid) => eid && watched.add(eid));
    }
    if (Array.isArray(this.config?.alerts)) {
      for (const a of this.config.alerts) {
        if (a?.entity) watched.add(a.entity);
      }
    }
    if (Array.isArray(this.config?.floors)) {
      for (const f of this.config.floors) {
        if (f?.entity) watched.add(f.entity);
        if (Array.isArray(f?.entities)) {
          f.entities.forEach((eid) => eid && watched.add(eid));
        }
      }
    }
    if (Array.isArray(this._wsData?.rooms)) {
      for (const r of this._wsData.rooms) {
        if (r.light_entity) watched.add(r.light_entity);
        if (r.lux_sensor) watched.add(r.lux_sensor);
        if (r.notification_light_entity) watched.add(r.notification_light_entity);
        if (r.notification_trigger_entity) watched.add(r.notification_trigger_entity);
        (r.secondary_lights || []).forEach((id) => id && watched.add(id));
        (r.leaf_lights || []).forEach((id) => id && watched.add(id));
        if (r.entities) {
          Object.values(r.entities).forEach((id) => id && watched.add(id));
        }
      }
    }
    const wsHoliday = this._wsData?.holiday_exterior;
    if (wsHoliday) {
      (wsHoliday.participating_decorations || []).forEach((id) => id && watched.add(id));
      (wsHoliday.active_decorations || []).forEach((id) => id && watched.add(id));
      (wsHoliday.participating_lights || []).forEach((id) => id && watched.add(id));
      (wsHoliday.exterior_lights || []).forEach((id) => id && watched.add(id));
      Object.values(wsHoliday.light_capabilities || {}).forEach((cap) => {
        if (!cap || typeof cap !== "object") return;
        [
          ...(cap.palette_selects || (cap.palette_select ? [cap.palette_select] : [])),
          ...(cap.preset_selects || (cap.preset_select ? [cap.preset_select] : [])),
          ...(cap.playlist_selects || (cap.playlist_select ? [cap.playlist_select] : [])),
          ...(cap.speed_numbers || (cap.speed_number ? [cap.speed_number] : [])),
          ...(cap.intensity_numbers || (cap.intensity_number ? [cap.intensity_number] : [])),
          ...(cap.sync_send_switches || []),
          ...(cap.sync_receive_switches || []),
        ].forEach((id) => id && watched.add(id));
      });
    }
    [
      newStates["sensor.active_holiday"]?.attributes?.active_decorations,
      oldStates["sensor.active_holiday"]?.attributes?.active_decorations,
    ].forEach((list) => {
      if (Array.isArray(list)) list.forEach((id) => id && watched.add(id));
    });

    for (const id of watched) {
      if (oldStates[id] !== newStates[id]) return true;
    }

    // Also watch all light.* and scene.* entities so floor stats, brightness, and scenes stay live
    const checkKeys = (statesObj) => {
      for (const id of Object.keys(statesObj)) {
        if ((id.startsWith("light.") || id.startsWith("scene.")) && oldStates[id] !== newStates[id]) {
          return true;
        }
      }
      return false;
    };
    return checkKeys(newStates) || checkKeys(oldStates);
  }

  _unsubscribeEngine() {
    if (this._wsUnsub) {
      try {
        this._wsUnsub();
      } catch (_err) {
        // Ignore teardown errors
      }
      this._wsUnsub = null;
    }
  }

  async _subscribeEngine() {
    if (!this.hass || this._wsUnsub || this._wsSubscribing) return;
    this._wsSubscribing = true;
    try {
      if (this.hass.connection && typeof this.hass.connection.subscribeMessage === "function") {
        const unsub = await this.hass.connection.subscribeMessage(
          (snapshot) => {
            this._wsData = snapshot;
            this._wsSnapshotAt = Date.now();
            this._wsError = null;
            this._syncCountdownTimer();
            this.requestUpdate();
          },
          { type: `${ENGINE_DOMAIN}/subscribe` }
        );
        if (!this.isConnected) {
          unsub();
        } else {
          this._wsUnsub = unsub;
        }
      } else {
        await this._fetchFallbackData();
      }
    } catch (err) {
      this._wsError = err?.message || "WebSocket unavailable";
      await this._fetchFallbackData();
    } finally {
      this._wsSubscribing = false;
    }
  }

  async _fetchFallbackData() {
    if (!this.hass) return;
    try {
      const res = await this.hass.callWS({ type: `${ENGINE_DOMAIN}/get_data` });
      if (res) {
        this._wsData = res;
        this._wsSnapshotAt = Date.now();
        this._wsError = null;
        this._syncCountdownTimer();
      }
    } catch (err) {
      this._wsError = err?.message || "Failed to query engine";
    }
  }

  _syncCountdownTimer() {
    const rooms = this._wsData?.rooms || [];
    const hasOverride = rooms.some((r) => r.override_active);
    const countdownVisible = Boolean(this._drawerMode || this._modalOpen);
    if (hasOverride && countdownVisible) {
      if (!this._countdownInterval) {
        this._countdownInterval = setInterval(() => {
          this._tickNow = Date.now();
        }, 1000);
      }
    } else if (this._countdownInterval) {
      clearInterval(this._countdownInterval);
      this._countdownInterval = null;
    }
  }

  _fireHaptic(type = "light") {
    const ev = new Event("haptic", { bubbles: true, composed: true });
    ev.detail = type;
    this.dispatchEvent(ev);
  }

  _showToast(msg) {
    this._toastMsg = msg;
    clearTimeout(this._toastTimer);
    this._toastTimer = setTimeout(() => {
      this._toastMsg = null;
    }, 2200);
  }

  _showMoreInfo(entityId, ev = null) {
    if (ev) ev.stopPropagation();
    if (!entityId) return;
    this._fireHaptic("light");
    const event = new Event("hass-more-info", { bubbles: true, composed: true });
    event.detail = { entityId };
    this.dispatchEvent(event);
  }

  _navigateTo(path) {
    if (!path) return;
    this._fireHaptic("light");
    window.history.pushState(null, "", path);
    window.dispatchEvent(new Event("location-changed", { bubbles: true, composed: true }));
  }

  _executeActionConfig(actionConfig, fallbackEntityId = null) {
    if (!actionConfig || !this.hass) return;
    const action = actionConfig.action;
    if (action === "none") return;
    this._fireHaptic("light");

    if (action === "fire-dom-event") {
      const event = new Event("ll-custom", { bubbles: true, composed: true, cancelable: false });
      event.detail = actionConfig;
      this.dispatchEvent(event);
    } else if (action === "call-service" || action === "perform-action") {
      const serviceString = actionConfig.perform_action || actionConfig.service || "";
      if (serviceString.includes(".")) {
        const [domain, service] = serviceString.split(".", 2);
        const serviceData = {
          ...(actionConfig.data || {}),
          ...(actionConfig.target || {}),
        };
        if (fallbackEntityId && !serviceData.entity_id && !actionConfig.target) {
          serviceData.entity_id = fallbackEntityId;
        }
        this.hass.callService(domain, service, serviceData);
      }
    } else if (action === "navigate") {
      this._navigateTo(actionConfig.navigation_path);
    } else if (action === "url" && actionConfig.url_path) {
      window.open(actionConfig.url_path, "_blank");
    } else if (action === "toggle") {
      const target = actionConfig.entity || fallbackEntityId;
      if (target) {
        const domain = target.split(".")[0];
        this.hass.callService(domain === "light" ? "light" : "homeassistant", "toggle", {
          entity_id: target,
        });
      }
    } else if (action === "more-info") {
      this._showMoreInfo(actionConfig.entity || fallbackEntityId);
    }
  }

  // ==========================================
  // DISCOVERY & STATE AGGREGATION
  // ==========================================

  _getExcludeSet() {
    const arr = Array.isArray(this.config?.exclude_entities)
      ? this.config.exclude_entities
      : [];
    return new Set(arr.filter(Boolean));
  }

  _expandLightGroup(entityId, visited = new Set()) {
    if (!entityId || visited.has(entityId)) return [];
    const excludeSet = this._getExcludeSet();
    if (excludeSet.has(entityId)) return [];

    const st = this.hass?.states?.[entityId];
    if (!st) return [entityId];

    const members = st.attributes?.entity_id;
    if (Array.isArray(members) && members.length > 0) {
      const nextVisited = new Set(visited);
      nextVisited.add(entityId);
      const result = [];
      for (const child of members) {
        if (typeof child === "string") {
          for (const leaf of this._expandLightGroup(child, nextVisited)) {
            if (!result.includes(leaf)) result.push(leaf);
          }
        }
      }
      return result;
    }

    return [entityId];
  }

  _cleanFloorName(rawName, entityId = "") {
    let name = String(rawName || entityId || "")
      .replace(/^light\./i, "")
      .replace(/_/g, " ")
      .trim();
    name = name.replace(/\s+lights?$/i, "").trim();
    return name || rawName || "Lights";
  }

  _inferFloorIcon(floorId, floorName, explicitIcon) {
    if (explicitIcon) return explicitIcon;
    const key = `${floorId} ${floorName}`.toLowerCase();
    if (key.includes("attic")) return "mdi:home-roof";
    if (key.includes("upstairs") || key.includes("floor 2") || key.includes("second")) {
      return "mdi:home-floor-2";
    }
    if (key.includes("downstairs") || key.includes("main") || key.includes("first") || key.includes("ground")) {
      return "mdi:home-floor-1";
    }
    if (key.includes("basement") || key.includes("lower") || key.includes("cellar")) {
      return "mdi:home-floor-b";
    }
    if (key.includes("outside") || key.includes("exterior") || key.includes("outdoor") || key.includes("porch") || key.includes("yard")) {
      return "mdi:pine-tree";
    }
    return "mdi:lightbulb-group";
  }

  _resolveFloors() {
    const excludeSet = this._getExcludeSet();
    const explicitFloors = this.config?.floors;

    // 1. Explicit YAML floor configuration
    if (Array.isArray(explicitFloors) && explicitFloors.length > 0) {
      return explicitFloors
        .map((f, idx) => {
          const id = f.id || f.entity || `floor_${idx}`;
          const leaves = [];
          if (f.entity) {
            this._expandLightGroup(f.entity).forEach((l) => !leaves.includes(l) && leaves.push(l));
          }
          if (Array.isArray(f.entities)) {
            f.entities.forEach((ent) => {
              this._expandLightGroup(ent).forEach((l) => !leaves.includes(l) && leaves.push(l));
            });
          }
          const st = f.entity ? this.hass?.states?.[f.entity] : null;
          const name = f.name || this._cleanFloorName(st?.attributes?.friendly_name || id, f.entity);
          return {
            id,
            name,
            entity: f.entity || null,
            icon: this._inferFloorIcon(id, name, f.icon),
            leaves,
          };
        })
        .filter((f) => f.leaves.length > 0 || f.entity);
    }

    // 2. Recursive expansion from master_light (e.g. light.all_lights)
    const masterId = this.config?.master_light || "light.all_lights";
    const masterSt = masterId ? this.hass?.states?.[masterId] : null;
    const masterMembers = masterSt?.attributes?.entity_id;
    if (Array.isArray(masterMembers) && masterMembers.length > 0) {
      const floors = [];
      const looseLeaves = [];

      for (const childId of masterMembers) {
        if (excludeSet.has(childId)) continue;
        const childSt = this.hass?.states?.[childId];
        const childMembers = childSt?.attributes?.entity_id;
        if (Array.isArray(childMembers) && childMembers.length > 0) {
          const leaves = this._expandLightGroup(childId);
          if (leaves.length === 0) continue;
          const name = this._cleanFloorName(childSt?.attributes?.friendly_name || childId, childId);
          floors.push({
            id: childId,
            name,
            entity: childId,
            icon: this._inferFloorIcon(childId, name, childSt?.attributes?.icon),
            leaves,
          });
        } else {
          looseLeaves.push(childId);
        }
      }

      if (looseLeaves.length > 0) {
        floors.push({
          id: "other_lights",
          name: "Other",
          entity: null,
          icon: "mdi:lightbulb-group",
          leaves: looseLeaves,
        });
      }

      if (floors.length > 0) return floors;
    }

    // 3. Fallback to Home Assistant Floor & Area Registry from WebSocket
    const haHierarchy = this._wsData?.ha_hierarchy;
    if (haHierarchy) {
      const isGroupLight = (eid) => {
        const members = this.hass?.states?.[eid]?.attributes?.entity_id;
        return Array.isArray(members) && members.length > 0;
      };
      const floors = [];
      for (const fl of haHierarchy.floors || []) {
        const leaves = [];
        for (const area of fl.areas || []) {
          for (const lid of area.lights || []) {
            if (!excludeSet.has(lid) && !isGroupLight(lid) && !leaves.includes(lid)) {
              leaves.push(lid);
            }
          }
        }
        if (leaves.length > 0) {
          floors.push({
            id: fl.floor_id,
            name: fl.name,
            entity: null,
            icon: this._inferFloorIcon(fl.floor_id, fl.name, fl.icon),
            leaves,
          });
        }
      }

      const unassignedLeaves = [];
      for (const area of haHierarchy.unassigned_areas || []) {
        for (const lid of area.lights || []) {
          if (!excludeSet.has(lid) && !isGroupLight(lid) && !unassignedLeaves.includes(lid)) {
            unassignedLeaves.push(lid);
          }
        }
      }
      if (unassignedLeaves.length > 0) {
        floors.push({
          id: "exterior_other",
          name: "Exterior & Other",
          entity: null,
          icon: "mdi:pine-tree",
          leaves: unassignedLeaves,
        });
      }
      if (floors.length > 0) return floors;
    }

    // 4. Final fallback: all non-group lights in engine rooms or hass.states
    const allLeaves = [];
    for (const r of this._wsData?.rooms || []) {
      for (const lid of r.leaf_lights || []) {
        if (!excludeSet.has(lid) && !allLeaves.includes(lid)) {
          allLeaves.push(lid);
        }
      }
    }
    if (allLeaves.length === 0 && this.hass?.states) {
      for (const [eid, st] of Object.entries(this.hass.states)) {
        if (
          eid.startsWith("light.") &&
          !excludeSet.has(eid) &&
          !(Array.isArray(st.attributes?.entity_id) && st.attributes.entity_id.length > 0)
        ) {
          allLeaves.push(eid);
        }
      }
    }
    return allLeaves.length > 0
      ? [
          {
            id: "all",
            name: "All Lights",
            entity: this.config?.master_light || null,
            icon: "mdi:lightbulb-group",
            leaves: allLeaves,
          },
        ]
      : [];
  }

  _getAllLeafLights(floors) {
    const all = [];
    for (const f of floors) {
      for (const lid of f.leaves) {
        if (!all.includes(lid)) all.push(lid);
      }
    }
    return all;
  }

  _buildEngineRoomMaps() {
    const rooms = this._wsData?.rooms || [];
    const leafToRoom = {};
    for (const room of rooms) {
      const candidates = new Set(room.leaf_lights || []);
      if (room.light_entity) {
        this._expandLightGroup(room.light_entity).forEach((l) => candidates.add(l));
      }
      (room.secondary_lights || []).forEach((s) => {
        this._expandLightGroup(s).forEach((l) => candidates.add(l));
      });
      for (const lid of candidates) {
        if (!leafToRoom[lid]) {
          leafToRoom[lid] = room;
        }
      }
    }
    return { rooms, leafToRoom };
  }

  _buildLeafSubgroupLabels(floors) {
    const leafGroupName = {};
    for (const f of floors) {
      const parentSt = f.entity ? this.hass?.states?.[f.entity] : null;
      const children = parentSt?.attributes?.entity_id;
      if (Array.isArray(children)) {
        for (const childId of children) {
          const childSt = this.hass?.states?.[childId];
          const subMembers = childSt?.attributes?.entity_id;
          if (Array.isArray(subMembers) && subMembers.length > 0) {
            const label = this._cleanFloorName(
              childSt?.attributes?.friendly_name || childId,
              childId
            );
            for (const leaf of this._expandLightGroup(childId)) {
              if (!leafGroupName[leaf]) leafGroupName[leaf] = label;
            }
          }
        }
      }
    }
    return leafGroupName;
  }

  _isLightOn(entityId) {
    return this.hass?.states?.[entityId]?.state === "on";
  }

  _getLightPct(entityId) {
    if (this._draggingSliders && this._draggingSliders[entityId] !== undefined) {
      return this._draggingSliders[entityId];
    }
    const st = this.hass?.states?.[entityId];
    if (!st || st.state !== "on") return 0;
    const rawBrightness = st.attributes?.brightness;
    if (rawBrightness != null && !isNaN(Number(rawBrightness))) {
      return Math.max(1, Math.min(100, Math.round((Number(rawBrightness) / 255) * 100)));
    }
    return 100;
  }

  _isLightDimmable(entityId) {
    const st = this.hass?.states?.[entityId];
    if (!st) return false;
    const modes = st.attributes?.supported_color_modes;
    if (Array.isArray(modes) && modes.length > 0) {
      return modes.some((m) => m !== "onoff");
    }
    return st.attributes?.brightness !== undefined;
  }

  _getLightName(entityId) {
    const st = this.hass?.states?.[entityId];
    return st?.attributes?.friendly_name || entityId.replace(/^light\./, "").replace(/_/g, " ");
  }

  _getEntityName(entityId) {
    const st = this.hass?.states?.[entityId];
    return st?.attributes?.friendly_name || String(entityId || "").replace(/^[^.]+\./, "").replace(/_/g, " ");
  }

  _normalizeSlug(str) {
    return String(str || "")
      .toLowerCase()
      .replace(/['’]/g, "")
      .replace(/[^a-z0-9]+/g, "_")
      .replace(/^_+|_+$/g, "");
  }

  _formatEffectLabel(effect, withEmoji = true) {
    const raw = String(effect || "").trim();
    const key = raw.toLowerCase();
    const map = {
      candle: ["🕯️", "Candle"],
      fire: ["🔥", "Fire"],
      prism: ["🌈", "Prism"],
      sparkle: ["✨", "Sparkle"],
      opal: ["💎", "Opal"],
      glisten: ["🌟", "Glisten"],
      sunrise: ["🌅", "Sunrise"],
      sunset: ["🌇", "Sunset"],
      cosmos: ["🌌", "Cosmos"],
      enchant: ["✨", "Enchant"],
      sunbeam: ["☀️", "Sunbeam"],
      underwater: ["🌊", "Underwater"],
      "slow pulse": ["💓", "Slow Pulse"],
      "fast pulse": ["⚡", "Fast Pulse"],
    };
    const entry = map[key];
    if (entry) {
      return withEmoji ? `${entry[0]} ${entry[1]}` : entry[1];
    }
    const label = raw
      .replace(/_/g, " ")
      .replace(/\b\w/g, (ch) => ch.toUpperCase());
    return withEmoji ? `✨ ${label}` : label;
  }

  _getLightEffects(entityId) {
    const rawList = this.hass?.states?.[entityId]?.attributes?.effect_list;
    if (!Array.isArray(rawList) || rawList.length === 0) return [];
    const seen = new Set();
    const effects = [];
    for (const item of rawList) {
      if (typeof item !== "string") continue;
      const clean = item.trim();
      if (!clean || ["off", "none", "solid"].includes(clean.toLowerCase())) continue;
      if (!seen.has(clean)) {
        seen.add(clean);
        effects.push(clean);
      }
    }
    return effects;
  }

  _getLightEffectOffValue(entityId) {
    const rawList = this.hass?.states?.[entityId]?.attributes?.effect_list;
    if (Array.isArray(rawList)) {
      const solidMatch = rawList.find(
        (item) => typeof item === "string" && item.trim().toLowerCase() === "solid"
      );
      if (solidMatch) return solidMatch.trim();
      const match = rawList.find(
        (item) => typeof item === "string" && ["off", "none"].includes(item.trim().toLowerCase())
      );
      if (match) return match.trim();
    }
    return "off";
  }

  _getWledCapabilities(entityId) {
    if (!entityId) return null;
    const capMap = this._wsData?.holiday_exterior?.light_capabilities || {};
    if (capMap[entityId]) return capMap[entityId];
    const states = this.hass?.states || {};
    const st = states[entityId];
    const members = Array.isArray(st?.attributes?.entity_id) ? st.attributes.entity_id : [];
    if (members.length > 1) {
      const memberCaps = members.map((m) => capMap[m]).filter(Boolean);
      if (memberCaps.length > 0) {
        const uniq = (arr) => [...new Set(arr.filter(Boolean))];
        const paletteSelects = uniq(memberCaps.flatMap((c) => c.palette_selects || (c.palette_select ? [c.palette_select] : [])));
        const presetSelects = uniq(memberCaps.flatMap((c) => c.preset_selects || (c.preset_select ? [c.preset_select] : [])));
        const playlistSelects = uniq(memberCaps.flatMap((c) => c.playlist_selects || (c.playlist_select ? [c.playlist_select] : [])));
        const speedNumbers = uniq(memberCaps.flatMap((c) => c.speed_numbers || (c.speed_number ? [c.speed_number] : [])));
        const intensityNumbers = uniq(memberCaps.flatMap((c) => c.intensity_numbers || (c.intensity_number ? [c.intensity_number] : [])));
        const syncSendSwitches = uniq(memberCaps.flatMap((c) => c.sync_send_switches || []));
        const syncReceiveSwitches = uniq(memberCaps.flatMap((c) => c.sync_receive_switches || []));
        return {
          effects: uniq(memberCaps.flatMap((c) => c.effects || [])),
          presets: uniq(memberCaps.flatMap((c) => c.presets || [])),
          palettes: uniq(memberCaps.flatMap((c) => c.palettes || [])),
          preset_select: presetSelects[0] || null,
          playlist_select: playlistSelects[0] || null,
          palette_select: paletteSelects[0] || null,
          speed_number: speedNumbers[0] || null,
          intensity_number: intensityNumbers[0] || null,
          preset_selects: presetSelects,
          playlist_selects: playlistSelects,
          palette_selects: paletteSelects,
          speed_numbers: speedNumbers,
          intensity_numbers: intensityNumbers,
          sync_send_switches: syncSendSwitches,
          sync_receive_switches: syncReceiveSwitches,
          is_wled: memberCaps.some((c) => c.is_wled || c.palette_select),
          is_group: true,
          members,
        };
      }
    }
    const rawEff = Array.isArray(st?.attributes?.effect_list) ? st.attributes.effect_list : [];
    const hasSolid = rawEff.some((e) => String(e || "").trim().toLowerCase() === "solid");
    if (!hasSolid && rawEff.length <= 20) return null;
    const baseSlug = entityId.replace(/^light\./, "");
    const palId = states[`select.${baseSlug}_color_palette`] ? `select.${baseSlug}_color_palette` : null;
    const preId = states[`select.${baseSlug}_preset`] ? `select.${baseSlug}_preset` : null;
    const plyId = states[`select.${baseSlug}_playlist`] ? `select.${baseSlug}_playlist` : null;
    const spdId = states[`number.${baseSlug}_speed`] ? `number.${baseSlug}_speed` : null;
    const intId = states[`number.${baseSlug}_intensity`] ? `number.${baseSlug}_intensity` : null;
    const syncS = states[`switch.${baseSlug}_sync_send`] ? `switch.${baseSlug}_sync_send` : null;
    const syncR = states[`switch.${baseSlug}_sync_receive`] ? `switch.${baseSlug}_sync_receive` : null;
    return {
      effects: rawEff.filter((e) => e && !["none", "off"].includes(String(e).toLowerCase())),
      presets: [
        ...(Array.isArray(states[preId]?.attributes?.options) ? states[preId].attributes.options : []),
        ...(Array.isArray(states[plyId]?.attributes?.options) ? states[plyId].attributes.options : []),
      ],
      palettes: Array.isArray(states[palId]?.attributes?.options) ? states[palId].attributes.options : [],
      preset_select: preId,
      playlist_select: plyId,
      palette_select: palId,
      speed_number: spdId,
      intensity_number: intId,
      preset_selects: preId ? [preId] : [],
      playlist_selects: plyId ? [plyId] : [],
      palette_selects: palId ? [palId] : [],
      speed_numbers: spdId ? [spdId] : [],
      intensity_numbers: intId ? [intId] : [],
      sync_send_switches: syncS ? [syncS] : [],
      sync_receive_switches: syncR ? [syncR] : [],
      is_wled: Boolean(palId || preId || spdId || intId || rawEff.length > 20),
      is_group: members.length > 1,
      members: members.length > 1 ? members : [entityId],
    };
  }

  _isWledLight(entityId) {
    const caps = this._getWledCapabilities(entityId);
    return Boolean(
      caps && (caps.is_wled || caps.palette_select || (Array.isArray(caps.effects) && caps.effects.length > 20))
    );
  }

  _getWledHolidayThemes() {
    const wsThemes = this._wsData?.holiday_exterior?.wled_holiday_themes;
    return Array.isArray(wsThemes) && wsThemes.length > 0 ? wsThemes : DEFAULT_WLED_HOLIDAY_THEMES;
  }

  _getWledActivePalette(caps) {
    const palEnt = caps?.palette_select || caps?.palette_selects?.[0];
    if (!palEnt) return "";
    const st = this.hass?.states?.[palEnt]?.state;
    if (!st || st === "unknown" || st === "unavailable") return "";
    return String(st).trim();
  }

  _getWledNumericVal(caps, kind, fallback = 128) {
    const entId =
      kind === "speed"
        ? caps?.speed_number || caps?.speed_numbers?.[0]
        : caps?.intensity_number || caps?.intensity_numbers?.[0];
    if (!entId) return fallback;
    const dragKey = `wled_${kind}_${entId}`;
    if (this._draggingSliders?.[dragKey] !== undefined) {
      return this._draggingSliders[dragKey];
    }
    const raw = Number(this.hass?.states?.[entId]?.state);
    return Number.isFinite(raw) ? Math.round(raw) : fallback;
  }

  _getWledPaletteMeta(paletteName, fallbackRgb = null) {
    const key = String(paletteName || "default").trim().toLowerCase();
    const found = WLED_PALETTE_META[key];
    if (found) {
      if (key.startsWith("*") && Array.isArray(fallbackRgb) && fallbackRgb.length >= 3) {
        const hex = this._rgbToHex(fallbackRgb);
        return {
          colors: key.includes("1&2") || key.includes("gradient") ? [hex, "#fff3e0", "#448aff"] : [hex, hex],
          desc: found.desc,
        };
      }
      return found;
    }
    return {
      colors: Array.isArray(fallbackRgb) && fallbackRgb.length >= 3 ? [this._rgbToHex(fallbackRgb), "#ffe0b2"] : ["#ffab40", "#4fc3f7", "#ab47bc"],
      desc: "WLED built-in color palette",
    };
  }

  _getWledEffectMeta(effectName) {
    const raw = String(effectName || "Solid").trim();
    const key = raw.toLowerCase();
    if (WLED_EFFECT_META[key]) return WLED_EFFECT_META[key];
    if (!key || key === "none" || key === "off" || key === "solid") {
      return WLED_EFFECT_META.solid;
    }
    if (key.startsWith("ps ")) {
      return { motion: "wave", tag: "Physics", desc: "Dynamic WLED physics/audio-reactive particle animation." };
    }
    if (key.includes("twinkle") || key.includes("fairy")) {
      return { motion: "twinkle", tag: "Twinkle", desc: "Individual lights twinkling and fading across the roofline." };
    }
    if (key.includes("chase") || key.includes("running") || key.includes("theater") || key.includes("wipe")) {
      return { motion: "chase", tag: "Chase", desc: "Repeating color bands gliding steadily along the strip." };
    }
    if (key.includes("firework") || key.includes("burst") || key.includes("lightning") || key.includes("strobe") || key.includes("ripple")) {
      return { motion: "burst", tag: "Burst", desc: "Energetic bursts and expanding flashes across the eaves." };
    }
    if (key.includes("fire") || key.includes("candle") || key.includes("lava") || key.includes("flicker")) {
      return { motion: "flicker", tag: "Flicker", desc: "Warm organic flame or candle flicker." };
    }
    if (key.includes("sparkle") || key.includes("glitter") || key.includes("shimmer")) {
      return { motion: "sparkle", tag: "Sparkle", desc: "Crisp twinkling glints over your selected color palette." };
    }
    if (key.includes("scan") || key.includes("meteor") || key.includes("sinelon") || key.includes("comet") || key.includes("sweep")) {
      return { motion: "sweep", tag: "Sweep", desc: "Focused glowing trail sweeping back and forth." };
    }
    if (key.includes("breathe") || key.includes("fade") || key.includes("heartbeat") || key.includes("pulse")) {
      return { motion: "breathe", tag: "Calm", desc: "Gentle rhythmic brightening and fading." };
    }
    if (key.includes("noise") || key.includes("wave") || key.includes("rainbow") || key.includes("aurora") || key.includes("plasma") || key.includes("blend") || key.includes("gradient")) {
      return { motion: "wave", tag: "Wave", desc: "Smooth flowing color transitions across the palette." };
    }
    return { motion: "wave", tag: "Animated", desc: "WLED firmware animation driven by your selected palette." };
  }

  _buildWledGradientCss(colors) {
    const arr = Array.isArray(colors) && colors.length > 0 ? colors : ["#ffab40", "#ffe0b2"];
    if (arr.length === 1) return arr[0];
    return `linear-gradient(90deg, ${arr.join(", ")})`;
  }

  _kelvinToPreviewHex(kelvin) {
    const k = Number(kelvin || 2700);
    if (k <= 2100) return "#ff9e43";
    if (k <= 2600) return "#ffb969";
    if (k <= 3100) return "#ffd29b";
    if (k <= 4200) return "#ffe8c8";
    return "#f4f8ff";
  }

  _getWledPaceLabel(speedVal) {
    if (speedVal === null || speedVal === undefined || speedVal === "") return "";
    const n = Number(speedVal);
    if (!Number.isFinite(n)) return "";
    if (n <= 75) return "Calm";
    if (n <= 130) return "Balanced";
    return "Lively";
  }

  _renderWledLookPreview({
    mode = "effect",
    effect = "Solid",
    palette = "Default",
    speed = null,
    intensity = null,
    kelvin = 2700,
    rgb = null,
    wledColors = null,
    brightness = 100,
  }) {
    const isWhite = mode === "color_temp" || (mode === "effect" && String(effect || "").toLowerCase() === "solid" && !rgb && !(Array.isArray(wledColors) && wledColors.length));
    const isRgb = mode === "rgb";
    const effMeta = isWhite || isRgb ? WLED_EFFECT_META.solid : this._getWledEffectMeta(effect);
    const nonBlackSlots = Array.isArray(wledColors)
      ? wledColors
          .filter((c) => Array.isArray(c) && c.length >= 3 && (Number(c[0]) + Number(c[1]) + Number(c[2]) > 0))
          .map((c) => this._rgbToHex(c))
      : [];
    const usesSlots = !isWhite && !isRgb && nonBlackSlots.length > 0 && (
      effMeta.tag === "Color Slot" ||
      String(palette || "").startsWith("*") ||
      !palette ||
      String(palette || "").toLowerCase() === "default"
    );

    const palMeta = isWhite
      ? {
          colors: [this._kelvinToPreviewHex(kelvin), "#fff8e1", this._kelvinToPreviewHex(kelvin)],
          desc: `${kelvin}K architectural white (${brightness ?? 100}% brightness)`,
        }
      : isRgb
      ? {
          colors: [this._rgbToHex(rgb || [255, 140, 0]), this._rgbToHex(rgb || [255, 140, 0])],
          desc: `Solid RGB color ${JSON.stringify(rgb || [255, 140, 0])}`,
        }
      : usesSlots
      ? {
          colors: nonBlackSlots,
          desc: `Exact WLED Color Slots (${nonBlackSlots.length} pure color${nonBlackSlots.length === 1 ? "" : "s"}, zero gradient bleed)`,
        }
      : this._getWledPaletteMeta(palette, rgb);

    const colors = palMeta.colors || ["#ffab40", "#ffe0b2"];
    const gradCss = this._buildWledGradientCss(colors);
    const pace = !isWhite && !isRgb ? this._getWledPaceLabel(speed) : "";
    const dots = Array.from({ length: 10 }, (_, idx) => colors[idx % colors.length]);
    const motionClass = `motion-${effMeta.motion || "solid"}`;
    const titleLabel = isWhite
      ? `${kelvin}K Warm White`
      : isRgb
      ? "Solid RGB Color"
      : effect || "Select an Animation";

    return html`
      <div class="wled-preview-card">
        <div class="wled-preview-strip ${motionClass}" style="--wled-grad:${gradCss};">
          <div class="wled-preview-glow" style="background:${gradCss};"></div>
          <div class="wled-preview-dots">
            ${dots.map(
              (c, idx) => html`
                <span
                  class="wled-preview-dot"
                  style="background:${c};box-shadow:0 0 8px ${c};--dot-i:${idx};"
                ></span>
              `
            )}
          </div>
        </div>
        <div class="wled-preview-meta">
          <div class="wled-preview-title-row">
            <span class="wled-preview-title">${titleLabel}</span>
            <span class="wled-preview-tag">${effMeta.tag}</span>
            ${pace ? html`<span class="wled-preview-tag subtle">${pace}</span>` : ""}
            ${!isWhite && !isRgb && palette
              ? html`<span class="wled-preview-tag palette">${palette}</span>`
              : ""}
          </div>
          <div class="wled-preview-desc">
            ${effMeta.desc}
            ${!isWhite && !isRgb && palMeta.desc ? html` <strong>Colors:</strong> ${palMeta.desc}.` : ""}
            ${isWhite || isRgb ? html` ${palMeta.desc}.` : ""}
          </div>
        </div>
      </div>
    `;
  }

  _filterWledOptions(allOptions, curatedOrder, queryStr = "", maxDefault = 14) {
    const cleanAll = Array.isArray(allOptions)
      ? allOptions.filter((x) => x && !["none", "off", "solid"].includes(String(x).trim().toLowerCase()))
      : [];
    const q = String(queryStr || "").trim().toLowerCase();
    if (q) {
      return cleanAll.filter((x) => String(x).toLowerCase().includes(q));
    }
    const availByLower = new Map();
    cleanAll.forEach((x) => availByLower.set(String(x).toLowerCase(), x));
    const prioritized = [];
    const seen = new Set();
    for (const c of curatedOrder) {
      const match = availByLower.get(String(c).toLowerCase());
      if (match && !seen.has(match)) {
        seen.add(match);
        prioritized.push(match);
      }
    }
    for (const x of cleanAll) {
      if (prioritized.length >= maxDefault) break;
      if (!seen.has(x)) {
        seen.add(x);
        prioritized.push(x);
      }
    }
    return prioritized;
  }

  _getAreaNameForLight(entityId) {
    const hierarchy = this._wsData?.ha_hierarchy;
    if (!hierarchy || !entityId) return "";
    for (const fl of hierarchy.floors || []) {
      for (const area of fl.areas || []) {
        if (Array.isArray(area.lights) && area.lights.includes(entityId)) {
          return area.name || "";
        }
      }
    }
    for (const area of hierarchy.unassigned_areas || []) {
      if (Array.isArray(area.lights) && area.lights.includes(entityId)) {
        return area.name || "";
      }
    }
    return "";
  }

  _getScenesForRoomOrLight(entityId, room = null, groupLabel = "") {
    if (!this.hass?.states) return [];
    const candidateSlugs = new Set();
    const addCandidate = (raw) => {
      const slug = this._normalizeSlug(raw);
      if (slug && slug.length >= 2) {
        candidateSlugs.add(slug);
      }
    };

    if (room?.room_id) addCandidate(room.room_id);
    if (room?.name) addCandidate(room.name);
    if (groupLabel) {
      addCandidate(groupLabel);
      const glSlug = this._normalizeSlug(groupLabel);
      if (glSlug && !glSlug.endsWith("_room") && !glSlug.endsWith("_bedroom")) {
        candidateSlugs.add(`${glSlug}_room`);
      }
    }
    const areaName = entityId ? this._getAreaNameForLight(entityId) : "";
    if (areaName) addCandidate(areaName);

    if (candidateSlugs.size === 0) return [];

    const looseCandidates = new Set([...candidateSlugs].map((s) => s.replace(/_/g, "")));
    const scenes = [];

    for (const [sid, st] of Object.entries(this.hass.states)) {
      if (!sid.startsWith("scene.") || !st) continue;
      const attrs = st.attributes || {};
      const groupSlug = this._normalizeSlug(attrs.group_name);
      const sceneObjLoose = this._normalizeSlug(sid.replace(/^scene\./, "")).replace(/_/g, "");

      let matched = false;
      if (groupSlug && candidateSlugs.has(groupSlug)) {
        matched = true;
      } else {
        for (const lc of looseCandidates) {
          if (sceneObjLoose.startsWith(lc)) {
            matched = true;
            break;
          }
        }
      }
      if (!matched) continue;

      const fullName = attrs.friendly_name || sid.replace(/^scene\./, "").replace(/_/g, " ");
      let shortName = attrs.name ? String(attrs.name).trim() : "";
      if (!shortName) {
        const prefixText = attrs.group_name || areaName || room?.name || groupLabel || "";
        if (prefixText && fullName.toLowerCase().startsWith(prefixText.toLowerCase())) {
          shortName = fullName.slice(prefixText.length).replace(/^[\s\-:·]+/, "").trim();
        }
        if (!shortName) shortName = fullName;
      }

      scenes.push({
        entityId: sid,
        name: shortName,
        fullName,
        isDynamic: Boolean(attrs.is_dynamic),
      });
    }

    scenes.sort((a, b) => a.name.localeCompare(b.name));
    return scenes;
  }

  _getFloorStats(floor, leafToRoom) {
    const total = floor.leaves.length;
    const active = floor.leaves.filter((id) => this._isLightOn(id));
    const on = active.length;
    const pct = on > 0
      ? Math.round(active.reduce((sum, id) => sum + this._getLightPct(id), 0) / on)
      : 0;
    const hasOverride = floor.leaves.some((id) => leafToRoom[id]?.override_active);
    const hasNotify = floor.leaves.some((id) =>
      Boolean(leafToRoom[id]?.notification_showing || leafToRoom[id]?.notification_pending)
    );
    return { total, on, pct, hasOverride, hasNotify };
  }

  _getOverrideRemainingSec(room) {
    if (!room?.override_active) return 0;
    const elapsedSec = Math.floor((this._tickNow - this._wsSnapshotAt) / 1000);
    return Math.max(0, Math.round((room.override_remaining_sec || 0) - elapsedSec));
  }

  _formatCountdown(sec) {
    if (!sec || sec <= 0) return "0m";
    if (sec >= 3600) {
      const h = Math.floor(sec / 3600);
      const m = Math.floor((sec % 3600) / 60);
      return `${h}h ${m}m`;
    }
    if (sec >= 60) {
      return `${Math.ceil(sec / 60)}m`;
    }
    return `${sec}s`;
  }

  _getSummaryMetrics(allLeaves) {
    const totalLights = allLeaves.length;
    const activeLeaves = allLeaves.filter((id) => this._isLightOn(id));
    const onLights = activeLeaves.length;
    const avgPct =
      this._draggingSliders?.__master__ !== undefined
        ? this._draggingSliders.__master__
        : onLights > 0
          ? Math.round(activeLeaves.reduce((s, id) => s + this._getLightPct(id), 0) / onLights)
          : 0;

    const wsSummary = this._wsData?.summary || {};
    const summaryAttr = this.hass?.states?.["sensor.passable_smart_light_engine_summary"]?.attributes || {};

    const totalRooms = wsSummary.total_rooms ?? summaryAttr.total_rooms ?? (this._wsData?.rooms?.length || 0);
    const autoRooms = wsSummary.rooms_auto_enabled ?? summaryAttr.rooms_auto_enabled ?? 0;
    const overrideCount = wsSummary.manual_overrides_count ?? summaryAttr.manual_overrides_count ?? 0;
    const circadianKelvin = wsSummary.current_circadian_kelvin ?? summaryAttr.current_circadian_kelvin ?? null;

    const activeNotifyRooms =
      wsSummary.notification_active_rooms ?? summaryAttr.notification_active_rooms;
    const pendingNotifyRooms =
      wsSummary.notification_pending_rooms ?? summaryAttr.notification_pending_rooms;
    const notifyRoomIds = new Set([
      ...(Array.isArray(activeNotifyRooms) ? activeNotifyRooms : []),
      ...(Array.isArray(pendingNotifyRooms) ? pendingNotifyRooms : []),
      ...(this._wsData?.rooms || [])
        .filter((r) => r.notification_showing || r.notification_pending)
        .map((r) => r.room_id),
    ]);
    const notifyCount = notifyRoomIds.size;

    return {
      totalLights,
      onLights,
      activeLeaves,
      avgPct,
      totalRooms,
      autoRooms,
      overrideCount,
      notifyCount,
      circadianKelvin,
    };
  }

  _getActiveAlerts() {
    const alerts = Array.isArray(this.config?.alerts) ? this.config.alerts : [];
    return alerts.filter((alert) => {
      if (!alert?.entity || !this.hass?.states?.[alert.entity]) return false;
      const stVal = String(this.hass.states[alert.entity].state);
      if (alert.state !== undefined && alert.state !== null && alert.state !== "") {
        return stVal === String(alert.state);
      }
      if (alert.operator && alert.value !== undefined) {
        const numState = parseFloat(stVal);
        const numVal = parseFloat(alert.value);
        if (isNaN(numState) || isNaN(numVal)) return false;
        switch (alert.operator) {
          case ">": return numState > numVal;
          case "<": return numState < numVal;
          case ">=": return numState >= numVal;
          case "<=": return numState <= numVal;
          case "==": return numState === numVal;
          case "!=": return numState !== numVal;
        }
      }
      return stVal === "on";
    });
  }

  // ==========================================
  // INTERACTION & SERVICE HANDLERS
  // ==========================================

  _toggleLight(entityId, ev = null) {
    if (ev) ev.stopPropagation();
    if (!this.hass || !entityId) return;
    this._fireHaptic("light");
    this.hass.callService("light", "toggle", { entity_id: entityId });
  }

  _toggleFloor(floor, ev = null) {
    if (ev) ev.stopPropagation();
    if (!this.hass || !floor) return;
    this._fireHaptic("medium");
    const activeLeaves = floor.leaves.filter((id) => this._isLightOn(id));
    if (activeLeaves.length > 0) {
      if (floor.entity) {
        this.hass.callService("light", "turn_off", { entity_id: floor.entity });
      } else {
        this.hass.callService("light", "turn_off", { entity_id: activeLeaves });
      }
    } else if (floor.entity) {
      this.hass.callService("light", "turn_on", { entity_id: floor.entity });
    } else if (floor.leaves.length > 0) {
      this.hass.callService("light", "turn_on", { entity_id: floor.leaves });
    }
  }

  _turnOffFloor(floor) {
    if (!this.hass || !floor) return;
    this._fireHaptic("medium");
    if (floor.entity) {
      this.hass.callService("light", "turn_off", { entity_id: floor.entity });
    } else {
      const active = floor.leaves.filter((id) => this._isLightOn(id));
      if (active.length > 0) {
        this.hass.callService("light", "turn_off", { entity_id: active });
      }
    }
  }

  _turnOffAllLights(allLeaves) {
    if (!this.hass) return;
    this._fireHaptic("medium");
    const masterId = this.config?.master_light;
    const hasMaster = Boolean(masterId && this.hass.states?.[masterId]);
    if (hasMaster) {
      this.hass.callService("light", "turn_off", { entity_id: masterId });
    }
    const masterLeaves = hasMaster ? new Set(this._expandLightGroup(masterId)) : new Set();
    const activeOutside = allLeaves.filter(
      (id) => this._isLightOn(id) && (!hasMaster || !masterLeaves.has(id))
    );
    if (activeOutside.length > 0) {
      this.hass.callService("light", "turn_off", { entity_id: activeOutside });
    }
  }

  _onLightSliderInput(entityId, ev) {
    const val = parseInt(ev.target.value, 10);
    this._draggingSliders = { ...this._draggingSliders, [entityId]: val };
  }

  _onLightSliderChange(entityId, ev) {
    const val = parseInt(ev.target.value, 10);
    const next = { ...this._draggingSliders };
    delete next[entityId];
    this._draggingSliders = next;
    this._fireHaptic("light");
    if (val <= 0) {
      this.hass.callService("light", "turn_off", { entity_id: entityId });
    } else {
      this.hass.callService("light", "turn_on", {
        entity_id: entityId,
        brightness_pct: val,
      });
    }
  }

  _onMasterSliderInput(ev) {
    const val = parseInt(ev.target.value, 10);
    this._draggingSliders = { ...this._draggingSliders, __master__: val };
  }

  _onMasterSliderChange(allLeaves, ev) {
    const val = parseInt(ev.target.value, 10);
    const next = { ...this._draggingSliders };
    delete next.__master__;
    this._draggingSliders = next;

    this._fireHaptic("light");
    if (val <= 0) {
      this._turnOffAllLights(allLeaves);
      return;
    }
    const activeLeaves = allLeaves.filter((id) => this._isLightOn(id));
    if (activeLeaves.length > 0) {
      this.hass.callService("light", "turn_on", {
        entity_id: activeLeaves,
        brightness_pct: val,
      });
    }
  }

  _onScopeSliderInput(ev) {
    const val = parseInt(ev.target.value, 10);
    this._draggingSliders = { ...this._draggingSliders, __scope__: val };
  }

  _onScopeSliderChange(scopeLeaves, ev) {
    const val = parseInt(ev.target.value, 10);
    const next = { ...this._draggingSliders };
    delete next.__scope__;
    this._draggingSliders = next;

    this._fireHaptic("light");
    const activeLeaves = scopeLeaves.filter((id) => this._isLightOn(id));
    if (activeLeaves.length === 0) return;
    if (val <= 0) {
      this.hass.callService("light", "turn_off", { entity_id: activeLeaves });
    } else {
      this.hass.callService("light", "turn_on", {
        entity_id: activeLeaves,
        brightness_pct: val,
      });
    }
  }

  _activateScene(sceneEntityId, ev = null) {
    if (ev) ev.stopPropagation();
    if (!this.hass || !sceneEntityId) return;
    this._fireHaptic("medium");
    const label = this._getEntityName(sceneEntityId);
    this.hass.callService("scene", "turn_on", { entity_id: sceneEntityId });
    this._showToast(`Activated ${label}`);
  }

  _setLightEffect(entityId, effectVal, ev = null) {
    if (ev) ev.stopPropagation();
    if (!this.hass || !entityId) return;
    this._fireHaptic("light");
    const offVal = this._getLightEffectOffValue(entityId);
    const isOff = String(effectVal || "").toLowerCase() === offVal.toLowerCase();
    this.hass.callService("light", "turn_on", {
      entity_id: entityId,
      effect: effectVal,
    });
    this._showToast(
      isOff
        ? `Reset ${this._getLightName(entityId)} to ${offVal}`
        : `${this._formatEffectLabel(effectVal, false)} on ${this._getLightName(entityId)}`
    );
  }

  async _applyWledThemeLive(entityId, themeObj, ev = null) {
    if (ev) ev.stopPropagation();
    if (!this.hass || !entityId || !themeObj) return;
    this._fireHaptic("light");
    const label = themeObj.name || themeObj.effect || (themeObj.color_temp_kelvin ? `${themeObj.color_temp_kelvin}K` : "WLED theme");
    try {
      const payload = {
        type: `${ENGINE_DOMAIN}/apply_wled_theme`,
        entity_id: entityId,
      };
      if (themeObj.id) {
        payload.theme_id = themeObj.id;
      } else {
        [
          "light_mode",
          "effect",
          "wled_palette",
          "wled_palette_entity",
          "wled_preset",
          "wled_preset_entity",
          "effect_speed",
          "effect_intensity",
          "brightness_pct",
          "color_temp_kelvin",
          "rgb_color",
          "wled_colors",
        ].forEach((k) => {
          if (themeObj[k] !== undefined && themeObj[k] !== null && themeObj[k] !== "") {
            payload[k] = themeObj[k];
          }
        });
      }
      await this.hass.callWS(payload);
      this._showToast(`${label} on ${this._getLightName(entityId)}`);
    } catch (_err) {
      // Fallback to direct HA service calls if WS command is unavailable
      const caps = this._getWledCapabilities(entityId) || {};
      const palEnts = caps.palette_selects || (caps.palette_select ? [caps.palette_select] : []);
      if (themeObj.light_mode === "color_temp") {
        for (const pe of palEnts) {
          this.hass.callService("select", "select_option", { entity_id: pe, option: "Default" });
        }
        this.hass.callService("light", "turn_on", {
          entity_id: entityId,
          effect: this._getLightEffectOffValue(entityId),
          color_temp_kelvin: Number(themeObj.color_temp_kelvin || 2700),
          brightness_pct: Number(themeObj.brightness_pct ?? 100),
        });
      } else if (themeObj.light_mode === "wled_preset" && themeObj.wled_preset) {
        const preEnts = caps.preset_selects || (caps.preset_select ? [caps.preset_select] : []);
        for (const pe of preEnts) {
          this.hass.callService("select", "select_option", { entity_id: pe, option: themeObj.wled_preset });
        }
        this.hass.callService("light", "turn_on", {
          entity_id: entityId,
          brightness_pct: Number(themeObj.brightness_pct ?? 100),
        });
      } else if (themeObj.effect) {
        if (themeObj.wled_palette) {
          for (const pe of palEnts) {
            this.hass.callService("select", "select_option", { entity_id: pe, option: themeObj.wled_palette });
          }
        }
        this.hass.callService("light", "turn_on", {
          entity_id: entityId,
          effect: themeObj.effect,
          brightness_pct: Number(themeObj.brightness_pct ?? 100),
        });
        if (themeObj.effect_speed != null) {
          (caps.speed_numbers || []).forEach((ne) =>
            this.hass.callService("number", "set_value", { entity_id: ne, value: Number(themeObj.effect_speed) })
          );
        }
        if (themeObj.effect_intensity != null) {
          (caps.intensity_numbers || []).forEach((ne) =>
            this.hass.callService("number", "set_value", { entity_id: ne, value: Number(themeObj.effect_intensity) })
          );
        }
      }
      this._showToast(`${label} on ${this._getLightName(entityId)}`);
    }
  }

  _setWledPalette(entityId, paletteVal, ev = null) {
    if (ev) ev.stopPropagation();
    if (!this.hass || !entityId || !paletteVal) return;
    this._fireHaptic("light");
    const caps = this._getWledCapabilities(entityId) || {};
    const palEnts = caps.palette_selects || (caps.palette_select ? [caps.palette_select] : []);
    palEnts.forEach((pe) => {
      this.hass.callService("select", "select_option", { entity_id: pe, option: paletteVal });
    });
    this._showToast(`Palette: ${paletteVal}`);
  }

  _setWledPreset(entityId, presetVal, ev = null) {
    if (ev) ev.stopPropagation();
    if (!this.hass || !entityId || !presetVal) return;
    this._fireHaptic("light");
    const caps = this._getWledCapabilities(entityId) || {};
    const preEnts =
      (caps.preset_selects?.length ? caps.preset_selects : null) ||
      (caps.playlist_selects?.length ? caps.playlist_selects : null) ||
      (caps.preset_select ? [caps.preset_select] : []);
    preEnts.forEach((pe) => {
      this.hass.callService("select", "select_option", { entity_id: pe, option: presetVal });
    });
    this._showToast(`Preset: ${presetVal}`);
  }

  _onWledNumberSlider(entityId, kind, val, commit = false) {
    const caps = this._getWledCapabilities(entityId) || {};
    const numEnts =
      kind === "speed"
        ? caps.speed_numbers || (caps.speed_number ? [caps.speed_number] : [])
        : caps.intensity_numbers || (caps.intensity_number ? [caps.intensity_number] : []);
    if (!numEnts.length) return;
    const primary = numEnts[0];
    const dragKey = `wled_${kind}_${primary}`;
    const numVal = Math.max(0, Math.min(255, Math.round(Number(val) || 0)));
    if (!commit) {
      this._draggingSliders = { ...this._draggingSliders, [dragKey]: numVal };
      return;
    }
    const nextDrag = { ...this._draggingSliders };
    delete nextDrag[dragKey];
    this._draggingSliders = nextDrag;
    numEnts.forEach((ne) => {
      this.hass.callService("number", "set_value", { entity_id: ne, value: numVal });
    });
  }

  _setWledWarmWhite(entityId, kelvin, ev = null) {
    if (ev) ev.stopPropagation();
    const currPct = this._getLightPct(entityId) || 70;
    this._applyWledThemeLive(
      entityId,
      {
        name: `${kelvin}K Warm White`,
        light_mode: "color_temp",
        color_temp_kelvin: kelvin,
        brightness_pct: currPct > 0 ? currPct : 70,
      },
      ev
    );
  }

  _toggleDrawer(mode) {
    if (this.config?.detail_mode === "popup") {
      this._openModal("lights", mode);
      return;
    }
    this._fireHaptic("light");
    this._drawerMode = this._drawerMode === mode ? null : mode;
    this._syncCountdownTimer();
  }

  _openModal(tab = "lights", floorFilter = null, expandRoomId = null) {
    this._fireHaptic("light");
    if (this._statsModalOpen) {
      this._statsModalOpen = false;
      this._statsHoverIdx = {};
    }
    this._modalTab = tab || "lights";
    if (floorFilter) {
      this._modalFloorFilter = floorFilter;
    } else if (this._drawerMode) {
      this._modalFloorFilter = this._drawerMode;
    } else {
      this._modalFloorFilter = "active";
    }
    if (expandRoomId) {
      this._expandedEngineRoom = expandRoomId;
    }
    clearTimeout(this._closeModalTimer);
    clearTimeout(this._swipeResetTimer);
    this._modalOpenedAt = Date.now();
    this._modalOpen = true;
    this._lockBackgroundScroll();
    if (!this._wsUnsub && !this._wsSubscribing) {
      this._subscribeEngine();
    } else if (!this._wsData) {
      this._fetchFallbackData();
    }
    this._syncCountdownTimer();
  }

  _closeModal() {
    this._fireHaptic("light");
    clearTimeout(this._swipeResetTimer);
    const overlay = this.shadowRoot?.querySelector(".popup-overlay");
    const content = this.shadowRoot?.querySelector(".popup-content");
    if (overlay) overlay.classList.add("closing");
    if (content) content.classList.add("closing");

    clearTimeout(this._closeModalTimer);
    this._closeModalTimer = setTimeout(() => {
      this._modalOpen = false;
      this._returnModalTab = null;
      this._showModalDimmer = false;
      this._expandedScenesEntity = null;
      this._confirmResetRoom = null;
      this._editingRoomId = null;
      this._editingRoomDraft = null;
      this._openEntityPickerKey = null;
      this._savingRoomConfig = false;
      this._roomConfigError = null;
      this._editingHolidayId = null;
      this._editingHolidayDraft = null;
      this._expandedHolidayLightOverride = null;
      this._savingHoliday = false;
      this._holidayConfigError = null;
      this._confirmDeleteHoliday = false;
      this._holidayPickerSearch = "";
      this._editingExteriorSettings = false;
      this._exteriorSettingsDraft = null;
      this._expandedBaselineOverride = null;
      this._savingExteriorSettings = false;
      this._exteriorSettingsError = null;
      this._editingOutageSettings = false;
      this._outageSettingsDraft = null;
      this._savingOutageSettings = false;
      this._outageSettingsError = null;
      this._detachOverlayScrollGuard();
      this._unlockBackgroundScroll();
      this._syncCountdownTimer();
    }, 180);
  }

  _openStatsModal(tab = null, roomId = null) {
    this._fireHaptic("light");
    if (this._modalOpen) {
      this._returnModalTab = this._modalTab || "lights";
      this._modalOpen = false;
      this._showModalDimmer = false;
      this._expandedScenesEntity = null;
      this._confirmResetRoom = null;
    } else {
      this._returnModalTab = null;
    }
    if (tab) {
      this._statsTab = tab;
    }
    if (roomId) {
      this._statsSelectedRoom = roomId;
    }
    this._statsHoverIdx = {};
    clearTimeout(this._closeModalTimer);
    clearTimeout(this._swipeResetTimer);
    this._statsModalOpen = true;
    this._lockBackgroundScroll();
    this._syncCountdownTimer();
    this._fetchStats(this._statsHours, false);
  }

  _closeStatsModal() {
    this._fireHaptic("light");
    clearTimeout(this._swipeResetTimer);
    const overlay = this.shadowRoot?.querySelector(".popup-overlay");
    const content = this.shadowRoot?.querySelector(".popup-content");
    if (overlay) overlay.classList.add("closing");
    if (content) content.classList.add("closing");

    clearTimeout(this._closeModalTimer);
    this._closeModalTimer = setTimeout(() => {
      this._statsModalOpen = false;
      this._returnModalTab = null;
      this._statsHoverIdx = {};
      this._detachOverlayScrollGuard();
      this._unlockBackgroundScroll();
      this._syncCountdownTimer();
    }, 180);
  }

  _ensureSelectedStatsRoom(data) {
    const rooms = data?.rooms || [];
    if (!rooms.length) {
      this._statsSelectedRoom = null;
      return;
    }
    if (
      this._statsSelectedRoom &&
      rooms.some((r) => r.room_id === this._statsSelectedRoom)
    ) {
      return;
    }
    const preferred =
      rooms.find((r) => r.has_lux_sensor && r.is_light_on) ||
      rooms.find((r) => r.has_lux_sensor) ||
      rooms[0];
    this._statsSelectedRoom = preferred?.room_id || null;
  }

  async _fetchStats(hours = this._statsHours, force = false) {
    if (!this.hass) return;
    const reqHours = [6, 24, 168].includes(Number(hours)) ? Number(hours) : 24;
    const cached = this._statsCache[reqHours];
    if (!force && cached && Date.now() - cached.fetchedAt < 60000) {
      this._statsData = cached.data;
      this._statsError = null;
      this._statsLoading = false;
      this._ensureSelectedStatsRoom(cached.data);
      return;
    }

    this._statsLoading = true;
    this._statsError = null;
    try {
      const allLeaves = this._getAllLeafLights(this._resolveFloors()).slice(0, 120);
      const res = await this.hass.callWS({
        type: `${ENGINE_DOMAIN}/get_stats`,
        hours: reqHours,
        light_entities: allLeaves,
      });
      this._statsCache[reqHours] = { fetchedAt: Date.now(), data: res };
      if (this._statsHours !== reqHours) return;
      this._statsData = res;
      this._ensureSelectedStatsRoom(res);
    } catch (err) {
      if (this._statsHours === reqHours) {
        this._statsError = err?.message || "Failed to load Light Stats";
      }
    } finally {
      if (this._statsHours === reqHours) {
        this._statsLoading = false;
      }
    }
  }

  _lockBackgroundScroll() {
    if (this._scrollLockedElements) return;
    const lockMap = (window.__passableScrollLocks = window.__passableScrollLocks || new Map());
    const targets = new Set();
    if (document.documentElement) targets.add(document.documentElement);
    if (document.body) targets.add(document.body);
    if (document.scrollingElement) targets.add(document.scrollingElement);

    let node = this.parentNode;
    while (node) {
      if (node.nodeType === 1) {
        const oy = window.getComputedStyle(node).overflowY;
        if (oy === "auto" || oy === "scroll" || oy === "overlay" || node.id === "view") {
          targets.add(node);
        }
      }
      node = node.parentNode || node.host || null;
    }

    const locked = [];
    targets.forEach((el) => {
      let entry = lockMap.get(el);
      if (!entry) {
        entry = {
          count: 0,
          overflow: el.style.overflow,
          overflowY: el.style.overflowY,
          overscrollBehavior: el.style.overscrollBehavior,
        };
        lockMap.set(el, entry);
      }
      if (entry.count === 0) {
        el.style.overflowY = "hidden";
        el.style.overscrollBehavior = "none";
      }
      entry.count += 1;
      locked.push(el);
    });
    this._scrollLockedElements = locked;
  }

  _unlockBackgroundScroll() {
    if (!this._scrollLockedElements) return;
    const lockMap = window.__passableScrollLocks;
    this._scrollLockedElements.forEach((el) => {
      const entry = lockMap && lockMap.get(el);
      if (!entry) return;
      entry.count -= 1;
      if (entry.count <= 0) {
        el.style.overflow = entry.overflow;
        el.style.overflowY = entry.overflowY;
        el.style.overscrollBehavior = entry.overscrollBehavior;
        lockMap.delete(el);
      }
    });
    this._scrollLockedElements = null;
  }

  _attachOverlayScrollGuard() {
    const overlay = this.shadowRoot?.querySelector(".popup-overlay");
    if (overlay === this._scrollGuardOverlay) return;
    this._detachOverlayScrollGuard();
    if (!overlay) return;
    overlay.addEventListener("wheel", this._onOverlayWheel, { passive: false });
    overlay.addEventListener("touchstart", this._onOverlayTouchStart, { passive: true });
    overlay.addEventListener("touchmove", this._onOverlayTouchMove, { passive: false });
    this._scrollGuardOverlay = overlay;
  }

  _detachOverlayScrollGuard() {
    if (!this._scrollGuardOverlay) return;
    this._scrollGuardOverlay.removeEventListener("wheel", this._onOverlayWheel);
    this._scrollGuardOverlay.removeEventListener("touchstart", this._onOverlayTouchStart);
    this._scrollGuardOverlay.removeEventListener("touchmove", this._onOverlayTouchMove);
    this._scrollGuardOverlay = null;
  }

  _findModalScrollContainer(ev, overlay) {
    const path = typeof ev.composedPath === "function" ? ev.composedPath() : [];
    const contentEl = overlay ? overlay.querySelector(".popup-content") : null;
    if (!contentEl || !path.includes(contentEl)) return null;
    for (const el of path) {
      if (el === overlay) break;
      if (!el || el.nodeType !== 1 || !contentEl.contains(el)) continue;
      const oy = window.getComputedStyle(el).overflowY;
      if ((oy === "auto" || oy === "scroll" || oy === "overlay") && el.scrollHeight > el.clientHeight + 1) {
        return el;
      }
    }
    return null;
  }

  _isInteractiveDragTarget(ev) {
    const path = typeof ev.composedPath === "function" ? ev.composedPath() : [];
    return path.some((el) => {
      if (!el || el.nodeType !== 1) return false;
      if (el.tagName === "HA-SLIDER" || el.tagName === "SELECT" || el.tagName === "TEXTAREA") return true;
      if (el.tagName === "INPUT") return true;
      return false;
    });
  }

  _onOverlayWheel(ev) {
    const overlay = this._scrollGuardOverlay;
    const scroller = this._findModalScrollContainer(ev, overlay);
    if (!scroller) {
      if (ev.cancelable) ev.preventDefault();
      return;
    }
    if (Math.abs(ev.deltaX) > Math.abs(ev.deltaY) && scroller.scrollWidth > scroller.clientWidth + 1) {
      return;
    }
    const atTop = scroller.scrollTop <= 0;
    const atBottom = scroller.scrollTop + scroller.clientHeight >= scroller.scrollHeight - 1;
    if ((ev.deltaY < 0 && atTop) || (ev.deltaY > 0 && atBottom)) {
      if (ev.cancelable) ev.preventDefault();
    }
  }

  _onOverlayTouchStart(ev) {
    if (ev.touches && ev.touches.length === 1) {
      this._guardTouchY = ev.touches[0].clientY;
      this._guardTouchX = ev.touches[0].clientX;
    }
  }

  _onOverlayTouchMove(ev) {
    if (!ev.touches || ev.touches.length !== 1 || this._isInteractiveDragTarget(ev)) return;
    const curY = ev.touches[0].clientY;
    const curX = ev.touches[0].clientX;
    const dy = curY - this._guardTouchY;
    const dx = curX - this._guardTouchX;
    this._guardTouchY = curY;
    this._guardTouchX = curX;

    if (Math.abs(dx) > Math.abs(dy) && Math.abs(dx) > 4) return;

    const overlay = this._scrollGuardOverlay;
    const scroller = this._findModalScrollContainer(ev, overlay);
    if (!scroller) {
      if (ev.cancelable) ev.preventDefault();
      return;
    }
    const atTop = scroller.scrollTop <= 0;
    const atBottom = scroller.scrollTop + scroller.clientHeight >= scroller.scrollHeight - 1;
    if ((dy > 0 && atTop) || (dy < 0 && atBottom)) {
      if (ev.cancelable) ev.preventDefault();
    }
  }

  _handlePopupTouchStart(e) {
    if (!e.touches || e.touches.length !== 1) return;
    if (e.target?.closest?.('input[type="range"]')) return;
    if (e.target?.closest?.(".stats-chart-interactive")) return;
    const popupContent = e.currentTarget;
    const scrollArea = popupContent.querySelector(".modal-scroll-area");
    const inScroll = Boolean(scrollArea && e.target && scrollArea.contains(e.target));
    if (inScroll && scrollArea.scrollTop > 0) return;

    clearTimeout(this._swipeResetTimer);
    this._touchStartY = e.touches[0].clientY;
    this._touchStartX = e.touches[0].clientX;
    this._touchCurrentY = this._touchStartY;
    this._touchTarget = popupContent;
    this._touchInScroll = inScroll;
    this._touchDragging = false;
    this._touchLockedHorizontal = false;
  }

  _handlePopupTouchMove(e) {
    if (this._touchStartY === undefined || !this._touchTarget || this._touchLockedHorizontal) return;
    if (!e.touches || e.touches.length !== 1) return;
    const popupContent = this._touchTarget;
    const currentY = e.touches[0].clientY;
    const currentX = e.touches[0].clientX;
    const deltaY = currentY - this._touchStartY;
    const deltaX = currentX - (this._touchStartX ?? currentX);

    if (!this._touchDragging) {
      if (Math.abs(deltaX) > Math.abs(deltaY) && Math.abs(deltaX) > 8) {
        this._touchLockedHorizontal = true;
        return;
      }
      if (this._touchInScroll) {
        const scrollArea = popupContent.querySelector(".modal-scroll-area");
        if (scrollArea && scrollArea.scrollTop > 0) {
          this._touchStartY = undefined;
          this._touchTarget = null;
          return;
        }
      }
      if (deltaY > 6) {
        this._touchDragging = true;
        clearTimeout(this._swipeResetTimer);
        popupContent.style.animation = "none";
        popupContent.style.transition = "none";
      } else {
        return;
      }
    }

    if (deltaY > 0) {
      if (e.cancelable) e.preventDefault();
      this._touchCurrentY = currentY;
      popupContent.style.transform = `translateY(${deltaY}px)`;
      const overlay = this.shadowRoot?.querySelector(".popup-overlay");
      if (overlay) {
        overlay.style.animation = "none";
        overlay.style.opacity = String(Math.max(0.2, 1 - deltaY / 360));
      }
    } else {
      this._touchCurrentY = this._touchStartY;
      popupContent.style.transform = "translateY(0px)";
    }
  }

  _handlePopupTouchEnd() {
    if (this._touchStartY === undefined || !this._touchTarget) return;
    const popupContent = this._touchTarget;
    const overlay = this.shadowRoot?.querySelector(".popup-overlay");
    const wasDragging = this._touchDragging;
    const deltaY =
      wasDragging && this._touchCurrentY !== undefined
        ? this._touchCurrentY - this._touchStartY
        : 0;

    this._touchStartY = undefined;
    this._touchStartX = undefined;
    this._touchCurrentY = undefined;
    this._touchTarget = null;
    this._touchInScroll = false;
    this._touchDragging = false;
    this._touchLockedHorizontal = false;

    if (deltaY > 80) {
      this._fireHaptic("light");
      popupContent.style.transition = "transform 180ms ease-in, opacity 180ms ease-in";
      popupContent.style.transform = "translateY(100%)";
      popupContent.style.opacity = "0";
      if (overlay) {
        overlay.style.transition = "opacity 180ms ease-in";
        overlay.style.opacity = "0";
      }
      clearTimeout(this._closeModalTimer);
      this._closeModalTimer = setTimeout(() => {
        this._modalOpen = false;
        this._statsModalOpen = false;
        this._returnModalTab = null;
        this._statsHoverIdx = {};
        this._showModalDimmer = false;
        this._expandedScenesEntity = null;
        this._confirmResetRoom = null;
        this._detachOverlayScrollGuard();
        this._unlockBackgroundScroll();
        this._syncCountdownTimer();
      }, 180);
    } else if (wasDragging) {
      popupContent.style.transition = "transform 250ms cubic-bezier(0.2, 0, 0, 1)";
      popupContent.style.transform = "translateY(0px)";
      if (overlay) {
        overlay.style.transition = "opacity 250ms cubic-bezier(0.2, 0, 0, 1)";
        overlay.style.opacity = "1";
      }
      clearTimeout(this._swipeResetTimer);
      this._swipeResetTimer = setTimeout(() => {
        popupContent.style.transition = "";
        popupContent.style.transform = "";
        popupContent.style.animation = "";
        if (overlay) {
          overlay.style.transition = "";
          overlay.style.opacity = "";
          overlay.style.animation = "";
        }
      }, 250);
    }
  }

  _handlePopupTouchCancel() {
    this._handlePopupTouchEnd();
  }

  async _callEngineWS(payload, successToast = null) {
    if (!this.hass) return null;
    try {
      const res = await this.hass.callWS(payload);
      if (successToast) this._showToast(successToast);
      if (!this._wsUnsub) {
        await this._fetchFallbackData();
      }
      return res;
    } catch (err) {
      this._showToast(err?.message || "Action failed");
      return null;
    }
  }

  _clearOverride(roomId = null, ev = null) {
    if (ev) ev.stopPropagation();
    this._fireHaptic("medium");
    this._callEngineWS(
      { type: `${ENGINE_DOMAIN}/clear_override`, room_id: roomId },
      roomId ? "Manual override cleared" : "All overrides cleared"
    );
  }

  _clearNotification(roomId = null, ev = null) {
    if (ev) ev.stopPropagation();
    this._fireHaptic("medium");
    this._callEngineWS(
      { type: `${ENGINE_DOMAIN}/clear_notification`, room_id: roomId },
      roomId ? "Notification cleared" : "All notifications cleared"
    );
  }

  _toggleRoomAuto(room, ev = null) {
    if (ev) ev.stopPropagation();
    this._fireHaptic("light");
    this._callEngineWS({
      type: `${ENGINE_DOMAIN}/set_room_auto`,
      room_id: room.room_id,
      enabled: !room.is_enabled,
    });
  }

  _toggleRoomCircadian(room, ev = null) {
    if (ev) ev.stopPropagation();
    this._fireHaptic("light");
    this._callEngineWS({
      type: `${ENGINE_DOMAIN}/set_room_circadian`,
      room_id: room.room_id,
      enabled: !room.circadian_enabled,
    });
  }

  _stepTargetLux(room, delta, ev = null) {
    if (ev) ev.stopPropagation();
    this._fireHaptic("light");
    const nextLux = Math.max(0, Math.min(1000, (room.seed_target_lux ?? 40) + delta));
    this._callEngineWS({
      type: `${ENGINE_DOMAIN}/set_target_lux`,
      room_id: room.room_id,
      target_lux: nextLux,
    });
  }

  async _calibrateRoom(roomId) {
    this._fireHaptic("medium");
    this._calibratingRoom = roomId;
    await this._callEngineWS(
      { type: `${ENGINE_DOMAIN}/calibrate_room`, room_id: roomId },
      `Calibration started for ${roomId.replace(/_/g, " ")}`
    );
    setTimeout(() => {
      if (this._calibratingRoom === roomId) {
        this._calibratingRoom = null;
      }
    }, 2500);
  }

  async _handleResetClick(roomId) {
    this._fireHaptic("medium");
    if (this._confirmResetRoom !== roomId) {
      this._confirmResetRoom = roomId;
      clearTimeout(this._confirmResetTimer);
      this._confirmResetTimer = setTimeout(() => {
        if (this._confirmResetRoom === roomId) {
          this._confirmResetRoom = null;
        }
      }, 4000);
      return;
    }
    this._confirmResetRoom = null;
    clearTimeout(this._confirmResetTimer);
    const resetType = this._resetTargetByRoom[roomId] || "all";
    await this._callEngineWS(
      {
        type: `${ENGINE_DOMAIN}/reset_learning_data`,
        room_id: roomId,
        reset_type: resetType,
      },
      `Reset ${resetType} for ${roomId.replace(/_/g, " ")}`
    );
  }

  _toggleSubsystemEntity(entityId) {
    if (!this.hass || !entityId) return;
    this._fireHaptic("light");
    this.hass.callService("switch", "toggle", { entity_id: entityId });
  }

  _toggleHolidayBannerLights(holidayInfo, ev = null) {
    if (ev) ev.stopPropagation();
    if (!this.hass) return;
    this._fireHaptic("medium");
    const participating = this._resolveHolidayParticipatingLeaves(holidayInfo);
    const anyOn = participating.some((id) => this._isLightOn(id));
    if (anyOn) {
      this.hass.callService("light", "turn_off", { entity_id: participating });
    } else {
      this._callEngineWS(
        {
          type: `${ENGINE_DOMAIN}/apply_holiday`,
          holiday_id: holidayInfo.active_holiday?.id || null,
        },
        `Applied ${holidayInfo.active_holiday?.name || "holiday"} lighting`
      );
    }
  }

  _resolveHolidayParticipatingLeaves(holidayInfo) {
    const raw = holidayInfo?.participating_lights || [];
    const leaves = [];
    for (const id of raw) {
      for (const leaf of this._expandLightGroup(id)) {
        if (!leaves.includes(leaf)) leaves.push(leaf);
      }
    }
    return leaves;
  }

  _handleRingPointerDown(floor, ev = null) {
    clearTimeout(this._ringHoldTimer);
    this._ringHoldFired = false;
    this._ringHoldStart = ev ? { x: ev.clientX, y: ev.clientY } : null;
    this._ringHoldTimer = setTimeout(() => {
      this._ringHoldFired = true;
      this._ringHoldStart = null;
      const anyOn = floor.leaves.some((id) => this._isLightOn(id));
      if (anyOn) {
        this._turnOffFloor(floor);
      } else {
        this._fireHaptic("light");
        this._toggleDrawer(floor.id);
      }
    }, 450);
  }

  _handleRingPointerMove(ev) {
    if (!this._ringHoldTimer || !this._ringHoldStart || !ev) return;
    const dist = Math.hypot(
      ev.clientX - this._ringHoldStart.x,
      ev.clientY - this._ringHoldStart.y
    );
    if (dist > 8) {
      this._handleRingPointerCancel();
    }
  }

  _handleRingPointerUp() {
    clearTimeout(this._ringHoldTimer);
    this._ringHoldStart = null;
  }

  _handleRingClick(floor, ev) {
    if (this._ringHoldFired) {
      this._ringHoldFired = false;
      ev?.preventDefault();
      ev?.stopPropagation();
      return;
    }
    this._toggleDrawer(floor.id);
  }

  _handleRingPointerCancel() {
    clearTimeout(this._ringHoldTimer);
    this._ringHoldFired = false;
    this._ringHoldStart = null;
  }

  // ==========================================
  // RENDERING HELPERS
  // ==========================================

  _renderSummaryStrip(metrics, floors, leafToRoom) {
    const anyOn = metrics.onLights > 0;
    const alerts = this._getActiveAlerts();
    const overrideRoom = (this._wsData?.rooms || []).find((r) => r.override_active);
    const notifyRooms = (this._wsData?.rooms || []).filter(
      (r) => r.notification_showing || r.notification_pending
    );

    const alertLayout = this._resolveAlertLayout();
    const summaryAlerts = [];
    const gridOutage = this._getGridOutageState();
    if (gridOutage.active) {
      const cap = gridOutage.max_brightness_pct;
      const socStr =
        gridOutage.battery_soc_pct !== null && gridOutage.battery_soc_pct !== undefined
          ? `SoC ${Math.round(gridOutage.battery_soc_pct)}%`
          : "";
      const tierSuffix =
        gridOutage.soc_tiers_enabled && socStr ? ` · ${socStr}` : "";
      const outsideNote = gridOutage.turn_off_outside_lights ? ", outside lights off" : "";
      if (gridOutage.daytime_active) {
        summaryAlerts.push({
          severity: 3,
          cls: gridOutage.active_soc_tier === "tier_2" ? "danger" : "warning",
          icon: gridOutage.active_soc_tier === "tier_2" ? "mdi:battery-alert" : "mdi:transmission-tower-off",
          label: `Grid Outage · Daylight Off${tierSuffix}`,
          shortLabel: "Outage · Day Off",
          title: `Grid outage active — daytime conservation blocking indoor lights${socStr ? ` (${socStr})` : ""}${outsideNote}. Tap to configure.`,
          onClick: (ev) => {
            ev.stopPropagation();
            this._openModal("engine");
            this._openOutageSettings();
          },
        });
      } else {
        summaryAlerts.push({
          severity: 3,
          cls: gridOutage.active_soc_tier === "tier_2" ? "danger" : "warning",
          icon: gridOutage.active_soc_tier === "tier_2" ? "mdi:battery-alert" : "mdi:transmission-tower-off",
          label: `Grid Outage · Max ${cap}%${tierSuffix}`,
          shortLabel: `Outage ${cap}%`,
          title: `Grid outage active — indoor lights capped at ${cap}% (base ${gridOutage.base_max_brightness_pct}%)${socStr ? `, ${socStr}` : ""}${outsideNote}. Tap to configure.`,
          onClick: (ev) => {
            ev.stopPropagation();
            this._openModal("engine");
            this._openOutageSettings();
          },
        });
      }
    }
    if (metrics.overrideCount > 0) {
      summaryAlerts.push({
        severity: 2,
        cls: "warning",
        icon: "mdi:flash-alert",
        label: `${metrics.overrideCount} Override`,
        shortLabel: `${metrics.overrideCount} Ovrd`,
        title: "Manual override active — tap to manage or clear",
        onClick: () => this._openModal("engine", null, overrideRoom?.room_id || null),
      });
    }
    if (metrics.notifyCount > 0) {
      summaryAlerts.push({
        severity: 2,
        cls: "info",
        icon: "mdi:bell-ring-outline",
        label: metrics.notifyCount > 1 ? `${metrics.notifyCount} Notify ✕` : "Notify ✕",
        shortLabel: metrics.notifyCount > 1 ? `${metrics.notifyCount} Ntfy` : "Notify",
        title: notifyRooms.length === 1
          ? `Visual notification in ${notifyRooms[0].name} — tap to clear`
          : "Visual notifications active — tap to clear all",
        onClick: (ev) => this._clearNotification(notifyRooms.length === 1 ? notifyRooms[0].room_id : null, ev),
      });
    }
    alerts.forEach((alert) => {
      const color = alert.color || "var(--info-color, #0284c7)";
      const label =
        alert.label ||
        this.hass?.states?.[alert.entity]?.attributes?.friendly_name ||
        "Alert";
      summaryAlerts.push({
        severity: 2,
        cls: "custom",
        color,
        icon: alert.icon || "mdi:alert-circle-outline",
        label,
        shortLabel: label.length > 10 ? `${label.slice(0, 9)}…` : label,
        title: label,
        onClick: (ev) => {
          ev.stopPropagation();
          this._executeActionConfig(
            alert.tap_action || { action: "more-info", entity: alert.entity },
            alert.entity
          );
        },
      });
    });
    summaryAlerts.sort((a, b) => b.severity - a.severity);
    const topAlert = summaryAlerts[0] || null;
    const badgeCls = topAlert
      ? (topAlert.cls === "warning" ? "warning" : "info")
      : "neutral";
    const badgeTitle = summaryAlerts.map((a) => a.label).join(" • ");
    const badgeText = summaryAlerts.length > 1 ? String(summaryAlerts.length) : "!";

    const renderSummaryAlertBtn = (a, extraCls = "", useShort = false) => a.cls === "custom"
      ? html`
          <button
            type="button"
            class="alert-pill-btn ${extraCls}"
            style="color:${a.color}; border-color:color-mix(in srgb, ${a.color} 40%, transparent); background:color-mix(in srgb, ${a.color} 15%, transparent);"
            @click=${a.onClick}
            title="${a.title}"
          >
            ${a.icon ? html`<ha-icon icon="${a.icon}" style="--mdc-icon-size:13px;"></ha-icon>` : ""}
            <span>${useShort ? a.shortLabel : a.label}</span>
          </button>
        `
      : html`
          <button
            type="button"
            class="zone-inline-chip ${a.cls} clickable ${extraCls}"
            @click=${a.onClick}
            title="${a.title}"
          >
            ${a.icon ? html`<ha-icon icon="${a.icon}" style="--mdc-icon-size:12px;"></ha-icon>` : ""}
            <span>${useShort ? a.shortLabel : a.label}</span>
          </button>
        `;

    return html`
      <div class="light-summary-strip">
        <div class="summary-strip-main">
          <div class="summary-strip-left">
            <span class="summary-status-dot ${anyOn ? "on" : ""}"></span>
            <button
              type="button"
              class="strip-active-pill ${this._drawerMode === "active" ? "drawer-open" : ""} ${anyOn ? "lit" : ""}"
              @click=${() => this._toggleDrawer("active")}
              title="Tap to expand all currently ON lights"
            >
              ${metrics.onLights}/${metrics.totalLights} On
            </button>
            ${metrics.totalRooms > 0
              ? html`
                  <span class="summary-sep">•</span>
                  <button
                    type="button"
                    class="strip-link-btn"
                    @click=${() => this._openModal("engine")}
                    title="Open Smart Light Engine Controls"
                  >
                    ${metrics.autoRooms}/${metrics.totalRooms} Auto
                  </button>
                `
              : ""}
            ${metrics.circadianKelvin && (alertLayout === "strip" || summaryAlerts.length === 0)
              ? html`
                  <span class="summary-sep strip-secondary-metric">•</span>
                  <span class="strip-metric-text strip-secondary-metric" title="Current Sun-Elevation Circadian Target">
                    ${metrics.circadianKelvin}K
                  </span>
                `
              : ""}
          </div>

          <div class="summary-strip-right">
            ${alertLayout === "compact" && topAlert
              ? html`
                  ${renderSummaryAlertBtn(topAlert, "compact-inline", true)}
                  ${summaryAlerts.length > 1
                    ? html`<span class="zone-inline-chip neutral compact-inline" title="${badgeTitle}">+${summaryAlerts.length - 1}</span>`
                    : ""}
                `
              : ""}

            ${anyOn
              ? html`
                  <button
                    type="button"
                    class="icon-circle-btn all-off-btn"
                    @click=${() => this._turnOffAllLights(this._getAllLeafLights(floors))}
                    title="Turn off all lights"
                    aria-label="Turn off all lights"
                  >
                    <ha-icon icon="mdi:power" style="--mdc-icon-size:16px;"></ha-icon>
                  </button>
                `
              : ""}

            ${this.config?.show_stats_button !== false
              ? html`
                  <button
                    type="button"
                    class="icon-circle-btn"
                    @click=${() => {
                      if (this.config?.stats_tap_action?.action) {
                        this._executeActionConfig(this.config.stats_tap_action);
                      } else {
                        this._openStatsModal();
                      }
                    }}
                    title="Open Light Stats"
                  >
                    <ha-icon icon="mdi:chart-line" style="--mdc-icon-size:16px;"></ha-icon>
                  </button>
                `
              : ""}

            <button
              type="button"
              class="icon-circle-btn badge-anchor"
              @click=${() => this._openModal("lights")}
              title="${summaryAlerts.length > 0 ? `Open Lighting Command Center (${badgeTitle})` : "Open Lighting Command Center"}"
            >
              <ha-icon icon="mdi:tune-variant" style="--mdc-icon-size:16px;"></ha-icon>
              ${topAlert && alertLayout === "badge"
                ? html`<span class="icon-corner-badge ${badgeCls}" title="${badgeTitle}">${badgeText}</span>`
                : topAlert && alertLayout === "compact"
                ? html`<span class="icon-corner-badge narrow-fallback ${badgeCls}" title="${badgeTitle}">${badgeText}</span>`
                : ""}
            </button>
          </div>
        </div>

        ${alertLayout === "strip" && summaryAlerts.length > 0
          ? html`
              <div class="summary-alert-substrip">
                ${summaryAlerts.map((a) => renderSummaryAlertBtn(a))}
              </div>
            `
          : ""}
      </div>
    `;
  }

  _renderHolidayBanner() {
    if (this.config?.show_holiday_banner !== true) return "";
    const holidayInfo = this._wsData?.holiday_exterior;
    const sensorObj = this.hass?.states?.["sensor.active_holiday"];
    const activeHoliday = holidayInfo?.active_holiday;
    const holidayEnabled =
      holidayInfo?.holiday_enabled ??
      (this.hass?.states?.["switch.holiday_lighting"]?.state !== "off");

    let name = activeHoliday?.name;
    let phrase = activeHoliday?.phrase;
    let icon = activeHoliday?.icon;
    let themeColor = activeHoliday?.theme_color;

    if (!activeHoliday && sensorObj && sensorObj.state && sensorObj.state !== "unknown" && sensorObj.state !== "unavailable") {
      name = sensorObj.state;
      phrase = sensorObj.attributes?.current_phrase || name;
      icon = sensorObj.attributes?.current_icon || "mdi:calendar-star";
      themeColor = sensorObj.attributes?.current_theme || "#b45f06";
    }

    if (!holidayEnabled || !name) return "";

    const safeTheme = /^#[0-9a-f]{3,8}$/i.test(String(themeColor || "")) ? themeColor : "#b45f06";
    const participating =
      holidayInfo?.participating_lights?.length > 0
        ? this._resolveHolidayParticipatingLeaves(holidayInfo)
        : (sensorObj?.attributes?.participating_lights || []).flatMap((id) =>
            this._expandLightGroup(id)
          );
    const deduped = [...new Set(participating)];
    const onCount = deduped.filter((id) => this._isLightOn(id)).length;
    const isLit = onCount > 0;
    const subLabel =
      deduped.length === 0
        ? `${name} active`
        : isLit
          ? `${onCount} of ${deduped.length} holiday light${deduped.length === 1 ? "" : "s"} on`
          : `${name} · Ready at sunset`;

    return html`
      <div
        class="holiday-banner ${isLit ? "lit" : "standby"}"
        style="${isLit
          ? `background:${safeTheme}; border-color:${safeTheme}; color:#ffffff;`
          : `background:color-mix(in srgb, ${safeTheme} 11%, transparent); border-color:${safeTheme};`}"
        @click=${() => this._openModal("holiday")}
        title="Tap to manage Holiday & Exterior Lighting"
      >
        <div class="holiday-banner-left">
          <div
            class="holiday-icon-badge"
            style="${isLit
              ? "background:rgba(255,255,255,0.20); color:#ffffff;"
              : `background:${safeTheme}; color:#ffffff;`}"
          >
            <ha-icon icon="${icon || "mdi:calendar-star"}" style="--mdc-icon-size:17px;"></ha-icon>
          </div>
          <div class="holiday-text-wrap">
            <div class="holiday-phrase">${phrase || name}</div>
            <div class="holiday-sub">${subLabel}</div>
          </div>
        </div>
        ${deduped.length > 0
          ? html`
              <button
                type="button"
                class="holiday-action-btn"
                style="${isLit
                  ? "background:rgba(255,255,255,0.18); border-color:rgba(255,255,255,0.45); color:#ffffff;"
                  : `border-color:${safeTheme}; color:${safeTheme}; background:transparent;`}"
                @click=${(ev) =>
                  this._toggleHolidayBannerLights(
                    holidayInfo || { active_holiday: { id: name }, participating_lights: deduped },
                    ev
                  )}
              >
                ${isLit ? "Turn Off" : "Turn On"}
              </button>
            `
          : ""}
      </div>
    `;
  }

  _renderMasterDimmer(metrics, allLeaves) {
    if (this.config?.show_master_dimmer !== true) return "";
    const anyOn = metrics.onLights > 0;
    return html`
      <div class="master-dimmer-row">
        <span class="master-label">Master</span>
        <div class="slider-track">
          <div class="slider-fill master" style="width:${metrics.avgPct}%;"></div>
          <input
            type="range"
            min="0"
            max="100"
            .value=${String(metrics.avgPct)}
            ?disabled=${!anyOn}
            class="dimmer-range"
            aria-label="Master brightness of active lights"
            @input=${this._onMasterSliderInput}
            @change=${(ev) => this._onMasterSliderChange(allLeaves, ev)}
          />
        </div>
        <span class="master-pct ${anyOn ? "lit" : ""}">${anyOn ? `${metrics.avgPct}%` : "Off"}</span>
      </div>
    `;
  }

  _renderFloorTiles(floors, leafToRoom) {
    const isOddCount = floors.length % 2 === 1;
    return html`
      <div class="floor-tiles-grid">
        ${floors.map((f, idx) => {
          const fs = this._getFloorStats(f, leafToRoom);
          const isOn = fs.on > 0;
          const isSelected = this._drawerMode === f.id;
          const spanFull = isOddCount && idx === floors.length - 1;
          return html`
            <div
              class="light-zone-card tile ${isOn ? "lit" : ""} ${isSelected ? "selected" : ""} ${spanFull ? "span-2" : ""}"
              @click=${() => this._toggleDrawer(f.id)}
              title="Tap to expand ${f.name} lights"
            >
              <div class="tile-main">
                <div class="tile-identity">
                  <div class="light-zone-icon-wrap compact ${isOn ? "lit" : ""}">
                    <ha-icon icon="${f.icon}" style="--mdc-icon-size:18px;"></ha-icon>
                  </div>
                  <div class="tile-text">
                    <div class="tile-name-row">
                      <span class="tile-name">${f.name}</span>
                      ${fs.hasOverride
                        ? html`<span class="override-dot" title="Manual override active"></span>`
                        : ""}
                      ${fs.hasNotify
                        ? html`<span class="notify-dot" title="Visual notification active"></span>`
                        : ""}
                    </div>
                    <div class="tile-sub ${isOn ? "lit" : ""}">
                      <span>${fs.on}/${fs.total} on</span>
                      ${isSelected
                        ? html`<ha-icon icon="mdi:chevron-down" style="--mdc-icon-size:14px;"></ha-icon>`
                        : ""}
                    </div>
                  </div>
                </div>
                <div class="tile-controls">
                  <span class="tile-pct ${isOn ? "lit" : ""}">${isOn ? `${fs.pct}%` : "Off"}</span>
                  <button
                    type="button"
                    class="floor-power-btn ${isOn ? "lit" : ""}"
                    @click=${(ev) => this._toggleFloor(f, ev)}
                    title="Toggle all ${f.name} lights"
                  >
                    <ha-icon icon="mdi:power" style="--mdc-icon-size:14px;"></ha-icon>
                  </button>
                </div>
              </div>
              <div class="tile-hairline">
                <div class="tile-hairline-fill" style="width:${fs.pct}%;"></div>
              </div>
            </div>
          `;
        })}
      </div>
    `;
  }

  _renderFloorBentoPills(floors, leafToRoom) {
    const n = floors.length;
    const getSpanClass = (idx) => {
      if (n === 1) return "span-6";
      if (n === 2 || n === 4) return "span-3";
      if (n === 3 || n === 6) return "span-2";
      if (n % 3 === 2) return idx < n - 2 ? "span-2" : "span-3";
      if (n % 3 === 1) return idx < n - 4 ? "span-2" : "span-3";
      return "span-2";
    };
    return html`
      <div class="floor-bento-grid">
        ${floors.map((f, idx) => {
          const fs = this._getFloorStats(f, leafToRoom);
          const isOn = fs.on > 0;
          const isSelected = this._drawerMode === f.id;
          const spanCls = getSpanClass(idx);
          const isOddLast = n % 2 === 1 && idx === n - 1;
          return html`
            <button
              type="button"
              class="bento-pill ${spanCls} ${isOddLast ? "bento-odd-last" : ""} ${isOn ? "lit" : ""} ${isSelected ? "selected" : ""}"
              @pointerdown=${(ev) => this._handleRingPointerDown(f, ev)}
              @pointermove=${(ev) => this._handleRingPointerMove(ev)}
              @pointerup=${() => this._handleRingPointerUp()}
              @pointercancel=${() => this._handleRingPointerCancel()}
              @pointerleave=${() => this._handleRingPointerCancel()}
              @click=${(ev) => this._handleRingClick(f, ev)}
              title="Tap: expand ${f.name} • Hold: turn off ${f.name}"
            >
              <div class="bento-icon-wrap ${isOn ? "lit" : ""}">
                <ha-icon icon="${f.icon}" style="--mdc-icon-size:15px;"></ha-icon>
              </div>
              <div class="bento-text">
                <div class="bento-name-row">
                  <span class="bento-name">${f.name}</span>
                  ${fs.hasOverride
                    ? html`<span class="override-dot" title="Manual override active"></span>`
                    : ""}
                  ${fs.hasNotify
                    ? html`<span class="notify-dot" title="Visual notification active"></span>`
                    : ""}
                </div>
                <div class="bento-sub ${isOn ? "lit" : ""}">
                  ${isOn ? `${fs.on}/${fs.total} · ${fs.pct}%` : "Off"}
                </div>
              </div>
              <div class="bento-hairline ${isOn ? "lit" : ""}">
                <div class="bento-hairline-fill" style="width:${isOn ? fs.pct : 0}%;"></div>
              </div>
            </button>
          `;
        })}
      </div>
    `;
  }

  _renderFloorCapsules(floors, leafToRoom) {
    return html`
      <div class="floor-capsules-grid" style="grid-template-columns:repeat(${Math.min(5, Math.max(1, floors.length))}, minmax(0, 1fr));">
        ${floors.map((f) => {
          const fs = this._getFloorStats(f, leafToRoom);
          const isOn = fs.on > 0;
          const isSelected = this._drawerMode === f.id;
          const litRatio = fs.total > 0 ? Math.round((fs.on / fs.total) * 100) : 0;
          const fillHeight = isOn ? Math.max(14, litRatio) : 0;
          return html`
            <button
              type="button"
              class="capsule-tile ${isOn ? "lit" : ""} ${isSelected ? "selected" : ""}"
              @pointerdown=${(ev) => this._handleRingPointerDown(f, ev)}
              @pointermove=${(ev) => this._handleRingPointerMove(ev)}
              @pointerup=${() => this._handleRingPointerUp()}
              @pointercancel=${() => this._handleRingPointerCancel()}
              @pointerleave=${() => this._handleRingPointerCancel()}
              @click=${(ev) => this._handleRingClick(f, ev)}
              title="Tap: expand ${f.name} • Hold: turn off ${f.name} (${fs.on}/${fs.total}${isOn ? `, ${fs.pct}% avg` : ""})"
            >
              ${isOn
                ? html`<div class="capsule-fill" style="height:${fillHeight}%;"></div>`
                : ""}
              <div class="capsule-icon-wrap ${isOn ? "lit" : ""}">
                <ha-icon icon="${f.icon}" style="--mdc-icon-size:14px;"></ha-icon>
              </div>
              <span class="capsule-name ${isOn || isSelected ? "lit" : ""}">${f.name}</span>
              <span class="capsule-count ${isOn ? "lit" : ""}">
                ${isOn ? `${fs.on}/${fs.total}` : "Off"}
                ${fs.hasOverride ? html`<span class="override-dot" title="Manual override active"></span>` : ""}
                ${fs.hasNotify ? html`<span class="notify-dot" title="Visual notification active"></span>` : ""}
              </span>
            </button>
          `;
        })}
      </div>
    `;
  }

  _renderFloorRings(floors, leafToRoom) {
    const r = 16;
    const c = 2 * Math.PI * r;
    return html`
      <div class="floor-rings-grid" style="grid-template-columns:repeat(${Math.min(5, Math.max(1, floors.length))}, minmax(0, 1fr));">
        ${floors.map((f) => {
          const fs = this._getFloorStats(f, leafToRoom);
          const isOn = fs.on > 0;
          const isSelected = this._drawerMode === f.id;
          const dash = (fs.pct / 100) * c;
          return html`
            <button
              type="button"
              class="ring-tile-btn ${isSelected ? "selected" : ""}"
              @pointerdown=${(ev) => this._handleRingPointerDown(f, ev)}
              @pointermove=${(ev) => this._handleRingPointerMove(ev)}
              @pointerup=${() => this._handleRingPointerUp()}
              @pointercancel=${() => this._handleRingPointerCancel()}
              @pointerleave=${() => this._handleRingPointerCancel()}
              @click=${(ev) => this._handleRingClick(f, ev)}
              title="Tap: expand ${f.name} • Hold: turn off ${f.name}"
            >
              <div class="ring-wrap">
                <svg class="ring-svg" viewBox="0 0 40 40">
                  <circle
                    cx="20"
                    cy="20"
                    r="${r}"
                    fill="none"
                    stroke="${isOn ? "rgba(148,163,184,0.22)" : "rgba(148,163,184,0.14)"}"
                    stroke-width="3.2"
                  ></circle>
                  <circle
                    cx="20"
                    cy="20"
                    r="${r}"
                    fill="none"
                    stroke="#f59e0b"
                    stroke-width="3.2"
                    stroke-linecap="round"
                    stroke-opacity="${fs.pct > 0 ? 1 : 0}"
                    stroke-dasharray="${dash} ${c}"
                  ></circle>
                </svg>
                <span class="ring-val ${isOn ? "lit" : ""}">${isOn ? `${fs.pct}%` : "Off"}</span>
              </div>
              <span class="ring-name ${isOn || isSelected ? "lit" : ""}">${f.name}</span>
              <span class="ring-count ${isOn ? "lit" : ""}">
                ${fs.on}/${fs.total}
                ${fs.hasOverride ? html`<span class="override-dot"></span>` : ""}
                ${fs.hasNotify ? html`<span class="notify-dot" title="Visual notification active"></span>` : ""}
              </span>
            </button>
          `;
        })}
      </div>
    `;
  }

  _renderFloorRows(floors, leafToRoom) {
    return html`
      <div class="floor-rows-stack">
        ${floors.map((f) => {
          const fs = this._getFloorStats(f, leafToRoom);
          const isOn = fs.on > 0;
          const isSelected = this._drawerMode === f.id;
          const alertLayout = this._resolveAlertLayout();
          const rowChips = [];
          if (fs.hasOverride) {
            rowChips.push({ severity: 2, cls: "warning", label: "Override", shortLabel: "Ovrd" });
          }
          if (fs.hasNotify) {
            rowChips.push({ severity: 1, cls: "info", label: "Notify", shortLabel: "Notify" });
          }
          const topRowChip = rowChips[0] || null;
          const rowBadgeCls = topRowChip ? (topRowChip.cls === "warning" ? "warning" : "info") : "neutral";
          const rowBadgeTitle = rowChips.map((ch) => ch.label).join(" • ");
          const rowBadgeText = rowChips.length > 1 ? String(rowChips.length) : "!";

          return html`
            <div
              class="light-zone-card row ${isOn ? "lit" : ""} ${isSelected ? "selected" : ""}"
              @click=${() => this._toggleDrawer(f.id)}
              title="Tap to expand ${f.name} lights"
            >
              <div class="row-main-line">
                <div class="row-left">
                  <div class="light-zone-icon-wrap ${isOn ? "lit" : ""}">
                    <ha-icon icon="${f.icon}" style="--mdc-icon-size:20px;"></ha-icon>
                    ${topRowChip && alertLayout === "badge"
                      ? html`<span class="icon-corner-badge ${rowBadgeCls}" title="${rowBadgeTitle}">${rowBadgeText}</span>`
                      : topRowChip && alertLayout === "compact"
                      ? html`<span class="icon-corner-badge narrow-fallback ${rowBadgeCls}" title="${rowBadgeTitle}">${rowBadgeText}</span>`
                      : ""}
                  </div>
                  <div class="row-text">
                    <div class="row-title-line">
                      <span class="row-title">${f.name}</span>
                      ${alertLayout === "compact" && topRowChip
                        ? html`
                            <span class="zone-inline-chip ${topRowChip.cls} compact-inline" title="${topRowChip.label}">
                              ${topRowChip.shortLabel}
                            </span>
                            ${rowChips.length > 1
                              ? html`<span class="zone-inline-chip neutral compact-inline" title="${rowBadgeTitle}">+${rowChips.length - 1}</span>`
                              : ""}
                          `
                        : ""}
                    </div>
                    <div class="row-sub">
                      <span>${fs.on}/${fs.total} lights on</span>
                      <ha-icon
                        icon="${isSelected ? "mdi:chevron-up" : "mdi:chevron-down"}"
                        style="--mdc-icon-size:15px;"
                      ></ha-icon>
                    </div>
                  </div>
                </div>
                <div class="row-right">
                  <span class="row-pct ${isOn ? "lit" : ""}">${isOn ? `${fs.pct}%` : "Off"}</span>
                  <button
                    type="button"
                    class="floor-power-btn ${isOn ? "lit" : ""}"
                    @click=${(ev) => this._toggleFloor(f, ev)}
                    title="Toggle ${f.name}"
                  >
                    <ha-icon icon="mdi:power" style="--mdc-icon-size:15px;"></ha-icon>
                  </button>
                </div>
              </div>
              ${alertLayout === "strip" && rowChips.length > 0
                ? html`
                    <div class="unit-alert-strip" @click=${(ev) => ev.stopPropagation()}>
                      ${rowChips.map((ch) => html`<span class="zone-inline-chip ${ch.cls}">${ch.label}</span>`)}
                    </div>
                  `
                : ""}
            </div>
          `;
        })}
      </div>
    `;
  }

  _renderWledLiveTray(entityId, caps, currentEffect, hasActiveEffect, offEffectVal) {
    const scopeKey = `live_${entityId}`;
    const effQuery = this._wledEffectSearch?.[scopeKey] || "";
    const palQuery = this._wledPaletteSearch?.[scopeKey] || "";
    const themes = this._getWledHolidayThemes();
    const showAllThemes = Boolean(this._showAllWledThemes?.[scopeKey]);
    const activeHolidayId = this._wsData?.holiday_exterior?.active_holiday?.id || "";

    // Surface current holiday + everyday + one per major holiday by default, or all on expand
    const quickThemes = showAllThemes
      ? themes
      : (() => {
          const picked = [];
          const seenIds = new Set();
          const pushTheme = (t) => {
            if (t && !seenIds.has(t.id)) {
              seenIds.add(t.id);
              picked.push(t);
            }
          };
          if (activeHolidayId) {
            themes
              .filter((t) => Array.isArray(t.holiday_ids) && t.holiday_ids.includes(activeHolidayId))
              .forEach(pushTheme);
          }
          const holidayPriority = [
            "christmas",
            "halloween",
            "thanksgiving",
            "new_years_eve",
            "july_4th",
            "memorial_day",
            "valentines_day",
            "st_patricks_day",
            "everyday",
          ];
          holidayPriority.forEach((hid) => {
            const first = themes.find((t) => Array.isArray(t.holiday_ids) && t.holiday_ids.includes(hid));
            if (first) pushTheme(first);
          });
          return picked;
        })();

    const allEffects = caps.effects || this._getLightEffects(entityId);
    const filteredEffects = this._filterWledOptions(allEffects, CURATED_WLED_EFFECTS, effQuery, 16);
    const allPalettes = caps.palettes || [];
    const activePalette = this._getWledActivePalette(caps);
    const filteredPalettes = this._filterWledOptions(allPalettes, CURATED_WLED_PALETTES, palQuery, 14);
    const presets = (caps.presets || []).filter((p) => p && String(p).trim().toLowerCase() !== "preset at boot");

    const hasSpeed = Boolean(caps.speed_number || caps.speed_numbers?.length);
    const hasIntensity = Boolean(caps.intensity_number || caps.intensity_numbers?.length);
    const speedVal = hasSpeed ? this._getWledNumericVal(caps, "speed", 128) : 128;
    const intensityVal = hasIntensity ? this._getWledNumericVal(caps, "intensity", 128) : 128;

    const syncSendOn = (caps.sync_send_switches || []).some(
      (sid) => this.hass?.states?.[sid]?.state === "on"
    );
    const syncRecvOn = (caps.sync_receive_switches || []).some(
      (sid) => this.hass?.states?.[sid]?.state === "on"
    );
    const isSynced = syncSendOn || syncRecvOn;

    const currKelvin = Number(this.hass?.states?.[entityId]?.attributes?.color_temp_kelvin || 2700);
    const currRgb = this.hass?.states?.[entityId]?.attributes?.rgb_color || null;
    const currBri = this._getLightPct(entityId) || 100;

    return html`
      <div class="light-scenes-tray wled-studio-tray" @click=${(ev) => ev.stopPropagation()}>
        <div class="wled-status-bar">
          <div class="wled-status-pills">
            <span class="wled-status-pill">
              ${hasActiveEffect ? currentEffect : "Solid"}
            </span>
            ${activePalette && activePalette.toLowerCase() !== "default"
              ? html`<span class="wled-status-pill palette">${activePalette}</span>`
              : ""}
            ${caps.is_group && caps.members?.length > 1
              ? html`<span class="wled-status-pill meta">${caps.members.length} strings</span>`
              : ""}
            ${isSynced
              ? html`<span class="wled-status-pill synced" title="WLED UDP Sync active">UDP Sync</span>`
              : ""}
          </div>
          <div class="wled-white-bar">
            <button
              type="button"
              class="scene-chip ${!hasActiveEffect ? "active" : ""}"
              @click=${(ev) => this._setLightEffect(entityId, offEffectVal, ev)}
              title="Switch to static Solid mode"
            >
              Solid
            </button>
            ${[2200, 2700, 3000, 4000].map(
              (k) => html`
                <button
                  type="button"
                  class="scene-chip"
                  @click=${(ev) => this._setWledWarmWhite(entityId, k, ev)}
                  title="Architectural ${k}K white (Solid)"
                >
                  ${k}K
                </button>
              `
            )}
          </div>
        </div>

        ${this._renderWledLookPreview({
          mode: hasActiveEffect ? "effect" : "color_temp",
          effect: hasActiveEffect ? currentEffect : "Solid",
          palette: activePalette || "Default",
          speed: hasSpeed ? speedVal : null,
          intensity: hasIntensity ? intensityVal : null,
          kelvin: currKelvin,
          rgb: currRgb,
          brightness: currBri,
        })}

        <div class="scenes-tray-group">
          <div class="wled-group-head">
            <span class="scenes-tray-label">Holiday &amp; Architectural Themes</span>
            ${themes.length > quickThemes.length || showAllThemes
              ? html`
                  <button
                    type="button"
                    class="wled-inline-link"
                    @click=${() => {
                      this._showAllWledThemes = {
                        ...this._showAllWledThemes,
                        [scopeKey]: !showAllThemes,
                      };
                    }}
                  >
                    ${showAllThemes ? "Less" : `All (${themes.length})`}
                  </button>
                `
              : ""}
          </div>
          <div class="scenes-chip-row">
            ${quickThemes.map((t) => {
              const isThemeActive =
                (t.light_mode === "effect" &&
                  hasActiveEffect &&
                  String(currentEffect || "").toLowerCase() === String(t.effect || "").toLowerCase() &&
                  (!t.wled_palette ||
                    String(activePalette || "").toLowerCase() === String(t.wled_palette || "").toLowerCase())) ||
                (t.light_mode === "color_temp" && !hasActiveEffect);
              const tColors =
                Array.isArray(t.colors) && t.colors.length > 0
                  ? t.colors
                  : this._getWledPaletteMeta(t.wled_palette).colors;
              const tGrad = this._buildWledGradientCss(tColors);
              const tSub =
                t.light_mode === "color_temp"
                  ? `${t.color_temp_kelvin || 2700}K Solid`
                  : `${t.effect}${t.wled_palette ? ` · ${t.wled_palette}` : ""}`;
              return html`
                <button
                  type="button"
                  class="scene-chip wled-theme-chip rich ${isThemeActive ? "active" : ""}"
                  @click=${(ev) => this._applyWledThemeLive(entityId, t, ev)}
                  title="${t.name} (${tSub}) — ${t.description || ""}"
                >
                  <span class="wled-grad-pill" style="background:${tGrad};"></span>
                  <span class="wled-theme-label">${t.name}</span>
                </button>
              `;
            })}
          </div>
        </div>

        ${presets.length > 0
          ? html`
              <div class="scenes-tray-group">
                <span class="scenes-tray-label">WLED Device Presets</span>
                <div class="scenes-chip-row">
                  ${presets.map(
                    (p) => html`
                      <button
                        type="button"
                        class="scene-chip"
                        @click=${(ev) => this._setWledPreset(entityId, p, ev)}
                      >
                        ${p}
                      </button>
                    `
                  )}
                </div>
              </div>
            `
          : ""}

        ${allEffects.length > 0
          ? html`
              <div class="scenes-tray-group">
                <div class="wled-group-head">
                  <span class="scenes-tray-label">Animations (${allEffects.length})</span>
                  <input
                    type="search"
                    class="wled-search-input"
                    placeholder="Search effects..."
                    .value=${effQuery}
                    @input=${(ev) => {
                      this._wledEffectSearch = {
                        ...this._wledEffectSearch,
                        [scopeKey]: ev.target.value,
                      };
                    }}
                  />
                </div>
                <div class="scenes-chip-row wled-picker-scroll thin-scroll">
                  ${filteredEffects.length > 0
                    ? filteredEffects.map((eff) => {
                        const isEffActive =
                          hasActiveEffect &&
                          String(currentEffect).trim().toLowerCase() === eff.toLowerCase();
                        const em = this._getWledEffectMeta(eff);
                        return html`
                          <button
                            type="button"
                            class="scene-chip wled-fx-chip ${isEffActive ? "active" : ""}"
                            @click=${(ev) => this._setLightEffect(entityId, eff, ev)}
                            title="${eff} (${em.tag}): ${em.desc}"
                          >
                            <span>${eff}</span>
                            <span class="wled-chip-mini-tag">${em.tag}</span>
                          </button>
                        `;
                      })
                    : html`<span class="wled-empty-note">No matching effects</span>`}
                </div>
              </div>
            `
          : ""}

        ${allPalettes.length > 0
          ? html`
              <div class="scenes-tray-group">
                <div class="wled-group-head">
                  <span class="scenes-tray-label">Color Palettes (${allPalettes.length})</span>
                  <input
                    type="search"
                    class="wled-search-input"
                    placeholder="Search palettes..."
                    .value=${palQuery}
                    @input=${(ev) => {
                      this._wledPaletteSearch = {
                        ...this._wledPaletteSearch,
                        [scopeKey]: ev.target.value,
                      };
                    }}
                  />
                </div>
                <div class="scenes-chip-row wled-picker-scroll thin-scroll">
                  ${filteredPalettes.length > 0
                    ? filteredPalettes.map((pal) => {
                        const isPalActive =
                          activePalette && activePalette.toLowerCase() === pal.toLowerCase();
                        const pm = this._getWledPaletteMeta(pal, currRgb);
                        return html`
                          <button
                            type="button"
                            class="scene-chip wled-theme-chip ${isPalActive ? "active" : ""}"
                            @click=${(ev) => this._setWledPalette(entityId, pal, ev)}
                            title="${pal}: ${pm.desc}"
                          >
                            <span class="wled-grad-pill" style="background:${this._buildWledGradientCss(pm.colors)};"></span>
                            <span>${pal}</span>
                          </button>
                        `;
                      })
                    : html`<span class="wled-empty-note">No matching palettes</span>`}
                </div>
              </div>
            `
          : ""}

        ${hasSpeed || hasIntensity
          ? html`
              <div class="wled-sliders-grid">
                ${hasSpeed
                  ? html`
                      <div class="wled-slider-col">
                        <div class="wled-slider-head">
                          <span class="scenes-tray-label">Speed</span>
                          <span class="wled-slider-val">${Math.round((speedVal / 255) * 100)}%</span>
                        </div>
                        <div class="slider-track small">
                          <div class="slider-fill" style="width:${Math.round((speedVal / 255) * 100)}%;"></div>
                          <input
                            type="range"
                            min="0"
                            max="255"
                            step="1"
                            .value=${String(speedVal)}
                            class="dimmer-range"
                            aria-label="WLED effect speed"
                            @input=${(ev) => this._onWledNumberSlider(entityId, "speed", ev.target.value, false)}
                            @change=${(ev) => this._onWledNumberSlider(entityId, "speed", ev.target.value, true)}
                          />
                        </div>
                      </div>
                    `
                  : ""}
                ${hasIntensity
                  ? html`
                      <div class="wled-slider-col">
                        <div class="wled-slider-head">
                          <span class="scenes-tray-label">Intensity</span>
                          <span class="wled-slider-val">${Math.round((intensityVal / 255) * 100)}%</span>
                        </div>
                        <div class="slider-track small">
                          <div class="slider-fill" style="width:${Math.round((intensityVal / 255) * 100)}%;"></div>
                          <input
                            type="range"
                            min="0"
                            max="255"
                            step="1"
                            .value=${String(intensityVal)}
                            class="dimmer-range"
                            aria-label="WLED effect intensity"
                            @input=${(ev) => this._onWledNumberSlider(entityId, "intensity", ev.target.value, false)}
                            @change=${(ev) => this._onWledNumberSlider(entityId, "intensity", ev.target.value, true)}
                          />
                        </div>
                      </div>
                    `
                  : ""}
              </div>
            `
          : ""}
      </div>
    `;
  }

  _renderLightRow(entityId, leafToRoom, leafGroupName, showFloorContext = false, floorNameByLeaf = {}) {
    const isOn = this._isLightOn(entityId);
    const pct = this._getLightPct(entityId);
    const dimmable = this._isLightDimmable(entityId);
    const name = this._getLightName(entityId);
    const room = leafToRoom[entityId];
    const isNotifClaimed = room?.notification_showing && room?.notification_light_entity === entityId;
    const isNotifPendingOnBulb =
      !isNotifClaimed &&
      Boolean(room?.notification_pending) &&
      room?.notification_light_entity === entityId;
    const wledCaps = this._getWledCapabilities(entityId);
    const isWled = Boolean(
      wledCaps &&
        (wledCaps.is_wled ||
          wledCaps.palette_select ||
          (Array.isArray(wledCaps.effects) && wledCaps.effects.length > 20))
    );
    const effects = this._getLightEffects(entityId);
    const scenes = isWled ? [] : this._getScenesForRoomOrLight(entityId, room, leafGroupName[entityId]);
    const hasScenesOrEffects = isWled || effects.length > 0 || scenes.length > 0;
    const currentEffect = this.hass?.states?.[entityId]?.attributes?.effect;
    const hasActiveEffect = Boolean(
      currentEffect && !["off", "none", "solid"].includes(String(currentEffect).trim().toLowerCase())
    );
    const activeWledPalette = isWled ? this._getWledActivePalette(wledCaps) : "";
    const isScenesOpen = hasScenesOrEffects && this._expandedScenesEntity === entityId;
    const offEffectVal = this._getLightEffectOffValue(entityId);

    const contextParts = [];
    if (showFloorContext && floorNameByLeaf[entityId]) {
      contextParts.push(floorNameByLeaf[entityId]);
    }
    if (room) {
      contextParts.push(room.name);
    } else if (leafGroupName[entityId]) {
      contextParts.push(leafGroupName[entityId]);
    } else if (isWled && wledCaps?.is_group && wledCaps.members?.length > 1) {
      contextParts.push(`${wledCaps.members.length} WLED strings`);
    }
    const subText = contextParts.join(" · ");

    const chipLabel = isWled
      ? hasActiveEffect
        ? activeWledPalette && activeWledPalette.toLowerCase() !== "default"
          ? `${currentEffect} · ${activeWledPalette}`
          : currentEffect
        : `✨ WLED${isScenesOpen ? " ▴" : ""}`
      : hasActiveEffect
      ? this._formatEffectLabel(currentEffect, true)
      : `✨ Scenes${isScenesOpen ? " ▴" : ""}`;

    return html`
      <div class="light-item-row ${isOn ? "lit" : ""}">
        <div class="light-item-main">
          <div class="light-item-left">
            <button
              type="button"
              class="bulb-toggle-btn ${isOn ? "lit" : ""}"
              @click=${(ev) => this._toggleLight(entityId, ev)}
              title="Toggle ${name}"
            >
              <ha-icon icon="${isWled ? (isOn ? "mdi:led-strip-variant" : "mdi:led-strip") : (isOn ? "mdi:lightbulb" : "mdi:lightbulb-outline")}" style="--mdc-icon-size:15px;"></ha-icon>
            </button>
            <div class="light-item-text">
              <div class="light-item-name-row">
                <button
                  type="button"
                  class="light-name-btn ${isOn ? "lit" : ""}"
                  @click=${(ev) => this._showMoreInfo(entityId, ev)}
                  title="Open details & color controls for ${entityId}"
                >
                  ${name}
                </button>
                ${isNotifClaimed || isNotifPendingOnBulb
                  ? html`
                      <button
                        type="button"
                        class="zone-inline-chip info clickable"
                        @click=${(ev) => this._clearNotification(room.room_id, ev)}
                        title="Clear visual notification for ${room.name}"
                      >
                        ${isNotifClaimed ? "Notify ✕" : "Notify Pending ✕"}
                      </button>
                    `
                  : ""}
                ${room?.override_active
                  ? html`
                      <button
                        type="button"
                        class="zone-inline-chip warning clickable"
                        @click=${(ev) => this._clearOverride(room.room_id, ev)}
                        title="Clear manual override for ${room.name}"
                      >
                        Override ${this._formatCountdown(this._getOverrideRemainingSec(room))} ✕
                      </button>
                    `
                  : ""}
                ${hasScenesOrEffects
                  ? html`
                      <button
                        type="button"
                        class="zone-inline-chip clickable ${hasActiveEffect ? "warning" : (isScenesOpen ? "info" : "neutral")}"
                        @click=${(ev) => {
                          ev.stopPropagation();
                          this._fireHaptic("light");
                          this._expandedScenesEntity = isScenesOpen ? null : entityId;
                        }}
                        title=${isWled ? "Open WLED themes, animations, palettes, speed & intensity" : "Select Hue room scenes or bulb effects"}
                      >
                        ${chipLabel}
                      </button>
                    `
                  : ""}
              </div>
              ${subText ? html`<div class="light-item-sub">${subText}</div>` : ""}
            </div>
          </div>

          <div class="light-item-right">
            ${dimmable
              ? html`
                  <div class="slider-track small">
                    <div class="slider-fill" style="width:${pct}%;"></div>
                    <input
                      type="range"
                      min="0"
                      max="100"
                      .value=${String(pct)}
                      class="dimmer-range"
                      aria-label="${name} brightness"
                      @input=${(ev) => this._onLightSliderInput(entityId, ev)}
                      @change=${(ev) => this._onLightSliderChange(entityId, ev)}
                    />
                  </div>
                  <span class="light-pct-label ${isOn ? "lit" : ""}">${isOn ? `${pct}%` : "Off"}</span>
                `
              : html`
                  <button
                    type="button"
                    class="onoff-chip ${isOn ? "lit" : ""}"
                    @click=${(ev) => this._toggleLight(entityId, ev)}
                  >
                    ${isOn ? "On" : "Off"}
                  </button>
                `}
          </div>
        </div>

        ${isScenesOpen
          ? isWled
            ? this._renderWledLiveTray(entityId, wledCaps, currentEffect, hasActiveEffect, offEffectVal)
            : html`
                <div class="light-scenes-tray" @click=${(ev) => ev.stopPropagation()}>
                  ${scenes.length > 0
                    ? html`
                        <div class="scenes-tray-group">
                          <span class="scenes-tray-label">Room Scenes</span>
                          <div class="scenes-chip-row">
                            ${scenes.map(
                              (sc) => html`
                                <button
                                  type="button"
                                  class="scene-chip"
                                  @click=${(ev) => this._activateScene(sc.entityId, ev)}
                                  title="Activate ${sc.fullName}"
                                >
                                  ${sc.name}
                                </button>
                              `
                            )}
                          </div>
                        </div>
                      `
                    : ""}
                  ${effects.length > 0
                    ? html`
                        <div class="scenes-tray-group">
                          <span class="scenes-tray-label">Effects</span>
                          <div class="scenes-chip-row">
                            <button
                              type="button"
                              class="scene-chip ${!hasActiveEffect ? "active" : ""}"
                              @click=${(ev) => this._setLightEffect(entityId, offEffectVal, ev)}
                            >
                              Off
                            </button>
                            ${effects.map((eff) => {
                              const isEffActive =
                                hasActiveEffect &&
                                String(currentEffect).trim().toLowerCase() === eff.toLowerCase();
                              return html`
                                <button
                                  type="button"
                                  class="scene-chip ${isEffActive ? "active" : ""}"
                                  @click=${(ev) => this._setLightEffect(entityId, eff, ev)}
                                >
                                  ${this._formatEffectLabel(eff, true)}
                                </button>
                              `;
                            })}
                          </div>
                        </div>
                      `
                    : ""}
                </div>
              `
          : ""}
      </div>
    `;
  }

  _renderInlineDrawer(floors, allLeaves, leafToRoom, leafGroupName) {
    if (this.config?.detail_mode === "popup" || !this._drawerMode) return "";
    const isActiveMode = this._drawerMode === "active";
    const targetFloor = isActiveMode ? null : floors.find((f) => f.id === this._drawerMode);
    if (!isActiveMode && !targetFloor) return "";

    const floorNameByLeaf = {};
    floors.forEach((f) => {
      f.leaves.forEach((lid) => {
        if (!floorNameByLeaf[lid]) floorNameByLeaf[lid] = f.name;
      });
    });

    let list = isActiveMode
      ? allLeaves.filter((id) => this._isLightOn(id))
      : targetFloor.leaves.filter((id) => !this._drawerOnOnly || this._isLightOn(id));

    list = [...list].sort((a, b) => Number(this._isLightOn(b)) - Number(this._isLightOn(a)));

    const floorStats = targetFloor ? this._getFloorStats(targetFloor, leafToRoom) : null;
    const title = isActiveMode
      ? `Active Lights • ${list.length} on`
      : `${targetFloor.name} • ${floorStats.on}/${floorStats.total} on`;

    return html`
      <div class="light-drawer">
        <div class="drawer-header">
          <div class="drawer-title-group">
            <span class="drawer-title">${title}</span>
            ${!isActiveMode
              ? html`
                  <button
                    type="button"
                    class="drawer-filter-btn ${this._drawerOnOnly ? "active" : ""}"
                    @click=${() => {
                      this._fireHaptic("light");
                      this._drawerOnOnly = !this._drawerOnOnly;
                    }}
                  >
                    ${this._drawerOnOnly ? "On Only" : "All"}
                  </button>
                `
              : ""}
          </div>
          <div class="drawer-actions">
            ${!isActiveMode && floorStats.on > 0
              ? html`
                  <button
                    type="button"
                    class="floor-off-pill-btn"
                    @click=${() => this._turnOffFloor(targetFloor)}
                  >
                    Floor Off
                  </button>
                `
              : ""}
            <button
              type="button"
              class="drawer-manage-btn"
              @click=${() =>
                this._openModal("lights", isActiveMode ? "active" : targetFloor.id)}
              title="Open full room & Smart Light Engine controls"
            >
              <span>Manage</span>
              <ha-icon icon="mdi:open-in-new" style="--mdc-icon-size:13px;"></ha-icon>
            </button>
            <button
              type="button"
              class="drawer-close-btn"
              @click=${() => {
                this._fireHaptic("light");
                this._drawerMode = null;
                this._syncCountdownTimer();
              }}
              title="Collapse drawer"
            >
              <ha-icon icon="mdi:close" style="--mdc-icon-size:16px;"></ha-icon>
            </button>
          </div>
        </div>

        <div class="drawer-list thin-scroll">
          ${list.length > 0
            ? list.map((lid) =>
                this._renderLightRow(lid, leafToRoom, leafGroupName, isActiveMode, floorNameByLeaf)
              )
            : html`<div class="drawer-empty">No lights currently on in this view.</div>`}
        </div>
      </div>
    `;
  }

  _renderFooterStrip() {
    if (this.config?.show_engine_footer === false) return "";
    const duskOn = this.hass?.states?.["switch.exterior_dusk_to_dawn_lighting"]?.state === "on";
    const holidayOn = this.hass?.states?.["switch.holiday_lighting"]?.state === "on";
    const awayOn = this.hass?.states?.["switch.simulate_presence_away_mode"]?.state === "on";
    const holidaySensor = this.hass?.states?.["sensor.active_holiday"];
    const activeHolidayObj = this._wsData?.holiday_exterior?.active_holiday;
    const sensorHolidayName =
      holidaySensor?.state &&
      holidaySensor.state !== "unknown" &&
      holidaySensor.state !== "unavailable"
        ? holidaySensor.state
        : null;
    const activeHolidayName = activeHolidayObj?.name || sensorHolidayName || "Holiday";
    const activeHolidayIcon =
      activeHolidayObj?.icon ||
      (sensorHolidayName ? holidaySensor?.attributes?.current_icon : null) ||
      null;

    return html`
      <div class="engine-footer-strip">
        <div class="footer-chips">
          ${this.hass?.states?.["switch.exterior_dusk_to_dawn_lighting"]
            ? html`
                <button
                  type="button"
                  class="footer-chip ${duskOn ? "sky" : ""}"
                  @click=${() =>
                    this._toggleSubsystemEntity("switch.exterior_dusk_to_dawn_lighting")}
                >
                  Dusk-Dawn
                </button>
              `
            : ""}
          ${this.hass?.states?.["switch.holiday_lighting"] || holidaySensor
            ? html`
                <button
                  type="button"
                  class="footer-chip ${holidayOn ? "amber" : ""}"
                  @click=${() => this._openModal("holiday")}
                  title="Open Holiday & Exterior Lighting"
                >
                  ${activeHolidayIcon
                    ? html`<ha-icon icon="${activeHolidayIcon}" style="--mdc-icon-size:13px;"></ha-icon>`
                    : ""}
                  <span>${activeHolidayName}</span>
                </button>
              `
            : ""}
          ${this.hass?.states?.["switch.simulate_presence_away_mode"]
            ? html`
                <button
                  type="button"
                  class="footer-chip ${awayOn ? "amber-strong" : ""}"
                  @click=${() => this._toggleSubsystemEntity("switch.simulate_presence_away_mode")}
                >
                  Away Sim${awayOn ? " · Active" : ""}
                </button>
              `
            : ""}
        </div>
        <button
          type="button"
          class="footer-command-link"
          @click=${() => this._openModal("engine")}
          title="Open Lighting Command Center"
          aria-label="Open Lighting Command Center"
        >
          Engine ›
        </button>
      </div>
    `;
  }

  // ==========================================
  // MODAL COMMAND CENTER (4 TABS)
  // ==========================================

  _renderYieldCurveSvg(room) {
    const curves = room.room_curves || {};
    const points = Object.entries(curves)
      .map(([pct, lux]) => [parseFloat(pct), parseFloat(lux)])
      .filter(([pct, lux]) => !isNaN(pct) && !isNaN(lux) && pct >= 0 && pct <= 100 && lux >= 0)
      .sort((a, b) => a[0] - b[0]);

    const hasLearned = points.length >= 2;
    const rawRatio = Number(room.lux_yield);
    const defaultRatio = !isNaN(rawRatio) && rawRatio > 0 ? rawRatio : 0.2;

    // Mirror engine.get_expected_lux linear interpolation/extrapolation across 0–100%
    const expectedLuxAt = (pct) => {
      if (!hasLearned) return Math.max(0, pct * defaultRatio);
      if (pct <= points[0][0]) {
        return points[0][0] === 0
          ? points[0][1]
          : Math.max(0, (points[0][1] / points[0][0]) * pct);
      }
      if (pct >= points[points.length - 1][0]) {
        const [pLast, lLast] = points[points.length - 1];
        const [pPrev, lPrev] = points[points.length - 2];
        const slope =
          pLast > pPrev ? Math.max(0.1, (lLast - lPrev) / (pLast - pPrev)) : defaultRatio;
        return Math.max(0, lLast + slope * (pct - pLast));
      }
      for (let i = 0; i < points.length - 1; i++) {
        const [p1, l1] = points[i];
        const [p2, l2] = points[i + 1];
        if (p1 <= pct && pct <= p2) {
          if (p2 === p1) return l1;
          return l1 + ((pct - p1) / (p2 - p1)) * (l2 - l1);
        }
      }
      return points[points.length - 1][1];
    };

    const fullCurvePts = [];
    if (hasLearned) {
      if (points[0][0] > 0) fullCurvePts.push([0, expectedLuxAt(0)]);
      for (const pt of points) fullCurvePts.push(pt);
      if (points[points.length - 1][0] < 100) fullCurvePts.push([100, expectedLuxAt(100)]);
    } else {
      for (const pct of [0, 25, 50, 75, 100]) {
        fullCurvePts.push([pct, expectedLuxAt(pct)]);
      }
    }

    const peakLux = Math.max(1, ...fullCurvePts.map(([, l]) => l));
    const rawStep = (peakLux * 1.15) / 4;
    const niceSteps = [0.5, 1, 1.5, 2, 2.5, 5, 10, 15, 20, 25, 50, 75, 100, 150, 200, 250, 500];
    const yStep = niceSteps.find((val) => val >= rawStep) ?? Math.ceil(rawStep / 100) * 100;
    const yMax = yStep * 4;
    const yTicks = [0, yStep, yStep * 2, yStep * 3, yMax];

    const fmtLux = (v) => {
      const rounded = Math.round(v * 10) / 10;
      return Number.isInteger(rounded) ? String(rounded) : rounded.toFixed(1).replace(/\.0$/, "");
    };

    const padLeft = 44;
    const padRight = 16;
    const padTop = 18;
    const padBottom = 34;
    const svgW = 380;
    const svgH = 154;
    const plotW = svgW - padLeft - padRight; // 320
    const plotH = svgH - padTop - padBottom; // 102
    const y0 = padTop + plotH; // 120

    const toX = (pct) => padLeft + (Math.max(0, Math.min(100, pct)) / 100) * plotW;
    const toY = (lux) => padTop + plotH - (Math.max(0, Math.min(yMax, lux)) / yMax) * plotH;

    const fullCoords = fullCurvePts.map(([pct, lux]) => ({
      pct: Math.round(pct),
      lux: Math.round(lux * 10) / 10,
      x: toX(pct),
      y: toY(lux),
    }));
    const fullPolylinePts = fullCoords.map((p) => `${p.x.toFixed(1)},${p.y.toFixed(1)}`).join(" ");
    const areaPath =
      `M ${fullCoords[0].x.toFixed(1)} ${y0} ` +
      fullCoords.map((p) => `L ${p.x.toFixed(1)} ${p.y.toFixed(1)}`).join(" ") +
      ` L ${fullCoords[fullCoords.length - 1].x.toFixed(1)} ${y0} Z`;

    const dotSource = hasLearned ? points : fullCurvePts.filter(([pct]) => pct > 0);
    const measuredCoords = dotSource.map(([pct, lux]) => ({
      pct: Math.round(pct),
      lux: Math.round(lux * 10) / 10,
      x: toX(pct),
      y: toY(lux),
    }));
    const measuredPolylinePts = measuredCoords.map((p) => `${p.x.toFixed(1)},${p.y.toFixed(1)}`).join(" ");

    // Select non-overlapping callouts (>= 34px apart horizontally), always prioritizing endpoints
    const selectedIndices = new Set();
    const selectedXs = [];
    if (measuredCoords.length > 0) {
      const lastIdx = measuredCoords.length - 1;
      selectedIndices.add(lastIdx);
      selectedXs.push(measuredCoords[lastIdx].x);
      if (lastIdx > 0 && Math.abs(measuredCoords[0].x - measuredCoords[lastIdx].x) >= 34) {
        selectedIndices.add(0);
        selectedXs.push(measuredCoords[0].x);
      }
      for (let i = 1; i < lastIdx; i++) {
        const cx = measuredCoords[i].x;
        if (selectedXs.every((sx) => Math.abs(cx - sx) >= 34)) {
          selectedIndices.add(i);
          selectedXs.push(cx);
        }
      }
    }

    const gradId = `yieldGrad-${String(room.room_id || "room").replace(/[^a-zA-Z0-9_-]/g, "_")}`;

    return html`
      <div class="yield-chart-box">
        <div class="yield-chart-header">
          <div class="yield-chart-title">
            <span>Calibration Curve</span>
            <span class="zone-inline-chip neutral">
              ${hasLearned ? `${points.length} pts` : "Estimated"}
            </span>
          </div>
          <div class="yield-chart-legend">
            ${hasLearned
              ? html`
                  <span class="yield-legend-item">
                    <span class="yield-legend-dot"></span>Measured
                  </span>
                `
              : ""}
            <span class="yield-legend-item">
              <span class="yield-legend-dash"></span>Interpolated
            </span>
          </div>
        </div>

        <svg viewBox="0 0 ${svgW} ${svgH}" class="yield-svg" role="img" aria-label="Calibration curve: dimmer brightness percentage versus measured lux">
          <defs>
            <linearGradient id="${gradId}" x1="0" y1="0" x2="0" y2="1">
              <stop offset="0%" stop-color="#f59e0b" stop-opacity="0.28" />
              <stop offset="100%" stop-color="#f59e0b" stop-opacity="0.02" />
            </linearGradient>
          </defs>

          ${yTicks.map((val) => {
            const y = toY(val);
            const isZero = val === 0;
            return svg`
              <line
                x1="${padLeft}"
                y1="${y.toFixed(1)}"
                x2="${padLeft + plotW}"
                y2="${y.toFixed(1)}"
                stroke="${isZero ? "rgba(148,163,184,0.32)" : "rgba(148,163,184,0.16)"}"
                stroke-dasharray="${isZero ? "none" : "3 3"}"
                stroke-width="1"
              ></line>
              <text
                x="${padLeft - 6}"
                y="${(y + 3.5).toFixed(1)}"
                text-anchor="end"
                fill="var(--secondary-text-color)"
                font-size="9.5"
              >${fmtLux(val)} lx</text>
            `;
          })}

          ${[0, 25, 50, 75, 100].map((pct) => {
            const x = toX(pct);
            const isOrigin = pct === 0;
            return svg`
              <line
                x1="${x.toFixed(1)}"
                y1="${padTop}"
                x2="${x.toFixed(1)}"
                y2="${y0}"
                stroke="${isOrigin ? "rgba(148,163,184,0.28)" : "rgba(148,163,184,0.13)"}"
                stroke-dasharray="${isOrigin ? "none" : "3 3"}"
                stroke-width="1"
              ></line>
              <text
                x="${x.toFixed(1)}"
                y="${y0 + 14}"
                text-anchor="middle"
                fill="var(--secondary-text-color)"
                font-size="9.5"
              >${pct}%</text>
            `;
          })}

          <text
            x="${padLeft + plotW / 2}"
            y="${y0 + 29}"
            text-anchor="middle"
            fill="var(--secondary-text-color)"
            font-size="9.5"
            font-weight="600"
          >Dimmer Brightness (%) → Measured Illuminance (lx)</text>

          <path d="${areaPath}" fill="url(#${gradId})"></path>

          <polyline
            fill="none"
            stroke="rgba(245, 158, 11, 0.55)"
            stroke-width="1.8"
            stroke-dasharray="4 3"
            stroke-linecap="round"
            stroke-linejoin="round"
            points="${fullPolylinePts}"
          ></polyline>

          ${hasLearned
            ? svg`
                <polyline
                  fill="none"
                  stroke="#f59e0b"
                  stroke-width="2.6"
                  stroke-linecap="round"
                  stroke-linejoin="round"
                  points="${measuredPolylinePts}"
                ></polyline>
              `
            : ""}

          ${measuredCoords.map((p, idx) => {
            const showCallout = selectedIndices.has(idx);
            const labelX = Math.max(padLeft + 14, Math.min(padLeft + plotW - 14, p.x));
            return svg`
              <circle
                cx="${p.x.toFixed(1)}"
                cy="${p.y.toFixed(1)}"
                r="${hasLearned ? "3.4" : "2.8"}"
                fill="${hasLearned ? "var(--m3-amber, #f59e0b)" : "var(--ha-card-background, var(--m3-surface-low))"}"
                stroke="${hasLearned ? "var(--ha-card-background, var(--m3-surface-low))" : "var(--m3-amber, #f59e0b)"}"
                stroke-width="1.6"
              ></circle>
              ${showCallout
                ? svg`
                    <text
                      x="${labelX.toFixed(1)}"
                      y="${Math.max(12, p.y - 7).toFixed(1)}"
                      text-anchor="middle"
                      fill="var(--primary-text-color)"
                      font-size="9.5"
                      font-weight="700"
                    >${fmtLux(p.lux)} lx</text>
                  `
                : ""}
            `;
          })}
        </svg>

        ${hasLearned
          ? html`
              <div class="yield-points-strip">
                ${points.map(
                  ([pct, lux]) => html`
                    <span class="yield-point-pill">${Math.round(pct)}% → ${fmtLux(lux)} lx</span>
                  `
                )}
              </div>
            `
          : html`
              <div class="yield-fallback-note">
                Estimated from default lux ratio (${room.lux_yield} lx/%) — tap Calibrate Curve to measure
              </div>
            `}
      </div>
    `;
  }

  _renderModalLightsTab(floors, allLeaves, leafToRoom, leafGroupName, metrics) {
    const isActiveOnly = this._modalFloorFilter === "active";
    const targetFloor = isActiveOnly
      ? null
      : floors.find((f) => f.id === this._modalFloorFilter) || floors[0] || null;
    const effectiveFilter = isActiveOnly ? "active" : (targetFloor?.id || "active");

    const sourceLeaves = isActiveOnly
      ? allLeaves.filter((id) => this._isLightOn(id))
      : (targetFloor?.leaves || []);

    const scopeActiveLeaves = sourceLeaves.filter((id) => this._isLightOn(id));
    const scopeAnyOn = scopeActiveLeaves.length > 0;
    const scopeAvgPct =
      this._draggingSliders?.__scope__ !== undefined
        ? this._draggingSliders.__scope__
        : scopeAnyOn
          ? Math.round(
              scopeActiveLeaves.reduce((sum, id) => sum + this._getLightPct(id), 0) /
                scopeActiveLeaves.length
            )
          : 0;
    const scopeLabel = isActiveOnly ? "Master" : (targetFloor?.name || "Floor");

    // Group sourceLeaves into room buckets (engine rooms first, then manual sub-groups)
    const buckets = [];
    const bucketByKey = {};
    for (const lid of sourceLeaves) {
      const room = leafToRoom[lid];
      const key = room ? `engine:${room.room_id}` : `manual:${leafGroupName[lid] || "Other Lights"}`;
      if (!bucketByKey[key]) {
        bucketByKey[key] = {
          key,
          title: room ? room.name : (leafGroupName[lid] || "Other Lights"),
          room: room || null,
          lights: [],
        };
        buckets.push(bucketByKey[key]);
      }
      bucketByKey[key].lights.push(lid);
    }

    return html`
      <div class="modal-filter-pills">
        <button
          type="button"
          class="modal-filter-pill ${effectiveFilter === "active" ? "active" : ""}"
          @click=${() => {
            this._fireHaptic("light");
            this._modalFloorFilter = "active";
          }}
        >
          <ha-ripple></ha-ripple>
          Active (${metrics.onLights})
        </button>
        ${floors.map(
          (f) => html`
            <button
              type="button"
              class="modal-filter-pill ${effectiveFilter === f.id ? "active" : ""}"
              @click=${() => {
                this._fireHaptic("light");
                this._modalFloorFilter = f.id;
              }}
            >
              <ha-ripple></ha-ripple>
              ${f.name}
            </button>
          `
        )}
        <button
          type="button"
          class="modal-filter-pill dimmer-toggle ${this._showModalDimmer ? "active-amber" : ""}"
          @click=${() => {
            this._fireHaptic("light");
            this._showModalDimmer = !this._showModalDimmer;
          }}
          title="Show brightness dimmer scoped to currently selected lights"
        >
          <ha-ripple></ha-ripple>
          <ha-icon icon="mdi:brightness-6" style="--mdc-icon-size:13px;"></ha-icon>
          <span>${scopeLabel} Dimmer</span>
        </button>
      </div>

      ${this._showModalDimmer
        ? html`
            <div class="modal-scope-dimmer-card">
              <div class="modal-scope-dimmer-header">
                <span class="modal-scope-dimmer-title">${scopeLabel} Brightness</span>
                <span class="modal-scope-dimmer-sub">
                  ${scopeAnyOn
                    ? `Adjusts ${scopeActiveLeaves.length} active light${scopeActiveLeaves.length === 1 ? "" : "s"}`
                    : "No active lights in selection"}
                </span>
              </div>
              <div class="master-dimmer-row">
                <div class="slider-track">
                  <div class="slider-fill master" style="width:${scopeAvgPct}%;"></div>
                  <input
                    type="range"
                    min="0"
                    max="100"
                    .value=${String(scopeAvgPct)}
                    ?disabled=${!scopeAnyOn}
                    class="dimmer-range"
                    aria-label="${scopeLabel} brightness of active lights"
                    @input=${this._onScopeSliderInput}
                    @change=${(ev) => this._onScopeSliderChange(sourceLeaves, ev)}
                  />
                </div>
                <span class="master-pct ${scopeAnyOn ? "lit" : ""}">${scopeAnyOn ? `${scopeAvgPct}%` : "Off"}</span>
              </div>
            </div>
          `
        : ""}

      <div class="modal-scroll-area thin-scroll">
        ${buckets.length > 0
          ? buckets.map((b) => {
              const r = b.room;
              const sortedLights = [...b.lights].sort(
                (a, c) => Number(this._isLightOn(c)) - Number(this._isLightOn(a))
              );
              const modeLabel = r
                ? (MODE_LABELS[r.active_mode] || r.active_mode)
                : "Manual";
              const roomScenes = this._getScenesForRoomOrLight(b.lights[0], r, b.title);
              return html`
                <div class="passable-section-card">
                  <div class="room-card-header">
                    <div class="room-card-title-group">
                      <span class="room-card-title">${b.title}</span>
                      ${r
                        ? html`
                            <span class="room-lux-readout">
                              ${r.ambient_lux !== null ? `${r.ambient_lux} / ` : "Target "}${r.blended_target_lux ?? r.seed_target_lux} lx
                            </span>
                          `
                        : html`<span class="room-lux-readout">Manual</span>`}
                    </div>

                    ${r
                      ? html`
                          <div class="room-card-controls">
                            ${r.override_active
                              ? html`
                                  <button
                                    type="button"
                                    class="zone-inline-chip warning clickable"
                                    @click=${(ev) => this._clearOverride(r.room_id, ev)}
                                    title="Tap to clear manual override"
                                  >
                                    Override ${this._formatCountdown(this._getOverrideRemainingSec(r))} ✕
                                  </button>
                                  ${r.notification_showing || r.notification_pending
                                    ? html`
                                        <button
                                          type="button"
                                          class="zone-inline-chip info clickable"
                                          @click=${(ev) => this._clearNotification(r.room_id, ev)}
                                          title="Tap to clear visual notification"
                                        >
                                          ${r.notification_showing ? "Notify ✕" : "Notify Pending ✕"}
                                        </button>
                                      `
                                    : ""}
                                `
                              : r.notification_showing || r.notification_pending
                                ? html`
                                    <button
                                      type="button"
                                      class="zone-inline-chip info clickable"
                                      @click=${(ev) => this._clearNotification(r.room_id, ev)}
                                      title="Tap to clear visual notification"
                                    >
                                      ${r.notification_showing ? "Notify ✕" : "Notify Pending ✕"}
                                    </button>
                                  `
                                : html`<span class="zone-inline-chip neutral">${modeLabel}</span>`}
                            <button
                              type="button"
                              class="room-pill-toggle ${r.is_enabled ? "green" : ""}"
                              @click=${(ev) => this._toggleRoomAuto(r, ev)}
                            >
                              Auto
                            </button>
                            <button
                              type="button"
                              class="room-pill-toggle ${r.circadian_enabled ? "sky" : ""}"
                              @click=${(ev) => this._toggleRoomCircadian(r, ev)}
                            >
                              Circadian
                            </button>
                          </div>
                        `
                      : ""}
                  </div>

                  ${roomScenes.length > 0
                    ? html`
                        <div class="room-scenes-strip">
                          <span class="scenes-strip-icon">✨</span>
                          ${roomScenes.map(
                            (sc) => html`
                              <button
                                type="button"
                                class="scene-chip"
                                @click=${(ev) => this._activateScene(sc.entityId, ev)}
                                title="Activate ${sc.fullName}"
                              >
                                ${sc.name}
                              </button>
                            `
                          )}
                        </div>
                      `
                    : ""}

                  <div class="room-lights-list">
                    ${sortedLights.map((lid) =>
                      this._renderLightRow(lid, leafToRoom, leafGroupName, false)
                    )}
                  </div>
                </div>
              `;
            })
          : html`
              <div class="modal-empty-state">
                All lights are currently off. Switch to a floor pill above to turn lights on.
              </div>
            `}
      </div>
    `;
  }

  _getGridOutageState() {
    const wsOutage = this._wsData?.grid_outage;
    if (wsOutage && typeof wsOutage === "object" && Object.keys(wsOutage).length > 0) {
      const baseCap = Number(wsOutage.base_max_brightness_pct ?? wsOutage.max_brightness_pct ?? 50);
      return {
        enabled: wsOutage.enabled !== false,
        active: Boolean(wsOutage.active),
        phase: wsOutage.phase || (wsOutage.active ? "nighttime_cap" : "inactive"),
        grid_entity: wsOutage.grid_entity || "binary_sensor.power_grid_status",
        grid_state: wsOutage.grid_state || "unknown",
        base_max_brightness_pct: baseCap,
        max_brightness_pct: Number(wsOutage.max_brightness_pct ?? baseCap),
        soc_tiers_enabled: wsOutage.soc_tiers_enabled !== false,
        battery_soc_entity: wsOutage.battery_soc_entity || "sensor.my_home_percentage_charged",
        battery_soc_pct:
          wsOutage.battery_soc_pct !== undefined && wsOutage.battery_soc_pct !== null
            ? Number(wsOutage.battery_soc_pct)
            : null,
        active_soc_tier: wsOutage.active_soc_tier || (wsOutage.active ? "normal" : "inactive"),
        tier1_soc_pct: Number(wsOutage.tier1_soc_pct ?? 50),
        tier1_max_brightness_pct: Number(wsOutage.tier1_max_brightness_pct ?? 25),
        tier2_soc_pct: Number(wsOutage.tier2_soc_pct ?? 20),
        tier2_max_brightness_pct: Number(wsOutage.tier2_max_brightness_pct ?? 15),
        soc_hysteresis_pct: Number(wsOutage.soc_hysteresis_pct ?? 5),
        allow_manual_override: Boolean(wsOutage.allow_manual_override),
        turn_off_outside_lights: wsOutage.turn_off_outside_lights !== false,
        daytime_block_lights: wsOutage.daytime_block_lights !== false,
        daytime_active: Boolean(wsOutage.daytime_active),
        sun_elevation:
          wsOutage.sun_elevation !== undefined && wsOutage.sun_elevation !== null
            ? Number(wsOutage.sun_elevation)
            : null,
        daytime_min_sun_elevation: Number(wsOutage.daytime_min_sun_elevation ?? 5),
        daytime_lux_threshold: Number(wsOutage.daytime_lux_threshold ?? 0),
        daytime_excluded_lights: Array.isArray(wsOutage.daytime_excluded_lights)
          ? wsOutage.daytime_excluded_lights
          : [],
        extra_lights: Array.isArray(wsOutage.extra_lights) ? wsOutage.extra_lights : [],
        outside_lights: Array.isArray(wsOutage.outside_lights) ? wsOutage.outside_lights : [],
        excluded_lights: Array.isArray(wsOutage.excluded_lights) ? wsOutage.excluded_lights : [],
        monitored_indoor_count: Number(wsOutage.monitored_indoor_count ?? 0),
        outside_targets_count: Number(wsOutage.outside_targets_count ?? 0),
        clamped_lights_count: Number(wsOutage.clamped_lights_count ?? 0),
        blocked_lights_count: Number(wsOutage.blocked_lights_count ?? 0),
        outside_suppressed: Boolean(wsOutage.outside_suppressed),
      };
    }
    const summaryAttrs = this.hass?.states?.["sensor.passable_smart_light_engine_summary"]?.attributes || {};
    const activeSt = this.hass?.states?.["binary_sensor.grid_outage_energy_saver_active"];
    const switchSt = this.hass?.states?.["switch.grid_outage_energy_saver"];
    const sunSt = this.hass?.states?.["sun.sun"];
    const attrs = activeSt?.attributes || switchSt?.attributes || {};
    const gridEntity =
      attrs.grid_entity || summaryAttrs.grid_outage_grid_entity || "binary_sensor.power_grid_status";
    const socEntity = attrs.battery_soc_entity || "sensor.my_home_percentage_charged";
    const rawSoc =
      attrs.battery_soc_pct ??
      summaryAttrs.grid_outage_battery_soc_pct ??
      this.hass?.states?.[socEntity]?.state;
    const parsedSoc =
      rawSoc !== undefined && rawSoc !== null && !isNaN(Number(rawSoc)) ? Number(rawSoc) : null;
    const rawElev = attrs.sun_elevation ?? sunSt?.attributes?.elevation;
    const baseCap = Number(
      attrs.base_max_brightness_pct ??
        summaryAttrs.grid_outage_base_max_brightness_pct ??
        attrs.max_brightness_pct ??
        summaryAttrs.grid_outage_max_brightness_pct ??
        50
    );
    return {
      enabled:
        attrs.enabled !== undefined
          ? Boolean(attrs.enabled)
          : switchSt
            ? switchSt.state !== "off"
            : summaryAttrs.grid_outage_enabled !== false,
      active: Boolean(activeSt?.state === "on" || summaryAttrs.grid_outage_active),
      phase:
        attrs.phase ||
        summaryAttrs.grid_outage_phase ||
        (activeSt?.state === "on" ? "nighttime_cap" : "inactive"),
      grid_entity: gridEntity,
      grid_state: attrs.grid_state || this.hass?.states?.[gridEntity]?.state || "unknown",
      base_max_brightness_pct: baseCap,
      max_brightness_pct: Number(
        attrs.max_brightness_pct ?? summaryAttrs.grid_outage_max_brightness_pct ?? baseCap
      ),
      soc_tiers_enabled:
        attrs.soc_tiers_enabled !== undefined
          ? Boolean(attrs.soc_tiers_enabled)
          : summaryAttrs.grid_outage_soc_tiers_enabled !== false,
      battery_soc_entity: socEntity,
      battery_soc_pct: parsedSoc,
      active_soc_tier:
        attrs.active_soc_tier ||
        summaryAttrs.grid_outage_active_soc_tier ||
        (activeSt?.state === "on" ? "normal" : "inactive"),
      tier1_soc_pct: Number(attrs.tier1_soc_pct ?? 50),
      tier1_max_brightness_pct: Number(attrs.tier1_max_brightness_pct ?? 25),
      tier2_soc_pct: Number(attrs.tier2_soc_pct ?? 20),
      tier2_max_brightness_pct: Number(attrs.tier2_max_brightness_pct ?? 15),
      soc_hysteresis_pct: Number(attrs.soc_hysteresis_pct ?? 5),
      allow_manual_override: Boolean(
        attrs.allow_manual_override ?? summaryAttrs.grid_outage_allow_manual_override
      ),
      turn_off_outside_lights:
        attrs.turn_off_outside_lights !== undefined
          ? Boolean(attrs.turn_off_outside_lights)
          : summaryAttrs.grid_outage_turn_off_outside_lights !== false,
      daytime_block_lights:
        attrs.daytime_block_lights !== undefined ? Boolean(attrs.daytime_block_lights) : true,
      daytime_active: Boolean(attrs.daytime_active ?? summaryAttrs.grid_outage_daytime_active),
      sun_elevation: rawElev !== undefined && rawElev !== null ? Number(rawElev) : null,
      daytime_min_sun_elevation: Number(attrs.daytime_min_sun_elevation ?? 5),
      daytime_lux_threshold: Number(attrs.daytime_lux_threshold ?? 0),
      daytime_excluded_lights: Array.isArray(attrs.daytime_excluded_lights)
        ? attrs.daytime_excluded_lights
        : [],
      extra_lights: Array.isArray(attrs.extra_lights) ? attrs.extra_lights : [],
      outside_lights: Array.isArray(attrs.outside_lights) ? attrs.outside_lights : [],
      excluded_lights: Array.isArray(attrs.excluded_lights) ? attrs.excluded_lights : [],
      monitored_indoor_count: Number(attrs.monitored_indoor_count ?? 0),
      outside_targets_count: Number(attrs.outside_targets_count ?? 0),
      clamped_lights_count: Number(attrs.clamped_lights_count ?? 0),
      blocked_lights_count: Number(attrs.blocked_lights_count ?? 0),
      outside_suppressed: Boolean(
        attrs.outside_suppressed ?? summaryAttrs.grid_outage_outside_suppressed
      ),
    };
  }

  _openOutageSettings(ev = null) {
    if (ev) ev.stopPropagation();
    this._fireHaptic("light");
    const outage = this._getGridOutageState();
    this._outageSettingsDraft = {
      outage_enabled: Boolean(outage.enabled),
      outage_grid_entity: outage.grid_entity || "binary_sensor.power_grid_status",
      outage_max_brightness_pct: Number(outage.base_max_brightness_pct ?? outage.max_brightness_pct ?? 50),
      outage_soc_tiers_enabled: outage.soc_tiers_enabled !== false,
      outage_battery_soc_entity: outage.battery_soc_entity || "sensor.my_home_percentage_charged",
      outage_tier1_soc_pct: Number(outage.tier1_soc_pct ?? 50),
      outage_tier1_max_brightness_pct: Number(outage.tier1_max_brightness_pct ?? 25),
      outage_tier2_soc_pct: Number(outage.tier2_soc_pct ?? 20),
      outage_tier2_max_brightness_pct: Number(outage.tier2_max_brightness_pct ?? 15),
      outage_soc_hysteresis_pct: Number(outage.soc_hysteresis_pct ?? 5),
      outage_allow_manual_override: Boolean(outage.allow_manual_override),
      outage_daytime_block_lights: outage.daytime_block_lights !== false,
      outage_daytime_min_sun_elevation: Number(outage.daytime_min_sun_elevation ?? 5),
      outage_daytime_lux_threshold: Number(outage.daytime_lux_threshold ?? 0),
      outage_daytime_excluded_lights: Array.isArray(outage.daytime_excluded_lights)
        ? [...outage.daytime_excluded_lights]
        : [],
      outage_extra_lights: Array.isArray(outage.extra_lights) ? [...outage.extra_lights] : [],
      outage_excluded_lights: Array.isArray(outage.excluded_lights) ? [...outage.excluded_lights] : [],
      outage_turn_off_outside_lights: outage.turn_off_outside_lights !== false,
      outage_outside_lights: Array.isArray(outage.outside_lights) ? [...outage.outside_lights] : [],
    };
    this._editingOutageSettings = true;
    this._outageSettingsError = null;
    this._openEntityPickerKey = null;
    this._holidayPickerSearch = "";
  }

  _closeOutageSettings() {
    this._editingOutageSettings = false;
    this._outageSettingsDraft = null;
    this._outageSettingsError = null;
    this._openEntityPickerKey = null;
    this._holidayPickerSearch = "";
  }

  _setOutageDraftField(key, value) {
    this._outageSettingsDraft = {
      ...(this._outageSettingsDraft || {}),
      [key]: value,
    };
  }

  async _toggleOutageEnabledQuick(ev = null) {
    if (ev) ev.stopPropagation();
    if (!this.hass) return;
    this._fireHaptic("light");
    const outage = this._getGridOutageState();
    try {
      await this.hass.callWS({
        type: `${ENGINE_DOMAIN}/update_outage_settings`,
        options: { outage_enabled: !outage.enabled },
      });
      this._showToast(!outage.enabled ? "Grid Outage Saver enabled" : "Grid Outage Saver disabled");
      if (!this._wsUnsub) {
        await this._fetchFallbackData();
      }
    } catch (err) {
      this._showToast(err?.message || "Failed to update Grid Outage Saver");
    }
  }

  async _saveOutageSettings() {
    if (!this.hass || !this._outageSettingsDraft || this._savingOutageSettings) return;
    this._savingOutageSettings = true;
    this._outageSettingsError = null;
    try {
      await this.hass.callWS({
        type: `${ENGINE_DOMAIN}/update_outage_settings`,
        options: this._outageSettingsDraft,
      });
      this._fireHaptic("success");
      this._showToast("Grid Outage Saver settings saved");
      this._closeOutageSettings();
      if (!this._wsUnsub) {
        await this._fetchFallbackData();
      }
    } catch (err) {
      this._outageSettingsError = err?.message || "Failed to save Grid Outage Saver settings.";
    } finally {
      this._savingOutageSettings = false;
    }
  }

  _renderOutageSettingsView() {
    const d = this._outageSettingsDraft || {};
    const outage = this._getGridOutageState();
    const gridStatusLabel = outage.active
      ? `Outage Active (${outage.grid_state})`
      : outage.grid_state === "unknown" || outage.grid_state === "unconfigured"
        ? `Status: ${outage.grid_state}`
        : `Grid Online (${outage.grid_state})`;

    return html`
      <div class="room-config-topbar">
        <button type="button" class="secondary-action-btn" @click=${() => this._closeOutageSettings()}>
          <ha-icon icon="mdi:arrow-left" style="--mdc-icon-size:15px;"></ha-icon>
          <span>Back</span>
        </button>
        <div class="room-config-title-wrap">
          <span class="room-config-title">Grid Outage Saver</span>
          <span class="room-config-sub">${gridStatusLabel} · ${outage.monitored_indoor_count} indoor · ${outage.outside_targets_count} outside</span>
        </div>
        <button
          type="button"
          class="primary-action-btn"
          ?disabled=${this._savingOutageSettings}
          @click=${() => this._saveOutageSettings()}
        >
          ${this._savingOutageSettings ? "Saving..." : "Save"}
        </button>
      </div>

      ${this._outageSettingsError
        ? html`<div class="room-cfg-error">${this._outageSettingsError}</div>`
        : ""}

      <div class="modal-scroll-area thin-scroll room-cfg-scroll">
        <div class="room-cfg-card">
          <div class="room-cfg-card-title">⚡ Outage Detection</div>
          <div class="room-cfg-toggle-row">
            <div class="room-cfg-toggle-text">
              <span class="room-cfg-label">Enable Grid Outage Saver</span>
              <span class="room-cfg-help">Automatically conserve battery power when grid power goes offline.</span>
            </div>
            <button
              type="button"
              class="cfg-switch-pill ${d.outage_enabled ? "on" : ""}"
              role="switch"
              aria-checked="${Boolean(d.outage_enabled)}"
              @click=${() => {
                this._fireHaptic("light");
                this._setOutageDraftField("outage_enabled", !d.outage_enabled);
              }}
            >
              <span class="cfg-switch-knob"></span>
            </button>
          </div>
          ${this._renderHolidayEntityPicker({
            pickerKey: "outage_grid_entity",
            label: "Power Grid Status Entity",
            helpText: "Binary sensor or sensor that reports off/offline/islanded during a grid outage.",
            value: d.outage_grid_entity || "",
            onChange: (val) => this._setOutageDraftField("outage_grid_entity", val),
            domains: ["binary_sensor", "sensor"],
            multiple: false,
            placeholder: "Select power grid status sensor...",
          })}
        </div>

        <div class="room-cfg-card">
          <div class="room-cfg-card-title">☀️ Daytime Conservation</div>
          <div class="room-cfg-toggle-row">
            <div class="room-cfg-toggle-text">
              <span class="room-cfg-label">Prevent Lights Turning On During Daytime</span>
              <span class="room-cfg-help">Turns off and blocks non-excluded indoor lights during daylight outages (with 1° hysteresis).</span>
            </div>
            <button
              type="button"
              class="cfg-switch-pill ${d.outage_daytime_block_lights ? "on" : ""}"
              role="switch"
              aria-checked="${Boolean(d.outage_daytime_block_lights)}"
              @click=${() => {
                this._fireHaptic("light");
                this._setOutageDraftField("outage_daytime_block_lights", !d.outage_daytime_block_lights);
              }}
            >
              <span class="cfg-switch-knob"></span>
            </button>
          </div>
          ${d.outage_daytime_block_lights
            ? html`
                <div class="room-cfg-field">
                  <div class="room-cfg-slider-head">
                    <span class="room-cfg-label">Daylight Sun Elevation Threshold</span>
                    <span class="room-cfg-val">
                      ${d.outage_daytime_min_sun_elevation ?? 5}°${outage.sun_elevation !== null && outage.sun_elevation !== undefined
                        ? ` (now ${outage.sun_elevation.toFixed(1)}°)`
                        : ""}
                    </span>
                  </div>
                  <input
                    type="range"
                    class="room-cfg-range"
                    min="-6"
                    max="25"
                    step="1"
                    .value=${String(d.outage_daytime_min_sun_elevation ?? 5)}
                    @input=${(ev) => this._setOutageDraftField("outage_daytime_min_sun_elevation", Number(ev.target.value))}
                  />
                </div>
                <div class="room-cfg-field">
                  <div class="room-cfg-slider-head">
                    <span class="room-cfg-label">Dark-Room Lux Fallback</span>
                    <span class="room-cfg-val">
                      ${Number(d.outage_daytime_lux_threshold ?? 0) === 0
                        ? "Off (Sun Only)"
                        : `${d.outage_daytime_lux_threshold} lx`}
                    </span>
                  </div>
                  <input
                    type="range"
                    class="room-cfg-range"
                    min="0"
                    max="150"
                    step="5"
                    .value=${String(d.outage_daytime_lux_threshold ?? 0)}
                    @input=${(ev) => this._setOutageDraftField("outage_daytime_lux_threshold", Number(ev.target.value))}
                  />
                  <span class="room-cfg-help">
                    When above 0 lx, rooms reading below this lux level fall back to the nighttime brightness cap.
                  </span>
                </div>
                ${this._renderHolidayEntityPicker({
                  pickerKey: "outage_daytime_excluded_lights",
                  label: "Daytime-Allowed Lights / Groups (Windowless Rooms)",
                  helpText: "Lights allowed to run at the nighttime brightness cap during daytime outages (e.g. basement or interior closets).",
                  value: d.outage_daytime_excluded_lights || [],
                  onChange: (val) => this._setOutageDraftField("outage_daytime_excluded_lights", val),
                  domains: ["light"],
                  multiple: true,
                  placeholder: "Select windowless room lights...",
                })}
              `
            : ""}
        </div>

        <div class="room-cfg-card">
          <div class="room-cfg-card-title">🌙 Nighttime Brightness Conservation</div>
          <span class="room-cfg-help">
            Keeps room automation running at night (or in daytime-allowed rooms) while capping brightness to preserve battery power.
          </span>
          <div class="room-cfg-field">
            <div class="room-cfg-slider-head">
              <span class="room-cfg-label">Base Max Brightness Cap</span>
              <span class="room-cfg-val">${d.outage_max_brightness_pct ?? 50}%</span>
            </div>
            <input
              type="range"
              class="room-cfg-range"
              min="5"
              max="100"
              step="5"
              .value=${String(d.outage_max_brightness_pct ?? 50)}
              @input=${(ev) => this._setOutageDraftField("outage_max_brightness_pct", Number(ev.target.value))}
            />
          </div>
          <div class="room-cfg-toggle-row">
            <div class="room-cfg-toggle-text">
              <span class="room-cfg-label">Allow Manual Overrides Above Cap</span>
              <span class="room-cfg-help">When ON, lights still dim at outage start and automations stay capped, but manual raises above ${d.outage_max_brightness_pct ?? 50}% are allowed.</span>
            </div>
            <button
              type="button"
              class="cfg-switch-pill ${d.outage_allow_manual_override ? "on" : ""}"
              role="switch"
              aria-checked="${Boolean(d.outage_allow_manual_override)}"
              @click=${() => {
                this._fireHaptic("light");
                this._setOutageDraftField("outage_allow_manual_override", !d.outage_allow_manual_override);
              }}
            >
              <span class="cfg-switch-knob"></span>
            </button>
          </div>
          ${this._renderHolidayEntityPicker({
            pickerKey: "outage_extra_lights",
            label: "Additional Indoor Lights / Groups",
            helpText: "Extra indoor lights or groups (e.g. Interior Lights) capped alongside Smart Light Engine rooms.",
            value: d.outage_extra_lights || [],
            onChange: (val) => this._setOutageDraftField("outage_extra_lights", val),
            domains: ["light"],
            multiple: true,
            placeholder: "Select indoor lights or groups...",
          })}
          ${this._renderHolidayEntityPicker({
            pickerKey: "outage_excluded_lights",
            label: "Excluded Lights",
            helpText: "Essential or safety lights that should never be dimmed or turned off during an outage.",
            value: d.outage_excluded_lights || [],
            onChange: (val) => this._setOutageDraftField("outage_excluded_lights", val),
            domains: ["light"],
            multiple: true,
            placeholder: "Select lights to exempt...",
          })}
        </div>

        <div class="room-cfg-card">
          <div class="room-cfg-card-title">🔋 Battery SoC Tiers</div>
          <div class="room-cfg-toggle-row">
            <div class="room-cfg-toggle-text">
              <span class="room-cfg-label">Enable Battery SoC Tiered Caps</span>
              <span class="room-cfg-help">
                Steps brightness down as battery drains and recovers back up to your ${d.outage_max_brightness_pct ?? 50}% base cap as solar recharges.
              </span>
            </div>
            <button
              type="button"
              class="cfg-switch-pill ${d.outage_soc_tiers_enabled ? "on" : ""}"
              role="switch"
              aria-checked="${Boolean(d.outage_soc_tiers_enabled)}"
              @click=${() => {
                this._fireHaptic("light");
                this._setOutageDraftField("outage_soc_tiers_enabled", !d.outage_soc_tiers_enabled);
              }}
            >
              <span class="cfg-switch-knob"></span>
            </button>
          </div>
          ${d.outage_soc_tiers_enabled
            ? html`
                ${this._renderHolidayEntityPicker({
                  pickerKey: "outage_battery_soc_entity",
                  label: "Battery SoC Sensor",
                  helpText: "Percentage sensor reporting home battery state of charge.",
                  value: d.outage_battery_soc_entity || "",
                  onChange: (val) => this._setOutageDraftField("outage_battery_soc_entity", val),
                  domains: ["sensor"],
                  multiple: false,
                  placeholder: "Select battery SoC sensor...",
                })}
                <div class="room-cfg-field">
                  <div class="room-cfg-slider-head">
                    <span class="room-cfg-label">Tier 1 (Low Battery) SoC Threshold</span>
                    <span class="room-cfg-val">&lt; ${d.outage_tier1_soc_pct ?? 50}%</span>
                  </div>
                  <input
                    type="range"
                    class="room-cfg-range"
                    min="25"
                    max="80"
                    step="5"
                    .value=${String(d.outage_tier1_soc_pct ?? 50)}
                    @input=${(ev) => this._setOutageDraftField("outage_tier1_soc_pct", Number(ev.target.value))}
                  />
                </div>
                <div class="room-cfg-field">
                  <div class="room-cfg-slider-head">
                    <span class="room-cfg-label">Tier 1 Max Brightness</span>
                    <span class="room-cfg-val">${d.outage_tier1_max_brightness_pct ?? 25}%</span>
                  </div>
                  <input
                    type="range"
                    class="room-cfg-range"
                    min="5"
                    max="100"
                    step="5"
                    .value=${String(d.outage_tier1_max_brightness_pct ?? 25)}
                    @input=${(ev) => this._setOutageDraftField("outage_tier1_max_brightness_pct", Number(ev.target.value))}
                  />
                </div>
                <div class="room-cfg-field">
                  <div class="room-cfg-slider-head">
                    <span class="room-cfg-label">Critical Tier 2 SoC Threshold</span>
                    <span class="room-cfg-val">&lt; ${d.outage_tier2_soc_pct ?? 20}%</span>
                  </div>
                  <input
                    type="range"
                    class="room-cfg-range"
                    min="5"
                    max="45"
                    step="5"
                    .value=${String(d.outage_tier2_soc_pct ?? 20)}
                    @input=${(ev) => this._setOutageDraftField("outage_tier2_soc_pct", Number(ev.target.value))}
                  />
                </div>
                <div class="room-cfg-field">
                  <div class="room-cfg-slider-head">
                    <span class="room-cfg-label">Critical Tier 2 Max Brightness</span>
                    <span class="room-cfg-val">${d.outage_tier2_max_brightness_pct ?? 15}%</span>
                  </div>
                  <input
                    type="range"
                    class="room-cfg-range"
                    min="5"
                    max="100"
                    step="5"
                    .value=${String(d.outage_tier2_max_brightness_pct ?? 15)}
                    @input=${(ev) => this._setOutageDraftField("outage_tier2_max_brightness_pct", Number(ev.target.value))}
                  />
                </div>
                <div class="room-cfg-field">
                  <div class="room-cfg-slider-head">
                    <span class="room-cfg-label">Solar Recovery Hysteresis</span>
                    <span class="room-cfg-val">+${d.outage_soc_hysteresis_pct ?? 5}%</span>
                  </div>
                  <input
                    type="range"
                    class="room-cfg-range"
                    min="2"
                    max="15"
                    step="1"
                    .value=${String(d.outage_soc_hysteresis_pct ?? 5)}
                    @input=${(ev) => this._setOutageDraftField("outage_soc_hysteresis_pct", Number(ev.target.value))}
                  />
                  <span class="room-cfg-help">
                    Recovers to Tier 1 at ≥ ${Math.min(100, Number(d.outage_tier2_soc_pct ?? 20) + Number(d.outage_soc_hysteresis_pct ?? 5))}% and Base Cap at ≥ ${Math.min(100, Number(d.outage_tier1_soc_pct ?? 50) + Number(d.outage_soc_hysteresis_pct ?? 5))}%.
                  </span>
                </div>
              `
            : ""}
        </div>

        <div class="room-cfg-card">
          <div class="room-cfg-card-title">🏡 Outside &amp; Holiday Shutoff</div>
          <div class="room-cfg-toggle-row">
            <div class="room-cfg-toggle-text">
              <span class="room-cfg-label">Turn Off Outside Lights</span>
              <span class="room-cfg-help">Turns off Exterior Dusk-to-Dawn, Holiday lights, decoration plugs, and additional outside lights during an outage, resuming when power returns.</span>
            </div>
            <button
              type="button"
              class="cfg-switch-pill ${d.outage_turn_off_outside_lights ? "on" : ""}"
              role="switch"
              aria-checked="${Boolean(d.outage_turn_off_outside_lights)}"
              @click=${() => {
                this._fireHaptic("light");
                this._setOutageDraftField("outage_turn_off_outside_lights", !d.outage_turn_off_outside_lights);
              }}
            >
              <span class="cfg-switch-knob"></span>
            </button>
          </div>
          ${d.outage_turn_off_outside_lights
            ? this._renderHolidayEntityPicker({
                pickerKey: "outage_outside_lights",
                label: "Additional Outside Lights / Groups",
                helpText: "Extra outdoor lights or groups (e.g. Outside Lights) shut off alongside Exterior & Holiday lighting.",
                value: d.outage_outside_lights || [],
                onChange: (val) => this._setOutageDraftField("outage_outside_lights", val),
                domains: ["light"],
                multiple: true,
                placeholder: "Select outdoor lights or groups...",
              })
            : ""}
        </div>
      </div>
    `;
  }

  _renderModalEngineTab(metrics) {
    if (this._editingOutageSettings && this._outageSettingsDraft) {
      return this._renderOutageSettingsView();
    }
    const rooms = this._wsData?.rooms || [];
    if (rooms.length === 0) {
      return html`
        <div class="modal-empty-state">
          ${this._wsError
            ? `Smart Light Engine data unavailable: ${this._wsError}`
            : "No Smart Light Engine rooms are configured yet."}
        </div>
      `;
    }

    if (this._editingRoomId && this._editingRoomDraft) {
      return this._renderRoomConfigView();
    }

    const outage = this._getGridOutageState();
    const tierNote =
      outage.active && outage.soc_tiers_enabled
        ? outage.active_soc_tier === "tier_2"
          ? `Critical (<${outage.tier2_soc_pct}% → ${outage.max_brightness_pct}%)`
          : outage.active_soc_tier === "tier_1"
            ? `Low (<${outage.tier1_soc_pct}% → ${outage.max_brightness_pct}%)`
            : `Normal (${outage.base_max_brightness_pct}%)`
        : "";
    const outageBadgeLabel = outage.active
      ? outage.daytime_active
        ? `Daytime · Lights Off`
        : `Night · Max ${outage.max_brightness_pct}%`
      : outage.enabled
        ? `Armed · ${outage.daytime_block_lights ? "Day Off / " : ""}Base ${outage.base_max_brightness_pct}%`
        : "Off";
    const socPart =
      outage.battery_soc_pct !== null && outage.battery_soc_pct !== undefined
        ? `Battery ${Math.round(outage.battery_soc_pct)}%${tierNote ? ` (${tierNote})` : ""} · `
        : "";
    const elevNote =
      outage.sun_elevation !== null && outage.sun_elevation !== undefined
        ? `Sun ${outage.sun_elevation.toFixed(1)}° · `
        : "";
    const outageSub = `${socPart}${elevNote}${outage.allow_manual_override ? "Manual override allowed" : "Strict enforcement"} · ${
      outage.turn_off_outside_lights ? "Outside lights off" : "Outside lights on"
    }`;

    return html`
      <div class="modal-scroll-area thin-scroll">
        <div class="light-kpi-grid">
          <div class="light-kpi-card">
            <span class="kpi-label">ROOMS AUTO</span>
            <span class="kpi-val green">${metrics.autoRooms}/${metrics.totalRooms}</span>
          </div>
          <button
            type="button"
            class="light-kpi-card clickable ${metrics.overrideCount > 0 ? "warn" : ""}"
            @click=${() => metrics.overrideCount > 0 && this._clearOverride(null)}
            title="${metrics.overrideCount > 0 ? "Tap to clear all manual overrides" : "No active manual overrides"}"
          >
            <span class="kpi-label">OVERRIDES</span>
            <span class="kpi-val ${metrics.overrideCount > 0 ? "amber" : ""}">
              ${metrics.overrideCount}${metrics.overrideCount > 0 ? " ✕" : ""}
            </span>
          </button>
          <div class="light-kpi-card">
            <span class="kpi-label">CIRCADIAN</span>
            <span class="kpi-val sky">${metrics.circadianKelvin ? `${metrics.circadianKelvin}K` : "--"}</span>
          </div>
          <div class="light-kpi-card">
            <span class="kpi-label">LEARNED</span>
            <span class="kpi-val">${rooms.filter((r) => r.curve_points_count > 0).length} Rooms</span>
          </div>
        </div>

        <div class="outage-status-card ${outage.active ? "active" : ""}">
          <div class="outage-status-left">
            <div class="outage-icon-wrap ${outage.active ? "active" : ""}">
              <ha-icon
                icon="${outage.active ? "mdi:transmission-tower-off" : "mdi:transmission-tower"}"
                style="--mdc-icon-size:18px;"
              ></ha-icon>
            </div>
            <div class="outage-status-text">
              <div class="outage-status-title-row">
                <span class="outage-status-title">${outage.active ? "Grid Outage Active" : "Grid Outage Saver"}</span>
                <span class="zone-inline-chip ${outage.active ? "warning" : outage.enabled ? "info" : "neutral"}">
                  ${outageBadgeLabel}
                </span>
              </div>
              <span class="outage-status-sub">${outageSub}</span>
            </div>
          </div>
          <div class="outage-status-actions">
            <button
              type="button"
              class="cfg-switch-pill ${outage.enabled ? "on" : ""}"
              role="switch"
              aria-checked="${Boolean(outage.enabled)}"
              title="${outage.enabled ? "Disable Grid Outage Saver" : "Enable Grid Outage Saver"}"
              @click=${(ev) => this._toggleOutageEnabledQuick(ev)}
            >
              <span class="cfg-switch-knob"></span>
            </button>
            <button
              type="button"
              class="secondary-action-btn compact-cfg-btn"
              title="Configure Grid Outage Saver"
              aria-label="Configure Grid Outage Saver"
              @click=${(ev) => this._openOutageSettings(ev)}
            >
              <ha-icon icon="mdi:cog-outline" style="--mdc-icon-size:14px;"></ha-icon>
              <span>Configure</span>
            </button>
          </div>
        </div>

        <div class="engine-accordions-list">
          ${rooms.map((r) => {
            const isExpanded = this._expandedEngineRoom === r.room_id;
            const selectedReset = this._resetTargetByRoom[r.room_id] || "all";
            const isConfirmingReset = this._confirmResetRoom === r.room_id;
            const isCalibrating = this._calibratingRoom === r.room_id;
            return html`
              <div class="passable-accordion-card ${isExpanded ? "expanded" : ""}">
                <div class="passable-accordion-header" @click=${() => {
                  this._fireHaptic("light");
                  this._expandedEngineRoom = isExpanded ? null : r.room_id;
                }}>
                  <div class="accordion-room-left">
                    <span class="accordion-main-text">${r.name}</span>
                    ${r.override_active
                      ? html`<span class="zone-inline-chip warning">Override ${this._formatCountdown(this._getOverrideRemainingSec(r))}</span>`
                      : r.notification_showing || r.notification_pending
                        ? html`
                            <button
                              type="button"
                              class="zone-inline-chip info clickable"
                              @click=${(ev) => this._clearNotification(r.room_id, ev)}
                              title="Tap to clear visual notification"
                            >
                              ${r.notification_showing ? "Notify ✕" : "Notify Pending ✕"}
                            </button>
                          `
                        : html`<span class="accordion-mode-sub">${MODE_LABELS[r.active_mode] || r.active_mode}</span>`}
                    <ha-icon
                      class="accordion-chevron"
                      icon="${isExpanded ? "mdi:chevron-up" : "mdi:chevron-down"}"
                      style="--mdc-icon-size:18px; color:var(--secondary-text-color);"
                    ></ha-icon>
                  </div>

                  <div class="accordion-room-controls" @click=${(ev) => ev.stopPropagation()}>
                    <div class="step-controller-pill compact">
                      <button type="button" class="pill-btn" @click=${(ev) => this._stepTargetLux(r, -5, ev)}>-</button>
                      <span class="pill-value">${r.seed_target_lux} lx</span>
                      <button type="button" class="pill-btn" @click=${(ev) => this._stepTargetLux(r, 5, ev)}>+</button>
                    </div>
                    <button
                      type="button"
                      class="room-pill-toggle ${r.is_enabled ? "green" : ""}"
                      @click=${(ev) => this._toggleRoomAuto(r, ev)}
                    >
                      Auto
                    </button>
                    <button
                      type="button"
                      class="room-pill-toggle ${r.circadian_enabled ? "sky" : ""}"
                      @click=${(ev) => this._toggleRoomCircadian(r, ev)}
                    >
                      Circ
                    </button>
                    <button
                      type="button"
                      class="room-gear-btn"
                      title="Configure Room Settings"
                      aria-label="Configure Room Settings"
                      @click=${(ev) => this._openRoomConfigEditor(r, ev)}
                    >
                      <ha-icon icon="mdi:cog-outline" style="--mdc-icon-size:15px;"></ha-icon>
                    </button>
                  </div>
                </div>

                ${isExpanded
                  ? html`
                      <div class="passable-accordion-body">
                        <div class="engine-detail-meta">
                          <span class="detail-yield">
                            Yield: <strong>${r.lux_yield} lx/%</strong>
                            ${r.ambient_lux !== null ? ` • Live: ${r.ambient_lux} lx` : ""}
                            • Blended: ${r.blended_target_lux} lx
                          </span>
                          <div class="detail-badges">
                            <span class="zone-inline-chip neutral">Media ${r.media_target_pct}%</span>
                            <span class="zone-inline-chip neutral">Night ${r.late_night_target_pct}%</span>
                            <span class="zone-inline-chip neutral">Timeout ${r.effective_presence_timeout_min}m</span>
                            ${r.override_active
                              ? html`
                                  <button
                                    type="button"
                                    class="zone-inline-chip warning clickable"
                                    @click=${(ev) => this._clearOverride(r.room_id, ev)}
                                  >
                                    Clear Override ✕
                                  </button>
                                `
                              : ""}
                            ${r.notification_showing || r.notification_pending
                              ? html`
                                  <button
                                    type="button"
                                    class="zone-inline-chip info clickable"
                                    @click=${(ev) => this._clearNotification(r.room_id, ev)}
                                  >
                                    Clear Notify ✕
                                  </button>
                                `
                              : ""}
                          </div>
                        </div>

                        ${this._renderYieldCurveSvg(r)}

                        <div class="engine-detail-actions">
                          <button
                            type="button"
                            class="primary-action-btn"
                            ?disabled=${isCalibrating}
                            @click=${() => this._calibrateRoom(r.room_id)}
                          >
                            ${isCalibrating ? "Calibrating..." : "Calibrate Curve"}
                          </button>
                          <button
                            type="button"
                            class="secondary-action-btn"
                            @click=${(ev) => this._openRoomConfigEditor(r, ev)}
                          >
                            <ha-icon icon="mdi:cog-outline" style="--mdc-icon-size:14px;"></ha-icon>
                            <span>Configure Settings</span>
                          </button>

                          <div class="reset-controls-group">
                            <select
                              class="compact-select"
                              .value=${selectedReset}
                              @change=${(ev) => {
                                this._resetTargetByRoom = {
                                  ...this._resetTargetByRoom,
                                  [r.room_id]: ev.target.value,
                                };
                              }}
                            >
                              ${RESET_TYPE_OPTIONS.map(
                                (opt) => html`<option value="${opt.value}">${opt.label}</option>`
                              )}
                            </select>
                            <button
                              type="button"
                              class="danger-action-btn ${isConfirmingReset ? "confirming" : ""}"
                              @click=${() => this._handleResetClick(r.room_id)}
                            >
                              ${isConfirmingReset ? "Confirm Reset?" : "Reset"}
                            </button>
                          </div>
                        </div>
                      </div>
                    `
                  : ""}
              </div>
            `;
          })}
        </div>
      </div>
    `;
  }

  _openRoomConfigEditor(room, ev = null) {
    if (ev) ev.stopPropagation();
    this._fireHaptic("light");
    const cfg = room?.config || {};
    const draft = {
      room_name: cfg.room_name || room.name || room.room_id,
      light_entity: cfg.light_entity || room.light_entity || "",
      secondary_lights: Array.isArray(cfg.secondary_lights) ? [...cfg.secondary_lights] : [],
      suppress_main_when_secondary_on: Boolean(cfg.suppress_main_when_secondary_on),
      presence_entity: Array.isArray(cfg.presence_entity) ? [...cfg.presence_entity] : [],
      lux_sensor: cfg.lux_sensor || room.lux_sensor || "",
      target_lux: cfg.target_lux ?? room.seed_target_lux ?? 40,
      default_lux_ratio: cfg.default_lux_ratio ?? 0.2,
      presence_timeout_min: cfg.presence_timeout_min ?? room.base_presence_timeout_min ?? 5,
      timeout_scale_entities: Array.isArray(cfg.timeout_scale_entities) ? [...cfg.timeout_scale_entities] : [],
      timeout_scale_factor: cfg.timeout_scale_factor ?? 3.0,
      min_occupied_pct: cfg.min_occupied_pct ?? 0,
      circadian_enabled: cfg.circadian_enabled ?? room.circadian_enabled ?? true,
      min_color_temp: cfg.min_color_temp ?? room.min_color_temp ?? 2700,
      max_color_temp: cfg.max_color_temp ?? room.max_color_temp ?? 5500,
      late_night_enabled: Boolean(cfg.late_night_enabled),
      late_night_pct: cfg.late_night_pct ?? 20,
      late_night_learn_prefs: cfg.late_night_learn_prefs ?? true,
      late_night_condition_type: cfg.late_night_condition_type || "fixed_time",
      late_night_start_time: String(cfg.late_night_start_time || "22:00:00").slice(0, 5),
      late_night_stop_time: String(cfg.late_night_stop_time || "06:00:00").slice(0, 5),
      late_night_start_entity: cfg.late_night_start_entity || "",
      late_night_stop_entity: cfg.late_night_stop_entity || "",
      late_night_entity: cfg.late_night_entity || "",
      late_night_entity_states: cfg.late_night_entity_states || "",
      media_entities: Array.isArray(cfg.media_entities) ? [...cfg.media_entities] : [],
      media_seed_pct: cfg.media_seed_pct ?? 20,
      media_respect_ambient_lux: cfg.media_respect_ambient_lux ?? true,
      media_learn_prefs: cfg.media_learn_prefs ?? true,
      override_timeout_min: cfg.override_timeout_min ?? room.override_timeout_min ?? 60,
      ignore_max_brightness_override: cfg.ignore_max_brightness_override ?? true,
      create_override_switch: Boolean(cfg.create_override_switch),
      manual_override_entity: cfg.manual_override_entity || "",
      create_freeze_switch: Boolean(cfg.create_freeze_switch),
      bypass_freeze_entities: Array.isArray(cfg.bypass_freeze_entities) ? [...cfg.bypass_freeze_entities] : [],
      bypass_off_entities: Array.isArray(cfg.bypass_off_entities) ? [...cfg.bypass_off_entities] : [],
      settling_cooldown_sec: cfg.settling_cooldown_sec ?? 45,
      power_grid_entity: cfg.power_grid_entity || "",
      notification_light_enabled: Boolean(cfg.notification_light_enabled),
      notification_trigger_entity: cfg.notification_trigger_entity || "",
      notification_light_entity: cfg.notification_light_entity || "",
      notification_color: Array.isArray(cfg.notification_color) ? [...cfg.notification_color] : [0, 0, 255],
      notification_brightness_pct: cfg.notification_brightness_pct ?? 100,
      notification_presence_gated: cfg.notification_presence_gated ?? true,
      notification_suppression_entities: Array.isArray(cfg.notification_suppression_entities)
        ? [...cfg.notification_suppression_entities]
        : [],
    };
    this._editingRoomId = room.room_id;
    this._editingRoomDraft = draft;
    this._editingEntitySearch = {};
    this._openEntityPickerKey = null;
    this._roomConfigError = null;
    this._savingRoomConfig = false;
  }

  _closeRoomConfigEditor() {
    this._fireHaptic("light");
    this._editingRoomId = null;
    this._editingRoomDraft = null;
    this._openEntityPickerKey = null;
    this._roomConfigError = null;
    this._savingRoomConfig = false;
  }

  _setRoomDraftField(key, value) {
    if (!this._editingRoomDraft) return;
    this._roomConfigError = null;
    this._editingRoomDraft = {
      ...this._editingRoomDraft,
      [key]: value,
    };
  }

  _rgbToHex(rgb) {
    if (!Array.isArray(rgb) || rgb.length < 3) return "#0000ff";
    const toHex = (n) => Math.max(0, Math.min(255, Number(n) || 0)).toString(16).padStart(2, "0");
    return `#${toHex(rgb[0])}${toHex(rgb[1])}${toHex(rgb[2])}`;
  }

  _hexToRgb(hex) {
    const clean = String(hex || "").replace("#", "");
    if (clean.length !== 6) return [0, 0, 255];
    return [
      parseInt(clean.slice(0, 2), 16) || 0,
      parseInt(clean.slice(2, 4), 16) || 0,
      parseInt(clean.slice(4, 6), 16) || 0,
    ];
  }

  _getPickerCandidates(domains = [], deviceClass = null) {
    const states = this.hass?.states || {};
    const domainSet = Array.isArray(domains) && domains.length > 0 ? new Set(domains) : null;
    const list = [];
    for (const [eid, st] of Object.entries(states)) {
      const dom = eid.split(".")[0];
      if (domainSet && !domainSet.has(dom)) continue;
      if (deviceClass && st?.attributes?.device_class !== deviceClass) continue;
      const friendly = st?.attributes?.friendly_name || eid;
      list.push({
        entity_id: eid,
        name: friendly,
        state: st?.state ?? "unknown",
      });
    }
    list.sort((a, b) => a.name.localeCompare(b.name));
    return list;
  }

  _renderConfigEntityPicker(fieldKey, label, helpText, opts = {}) {
    const d = this._editingRoomDraft || {};
    const multiple = Boolean(opts.multiple);
    const domains = opts.domains || [];
    const deviceClass = opts.deviceClass || null;
    const isOpen = this._openEntityPickerKey === fieldKey;
    const searchVal = (this._editingEntitySearch[fieldKey] || "").toLowerCase();
    const rawVal = d[fieldKey];
    const selectedList = multiple
      ? (Array.isArray(rawVal) ? rawVal : [])
      : (rawVal ? [rawVal] : []);

    const candidates = isOpen
      ? this._getPickerCandidates(domains, deviceClass).filter((item) => {
          if (multiple && selectedList.includes(item.entity_id)) return false;
          if (!searchVal) return true;
          return (
            item.name.toLowerCase().includes(searchVal) ||
            item.entity_id.toLowerCase().includes(searchVal)
          );
        })
      : [];

    return html`
      <div class="room-cfg-field">
        <div class="room-cfg-label-row">
          <span class="room-cfg-label">${label}</span>
          ${opts.required ? html`<span class="room-cfg-req">Required</span>` : ""}
        </div>

        <div class="entity-picker-box">
          ${selectedList.length > 0
            ? html`
                <div class="entity-chip-wrap">
                  ${selectedList.map((eid) => {
                    const st = this.hass?.states?.[eid];
                    const name = st?.attributes?.friendly_name || eid;
                    const stateStr = st?.state ?? "unavailable";
                    return html`
                      <span class="entity-chip" title="${eid}">
                        <span class="entity-chip-name">${name}</span>
                        <span class="entity-chip-state">${stateStr}</span>
                        ${(!opts.required || multiple)
                          ? html`
                              <button
                                type="button"
                                class="entity-chip-remove"
                                @click=${() => {
                                  if (multiple) {
                                    this._setRoomDraftField(
                                      fieldKey,
                                      selectedList.filter((id) => id !== eid)
                                    );
                                  } else {
                                    this._setRoomDraftField(fieldKey, "");
                                  }
                                }}
                                aria-label="Remove"
                              >
                                ✕
                              </button>
                            `
                          : ""}
                      </span>
                    `;
                  })}
                </div>
              `
            : ""}

          <button
            type="button"
            class="entity-picker-trigger"
            @click=${() => {
              this._openEntityPickerKey = isOpen ? null : fieldKey;
            }}
          >
            <span>
              ${multiple
                ? "+ Add Entity..."
                : selectedList.length > 0
                  ? "Change Entity..."
                  : "Select Entity..."}
            </span>
            <ha-icon
              icon="${isOpen ? "mdi:chevron-up" : "mdi:chevron-down"}"
              style="--mdc-icon-size:16px;"
            ></ha-icon>
          </button>

          ${isOpen
            ? html`
                <div class="entity-picker-dropdown">
                  <input
                    type="text"
                    class="entity-picker-search"
                    placeholder="Search entities by name or ID..."
                    .value=${this._editingEntitySearch[fieldKey] || ""}
                    @input=${(ev) => {
                      this._editingEntitySearch = {
                        ...this._editingEntitySearch,
                        [fieldKey]: ev.target.value,
                      };
                    }}
                  />
                  <div class="entity-picker-list thin-scroll">
                    ${candidates.length === 0
                      ? html`<div class="entity-picker-empty">No matching entities found</div>`
                      : candidates.slice(0, 60).map(
                          (item) => html`
                            <button
                              type="button"
                              class="entity-picker-option ${!multiple && rawVal === item.entity_id ? "selected" : ""}"
                              @click=${() => {
                                if (multiple) {
                                  this._setRoomDraftField(fieldKey, [...selectedList, item.entity_id]);
                                } else {
                                  this._setRoomDraftField(fieldKey, item.entity_id);
                                  this._openEntityPickerKey = null;
                                }
                              }}
                            >
                              <div class="entity-opt-main">
                                <span class="entity-opt-name">${item.name}</span>
                                <span class="entity-opt-id">${item.entity_id}</span>
                              </div>
                              <span class="entity-opt-state">${item.state}</span>
                            </button>
                          `
                        )}
                  </div>
                </div>
              `
            : ""}
        </div>

        ${helpText ? html`<div class="room-cfg-help">${helpText}</div>` : ""}
      </div>
    `;
  }

  _renderConfigToggle(fieldKey, label, helpText) {
    const d = this._editingRoomDraft || {};
    const checked = Boolean(d[fieldKey]);
    return html`
      <div class="room-cfg-toggle-row">
        <div class="room-cfg-toggle-text">
          <span class="room-cfg-label">${label}</span>
          ${helpText ? html`<span class="room-cfg-help">${helpText}</span>` : ""}
        </div>
        <button
          type="button"
          class="cfg-switch-pill ${checked ? "on" : ""}"
          role="switch"
          aria-checked="${checked}"
          @click=${() => {
            this._fireHaptic("light");
            this._setRoomDraftField(fieldKey, !checked);
          }}
        >
          <span class="cfg-switch-knob"></span>
        </button>
      </div>
    `;
  }

  async _saveRoomConfig() {
    if (!this.hass || !this._editingRoomId || !this._editingRoomDraft || this._savingRoomConfig) return;
    const d = this._editingRoomDraft;

    if (!d.light_entity) {
      this._roomConfigError = "Primary Light is required.";
      return;
    }
    if (!Array.isArray(d.presence_entity) || d.presence_entity.length === 0) {
      this._roomConfigError = "Select at least one Presence / Motion sensor.";
      return;
    }
    if (!d.lux_sensor) {
      this._roomConfigError = "Ambient Illuminance Sensor is required.";
      return;
    }
    if (d.late_night_enabled) {
      const m = d.late_night_condition_type || "fixed_time";
      if (m === "entity_state" && !d.late_night_entity) {
        this._roomConfigError = "Late Night Mode (Entity State) requires a Trigger Entity.";
        return;
      }
      if (m === "datetime_helper" && (!d.late_night_start_entity || !d.late_night_stop_entity)) {
        this._roomConfigError = "Late Night Mode (Time Helpers) requires both Start and Stop input_datetime helpers.";
        return;
      }
      if (m === "fixed_time" && (!d.late_night_start_time || !d.late_night_stop_time)) {
        this._roomConfigError = "Late Night Mode (Fixed Schedule) requires both Start and Stop times.";
        return;
      }
    }
    if (d.notification_light_enabled && (!d.notification_trigger_entity || !d.notification_light_entity)) {
      this._roomConfigError = "Visual Notification Light requires both a Trigger Entity and a Target Bulb.";
      return;
    }

    const normTime = (t) => {
      const s = String(t || "").trim();
      if (!s) return "";
      return s.split(":").length === 2 ? `${s}:00` : s;
    };

    const payloadConfig = {
      ...d,
      late_night_start_time: normTime(d.late_night_start_time || "22:00"),
      late_night_stop_time: normTime(d.late_night_stop_time || "06:00"),
    };

    this._savingRoomConfig = true;
    this._roomConfigError = null;
    try {
      await this.hass.callWS({
        type: `${ENGINE_DOMAIN}/update_room_config`,
        room_id: this._editingRoomId,
        config: payloadConfig,
      });
      this._fireHaptic("success");
      this._showToast("Room settings saved");
      this._editingRoomId = null;
      this._editingRoomDraft = null;
      this._openEntityPickerKey = null;
      if (!this._wsUnsub) {
        await this._fetchFallbackData();
      }
    } catch (err) {
      this._roomConfigError = err?.message || "Failed to save room settings.";
    } finally {
      this._savingRoomConfig = false;
    }
  }

  _renderRoomConfigView() {
    const d = this._editingRoomDraft || {};
    const lnMode = d.late_night_condition_type || "fixed_time";
    const hasSecondary = Array.isArray(d.secondary_lights) && d.secondary_lights.length > 0;
    const hasTimeoutScale = Array.isArray(d.timeout_scale_entities) && d.timeout_scale_entities.length > 0;
    const hasMedia = Array.isArray(d.media_entities) && d.media_entities.length > 0;

    return html`
      <div class="room-config-topbar">
        <button type="button" class="secondary-action-btn" @click=${() => this._closeRoomConfigEditor()}>
          <ha-icon icon="mdi:arrow-left" style="--mdc-icon-size:15px;"></ha-icon>
          <span>Back</span>
        </button>
        <div class="room-config-title-wrap">
          <span class="room-config-title">${d.room_name || this._editingRoomId}</span>
          <span class="room-config-sub">${this._editingRoomId}</span>
        </div>
        <button
          type="button"
          class="primary-action-btn"
          ?disabled=${this._savingRoomConfig}
          @click=${() => this._saveRoomConfig()}
        >
          ${this._savingRoomConfig ? "Saving..." : "Save Changes"}
        </button>
      </div>

      ${this._roomConfigError
        ? html`<div class="room-cfg-error">${this._roomConfigError}</div>`
        : ""}

      <div class="modal-scroll-area thin-scroll room-cfg-scroll">
        <div class="room-cfg-card">
          <div class="room-cfg-card-title">⚙️ Hardware, Presence &amp; Target Lux</div>
          <div class="room-cfg-field">
            <span class="room-cfg-label">Room Display Name</span>
            <input
              type="text"
              class="room-cfg-input"
              .value=${d.room_name || ""}
              @input=${(ev) => this._setRoomDraftField("room_name", ev.target.value)}
            />
          </div>

          ${this._renderConfigEntityPicker(
            "light_entity",
            "Primary Light or Group",
            "Main fixture or group controlled automatically when occupied.",
            { domains: ["light"], required: true }
          )}
          ${this._renderConfigEntityPicker(
            "presence_entity",
            "Presence / Motion Sensors",
            "Room stays occupied while any selected sensor is active.",
            { domains: ["binary_sensor", "input_boolean"], multiple: true, required: true }
          )}
          ${this._renderConfigEntityPicker(
            "lux_sensor",
            "Ambient Illuminance Sensor (Lux)",
            "Used to harvest daylight and calibrate room brightness yield.",
            { domains: ["sensor"], deviceClass: "illuminance", required: true }
          )}

          <div class="room-cfg-two-col">
            <div class="room-cfg-field">
              <span class="room-cfg-label">Target Ambient Lux (lx)</span>
              <input
                type="number"
                class="room-cfg-input"
                min="0"
                max="1000"
                step="5"
                .value=${String(d.target_lux ?? 40)}
                @input=${(ev) => this._setRoomDraftField("target_lux", Number(ev.target.value))}
              />
            </div>
            <div class="room-cfg-field">
              <span class="room-cfg-label">Vacancy Timeout (min)</span>
              <input
                type="number"
                class="room-cfg-input"
                min="1"
                max="120"
                step="1"
                .value=${String(d.presence_timeout_min ?? 5)}
                @input=${(ev) => this._setRoomDraftField("presence_timeout_min", Number(ev.target.value))}
              />
            </div>
          </div>

          ${this._renderConfigEntityPicker(
            "secondary_lights",
            "Secondary / Task Lamps (Optional)",
            "Swept off on vacancy and excluded from overhead curve learning.",
            { domains: ["light"], multiple: true }
          )}

          ${hasSecondary
            ? this._renderConfigToggle(
                "suppress_main_when_secondary_on",
                "Turn Off Primary Light When Secondary Lamp is ON",
                "Automatically shuts off overhead ceiling lights when a table/floor lamp is switched on."
              )
            : ""}

          ${this._renderConfigEntityPicker(
            "timeout_scale_entities",
            "Vacancy Timeout Multiplier Entities (Optional)",
            "Entities (e.g. Guest Mode) that extend the vacancy timer when active.",
            { multiple: true }
          )}

          ${hasTimeoutScale
            ? html`
                <div class="room-cfg-field">
                  <span class="room-cfg-label">Vacancy Timeout Multiplier (x)</span>
                  <input
                    type="number"
                    class="room-cfg-input"
                    min="1"
                    max="10"
                    step="0.5"
                    .value=${String(d.timeout_scale_factor ?? 3.0)}
                    @input=${(ev) => this._setRoomDraftField("timeout_scale_factor", Number(ev.target.value))}
                  />
                  <div class="room-cfg-help">
                    Effective timeout becomes ${Math.round((d.presence_timeout_min || 5) * (d.timeout_scale_factor || 1))}m while active.
                  </div>
                </div>
              `
            : ""}

          <div class="room-cfg-two-col">
            <div class="room-cfg-field">
              <span class="room-cfg-label">Min Occupied Floor (%)</span>
              <input
                type="number"
                class="room-cfg-input"
                min="0"
                max="100"
                step="5"
                .value=${String(d.min_occupied_pct ?? 0)}
                @input=${(ev) => this._setRoomDraftField("min_occupied_pct", Number(ev.target.value))}
              />
              <div class="room-cfg-help">0% allows full daylight shutoff.</div>
            </div>
            <div class="room-cfg-field">
              <span class="room-cfg-label">Initial Lux Ratio (lx/%)</span>
              <input
                type="number"
                class="room-cfg-input"
                min="0.01"
                max="20"
                step="0.05"
                .value=${String(d.default_lux_ratio ?? 0.2)}
                @input=${(ev) => this._setRoomDraftField("default_lux_ratio", Number(ev.target.value))}
              />
              <div class="room-cfg-help">Fallback before calibration completes.</div>
            </div>
          </div>
        </div>

        <div class="room-cfg-card">
          <div class="room-cfg-card-title">☀️ Circadian Rhythm</div>
          ${this._renderConfigToggle(
            "circadian_enabled",
            "Enable Sun-Based Circadian Rhythm",
            "Shifts Kelvin color temperature smoothly from sunrise to sunset."
          )}
          ${d.circadian_enabled
            ? html`
                <div class="room-cfg-two-col">
                  <div class="room-cfg-field">
                    <span class="room-cfg-label">Warmest Temp (K)</span>
                    <input
                      type="number"
                      class="room-cfg-input"
                      min="2000"
                      max="4000"
                      step="100"
                      .value=${String(d.min_color_temp ?? 2700)}
                      @input=${(ev) => this._setRoomDraftField("min_color_temp", Number(ev.target.value))}
                    />
                  </div>
                  <div class="room-cfg-field">
                    <span class="room-cfg-label">Coolest Temp (K)</span>
                    <input
                      type="number"
                      class="room-cfg-input"
                      min="4000"
                      max="6500"
                      step="100"
                      .value=${String(d.max_color_temp ?? 5500)}
                      @input=${(ev) => this._setRoomDraftField("max_color_temp", Number(ev.target.value))}
                    />
                  </div>
                </div>
              `
            : ""}
        </div>

        <div class="room-cfg-card">
          <div class="room-cfg-card-title">🌙 Late Night Mode</div>
          ${this._renderConfigToggle(
            "late_night_enabled",
            "Enable Late Night Mode",
            "Overrides daytime lux targeting with a dim nighttime preset when occupied."
          )}

          ${d.late_night_enabled
            ? html`
                <div class="room-cfg-field">
                  <div class="room-cfg-label-row">
                    <span class="room-cfg-label">Late Night Brightness % (Seed)</span>
                    <span class="room-cfg-val-badge">${d.late_night_pct ?? 20}%</span>
                  </div>
                  <input
                    type="range"
                    class="room-cfg-range"
                    min="0"
                    max="100"
                    step="5"
                    .value=${String(d.late_night_pct ?? 20)}
                    @input=${(ev) => this._setRoomDraftField("late_night_pct", Number(ev.target.value))}
                  />
                </div>

                ${this._renderConfigToggle(
                  "late_night_learn_prefs",
                  "Learn Manual Brightness Adjustments",
                  "When disabled, brightness remains fixed to the seed % above."
                )}

                <div class="room-cfg-field">
                  <span class="room-cfg-label">Trigger Mode</span>
                  <div class="segmented-mode-row">
                    <button
                      type="button"
                      class="segmented-mode-btn ${lnMode === "fixed_time" ? "active" : ""}"
                      @click=${() => this._setRoomDraftField("late_night_condition_type", "fixed_time")}
                    >
                      <ha-ripple></ha-ripple>
                      🕒 Fixed Schedule
                    </button>
                    <button
                      type="button"
                      class="segmented-mode-btn ${lnMode === "datetime_helper" ? "active" : ""}"
                      @click=${() => this._setRoomDraftField("late_night_condition_type", "datetime_helper")}
                    >
                      <ha-ripple></ha-ripple>
                      📅 Time Helpers
                    </button>
                    <button
                      type="button"
                      class="segmented-mode-btn ${lnMode === "entity_state" ? "active" : ""}"
                      @click=${() => this._setRoomDraftField("late_night_condition_type", "entity_state")}
                    >
                      <ha-ripple></ha-ripple>
                      🔌 Entity / State
                    </button>
                  </div>
                </div>

                ${lnMode === "fixed_time"
                  ? html`
                      <div class="room-cfg-two-col">
                        <div class="room-cfg-field">
                          <span class="room-cfg-label">Start Time</span>
                          <input
                            type="time"
                            class="room-cfg-input"
                            .value=${String(d.late_night_start_time || "22:00").slice(0, 5)}
                            @input=${(ev) => this._setRoomDraftField("late_night_start_time", ev.target.value)}
                          />
                        </div>
                        <div class="room-cfg-field">
                          <span class="room-cfg-label">Stop Time</span>
                          <input
                            type="time"
                            class="room-cfg-input"
                            .value=${String(d.late_night_stop_time || "06:00").slice(0, 5)}
                            @input=${(ev) => this._setRoomDraftField("late_night_stop_time", ev.target.value)}
                          />
                        </div>
                      </div>
                      <div class="room-cfg-help">
                        Supports overnight schedules automatically (e.g. 22:00 until 06:00).
                      </div>
                    `
                  : lnMode === "datetime_helper"
                    ? html`
                        ${this._renderConfigEntityPicker(
                          "late_night_start_entity",
                          "Start Time Helper (input_datetime)",
                          "Reads your Home Assistant input_datetime helper dynamically and re-arms automatically when changed.",
                          { domains: ["input_datetime"], required: true }
                        )}
                        ${this._renderConfigEntityPicker(
                          "late_night_stop_entity",
                          "Stop Time Helper (input_datetime)",
                          "Defines when Late Night ends and normal daytime lux targeting resumes.",
                          { domains: ["input_datetime"], required: true }
                        )}
                      `
                    : html`
                        ${this._renderConfigEntityPicker(
                          "late_night_entity",
                          "Trigger Entity / Group / Home State",
                          "Activates Late Night whenever this helper, group, schedule, or input_select is in an active bedtime state.",
                          {
                            domains: [
                              "input_boolean",
                              "binary_sensor",
                              "switch",
                              "group",
                              "schedule",
                              "input_select",
                              "sensor",
                            ],
                            required: true,
                          }
                        )}
                        <div class="room-cfg-field">
                          <span class="room-cfg-label">Active Trigger States (Optional)</span>
                          <input
                            type="text"
                            class="room-cfg-input"
                            placeholder="on, sleep, bedtime, pre-sleep"
                            .value=${d.late_night_entity_states || ""}
                            @input=${(ev) => this._setRoomDraftField("late_night_entity_states", ev.target.value)}
                          />
                          <div class="room-cfg-help">
                            Leave blank to match default active states (on, true, home, active, sleep, bedtime, pre-sleep).
                          </div>
                        </div>
                      `}
              `
            : ""}
        </div>

        <div class="room-cfg-card">
          <div class="room-cfg-card-title">📺 Media Player Dimming</div>
          ${this._renderConfigEntityPicker(
            "media_entities",
            "Media Player Entities",
            "Dim lights automatically whenever any selected media player is playing or paused.",
            { domains: ["media_player"], multiple: true }
          )}
          ${hasMedia
            ? html`
                <div class="room-cfg-field">
                  <div class="room-cfg-label-row">
                    <span class="room-cfg-label">Media Brightness % (Seed)</span>
                    <span class="room-cfg-val-badge">${d.media_seed_pct ?? 20}%</span>
                  </div>
                  <input
                    type="range"
                    class="room-cfg-range"
                    min="0"
                    max="100"
                    step="5"
                    .value=${String(d.media_seed_pct ?? 20)}
                    @input=${(ev) => this._setRoomDraftField("media_seed_pct", Number(ev.target.value))}
                  />
                </div>
                ${this._renderConfigToggle(
                  "media_respect_ambient_lux",
                  "Respect Natural Daylight",
                  "Keep lights off during playback if natural daylight already meets Target Lux."
                )}
                ${this._renderConfigToggle(
                  "media_learn_prefs",
                  "Learn Manual Media Adjustments",
                  "Average manual brightness tweaks during playback into the preset."
                )}
              `
            : ""}
        </div>

        <div class="room-cfg-card">
          <div class="room-cfg-card-title">🛑 Overrides, Bypasses &amp; Sensor Safeguards</div>
          <div class="room-cfg-info-banner">
            Manual wall-switch and app changes are always detected automatically. Optional switches and helpers below let you view or trigger locks from dashboards and automations.
          </div>

          <div class="room-cfg-two-col">
            <div class="room-cfg-field">
              <span class="room-cfg-label">Override Timeout (min)</span>
              <input
                type="number"
                class="room-cfg-input"
                min="5"
                max="240"
                step="5"
                .value=${String(d.override_timeout_min ?? 60)}
                @input=${(ev) => this._setRoomDraftField("override_timeout_min", Number(ev.target.value))}
              />
            </div>
            <div class="room-cfg-field">
              <span class="room-cfg-label">Lux Sensor Cooldown (s)</span>
              <input
                type="number"
                class="room-cfg-input"
                min="5"
                max="180"
                step="5"
                .value=${String(d.settling_cooldown_sec ?? 45)}
                @input=${(ev) => this._setRoomDraftField("settling_cooldown_sec", Number(ev.target.value))}
              />
            </div>
          </div>

          ${this._renderConfigToggle(
            "ignore_max_brightness_override",
            "Treat 100% Turn-On from Off as Normal On",
            "Prevents standard wall-switch turn-ons from locking manual override."
          )}
          ${this._renderConfigToggle(
            "create_override_switch",
            "Create Built-In Override Switch Entity",
            "Creates switch.<room>_manual_override to view or clear override locks."
          )}
          ${this._renderConfigEntityPicker(
            "manual_override_entity",
            "External Override Helper (Optional)",
            "Existing input_boolean or switch synced two-way with manual override.",
            { domains: ["input_boolean", "switch"] }
          )}
          ${this._renderConfigToggle(
            "create_freeze_switch",
            "Create Built-In Freeze Bypass Switch Entity",
            "Creates switch.<room>_freeze_bypass to pause dimming and hold current state."
          )}
          ${this._renderConfigEntityPicker(
            "bypass_freeze_entities",
            "Freeze Bypass Entities (Optional)",
            "Hold lights at their current state while active (e.g. sleeping in room).",
            { multiple: true }
          )}
          ${this._renderConfigEntityPicker(
            "bypass_off_entities",
            "Force-Off Bypass Entities (Optional)",
            "Pause automation and turn all room lights OFF while active (e.g. Away Mode).",
            { multiple: true }
          )}
          ${this._renderConfigEntityPicker(
            "power_grid_entity",
            "Power Grid Status Entity (Optional)",
            "Halts evaluation while offline so power-restoration spikes don't lock overrides.",
            { domains: ["binary_sensor", "sensor"] }
          )}
        </div>

        <div class="room-cfg-card">
          <div class="room-cfg-card-title">🔔 Visual Notification Light</div>
          ${this._renderConfigToggle(
            "notification_light_enabled",
            "Enable Visual Notification Light",
            "Claims one bulb to show a color alert while other room lights work normally."
          )}
          ${d.notification_light_enabled
            ? html`
                ${this._renderConfigEntityPicker(
                  "notification_trigger_entity",
                  "Notification Trigger Entity",
                  "Entity that triggers the alert when ON or active.",
                  { domains: ["input_boolean", "binary_sensor", "switch", "sensor"], required: true }
                )}
                ${this._renderConfigEntityPicker(
                  "notification_light_entity",
                  "Target Notification Bulb",
                  "Individual fixture or bulb claimed for visual alerts.",
                  { domains: ["light"], required: true }
                )}
                <div class="room-cfg-two-col">
                  <div class="room-cfg-field">
                    <span class="room-cfg-label">Alert Color</span>
                    <input
                      type="color"
                      class="room-cfg-color"
                      .value=${this._rgbToHex(d.notification_color)}
                      @input=${(ev) => this._setRoomDraftField("notification_color", this._hexToRgb(ev.target.value))}
                    />
                  </div>
                  <div class="room-cfg-field">
                    <span class="room-cfg-label">Alert Brightness %</span>
                    <input
                      type="number"
                      class="room-cfg-input"
                      min="1"
                      max="100"
                      step="5"
                      .value=${String(d.notification_brightness_pct ?? 100)}
                      @input=${(ev) => this._setRoomDraftField("notification_brightness_pct", Number(ev.target.value))}
                    />
                  </div>
                </div>
                ${this._renderConfigToggle(
                  "notification_presence_gated",
                  "Presence-Gated (Show Only When Occupied)",
                  "Turns the alert bulb off when the room becomes vacant."
                )}
                ${this._renderConfigEntityPicker(
                  "notification_suppression_entities",
                  "Sleep / Quiet Suppression Entities",
                  "Suppresses the visual alert while active (e.g. sleep mode).",
                  { multiple: true }
                )}
              `
            : ""}
        </div>
      </div>
    `;
  }

  _formatNextEventText(nextEvent) {
    if (!nextEvent) return "";
    const lightLabel = nextEvent.entity_id
      ? this._getLightName(nextEvent.entity_id)
      : "Light";
    const actionState = String(nextEvent.state || "on").toUpperCase();
    let timeText = nextEvent.time ? String(nextEvent.time) : "";
    if (timeText) {
      const parsed = new Date(timeText);
      if (!isNaN(parsed.getTime())) {
        timeText = parsed.toLocaleTimeString([], {
          hour: "numeric",
          minute: "2-digit",
        });
      }
    }
    return timeText
      ? `Next: ${lightLabel} → ${actionState} at ${timeText}`
      : `Next: ${lightLabel} → ${actionState}`;
  }

  _getFallbackHolidayState() {
    const sensorObj = this.hass?.states?.["sensor.active_holiday"];
    const attrs = sensorObj?.attributes || {};
    const stateName =
      sensorObj?.state &&
      sensorObj.state !== "unknown" &&
      sensorObj.state !== "unavailable"
        ? sensorObj.state
        : null;

    let catalog = [];
    if (typeof attrs.holiday_data === "string" && attrs.holiday_data.trim()) {
      try {
        const parsed = JSON.parse(attrs.holiday_data);
        if (parsed && typeof parsed === "object") {
          catalog = Object.entries(parsed).map(([name, info]) => ({
            id: name
              .toLowerCase()
              .replace(/'/g, "")
              .replace(/[^a-z0-9]+/g, "_")
              .replace(/^_+|_+$/g, ""),
            name,
            icon: info?.icon || "mdi:calendar-star",
            phrase: info?.phrase || name,
            theme_color: info?.theme_color || "#b45f06",
            light_mode: "rgb",
            decorations_on: Boolean(info?.decorations_on),
            start_date: "",
            end_date: "",
          }));
        }
      } catch (_err) {
        catalog = [];
      }
    }

    const active = stateName
      ? catalog.find((h) => h.name === stateName) || {
          id: stateName
            .toLowerCase()
            .replace(/'/g, "")
            .replace(/[^a-z0-9]+/g, "_")
            .replace(/^_+|_+$/g, ""),
          name: stateName,
          icon: attrs.current_icon || "mdi:calendar-star",
          phrase: attrs.current_phrase || stateName,
          theme_color: attrs.current_theme || "#b45f06",
          light_mode: attrs.current_effect ? "effect" : attrs.current_scene ? "hue_scene" : "rgb",
          start_date: "",
          end_date: "",
        }
      : null;

    return {
      active_holiday: active,
      participating_lights: Array.isArray(attrs.participating_lights)
        ? attrs.participating_lights
        : [],
      exterior_lights: Array.isArray(attrs.exterior_lights)
        ? attrs.exterior_lights
        : [],
      participating_decorations: Array.isArray(attrs.active_decorations)
        ? attrs.active_decorations
        : [],
      active_decorations: Array.isArray(attrs.active_decorations)
        ? attrs.active_decorations
        : [],
      catalog,
    };
  }

  _openHolidayEditor(holiday = null, ev = null) {
    if (ev) ev.stopPropagation();
    this._fireHaptic("light");
    const isNew = !holiday;
    const h = holiday || {};
    const rawOverrides =
      h.light_overrides && typeof h.light_overrides === "object" ? h.light_overrides : {};
    const clonedOverrides = {};
    Object.entries(rawOverrides).forEach(([lid, ov]) => {
      if (lid && ov && typeof ov === "object") {
        clonedOverrides[lid] = {
          ...ov,
          rgb_color: Array.isArray(ov.rgb_color) ? [...ov.rgb_color] : [255, 140, 0],
        };
      }
    });
    this._editingHolidayId = isNew ? "__new__" : h.id || h.name;
    this._editingHolidayDraft = {
      id: isNew ? "" : h.id || "",
      name: h.name || "",
      enabled: h.enabled !== undefined ? Boolean(h.enabled) : true,
      start_date: h.start_date || "10-01",
      end_date: h.end_date || "10-31",
      icon: h.icon || "mdi:calendar-star",
      phrase: h.phrase || "",
      theme_color: h.theme_color || "#9c4600",
      light_mode: h.light_mode || "rgb",
      hue_scene: h.hue_scene || "",
      dynamic_scene: h.dynamic_scene !== undefined ? Boolean(h.dynamic_scene) : true,
      ha_scene: h.ha_scene || "",
      wled_preset_entity: h.wled_preset_entity || "",
      wled_preset: h.wled_preset || "",
      wled_palette_entity: h.wled_palette_entity || "",
      wled_palette: h.wled_palette || "",
      wled_colors: Array.isArray(h.wled_colors) ? h.wled_colors.map((c) => [...c]) : [],
      effect: h.effect || "",
      fallback_effect: h.fallback_effect || "",
      effect_speed: h.effect_speed ?? null,
      effect_intensity: h.effect_intensity ?? null,
      rgb_color: Array.isArray(h.rgb_color) && h.rgb_color.length >= 3 ? [...h.rgb_color] : [255, 140, 0],
      color_temp_kelvin: Number(h.color_temp_kelvin || 2200),
      brightness_pct: Number(h.brightness_pct ?? 100),
      decorations_on: h.decorations_on !== undefined ? Boolean(h.decorations_on) : true,
      participating_lights: Array.isArray(h.participating_lights) ? [...h.participating_lights] : [],
      participating_decorations: Array.isArray(h.participating_decorations)
        ? [...h.participating_decorations]
        : [],
      light_overrides: clonedOverrides,
    };
    this._expandedHolidayLightOverride = null;
    this._holidayConfigError = null;
    this._confirmDeleteHoliday = false;
    this._openEntityPickerKey = null;
    this._holidayPickerSearch = "";
  }

  _closeHolidayEditor() {
    this._editingHolidayId = null;
    this._editingHolidayDraft = null;
    this._expandedHolidayLightOverride = null;
    this._holidayConfigError = null;
    this._confirmDeleteHoliday = false;
    this._openEntityPickerKey = null;
    this._holidayPickerSearch = "";
  }

  _setHolidayDraftPatch(patch) {
    this._editingHolidayDraft = {
      ...(this._editingHolidayDraft || {}),
      ...patch,
    };
  }

  _setHolidayDraftField(key, value) {
    this._editingHolidayDraft = {
      ...(this._editingHolidayDraft || {}),
      [key]: value,
    };
  }

  _setHolidayLightOverride(lightId, patchOrMode) {
    const d = this._editingHolidayDraft || {};
    const prevAll = d.light_overrides || {};
    const nextAll = { ...prevAll };
    if (patchOrMode === null || patchOrMode?.light_mode === "default") {
      delete nextAll[lightId];
    } else {
      const wsHoliday = this._wsData?.holiday_exterior || {};
      const caps = wsHoliday.light_capabilities?.[lightId] || {};
      const prev = prevAll[lightId] || {};
      const groupPresetEnts = caps.is_group
        ? new Set([
            ...(caps.preset_selects || []),
            ...(caps.playlist_selects || []),
            ...(caps.scene_selects || []),
          ])
        : null;
      const groupPaletteEnts = caps.is_group ? new Set(caps.palette_selects || []) : null;
      const defaultPresetEnt =
        prev.wled_preset_entity && !(groupPresetEnts && groupPresetEnts.has(prev.wled_preset_entity))
          ? prev.wled_preset_entity
          : "";
      const defaultPaletteEnt =
        prev.wled_palette_entity && !(groupPaletteEnts && groupPaletteEnts.has(prev.wled_palette_entity))
          ? prev.wled_palette_entity
          : "";
      nextAll[lightId] = {
        light_mode: prev.light_mode || d.light_mode || "rgb",
        rgb_color: Array.isArray(prev.rgb_color)
          ? [...prev.rgb_color]
          : Array.isArray(d.rgb_color)
          ? [...d.rgb_color]
          : [255, 140, 0],
        color_temp_kelvin: prev.color_temp_kelvin ?? d.color_temp_kelvin ?? 2200,
        brightness_pct: prev.brightness_pct ?? d.brightness_pct ?? 100,
        hue_scene: prev.hue_scene ?? "",
        dynamic_scene: prev.dynamic_scene ?? true,
        ha_scene: prev.ha_scene ?? "",
        wled_preset_entity: defaultPresetEnt,
        wled_preset: prev.wled_preset ?? "",
        wled_palette_entity: defaultPaletteEnt,
        wled_palette: prev.wled_palette ?? "",
        wled_colors: Array.isArray(prev.wled_colors) ? prev.wled_colors.map((c) => [...c]) : [],
        effect: prev.effect ?? "",
        fallback_effect: prev.fallback_effect ?? "",
        effect_speed: prev.effect_speed ?? null,
        effect_intensity: prev.effect_intensity ?? null,
        ...(typeof patchOrMode === "string" ? { light_mode: patchOrMode } : patchOrMode),
      };
    }
    this._editingHolidayDraft = {
      ...d,
      light_overrides: nextAll,
    };
  }

  _getHolidayCandidateLights(draft, wsHoliday) {
    const states = this.hass?.states || {};
    const seed = [
      ...(Array.isArray(draft?.participating_lights) ? draft.participating_lights : []),
      ...(Array.isArray(wsHoliday?.default_lights) ? wsHoliday.default_lights : []),
      ...Object.keys(draft?.light_overrides || {}),
    ];
    const expanded = [];
    const seen = new Set();
    const pushId = (eid) => {
      if (!eid || seen.has(eid)) return;
      seen.add(eid);
      expanded.push(eid);
    };
    seed.forEach((eid) => {
      pushId(eid);
      const members = states[eid]?.attributes?.entity_id;
      if (Array.isArray(members) && members.length > 0) {
        members.forEach((m) => {
          if (typeof m === "string" && m.startsWith("light.")) pushId(m);
        });
      }
    });
    return expanded;
  }

  _getHolidayLightCapabilities(lightId, wsHoliday) {
    const capMap = wsHoliday?.light_capabilities || {};
    const states = this.hass?.states || {};
    if (lightId && capMap[lightId]) {
      return capMap[lightId];
    }
    if (lightId) {
      const st = states[lightId];
      const rawEff = Array.isArray(st?.attributes?.effect_list) ? st.attributes.effect_list : [];
      return {
        effects: rawEff.filter((e) => e && !["none", "off"].includes(String(e).toLowerCase())),
        presets: [],
        palettes: [],
        preset_select: null,
        playlist_select: null,
        scene_select: null,
        palette_select: null,
        speed_number: null,
        intensity_number: null,
      };
    }
    const effects = new Set();
    const presets = new Set();
    const palettes = new Set();
    Object.values(capMap).forEach((c) => {
      (c?.effects || []).forEach((x) => effects.add(x));
      (c?.presets || []).forEach((x) => presets.add(x));
      (c?.palettes || []).forEach((x) => palettes.add(x));
    });
    return {
      effects: [...effects].sort((a, b) => a.localeCompare(b)),
      presets: [...presets],
      palettes: [...palettes],
    };
  }

  _formatHolidayOverrideBadge(ov) {
    if (!ov || !ov.light_mode || ov.light_mode === "default") return "Holiday Default";
    const m = ov.light_mode;
    const pct = ov.brightness_pct ?? 100;
    if (m === "off") return "Keep OFF";
    if (m === "hue_scene") {
      const f = this.hass?.states?.[ov.hue_scene]?.attributes?.friendly_name || ov.hue_scene || "Hue Scene";
      return `Hue: ${f}`;
    }
    if (m === "ha_scene") {
      const f = this.hass?.states?.[ov.ha_scene]?.attributes?.friendly_name || ov.ha_scene || "Scene/Script";
      return `Scene: ${f}`;
    }
    if (m === "wled_preset") return `WLED: ${ov.wled_preset || "Preset"}`;
    if (m === "effect") {
      return ov.wled_palette
        ? `${ov.effect || "FX"} · ${ov.wled_palette}`
        : `FX: ${ov.effect || "Custom"}`;
    }
    if (m === "color_temp") return `${ov.color_temp_kelvin || 2200}K (${pct}%)`;
    const rgb = Array.isArray(ov.rgb_color) ? ov.rgb_color : [255, 140, 0];
    return `RGB (${rgb[0]}, ${rgb[1]}, ${rgb[2]})`;
  }

  _renderHolidayEntityPicker({
    pickerKey,
    label,
    helpText = "",
    value,
    onChange,
    domains = null,
    multiple = false,
    placeholder = "Add entity...",
  }) {
    const isOpen = this._openEntityPickerKey === pickerKey;
    const states = this.hass?.states || {};
    const selectedList = multiple
      ? Array.isArray(value)
        ? value.filter(Boolean)
        : []
      : value
      ? [value]
      : [];

    const query = isOpen ? String(this._holidayPickerSearch || "").trim().toLowerCase() : "";
    const allEntities = Object.values(states)
      .filter((st) => {
        if (!st?.entity_id) return false;
        const dom = st.entity_id.split(".")[0];
        if (domains && domains.length && !domains.includes(dom)) return false;
        if (!query) return true;
        const fname = String(st.attributes?.friendly_name || "").toLowerCase();
        return st.entity_id.toLowerCase().includes(query) || fname.includes(query);
      })
      .sort((a, b) => {
        const an = String(a.attributes?.friendly_name || a.entity_id).toLowerCase();
        const bn = String(b.attributes?.friendly_name || b.entity_id).toLowerCase();
        return an.localeCompare(bn);
      });

    return html`
      <div class="room-cfg-field" @click=${(ev) => ev.stopPropagation()}>
        <span class="room-cfg-label">${label}</span>
        ${helpText ? html`<span class="room-cfg-help">${helpText}</span>` : ""}
        <div class="entity-picker-box">
          ${selectedList.length > 0
            ? html`
                <div class="entity-chip-wrap">
                  ${selectedList.map((eid) => {
                    const st = states[eid];
                    const fname = st?.attributes?.friendly_name || eid;
                    return html`
                      <span class="entity-chip" title=${eid}>
                        <span class="entity-chip-name">${fname}</span>
                        <button
                          type="button"
                          class="entity-chip-remove"
                          @click=${(ev) => {
                            ev.stopPropagation();
                            if (multiple) {
                              onChange(selectedList.filter((x) => x !== eid));
                            } else {
                              onChange("");
                            }
                          }}
                        >
                          ✕
                        </button>
                      </span>
                    `;
                  })}
                </div>
              `
            : ""}

          <button
            type="button"
            class="entity-picker-trigger"
            @click=${(ev) => {
              ev.stopPropagation();
              this._holidayPickerSearch = "";
              this._openEntityPickerKey = isOpen ? null : pickerKey;
            }}
          >
            <span>${selectedList.length > 0 ? (multiple ? placeholder : "Change entity...") : placeholder}</span>
            <ha-icon icon=${isOpen ? "mdi:chevron-up" : "mdi:chevron-down"} style="--mdc-icon-size:16px;"></ha-icon>
          </button>

          ${isOpen
            ? html`
                <div class="entity-picker-dropdown">
                  <input
                    type="text"
                    class="entity-picker-search"
                    placeholder="Search entities by name or ID..."
                    .value=${this._holidayPickerSearch || ""}
                    @input=${(ev) => {
                      this._holidayPickerSearch = ev.target.value;
                    }}
                    @click=${(ev) => ev.stopPropagation()}
                  />
                  <div class="entity-picker-list thin-scroll">
                    ${allEntities.length === 0
                      ? html`<div class="entity-picker-empty">No matching entities found</div>`
                      : allEntities.slice(0, 80).map((st) => {
                          const isPicked = selectedList.includes(st.entity_id);
                          return html`
                            <button
                              type="button"
                              class="entity-picker-option ${isPicked ? "picked" : ""}"
                              @click=${(ev) => {
                                ev.stopPropagation();
                                if (multiple) {
                                  if (isPicked) {
                                    onChange(selectedList.filter((x) => x !== st.entity_id));
                                  } else {
                                    onChange([...selectedList, st.entity_id]);
                                  }
                                } else {
                                  onChange(st.entity_id);
                                  this._openEntityPickerKey = null;
                                  this._holidayPickerSearch = "";
                                }
                              }}
                            >
                              <span style="text-align:left;overflow:hidden;text-overflow:ellipsis;white-space:nowrap;">
                                <strong>${st.attributes?.friendly_name || st.entity_id}</strong>
                                <span style="opacity:0.65;font-size:10.5px;margin-left:5px;">${st.entity_id}</span>
                              </span>
                              <span style="font-size:10.5px;opacity:0.75;">${isPicked ? "✓" : st.state}</span>
                            </button>
                          `;
                        })}
                  </div>
                </div>
              `
            : ""}
        </div>
      </div>
    `;
  }

  _renderHolidayModeInputs(
    cfgObj,
    onFieldChange,
    targetLightId = null,
    scopeKey = "base",
    wsHoliday = {},
    options = {}
  ) {
    const isOverride = Boolean(targetLightId);
    const mode = cfgObj.light_mode || (isOverride ? "default" : "rgb");
    const caps = this._getHolidayLightCapabilities(targetLightId, wsHoliday);
    const onBatchChange =
      typeof options.onBatchChange === "function"
        ? options.onBatchChange
        : (patch) => {
            Object.entries(patch).forEach(([k, v]) => onFieldChange(k, v));
          };
    const holidayIdHint = String(options.holidayId || this._editingHolidayDraft?.id || "").trim().toLowerCase();
    const isBaselineContext = Boolean(options.isBaseline);

    const modeChoices = isBaselineContext
      ? [
          { id: "default", label: "Global Baseline" },
          { id: "color_temp", label: "Warm White (K)" },
          { id: "rgb", label: "RGB Color" },
          { id: "effect", label: "WLED Effect" },
          { id: "wled_preset", label: "WLED Preset" },
          { id: "off", label: "Keep OFF" },
        ]
      : isOverride
      ? [
          { id: "default", label: "Holiday Default" },
          { id: "rgb", label: "RGB Color" },
          { id: "hue_scene", label: "Hue Scene" },
          { id: "wled_preset", label: "WLED / Soffit" },
          { id: "ha_scene", label: "HA / Tuya Scene" },
          { id: "effect", label: "WLED / FX" },
          { id: "color_temp", label: "White (K)" },
          { id: "off", label: "Keep OFF" },
        ]
      : [
          { id: "rgb", label: "RGB Color" },
          { id: "hue_scene", label: "Hue Scene" },
          { id: "wled_preset", label: "WLED / Soffit" },
          { id: "ha_scene", label: "HA / Tuya Scene" },
          { id: "effect", label: "WLED / FX" },
          { id: "color_temp", label: "White (K)" },
        ];

    const presetSelectEntity =
      cfgObj.wled_preset_entity ||
      caps.preset_select ||
      caps.playlist_select ||
      caps.scene_select ||
      "";
    const dynamicPresets = Array.isArray(
      presetSelectEntity && this.hass?.states?.[presetSelectEntity]?.attributes?.options
    )
      ? this.hass.states[presetSelectEntity].attributes.options
      : caps.presets || [];

    const paletteSelectEntity = cfgObj.wled_palette_entity || caps.palette_select || "";
    const dynamicPalettes = Array.isArray(
      paletteSelectEntity && this.hass?.states?.[paletteSelectEntity]?.attributes?.options
    )
      ? this.hass.states[paletteSelectEntity].attributes.options
      : caps.palettes || [];

    const effectsList = caps.effects || [];
    const effSearch = this._wledEffectSearch?.[scopeKey] || "";
    const palSearch = this._wledPaletteSearch?.[scopeKey] || "";
    const filteredEffects = this._filterWledOptions(effectsList, CURATED_WLED_EFFECTS, effSearch, 18);
    const filteredPalettes = this._filterWledOptions(dynamicPalettes, CURATED_WLED_PALETTES, palSearch, 16);

    const allThemes = this._getWledHolidayThemes();
    const showAllThemes = Boolean(this._showAllWledThemes?.[scopeKey]);
    const matchingThemes = isBaselineContext
      ? allThemes.filter((t) => Array.isArray(t.holiday_ids) && t.holiday_ids.includes("everyday"))
      : holidayIdHint
      ? allThemes.filter((t) => Array.isArray(t.holiday_ids) && t.holiday_ids.includes(holidayIdHint))
      : [];
    const visibleThemes =
      showAllThemes || matchingThemes.length === 0
        ? allThemes
        : matchingThemes;
    const isWledCapable = Boolean(
      caps.is_wled ||
        caps.palette_select ||
        caps.speed_number ||
        caps.intensity_number ||
        effectsList.length > 20 ||
        dynamicPalettes.length > 0
    );

    const applyThemeToEditor = (theme) => {
      const patch = {
        light_mode: theme.light_mode || "effect",
        brightness_pct: theme.brightness_pct ?? 100,
      };
      if (theme.light_mode === "color_temp") {
        patch.color_temp_kelvin = theme.color_temp_kelvin || 2700;
        patch.effect = "";
        patch.wled_palette = "";
        patch.wled_colors = [];
      } else {
        patch.effect = theme.effect || "";
        patch.wled_palette = theme.wled_palette || "";
        if (theme.effect_speed != null) patch.effect_speed = theme.effect_speed;
        if (theme.effect_intensity != null) patch.effect_intensity = theme.effect_intensity;
        if (Array.isArray(theme.rgb_color)) patch.rgb_color = [...theme.rgb_color];
        patch.wled_colors = Array.isArray(theme.wled_colors)
          ? theme.wled_colors.map((c) => [...c])
          : [];
      }
      onBatchChange(patch);
    };

    return html`
      <div class="holiday-mode-wrap">
        <div class="holiday-mode-grid">
          ${modeChoices.map(
            (mc) => html`
              <button
                type="button"
                class="segmented-mode-btn ${mode === mc.id ? "active" : ""}"
                @click=${() => onFieldChange("light_mode", mc.id)}
              >
                <ha-ripple></ha-ripple>
                ${mc.label}
              </button>
            `
          )}
        </div>

        ${isOverride && isWledCapable && !isBaselineContext && visibleThemes.length > 0
          ? html`
              <div class="room-cfg-field wled-theme-bar-box">
                <div class="wled-group-head">
                  <span class="room-cfg-label">
                    ✨ Quick WLED Holiday Themes${matchingThemes.length > 0 && !showAllThemes ? " (Recommended)" : ""}
                  </span>
                  ${matchingThemes.length > 0 && allThemes.length > matchingThemes.length
                    ? html`
                        <button
                          type="button"
                          class="wled-inline-link"
                          @click=${() => {
                            this._showAllWledThemes = {
                              ...this._showAllWledThemes,
                              [scopeKey]: !showAllThemes,
                            };
                          }}
                        >
                          ${showAllThemes ? "Holiday Only" : `All Themes (${allThemes.length})`}
                        </button>
                      `
                    : ""}
                </div>
                <div class="wled-theme-cards-grid">
                  ${visibleThemes.map((t) => {
                    const isSelected =
                      mode === (t.light_mode || "effect") &&
                      (t.light_mode === "color_temp"
                        ? Number(cfgObj.color_temp_kelvin) === Number(t.color_temp_kelvin)
                        : String(cfgObj.effect || "").toLowerCase() === String(t.effect || "").toLowerCase() &&
                          String(cfgObj.wled_palette || "").toLowerCase() === String(t.wled_palette || "").toLowerCase());
                    const tColors =
                      Array.isArray(t.colors) && t.colors.length > 0
                        ? t.colors
                        : this._getWledPaletteMeta(t.wled_palette).colors;
                    const tGrad = this._buildWledGradientCss(tColors);
                    const tMeta =
                      t.light_mode === "color_temp"
                        ? `${t.color_temp_kelvin || 2700}K Solid`
                        : `${t.effect || "FX"}${t.wled_palette ? ` · ${t.wled_palette}` : ""}`;
                    return html`
                      <button
                        type="button"
                        class="wled-theme-card-btn ${isSelected ? "active" : ""}"
                        @click=${() => applyThemeToEditor(t)}
                        title=${t.description || t.name}
                      >
                        <span class="wled-theme-card-bar" style="background:${tGrad};"></span>
                        <span class="wled-theme-card-name">${t.name}</span>
                        <span class="wled-theme-card-sub">${tMeta}</span>
                        ${t.description
                          ? html`<span class="wled-theme-card-desc">${t.description}</span>`
                          : ""}
                      </button>
                    `;
                  })}
                </div>
              </div>
            `
          : ""}

        ${isWledCapable && (mode === "effect" || mode === "color_temp" || mode === "rgb")
          ? this._renderWledLookPreview({
              mode,
              effect: cfgObj.effect || (mode === "effect" ? "" : "Solid"),
              palette: cfgObj.wled_palette || "Default",
              speed: cfgObj.effect_speed,
              intensity: cfgObj.effect_intensity,
              kelvin: cfgObj.color_temp_kelvin || 2700,
              rgb: cfgObj.rgb_color || null,
              wledColors: cfgObj.wled_colors || null,
              brightness: cfgObj.brightness_pct ?? 100,
            })
          : ""}

        ${mode === "default"
          ? html`
              <div class="room-cfg-info-banner">
                ${isBaselineContext
                  ? "Inherits the global Exterior Dusk-to-Dawn warm white baseline above. Pick Warm White (K), WLED Effect, or Keep OFF to customize this fixture independently."
                  : "Inherits the holiday's default look above. Choose any other mode to customize this light independently."}
              </div>
            `
          : mode === "off"
          ? html`
              <div class="room-cfg-info-banner">
                ${isBaselineContext
                  ? "Keeps this light OFF on regular non-holiday nights (only activates during scheduled holidays)."
                  : "Explicitly keeps this light turned OFF when this holiday runs (for example, keeping security floods off during Halloween)."}
              </div>
            `
          : html`
              ${mode === "rgb"
                ? html`
                    <div class="room-cfg-two-col">
                      <div class="room-cfg-field">
                        <span class="room-cfg-label">Solid RGB Color</span>
                        <input
                          type="color"
                          class="room-cfg-color"
                          .value=${this._rgbToHex(cfgObj.rgb_color || [255, 140, 0])}
                          @input=${(ev) => onFieldChange("rgb_color", this._hexToRgb(ev.target.value))}
                        />
                      </div>
                      <div class="room-cfg-field">
                        <span class="room-cfg-label">RGB Triplet</span>
                        <span class="room-cfg-help" style="padding-top:8px;font-weight:600;">
                          ${JSON.stringify(cfgObj.rgb_color || [255, 140, 0])}
                        </span>
                      </div>
                    </div>
                  `
                : ""}

              ${mode === "color_temp"
                ? html`
                    <div class="room-cfg-field">
                      <div class="room-cfg-slider-head">
                        <span class="room-cfg-label">Color Temperature (Kelvin)</span>
                        <span class="room-cfg-val">${cfgObj.color_temp_kelvin || 2700}K</span>
                      </div>
                      <input
                        type="range"
                        class="room-cfg-range"
                        min="2000"
                        max="6500"
                        step="100"
                        .value=${String(cfgObj.color_temp_kelvin || 2700)}
                        @input=${(ev) => onFieldChange("color_temp_kelvin", Number(ev.target.value))}
                      />
                      <div class="holiday-chip-pick-row" style="margin-top:4px;">
                        ${[
                          { k: 2000, label: "2000K Candle" },
                          { k: 2700, label: "2700K Warm Arch" },
                          { k: 3000, label: "3000K Soft White" },
                          { k: 4000, label: "4000K Neutral" },
                        ].map(
                          (kp) => html`
                            <button
                              type="button"
                              class="holiday-mini-chip ${Number(cfgObj.color_temp_kelvin || 2700) === kp.k ? "active" : ""}"
                              @click=${() => onFieldChange("color_temp_kelvin", kp.k)}
                            >
                              ${kp.label}
                            </button>
                          `
                        )}
                      </div>
                      <span class="room-cfg-help">
                        Automatically clamps to fixture Kelvin range and resets animated WLED effects &amp; palettes back to Solid.
                      </span>
                    </div>
                  `
                : ""}

              ${mode === "hue_scene"
                ? html`
                    ${this._renderHolidayEntityPicker({
                      pickerKey: `hol_${scopeKey}_hue_scene`,
                      label: "Philips Hue Scene Entity",
                      helpText: "Activated dynamically via hue.activate_scene when available.",
                      value: cfgObj.hue_scene || "",
                      onChange: (val) => onFieldChange("hue_scene", val),
                      domains: ["scene"],
                      placeholder: "Select Hue scene...",
                    })}
                    <div class="room-cfg-toggle-row">
                      <div class="room-cfg-toggle-text">
                        <span class="room-cfg-label">Dynamic Palette Loop</span>
                        <span class="room-cfg-help">Animate colors smoothly through the Hue scene palette.</span>
                      </div>
                      <button
                        type="button"
                        class="cfg-switch-pill ${cfgObj.dynamic_scene !== false ? "on" : ""}"
                        @click=${() => onFieldChange("dynamic_scene", cfgObj.dynamic_scene === false)}
                      >
                        <span class="cfg-switch-knob"></span>
                      </button>
                    </div>
                    <div class="room-cfg-field">
                      <span class="room-cfg-label">Optional Fallback Bulb Effect (Non-Hue Lights)</span>
                      <input
                        type="text"
                        class="room-cfg-input"
                        placeholder="e.g. fire, candle"
                        .value=${cfgObj.fallback_effect || ""}
                        @input=${(ev) => onFieldChange("fallback_effect", ev.target.value)}
                      />
                    </div>
                  `
                : ""}

              ${mode === "ha_scene"
                ? html`
                    <div class="room-cfg-info-banner">
                      Ideal for Tuya / Smart Life Tap-to-Run scenes (e.g. Lumary 3 stock app mode) or any multi-device Home Assistant Scene / Script.
                    </div>
                    ${this._renderHolidayEntityPicker({
                      pickerKey: `hol_${scopeKey}_ha_scene`,
                      label: "Home Assistant Scene, Tuya Tap-to-Run, or Script",
                      value: cfgObj.ha_scene || "",
                      onChange: (val) => onFieldChange("ha_scene", val),
                      domains: ["scene", "script"],
                      placeholder: "Select scene.* or script.*...",
                    })}
                  `
                : ""}

              ${mode === "wled_preset"
                ? html`
                    <div class="room-cfg-info-banner">
                      ${presetSelectEntity
                        ? html`Detected preset controller <strong>${presetSelectEntity}</strong>.`
                        : "Enter the exact WLED Preset or Playlist name from your WLED controller."}
                    </div>
                    ${dynamicPresets.length > 0
                      ? html`
                          <div class="room-cfg-field">
                            <span class="room-cfg-label">Discovered Presets / Playlists</span>
                            <div class="holiday-chip-pick-row">
                              ${dynamicPresets.slice(0, 30).map(
                                (p) => html`
                                  <button
                                    type="button"
                                    class="holiday-mini-chip ${cfgObj.wled_preset === p ? "active" : ""}"
                                    @click=${() => onFieldChange("wled_preset", p)}
                                  >
                                    ${p}
                                  </button>
                                `
                              )}
                            </div>
                          </div>
                        `
                      : ""}
                    <div class="room-cfg-field">
                      <span class="room-cfg-label">Preset / Playlist Name</span>
                      <input
                        type="text"
                        class="room-cfg-input"
                        placeholder="Exact preset name (e.g. Halloween Chase)"
                        .value=${cfgObj.wled_preset || ""}
                        @input=${(ev) => onFieldChange("wled_preset", ev.target.value)}
                      />
                    </div>
                    ${this._renderHolidayEntityPicker({
                      pickerKey: `hol_${scopeKey}_wled_preset_ent`,
                      label: "WLED Preset Select Entity (Optional Override)",
                      helpText: "Auto-discovered across single lights and WLED groups if left blank.",
                      value: cfgObj.wled_preset_entity || "",
                      onChange: (val) => onFieldChange("wled_preset_entity", val),
                      domains: ["select"],
                      placeholder: presetSelectEntity || "Auto-detect from light...",
                    })}
                  `
                : ""}

              ${mode === "effect"
                ? html`
                    ${effectsList.length > 0
                      ? html`
                          <div class="room-cfg-field">
                            <div class="wled-group-head">
                              <span class="room-cfg-label">Animations / Effects (${effectsList.length})</span>
                              <input
                                type="search"
                                class="wled-search-input"
                                placeholder="Search all ${effectsList.length} effects..."
                                .value=${effSearch}
                                @input=${(ev) => {
                                  this._wledEffectSearch = {
                                    ...this._wledEffectSearch,
                                    [scopeKey]: ev.target.value,
                                  };
                                }}
                              />
                            </div>
                            <div class="holiday-chip-pick-row wled-picker-scroll thin-scroll">
                              ${filteredEffects.length > 0
                                ? filteredEffects.map((eff) => {
                                    const em = this._getWledEffectMeta(eff);
                                    return html`
                                      <button
                                        type="button"
                                        class="holiday-mini-chip wled-fx-chip ${cfgObj.effect === eff ? "active" : ""}"
                                        @click=${() => onFieldChange("effect", eff)}
                                        title="${eff} (${em.tag}): ${em.desc}"
                                      >
                                        <span>${eff}</span>
                                        <span class="wled-chip-mini-tag">${em.tag}</span>
                                      </button>
                                    `;
                                  })
                                : html`<span class="wled-empty-note">No matching effects</span>`}
                            </div>
                          </div>
                        `
                      : ""}
                    <div class="room-cfg-field">
                      <span class="room-cfg-label">Effect Name</span>
                      <input
                        type="text"
                        class="room-cfg-input"
                        placeholder="e.g. Twinklefox, Fire 2012, Fireworks Starburst, Colorwaves"
                        .value=${cfgObj.effect || ""}
                        @input=${(ev) => onFieldChange("effect", ev.target.value)}
                      />
                    </div>
                    ${dynamicPalettes.length > 0 || cfgObj.wled_palette
                      ? html`
                          <div class="room-cfg-field">
                            <div class="wled-group-head">
                              <span class="room-cfg-label">WLED Color Palette (${dynamicPalettes.length})</span>
                              ${dynamicPalettes.length > 0
                                ? html`
                                    <input
                                      type="search"
                                      class="wled-search-input"
                                      placeholder="Search palettes..."
                                      .value=${palSearch}
                                      @input=${(ev) => {
                                        this._wledPaletteSearch = {
                                          ...this._wledPaletteSearch,
                                          [scopeKey]: ev.target.value,
                                        };
                                      }}
                                    />
                                  `
                                : ""}
                            </div>
                            ${dynamicPalettes.length > 0
                              ? html`
                                  <div class="holiday-chip-pick-row wled-picker-scroll thin-scroll">
                                    ${filteredPalettes.length > 0
                                      ? filteredPalettes.map((pal) => {
                                          const pm = this._getWledPaletteMeta(pal, cfgObj.rgb_color);
                                          return html`
                                            <button
                                              type="button"
                                              class="holiday-mini-chip wled-theme-chip ${cfgObj.wled_palette === pal ? "active" : ""}"
                                              @click=${() => onFieldChange("wled_palette", pal)}
                                              title="${pal}: ${pm.desc}"
                                            >
                                              <span class="wled-grad-pill" style="background:${this._buildWledGradientCss(pm.colors)};"></span>
                                              <span>${pal}</span>
                                            </button>
                                          `;
                                        })
                                      : html`<span class="wled-empty-note">No matching palettes</span>`}
                                  </div>
                                `
                              : ""}
                            <input
                              type="text"
                              class="room-cfg-input"
                              placeholder="Optional WLED palette (e.g. * Colors 1&2, * Colors Only, C9 New)"
                              .value=${cfgObj.wled_palette || ""}
                              @input=${(ev) => onFieldChange("wled_palette", ev.target.value)}
                            />
                          </div>
                        `
                      : ""}
                    ${isWledCapable &&
                    ((Array.isArray(cfgObj.wled_colors) && cfgObj.wled_colors.length > 0) ||
                      this._getWledEffectMeta(cfgObj.effect).tag === "Color Slot" ||
                      String(cfgObj.wled_palette || "").startsWith("*"))
                      ? (() => {
                          const slots = [
                            Array.isArray(cfgObj.wled_colors?.[0]) ? cfgObj.wled_colors[0] : (cfgObj.rgb_color || [255, 0, 0]),
                            Array.isArray(cfgObj.wled_colors?.[1]) ? cfgObj.wled_colors[1] : [0, 220, 0],
                            Array.isArray(cfgObj.wled_colors?.[2]) ? cfgObj.wled_colors[2] : [0, 0, 0],
                          ];
                          const slot3On = slots[2][0] + slots[2][1] + slots[2][2] > 0;
                          const updateSlot = (idx, rgbArr) => {
                            const next = slots.map((s) => [...s]);
                            next[idx] = rgbArr;
                            onBatchChange({ wled_colors: next, rgb_color: [...next[0]] });
                          };
                          return html`
                            <div class="room-cfg-field wled-slots-card">
                              <div class="wled-group-head">
                                <span class="room-cfg-label">WLED Color Slots (Exact Colors — No Bleed)</span>
                                ${Array.isArray(cfgObj.wled_colors) && cfgObj.wled_colors.length > 0
                                  ? html`
                                      <button
                                        type="button"
                                        class="wled-inline-link"
                                        @click=${() => onFieldChange("wled_colors", [])}
                                      >
                                        Clear Slots
                                      </button>
                                    `
                                  : ""}
                              </div>
                              <div class="wled-color-slots-grid">
                                <div class="wled-color-slot-box">
                                  <span class="room-cfg-help">Color 1 (Primary)</span>
                                  <input
                                    type="color"
                                    class="room-cfg-color"
                                    .value=${this._rgbToHex(slots[0])}
                                    @input=${(ev) => updateSlot(0, this._hexToRgb(ev.target.value))}
                                  />
                                </div>
                                <div class="wled-color-slot-box">
                                  <span class="room-cfg-help">Color 2 (Secondary)</span>
                                  <input
                                    type="color"
                                    class="room-cfg-color"
                                    .value=${this._rgbToHex(slots[1])}
                                    @input=${(ev) => updateSlot(1, this._hexToRgb(ev.target.value))}
                                  />
                                </div>
                                <div class="wled-color-slot-box">
                                  <div class="wled-group-head">
                                    <span class="room-cfg-help">Color 3</span>
                                    <button
                                      type="button"
                                      class="wled-inline-link"
                                      @click=${() => updateSlot(2, slot3On ? [0, 0, 0] : [255, 235, 200])}
                                    >
                                      ${slot3On ? "Off" : "Add"}
                                    </button>
                                  </div>
                                  ${slot3On
                                    ? html`
                                        <input
                                          type="color"
                                          class="room-cfg-color"
                                          .value=${this._rgbToHex(slots[2])}
                                          @input=${(ev) => updateSlot(2, this._hexToRgb(ev.target.value))}
                                        />
                                      `
                                    : html`<span class="wled-slot-off-pill">Unused (2-Color)</span>`}
                                </div>
                              </div>
                            </div>
                          `;
                        })()
                      : ""}
                    ${isWledCapable || cfgObj.effect_speed != null || cfgObj.effect_intensity != null
                      ? html`
                          <div class="room-cfg-two-col">
                            <div class="room-cfg-field">
                              <div class="room-cfg-slider-head">
                                <span class="room-cfg-label">Effect Speed</span>
                                <span class="room-cfg-val">
                                  ${cfgObj.effect_speed != null
                                    ? `${Math.round((Number(cfgObj.effect_speed) / 255) * 100)}% (${cfgObj.effect_speed})`
                                    : "Default"}
                                </span>
                              </div>
                              <input
                                type="range"
                                class="room-cfg-range"
                                min="0"
                                max="255"
                                step="5"
                                .value=${String(cfgObj.effect_speed ?? 128)}
                                @input=${(ev) => onFieldChange("effect_speed", Number(ev.target.value))}
                              />
                            </div>
                            <div class="room-cfg-field">
                              <div class="room-cfg-slider-head">
                                <span class="room-cfg-label">Effect Intensity</span>
                                <span class="room-cfg-val">
                                  ${cfgObj.effect_intensity != null
                                    ? `${Math.round((Number(cfgObj.effect_intensity) / 255) * 100)}% (${cfgObj.effect_intensity})`
                                    : "Default"}
                                </span>
                              </div>
                              <input
                                type="range"
                                class="room-cfg-range"
                                min="0"
                                max="255"
                                step="5"
                                .value=${String(cfgObj.effect_intensity ?? 128)}
                                @input=${(ev) => onFieldChange("effect_intensity", Number(ev.target.value))}
                              />
                            </div>
                          </div>
                        `
                      : ""}
                  `
                : ""}

              <div class="room-cfg-field">
                <div class="room-cfg-slider-head">
                  <span class="room-cfg-label">Brightness (%)</span>
                  <span class="room-cfg-val">${cfgObj.brightness_pct ?? 100}%</span>
                </div>
                <input
                  type="range"
                  class="room-cfg-range"
                  min="1"
                  max="100"
                  step="1"
                  .value=${String(cfgObj.brightness_pct ?? 100)}
                  @input=${(ev) => onFieldChange("brightness_pct", Number(ev.target.value))}
                />
              </div>

              ${isOverride && targetLightId && isWledCapable
                ? html`
                    <div style="display:flex;justify-content:flex-end;">
                      <button
                        type="button"
                        class="secondary-action-btn"
                        @click=${(ev) => this._applyWledThemeLive(targetLightId, cfgObj, ev)}
                      >
                        <ha-icon icon="mdi:play-circle-outline" style="--mdc-icon-size:15px;"></ha-icon>
                        <span>Test Live on Fixture</span>
                      </button>
                    </div>
                  `
                : ""}
            `}
      </div>
    `;
  }

  async _saveHoliday(andPreview = false) {
    if (!this.hass || !this._editingHolidayDraft || this._savingHoliday) return;
    this._savingHoliday = true;
    this._holidayConfigError = null;
    try {
      const res = await this.hass.callWS({
        type: `${ENGINE_DOMAIN}/save_holiday`,
        holiday: this._editingHolidayDraft,
      });
      if (andPreview && res?.holiday_id) {
        await this.hass.callWS({
          type: `${ENGINE_DOMAIN}/preview_holiday`,
          holiday_id: res.holiday_id,
          duration_sec: 60,
        });
      }
      this._fireHaptic("success");
      this._showToast(andPreview ? "Holiday saved & previewing (60s)" : "Holiday saved");
      this._closeHolidayEditor();
      if (!this._wsUnsub) {
        await this._fetchFallbackData();
      }
    } catch (err) {
      this._holidayConfigError = err?.message || "Failed to save holiday configuration.";
    } finally {
      this._savingHoliday = false;
    }
  }

  async _deleteHoliday() {
    if (!this.hass || !this._editingHolidayDraft?.id || this._savingHoliday) return;
    if (!this._confirmDeleteHoliday) {
      this._confirmDeleteHoliday = true;
      return;
    }
    this._savingHoliday = true;
    this._holidayConfigError = null;
    try {
      await this.hass.callWS({
        type: `${ENGINE_DOMAIN}/delete_holiday`,
        holiday_id: this._editingHolidayDraft.id,
      });
      this._fireHaptic("success");
      this._showToast("Holiday deleted");
      this._closeHolidayEditor();
      if (!this._wsUnsub) {
        await this._fetchFallbackData();
      }
    } catch (err) {
      this._holidayConfigError = err?.message || "Failed to delete holiday.";
    } finally {
      this._savingHoliday = false;
    }
  }

  _renderHolidayEditorView() {
    const d = this._editingHolidayDraft || {};
    const wsHoliday = this._wsData?.holiday_exterior || {};
    const states = this.hass?.states || {};
    const isNew = this._editingHolidayId === "__new__" || !d.id;
    const candidateLights = this._getHolidayCandidateLights(d, wsHoliday);
    const overrides = d.light_overrides || {};
    const activeOverrideCount = Object.values(overrides).filter(
      (ov) => ov && ov.light_mode && ov.light_mode !== "default"
    ).length;

    return html`
      <div class="room-config-topbar">
        <button type="button" class="secondary-action-btn" @click=${() => this._closeHolidayEditor()}>
          <ha-icon icon="mdi:arrow-left" style="--mdc-icon-size:15px;"></ha-icon>
          <span>Back</span>
        </button>
        <div class="room-config-title-wrap">
          <span class="room-config-title">${isNew ? "New Holiday" : d.name || "Edit Holiday"}</span>
          <span class="room-config-sub">${activeOverrideCount} per-light override(s)</span>
        </div>
        <div style="display:flex;gap:6px;align-items:center;">
          ${!isNew
            ? html`
                <button
                  type="button"
                  class="holiday-delete-btn ${this._confirmDeleteHoliday ? "confirm" : ""}"
                  ?disabled=${this._savingHoliday}
                  @click=${() => this._deleteHoliday()}
                >
                  ${this._confirmDeleteHoliday ? "Confirm Delete" : "Delete"}
                </button>
              `
            : ""}
          <button
            type="button"
            class="secondary-action-btn"
            ?disabled=${this._savingHoliday}
            @click=${() => this._saveHoliday(true)}
          >
            Save &amp; Test 60s
          </button>
          <button
            type="button"
            class="primary-action-btn"
            ?disabled=${this._savingHoliday}
            @click=${() => this._saveHoliday(false)}
          >
            ${this._savingHoliday ? "Saving..." : "Save"}
          </button>
        </div>
      </div>

      ${this._holidayConfigError
        ? html`<div class="room-cfg-error">${this._holidayConfigError}</div>`
        : ""}

      <div class="modal-scroll-area thin-scroll room-cfg-scroll">
        <div class="room-cfg-card">
          <div class="room-cfg-card-title">📅 Schedule &amp; Holiday Identity</div>
          <div class="room-cfg-two-col">
            <div class="room-cfg-field">
              <span class="room-cfg-label">Holiday Name</span>
              <input
                type="text"
                class="room-cfg-input"
                placeholder="e.g. Halloween"
                .value=${d.name || ""}
                @input=${(ev) => this._setHolidayDraftField("name", ev.target.value)}
              />
            </div>
            <div class="room-cfg-field">
              <span class="room-cfg-label">Card Badge / Phrase</span>
              <input
                type="text"
                class="room-cfg-input"
                placeholder="e.g. Spooky Glow"
                .value=${d.phrase || ""}
                @input=${(ev) => this._setHolidayDraftField("phrase", ev.target.value)}
              />
            </div>
          </div>

          <div class="room-cfg-two-col">
            <div class="room-cfg-field">
              <span class="room-cfg-label">Start Date (MM-DD)</span>
              <input
                type="text"
                class="room-cfg-input"
                placeholder="10-01"
                .value=${d.start_date || ""}
                @input=${(ev) => this._setHolidayDraftField("start_date", ev.target.value)}
              />
            </div>
            <div class="room-cfg-field">
              <span class="room-cfg-label">End Date (MM-DD)</span>
              <input
                type="text"
                class="room-cfg-input"
                placeholder="10-31"
                .value=${d.end_date || ""}
                @input=${(ev) => this._setHolidayDraftField("end_date", ev.target.value)}
              />
            </div>
          </div>

          <div class="room-cfg-two-col">
            <div class="room-cfg-field">
              <span class="room-cfg-label">MDI Icon</span>
              <input
                type="text"
                class="room-cfg-input"
                .value=${d.icon || "mdi:calendar-star"}
                @input=${(ev) => this._setHolidayDraftField("icon", ev.target.value)}
              />
            </div>
            <div class="room-cfg-field">
              <span class="room-cfg-label">UI Theme Accent Color</span>
              <input
                type="color"
                class="room-cfg-color"
                .value=${d.theme_color || "#9c4600"}
                @input=${(ev) => this._setHolidayDraftField("theme_color", ev.target.value)}
              />
            </div>
          </div>

          <div class="room-cfg-toggle-row">
            <div class="room-cfg-toggle-text">
              <span class="room-cfg-label">Holiday Enabled</span>
              <span class="room-cfg-help">Allow this holiday to run automatically on its scheduled dates.</span>
            </div>
            <button
              type="button"
              class="cfg-switch-pill ${d.enabled !== false ? "on" : ""}"
              @click=${() => this._setHolidayDraftField("enabled", d.enabled === false)}
            >
              <span class="cfg-switch-knob"></span>
            </button>
          </div>

          <div class="room-cfg-toggle-row">
            <div class="room-cfg-toggle-text">
              <span class="room-cfg-label">Turn On Holiday Decorations / Plugs</span>
              <span class="room-cfg-help">Activate exterior decoration switches during Dusk-to-Dawn for this holiday.</span>
            </div>
            <button
              type="button"
              class="cfg-switch-pill ${d.decorations_on !== false ? "on" : ""}"
              @click=${() => this._setHolidayDraftField("decorations_on", d.decorations_on === false)}
            >
              <span class="cfg-switch-knob"></span>
            </button>
          </div>
        </div>

        <div class="room-cfg-card">
          <div class="room-cfg-card-title">🎨 Holiday Default Look</div>
          <span class="room-cfg-help">
            Applied to all participating lights unless overridden for an individual fixture below.
          </span>
          ${this._renderHolidayModeInputs(
            d,
            (key, val) => this._setHolidayDraftField(key, val),
            null,
            "default",
            wsHoliday,
            {
              onBatchChange: (patch) => this._setHolidayDraftPatch(patch),
              holidayId: d.id || "",
            }
          )}
        </div>

        <div class="room-cfg-card">
          <div class="room-cfg-card-title">💡 Participating Lights &amp; Smart Plugs</div>
          ${this._renderHolidayEntityPicker({
            pickerKey: "hol_participating_lights",
            label: "Participating Holiday Lights",
            helpText: "Optional override. Leave empty to use your default exterior/holiday lights.",
            value: d.participating_lights || [],
            onChange: (val) => this._setHolidayDraftField("participating_lights", val),
            domains: ["light"],
            multiple: true,
            placeholder: "Use global default holiday lights (or pick specific lights)...",
          })}
          ${this._renderHolidayEntityPicker({
            pickerKey: "hol_participating_decos",
            label: "Participating Decoration Switches",
            helpText: "Optional override. Leave empty to use your default exterior decoration switches.",
            value: d.participating_decorations || [],
            onChange: (val) => this._setHolidayDraftField("participating_decorations", val),
            domains: ["switch", "input_boolean"],
            multiple: true,
            placeholder: "Use global default decoration switches...",
          })}
        </div>

        <div class="room-cfg-card">
          <div class="room-cfg-card-title">
            ✨ Per-Light Customizations (${activeOverrideCount} Active)
          </div>
          <span class="room-cfg-help">
            Give each fixture its own look—for example, Porch on a Hue Flame scene or orange, Side Sconce purple RGB, and Lumary 3 Soffit on a WLED preset or Tuya scene.
          </span>

          <div class="holiday-light-ov-list">
            ${candidateLights.map((lid) => {
              const st = states[lid];
              const fname = st?.attributes?.friendly_name || lid;
              const caps = this._getHolidayLightCapabilities(lid, wsHoliday);
              const ov = overrides[lid] || { light_mode: "default" };
              const hasOv = ov.light_mode && ov.light_mode !== "default";
              const isExp = this._expandedHolidayLightOverride === lid;
              const isWled = Boolean(caps.preset_select || caps.playlist_select || caps.palette_select);
              const hasEff = Array.isArray(caps.effects) && caps.effects.length > 0;

              return html`
                <div class="holiday-light-ov-item ${hasOv ? "customized" : ""}">
                  <div
                    class="holiday-light-ov-head"
                    @click=${() => {
                      this._expandedHolidayLightOverride = isExp ? null : lid;
                    }}
                  >
                    <div class="holiday-light-ov-info">
                      <div class="holiday-light-ov-name">
                        <span>${fname}</span>
                        ${isWled
                          ? html`<span class="holiday-cap-tag wled">WLED</span>`
                          : hasEff
                          ? html`<span class="holiday-cap-tag">FX</span>`
                          : ""}
                      </div>
                      <div class="holiday-light-ov-id">${lid}</div>
                    </div>
                    <div class="holiday-light-ov-right">
                      <span class="holiday-ov-pill ${hasOv ? "active" : ""}">
                        ${this._formatHolidayOverrideBadge(ov)}
                      </span>
                      <ha-icon
                        icon=${isExp ? "mdi:chevron-up" : "mdi:chevron-down"}
                        style="--mdc-icon-size:17px;opacity:0.75;"
                      ></ha-icon>
                    </div>
                  </div>

                  ${isExp
                    ? html`
                        <div class="holiday-light-ov-body">
                          ${hasOv
                            ? html`
                                <div style="display:flex;justify-content:flex-end;">
                                  <button
                                    type="button"
                                    class="holiday-reset-ov-btn"
                                    @click=${() => this._setHolidayLightOverride(lid, null)}
                                  >
                                    Reset to Holiday Default
                                  </button>
                                </div>
                              `
                            : ""}
                          ${this._renderHolidayModeInputs(
                            ov,
                            (key, val) =>
                              this._setHolidayLightOverride(
                                lid,
                                key === "light_mode" && val === "default" ? null : { [key]: val }
                              ),
                            lid,
                            `ov_${lid}`,
                            wsHoliday,
                            {
                              onBatchChange: (patch) => this._setHolidayLightOverride(lid, patch),
                              holidayId: d.id || "",
                            }
                          )}
                        </div>
                      `
                    : ""}
                </div>
              `;
            })}
          </div>

          ${this._renderHolidayEntityPicker({
            pickerKey: "hol_add_custom_light_ov",
            label: "+ Add / Jump to Any Light Entity",
            helpText: "Pick any other light (e.g. a newly added Lumary soffit controller) to customize it for this holiday.",
            value: "",
            onChange: (lid) => {
              if (!lid) return;
              if (!overrides[lid]) {
                this._setHolidayLightOverride(lid, d.light_mode || "rgb");
              }
              this._expandedHolidayLightOverride = lid;
            },
            domains: ["light"],
            placeholder: "Choose a light to customize...",
          })}
        </div>
      </div>
    `;
  }

  _openExteriorSettings(ev = null) {
    if (ev) ev.stopPropagation();
    this._fireHaptic("light");
    const wsHoliday = this._wsData?.holiday_exterior || {};
    const opts = wsHoliday.options || {};
    const rawBaselineOv =
      opts.exterior_baseline_overrides && typeof opts.exterior_baseline_overrides === "object"
        ? opts.exterior_baseline_overrides
        : {};
    const clonedBaselineOv = {};
    Object.entries(rawBaselineOv).forEach(([lid, ov]) => {
      if (lid && ov && typeof ov === "object") {
        clonedBaselineOv[lid] = {
          ...ov,
          rgb_color: Array.isArray(ov.rgb_color) ? [...ov.rgb_color] : [255, 209, 163],
        };
      }
    });
    this._exteriorSettingsDraft = {
      exterior_lights: Array.isArray(opts.exterior_lights)
        ? [...opts.exterior_lights]
        : Array.isArray(wsHoliday.exterior_lights)
        ? [...wsHoliday.exterior_lights]
        : [],
      holiday_global_lights: Array.isArray(opts.holiday_global_lights)
        ? [...opts.holiday_global_lights]
        : Array.isArray(wsHoliday.default_lights)
        ? [...wsHoliday.default_lights]
        : [],
      holiday_global_decorations: Array.isArray(opts.holiday_global_decorations)
        ? [...opts.holiday_global_decorations]
        : Array.isArray(wsHoliday.participating_decorations)
        ? [...wsHoliday.participating_decorations]
        : [],
      holiday_global_label: opts.holiday_global_label ?? "holiday_lights",
      exterior_baseline_kelvin: Number(opts.exterior_baseline_kelvin ?? 2000),
      exterior_baseline_brightness_pct: Number(opts.exterior_baseline_brightness_pct ?? 100),
      exterior_baseline_overrides: clonedBaselineOv,
      exterior_on_trigger: opts.exterior_on_trigger || "sunset",
      exterior_sunset_offset_min: Number(opts.exterior_sunset_offset_min ?? -30),
      exterior_on_time: opts.exterior_on_time || "18:00:00",
      exterior_off_trigger: opts.exterior_off_trigger || "sunrise",
      exterior_sunrise_offset_min: Number(opts.exterior_sunrise_offset_min ?? 30),
      exterior_off_time: opts.exterior_off_time || "06:00:00",
      holiday_late_night_behavior: opts.holiday_late_night_behavior || "all_night",
      holiday_home_state_entity: opts.holiday_home_state_entity || "input_select.home_state",
      decorations_on_trigger: opts.decorations_on_trigger || "sunset",
      decorations_sunset_offset_min: Number(opts.decorations_sunset_offset_min ?? 0),
      decorations_on_time: opts.decorations_on_time || "18:00:00",
      decorations_off_trigger: opts.decorations_off_trigger || "sleep",
      decorations_off_time: opts.decorations_off_time || "23:00:00",
      holiday_respect_presence_simulation:
        opts.holiday_respect_presence_simulation !== undefined
          ? Boolean(opts.holiday_respect_presence_simulation)
          : true,
      wled_auto_heal_enabled:
        opts.wled_auto_heal_enabled !== undefined
          ? Boolean(opts.wled_auto_heal_enabled)
          : true,
    };
    this._editingExteriorSettings = true;
    this._expandedBaselineOverride = null;
    this._exteriorSettingsError = null;
    this._openEntityPickerKey = null;
    this._holidayPickerSearch = "";
  }

  _closeExteriorSettings() {
    this._editingExteriorSettings = false;
    this._exteriorSettingsDraft = null;
    this._expandedBaselineOverride = null;
    this._exteriorSettingsError = null;
    this._openEntityPickerKey = null;
    this._holidayPickerSearch = "";
  }

  _setExteriorDraftField(key, value) {
    this._exteriorSettingsDraft = {
      ...(this._exteriorSettingsDraft || {}),
      [key]: value,
    };
  }

  _setBaselineOverride(lightId, patchOrMode) {
    const d = this._exteriorSettingsDraft || {};
    const prevAll = d.exterior_baseline_overrides || {};
    const nextAll = { ...prevAll };
    if (patchOrMode === null || patchOrMode?.light_mode === "default") {
      delete nextAll[lightId];
    } else {
      const wsHoliday = this._wsData?.holiday_exterior || {};
      const caps = wsHoliday.light_capabilities?.[lightId] || {};
      const prev = prevAll[lightId] || {};
      const groupPresetEnts = caps.is_group
        ? new Set([
            ...(caps.preset_selects || []),
            ...(caps.playlist_selects || []),
            ...(caps.scene_selects || []),
          ])
        : null;
      const groupPaletteEnts = caps.is_group ? new Set(caps.palette_selects || []) : null;
      const defaultPaletteEnt =
        prev.wled_palette_entity && !(groupPaletteEnts && groupPaletteEnts.has(prev.wled_palette_entity))
          ? prev.wled_palette_entity
          : "";
      const defaultPresetEnt =
        prev.wled_preset_entity && !(groupPresetEnts && groupPresetEnts.has(prev.wled_preset_entity))
          ? prev.wled_preset_entity
          : "";
      nextAll[lightId] = {
        light_mode: prev.light_mode || "color_temp",
        color_temp_kelvin: prev.color_temp_kelvin ?? 2700,
        brightness_pct: prev.brightness_pct ?? 65,
        rgb_color: Array.isArray(prev.rgb_color) ? [...prev.rgb_color] : [255, 209, 163],
        effect: prev.effect ?? "",
        wled_palette: prev.wled_palette ?? "",
        wled_palette_entity: defaultPaletteEnt,
        wled_preset: prev.wled_preset ?? "",
        wled_preset_entity: defaultPresetEnt,
        effect_speed: prev.effect_speed ?? null,
        effect_intensity: prev.effect_intensity ?? null,
        ...(typeof patchOrMode === "string" ? { light_mode: patchOrMode } : patchOrMode),
      };
    }
    this._exteriorSettingsDraft = {
      ...d,
      exterior_baseline_overrides: nextAll,
    };
  }

  async _saveExteriorSettings() {
    if (!this.hass || !this._exteriorSettingsDraft || this._savingExteriorSettings) return;
    this._savingExteriorSettings = true;
    this._exteriorSettingsError = null;
    try {
      await this.hass.callWS({
        type: `${ENGINE_DOMAIN}/update_holiday_options`,
        options: this._exteriorSettingsDraft,
      });
      this._fireHaptic("success");
      this._showToast("Exterior & Holiday settings saved");
      this._closeExteriorSettings();
      if (!this._wsUnsub) {
        await this._fetchFallbackData();
      }
    } catch (err) {
      this._exteriorSettingsError = err?.message || "Failed to save exterior & holiday settings.";
    } finally {
      this._savingExteriorSettings = false;
    }
  }

  _renderExteriorSettingsView() {
    const d = this._exteriorSettingsDraft || {};
    const wsHoliday = this._wsData?.holiday_exterior || {};
    const states = this.hass?.states || {};
    const baselineOverrides = d.exterior_baseline_overrides || {};
    const activeBaselineOvCount = Object.values(baselineOverrides).filter(
      (ov) => ov && ov.light_mode && ov.light_mode !== "default"
    ).length;

    const baselineCandidates = [
      ...new Set([
        ...(Array.isArray(d.exterior_lights) ? d.exterior_lights : []),
        ...Object.keys(baselineOverrides),
      ].filter(Boolean)),
    ];

    return html`
      <div class="room-config-topbar">
        <button type="button" class="secondary-action-btn" @click=${() => this._closeExteriorSettings()}>
          <ha-icon icon="mdi:arrow-left" style="--mdc-icon-size:15px;"></ha-icon>
          <span>Back</span>
        </button>
        <div class="room-config-title-wrap">
          <span class="room-config-title">Exterior &amp; Holiday Settings</span>
          <span class="room-config-sub">${(d.exterior_lights || []).length} exterior light(s) · ${activeBaselineOvCount} custom baseline(s)</span>
        </div>
        <button
          type="button"
          class="primary-action-btn"
          ?disabled=${this._savingExteriorSettings}
          @click=${() => this._saveExteriorSettings()}
        >
          ${this._savingExteriorSettings ? "Saving..." : "Save"}
        </button>
      </div>

      ${this._exteriorSettingsError
        ? html`<div class="room-cfg-error">${this._exteriorSettingsError}</div>`
        : ""}

      <div class="modal-scroll-area thin-scroll room-cfg-scroll">
        <div class="room-cfg-card">
          <div class="room-cfg-card-title">🏡 Participating Lights &amp; Smart Plugs</div>
          ${this._renderHolidayEntityPicker({
            pickerKey: "ext_global_lights",
            label: "Exterior Dusk-to-Dawn Lights",
            helpText: "Lights controlled automatically every night from dusk to dawn (warm white baseline or active holiday).",
            value: d.exterior_lights || [],
            onChange: (val) => this._setExteriorDraftField("exterior_lights", val),
            domains: ["light"],
            multiple: true,
            placeholder: "Select exterior lights or groups (e.g. Front Porch, Permanent Outdoor Lights)...",
          })}
          ${this._renderHolidayEntityPicker({
            pickerKey: "hol_global_lights",
            label: "Default Holiday Lights",
            helpText: "Default lights used by all holidays unless overridden per-holiday. Include Permanent Outdoor Lights here for holiday animations.",
            value: d.holiday_global_lights || [],
            onChange: (val) => this._setExteriorDraftField("holiday_global_lights", val),
            domains: ["light"],
            multiple: true,
            placeholder: "Select default holiday lights...",
          })}
          ${this._renderHolidayEntityPicker({
            pickerKey: "hol_global_decos",
            label: "Default Holiday Decoration Plugs",
            helpText: "Smart plugs/switches activated on holidays with decorations enabled.",
            value: d.holiday_global_decorations || [],
            onChange: (val) => this._setExteriorDraftField("holiday_global_decorations", val),
            domains: ["switch", "input_boolean"],
            multiple: true,
            placeholder: "Select decoration switches...",
          })}
        </div>

        <div class="room-cfg-card">
          <div class="room-cfg-card-title">🌙 Everyday Non-Holiday Baseline</div>
          <span class="room-cfg-help">
            Global warm-white look used on regular nights when no holiday is active (or after sleep if revert-to-baseline is enabled).
          </span>
          <div class="room-cfg-field">
            <div class="room-cfg-slider-head">
              <span class="room-cfg-label">Global Baseline Color Temp</span>
              <span class="room-cfg-val">${d.exterior_baseline_kelvin ?? 2000}K</span>
            </div>
            <input
              type="range"
              class="room-cfg-range"
              min="2000"
              max="6500"
              step="100"
              .value=${String(d.exterior_baseline_kelvin ?? 2000)}
              @input=${(ev) => this._setExteriorDraftField("exterior_baseline_kelvin", Number(ev.target.value))}
            />
          </div>
          <div class="room-cfg-field">
            <div class="room-cfg-slider-head">
              <span class="room-cfg-label">Global Baseline Brightness</span>
              <span class="room-cfg-val">${d.exterior_baseline_brightness_pct ?? 100}%</span>
            </div>
            <input
              type="range"
              class="room-cfg-range"
              min="1"
              max="100"
              step="1"
              .value=${String(d.exterior_baseline_brightness_pct ?? 100)}
              @input=${(ev) =>
                this._setExteriorDraftField("exterior_baseline_brightness_pct", Number(ev.target.value))}
            />
          </div>

          <div class="room-cfg-card-title" style="margin-top:6px;">
            ✨ Per-Light Non-Holiday Baselines (${activeBaselineOvCount} Active)
          </div>
          <span class="room-cfg-help">
            Give Permanent Outdoor Lights their own everyday architectural warm white (e.g. 2700K at 65%) or Keep OFF on non-holiday nights independently of Front Porch.
          </span>
          <div class="holiday-light-ov-list">
            ${baselineCandidates.map((lid) => {
              const st = states[lid];
              const fname = st?.attributes?.friendly_name || lid;
              const caps = this._getHolidayLightCapabilities(lid, wsHoliday);
              const ov = baselineOverrides[lid] || { light_mode: "default" };
              const hasOv = ov.light_mode && ov.light_mode !== "default";
              const isExp = this._expandedBaselineOverride === lid;
              const isWled = Boolean(caps.is_wled || caps.palette_select || (caps.effects?.length > 20));
              return html`
                <div class="holiday-light-ov-item ${hasOv ? "customized" : ""}">
                  <div
                    class="holiday-light-ov-head"
                    @click=${() => {
                      this._expandedBaselineOverride = isExp ? null : lid;
                    }}
                  >
                    <div class="holiday-light-ov-info">
                      <div class="holiday-light-ov-name">
                        <span>${fname}</span>
                        ${isWled ? html`<span class="holiday-cap-tag wled">WLED</span>` : ""}
                      </div>
                      <div class="holiday-light-ov-id">${lid}</div>
                    </div>
                    <div class="holiday-light-ov-right">
                      <span class="holiday-ov-pill ${hasOv ? "active" : ""}">
                        ${hasOv ? this._formatHolidayOverrideBadge(ov) : "Global Baseline"}
                      </span>
                      <ha-icon
                        icon=${isExp ? "mdi:chevron-up" : "mdi:chevron-down"}
                        style="--mdc-icon-size:17px;opacity:0.75;"
                      ></ha-icon>
                    </div>
                  </div>
                  ${isExp
                    ? html`
                        <div class="holiday-light-ov-body">
                          <div style="display:flex;justify-content:space-between;align-items:center;gap:6px;flex-wrap:wrap;">
                            ${isWled
                              ? html`
                                  <button
                                    type="button"
                                    class="holiday-mini-chip"
                                    @click=${() =>
                                      this._setBaselineOverride(lid, {
                                        light_mode: "color_temp",
                                        color_temp_kelvin: 2700,
                                        brightness_pct: 65,
                                      })}
                                  >
                                    ✨ Architectural 2700K (65%)
                                  </button>
                                `
                              : html`<span></span>`}
                            ${hasOv
                              ? html`
                                  <button
                                    type="button"
                                    class="holiday-reset-ov-btn"
                                    @click=${() => this._setBaselineOverride(lid, null)}
                                  >
                                    Reset to Global Baseline
                                  </button>
                                `
                              : ""}
                          </div>
                          ${this._renderHolidayModeInputs(
                            ov,
                            (key, val) =>
                              this._setBaselineOverride(
                                lid,
                                key === "light_mode" && val === "default" ? null : { [key]: val }
                              ),
                            lid,
                            `base_${lid}`,
                            wsHoliday,
                            {
                              isBaseline: true,
                              onBatchChange: (patch) => this._setBaselineOverride(lid, patch),
                            }
                          )}
                        </div>
                      `
                    : ""}
                </div>
              `;
            })}
          </div>
        </div>

        <div class="room-cfg-card">
          <div class="room-cfg-card-title">⏰ Dusk-to-Dawn &amp; Late-Night Schedule</div>
          <div class="room-cfg-two-col">
            <div class="room-cfg-field">
              <span class="room-cfg-label">Turn ON Trigger</span>
              <select
                class="room-cfg-input"
                .value=${d.exterior_on_trigger || "sunset"}
                @change=${(ev) => this._setExteriorDraftField("exterior_on_trigger", ev.target.value)}
              >
                <option value="sunset">At Sunset (Offset)</option>
                <option value="fixed_time">Fixed Time</option>
              </select>
            </div>
            <div class="room-cfg-field">
              ${d.exterior_on_trigger === "fixed_time"
                ? html`
                    <span class="room-cfg-label">On Time (HH:MM:SS)</span>
                    <input
                      type="text"
                      class="room-cfg-input"
                      .value=${d.exterior_on_time || "18:00:00"}
                      @input=${(ev) => this._setExteriorDraftField("exterior_on_time", ev.target.value)}
                    />
                  `
                : html`
                    <span class="room-cfg-label">Sunset Offset (min)</span>
                    <input
                      type="number"
                      class="room-cfg-input"
                      min="-120"
                      max="120"
                      step="5"
                      .value=${String(d.exterior_sunset_offset_min ?? -30)}
                      @input=${(ev) =>
                        this._setExteriorDraftField("exterior_sunset_offset_min", Number(ev.target.value))}
                    />
                  `}
            </div>
          </div>

          <div class="room-cfg-two-col">
            <div class="room-cfg-field">
              <span class="room-cfg-label">Turn OFF Trigger</span>
              <select
                class="room-cfg-input"
                .value=${d.exterior_off_trigger || "sunrise"}
                @change=${(ev) => this._setExteriorDraftField("exterior_off_trigger", ev.target.value)}
              >
                <option value="sunrise">At Sunrise (Offset)</option>
                <option value="fixed_time">Fixed Time</option>
              </select>
            </div>
            <div class="room-cfg-field">
              ${d.exterior_off_trigger === "fixed_time"
                ? html`
                    <span class="room-cfg-label">Off Time (HH:MM:SS)</span>
                    <input
                      type="text"
                      class="room-cfg-input"
                      .value=${d.exterior_off_time || "06:00:00"}
                      @input=${(ev) => this._setExteriorDraftField("exterior_off_time", ev.target.value)}
                    />
                  `
                : html`
                    <span class="room-cfg-label">Sunrise Offset (min)</span>
                    <input
                      type="number"
                      class="room-cfg-input"
                      min="-120"
                      max="120"
                      step="5"
                      .value=${String(d.exterior_sunrise_offset_min ?? 30)}
                      @input=${(ev) =>
                        this._setExteriorDraftField("exterior_sunrise_offset_min", Number(ev.target.value))}
                    />
                  `}
            </div>
          </div>

          <div class="room-cfg-field">
            <span class="room-cfg-label">Holiday Late-Night Behavior</span>
            <select
              class="room-cfg-input"
              .value=${d.holiday_late_night_behavior || "all_night"}
              @change=${(ev) => this._setExteriorDraftField("holiday_late_night_behavior", ev.target.value)}
            >
              <option value="all_night">All Night (Keep Holiday Scene Until Off Trigger)</option>
              <option value="revert_to_baseline_at_sleep">Revert to Warm White Baseline at Sleep</option>
            </select>
          </div>

          <div class="room-cfg-two-col">
            <div class="room-cfg-field">
              <span class="room-cfg-label">Decorations Off Trigger</span>
              <select
                class="room-cfg-input"
                .value=${d.decorations_off_trigger || "sleep"}
                @change=${(ev) => this._setExteriorDraftField("decorations_off_trigger", ev.target.value)}
              >
                <option value="sleep">At Sleep (Home State)</option>
                <option value="sunrise">At Sunrise</option>
                <option value="fixed_time">Fixed Cutoff Time</option>
              </select>
            </div>
            <div class="room-cfg-field">
              <span class="room-cfg-label">Decorations Off Time</span>
              <input
                type="text"
                class="room-cfg-input"
                .value=${d.decorations_off_time || "23:00:00"}
                @input=${(ev) => this._setExteriorDraftField("decorations_off_time", ev.target.value)}
              />
            </div>
          </div>

          <div class="room-cfg-toggle-row">
            <div class="room-cfg-toggle-text">
              <span class="room-cfg-label">Respect Away Presence Simulation</span>
              <span class="room-cfg-help">Avoid overriding exterior lights actively simulated while away.</span>
            </div>
            <button
              type="button"
              class="cfg-switch-pill ${d.holiday_respect_presence_simulation !== false ? "on" : ""}"
              @click=${() =>
                this._setExteriorDraftField(
                  "holiday_respect_presence_simulation",
                  d.holiday_respect_presence_simulation === false
                )}
            >
              <span class="cfg-switch-knob"></span>
            </button>
          </div>

          <div class="room-cfg-toggle-row">
            <div class="room-cfg-toggle-text">
              <span class="room-cfg-label">WLED Auto-Heal</span>
              <span class="room-cfg-help">Automatically restore holiday or exterior looks if a WLED controller reboots or drops off.</span>
            </div>
            <button
              type="button"
              class="cfg-switch-pill ${d.wled_auto_heal_enabled !== false ? "on" : ""}"
              @click=${() =>
                this._setExteriorDraftField(
                  "wled_auto_heal_enabled",
                  d.wled_auto_heal_enabled === false
                )}
            >
              <span class="cfg-switch-knob"></span>
            </button>
          </div>
        </div>
      </div>
    `;
  }

  _renderModalHolidayTab(leafToRoom = {}, leafGroupName = {}) {
    if (this._editingExteriorSettings && this._exteriorSettingsDraft) {
      return this._renderExteriorSettingsView();
    }
    if (this._editingHolidayId !== null && this._editingHolidayDraft) {
      return this._renderHolidayEditorView();
    }
    const wsHoliday = this._wsData?.holiday_exterior;
    const fallbackHoliday = this._getFallbackHolidayState();
    const holidayInfo = {
      ...fallbackHoliday,
      ...(wsHoliday || {}),
      active_holiday: wsHoliday?.active_holiday || fallbackHoliday.active_holiday,
      participating_lights:
        Array.isArray(wsHoliday?.participating_lights) && wsHoliday.participating_lights.length > 0
          ? wsHoliday.participating_lights
          : fallbackHoliday.participating_lights,
      exterior_lights:
        Array.isArray(wsHoliday?.exterior_lights) && wsHoliday.exterior_lights.length > 0
          ? wsHoliday.exterior_lights
          : fallbackHoliday.exterior_lights,
      participating_decorations:
        Array.isArray(wsHoliday?.participating_decorations) && wsHoliday.participating_decorations.length > 0
          ? wsHoliday.participating_decorations
          : fallbackHoliday.participating_decorations,
      active_decorations:
        Array.isArray(wsHoliday?.active_decorations) && wsHoliday.active_decorations.length > 0
          ? wsHoliday.active_decorations
          : fallbackHoliday.active_decorations,
      catalog:
        Array.isArray(wsHoliday?.catalog) && wsHoliday.catalog.length > 0
          ? wsHoliday.catalog
          : fallbackHoliday.catalog,
    };
    const catalog = holidayInfo.catalog || [];
    const active = holidayInfo.active_holiday;
    const duskOn =
      this.hass?.states?.["switch.exterior_dusk_to_dawn_lighting"]?.state === "on" ||
      holidayInfo.exterior_enabled;
    const holidayOn =
      this.hass?.states?.["switch.holiday_lighting"]?.state === "on" ||
      holidayInfo.holiday_enabled;
    const decorOn =
      this.hass?.states?.["switch.holiday_decorations"]?.state === "on" ||
      holidayInfo.decorations_enabled;

    const rawParticipating = Array.isArray(holidayInfo.participating_lights)
      ? holidayInfo.participating_lights.filter(Boolean)
      : [];
    const rawExterior = Array.isArray(holidayInfo.exterior_lights)
      ? holidayInfo.exterior_lights.filter(Boolean)
      : [];
    const holidayLightsRaw = [
      ...new Set(rawParticipating.length > 0 ? [...rawParticipating, ...rawExterior] : rawExterior),
    ];
    const holidayLights = [...holidayLightsRaw].sort(
      (a, b) => Number(this._isLightOn(b)) - Number(this._isLightOn(a))
    );
    const holidayLightsOn = holidayLights.filter((id) => this._isLightOn(id)).length;
    const anyHolidayLightOn = holidayLightsOn > 0;

    const holidayDecorations = [
      ...new Set(
        [
          ...(holidayInfo.participating_decorations || []),
          ...(holidayInfo.active_decorations || []),
        ].filter(Boolean)
      ),
    ];
    const decorOnCount = holidayDecorations.filter(
      (id) => this.hass?.states?.[id]?.state === "on"
    ).length;

    const safeTheme = /^#[0-9a-f]{3,8}$/i.test(String(active?.theme_color || ""))
      ? active.theme_color
      : "#b45f06";

    return html`
      <div class="modal-scroll-area thin-scroll">
        <div class="subsystem-toggle-grid">
          <button
            type="button"
            class="subsystem-toggle-tile ${duskOn ? "sky" : ""}"
            @click=${() => this._toggleSubsystemEntity("switch.exterior_dusk_to_dawn_lighting")}
          >
            <span class="subsys-title">Dusk-to-Dawn</span>
            <span class="subsys-state">${duskOn ? "ON" : "OFF"}</span>
          </button>
          <button
            type="button"
            class="subsystem-toggle-tile ${holidayOn ? "amber" : ""}"
            @click=${() => this._toggleSubsystemEntity("switch.holiday_lighting")}
          >
            <span class="subsys-title">Holiday Mode</span>
            <span class="subsys-state">${holidayOn ? "ON" : "OFF"}</span>
          </button>
          <button
            type="button"
            class="subsystem-toggle-tile ${decorOn ? "green" : ""}"
            @click=${() => this._toggleSubsystemEntity("switch.holiday_decorations")}
          >
            <span class="subsys-title">Decor Plugs</span>
            <span class="subsys-state">${decorOn ? "ON" : "OFF"}</span>
          </button>
        </div>

        ${active
          ? html`
              <div
                class="holiday-hero-card"
                style="background:${safeTheme}; border-color:${safeTheme}; color:#ffffff;"
              >
                <div class="holiday-hero-text">
                  <div class="holiday-hero-kicker">
                    ${active.name}${active.start_date && active.end_date ? ` · ${active.start_date} to ${active.end_date}` : ""}
                  </div>
                  <div class="holiday-hero-phrase">${active.phrase || active.name}</div>
                  <div class="holiday-hero-meta">
                    Mode: ${active.light_mode || "rgb"} · ${holidayLights.length} participating light${holidayLights.length === 1 ? "" : "s"}
                  </div>
                </div>
                ${holidayLights.length > 0
                  ? html`
                      <button
                        type="button"
                        class="holiday-hero-btn"
                        @click=${(ev) => this._toggleHolidayBannerLights(holidayInfo, ev)}
                      >
                        ${anyHolidayLightOn ? "Lights Off" : "Turn On"}
                      </button>
                    `
                  : ""}
              </div>
            `
          : html`
              <div class="passable-section-card">
                <div style="font-size:13px; font-weight:600; color:var(--secondary-text-color);">
                  No calendar holiday is currently active today. Preview or apply any holiday below.
                </div>
              </div>
            `}

        ${holidayLights.length > 0
          ? html`
              <div class="passable-section-card">
                <div class="passable-section-header">
                  <span class="passable-section-title">
                    ${active ? `${active.name} Lights` : "Holiday & Exterior Lights"}
                  </span>
                  <span class="zone-inline-chip neutral">${holidayLightsOn}/${holidayLights.length} on</span>
                </div>
                <div class="room-lights-list">
                  ${holidayLights.map((lid) =>
                    this._renderLightRow(lid, leafToRoom, leafGroupName, false)
                  )}
                </div>
              </div>
            `
          : ""}

        ${holidayDecorations.length > 0
          ? html`
              <div class="passable-section-card">
                <div class="passable-section-header">
                  <span class="passable-section-title">Holiday Decorations</span>
                  <span class="zone-inline-chip neutral">${decorOnCount}/${holidayDecorations.length} on</span>
                </div>
                <div class="room-lights-list">
                  ${holidayDecorations.map((eid) => {
                    const isOn = this.hass?.states?.[eid]?.state === "on";
                    const name = this._getEntityName(eid);
                    return html`
                      <div class="light-item-row ${isOn ? "lit" : ""}">
                        <div class="light-item-main">
                          <div class="light-item-left">
                            <button
                              type="button"
                              class="bulb-toggle-btn ${isOn ? "lit" : ""}"
                              @click=${(ev) => {
                                ev.stopPropagation();
                                this._toggleSubsystemEntity(eid);
                              }}
                              title="Toggle ${name}"
                            >
                              <ha-icon
                                icon="${isOn ? "mdi:power-plug" : "mdi:power-plug-outline"}"
                                style="--mdc-icon-size:15px;"
                              ></ha-icon>
                            </button>
                            <div class="light-item-text">
                              <div class="light-item-name-row">
                                <button
                                  type="button"
                                  class="light-name-btn ${isOn ? "lit" : ""}"
                                  @click=${(ev) => this._showMoreInfo(eid, ev)}
                                  title="Open details for ${eid}"
                                >
                                  ${name}
                                </button>
                              </div>
                            </div>
                          </div>
                          <div class="light-item-right">
                            <button
                              type="button"
                              class="onoff-chip ${isOn ? "lit" : ""}"
                              @click=${(ev) => {
                                ev.stopPropagation();
                                this._toggleSubsystemEntity(eid);
                              }}
                            >
                              ${isOn ? "On" : "Off"}
                            </button>
                          </div>
                        </div>
                      </div>
                    `;
                  })}
                </div>
              </div>
            `
          : ""}

        <div class="holiday-catalog-header">
          <span>Holiday Catalog &amp; Per-Light Presets</span>
          <div style="display:flex;gap:6px;align-items:center;">
            <button
              type="button"
              class="catalog-btn"
              @click=${(ev) => this._openExteriorSettings(ev)}
              title="Configure exterior dusk-to-dawn lights, per-light baselines, and schedules"
            >
              <ha-icon icon="mdi:tune" style="--mdc-icon-size:14px;"></ha-icon>
              <span>Settings</span>
            </button>
            <button
              type="button"
              class="catalog-btn primary"
              @click=${(ev) => this._openHolidayEditor(null, ev)}
            >
              + Add Holiday
            </button>
          </div>
        </div>

        <div class="holiday-catalog-list">
          ${catalog.map((h) => {
            const isSel = active && (active.id === h.id || active.name === h.name);
            const swatch = /^#[0-9a-f]{3,8}$/i.test(String(h.theme_color || ""))
              ? h.theme_color
              : "#b45f06";
            return html`
              <div class="holiday-catalog-row ${isSel ? "active" : ""}">
                <div class="holiday-cat-left">
                  <span class="holiday-swatch" style="background:${swatch};"></span>
                  <div class="holiday-cat-text">
                    <div class="holiday-cat-name">
                      ${h.name}
                      ${h.start_date && h.end_date
                        ? html`<span class="holiday-cat-dates">· ${h.start_date}–${h.end_date}</span>`
                        : ""}
                    </div>
                    <div class="holiday-cat-sub">
                      ${h.phrase || h.light_mode}
                      ${Number(h.override_count || 0) > 0
                        ? html`<span class="holiday-cat-ov-tag">· ${h.override_count} custom light(s)</span>`
                        : ""}
                    </div>
                  </div>
                </div>
                <div class="holiday-cat-actions">
                  <button
                    type="button"
                    class="catalog-btn"
                    @click=${(ev) => this._openHolidayEditor(h, ev)}
                  >
                    Edit
                  </button>
                  <button
                    type="button"
                    class="catalog-btn"
                    @click=${() =>
                      this._callEngineWS(
                        { type: `${ENGINE_DOMAIN}/preview_holiday`, holiday_id: h.id || h.name, duration_sec: 60 },
                        `Previewing ${h.name} (60s)`
                      )}
                  >
                    Preview 60s
                  </button>
                  <button
                    type="button"
                    class="catalog-btn ${isSel ? "primary" : ""}"
                    @click=${() =>
                      this._callEngineWS(
                        { type: `${ENGINE_DOMAIN}/apply_holiday`, holiday_id: h.id || h.name },
                        `Applied ${h.name}`
                      )}
                  >
                    Apply
                  </button>
                </div>
              </div>
            `;
          })}
        </div>
      </div>
    `;
  }

  _renderModalAwayTab() {
    const simSensor =
      this.hass?.states?.["sensor.passable_smart_light_engine_presence_simulation_presence_simulation_status"] ||
      this.hass?.states?.["sensor.presence_simulation_status"];
    const simAttrs = simSensor?.attributes || {};
    const wsSim = this._wsData?.presence_simulation || {};
    const sim = {
      enabled: wsSim.enabled ?? simAttrs.simulation_enabled,
      is_on: wsSim.is_on ?? simAttrs.is_active,
      status: wsSim.status ?? (simSensor?.state !== "unknown" && simSensor?.state !== "unavailable" ? simSensor?.state : undefined),
      mode: wsSim.mode ?? simAttrs.mode,
      label: wsSim.label ?? simAttrs.label,
      lookback_days: wsSim.lookback_days ?? simAttrs.lookback_days,
      jitter_minutes: wsSim.jitter_minutes ?? simAttrs.jitter_minutes,
      next_event: wsSim.next_event ?? simAttrs.next_event,
      configured_lights:
        Array.isArray(wsSim.configured_lights) && wsSim.configured_lights.length > 0
          ? wsSim.configured_lights
          : (Array.isArray(simAttrs.configured_lights) ? simAttrs.configured_lights : []),
      active_simulated_lights:
        Array.isArray(wsSim.active_simulated_lights) && wsSim.active_simulated_lights.length > 0
          ? wsSim.active_simulated_lights
          : (Array.isArray(simAttrs.active_simulated_lights) ? simAttrs.active_simulated_lights : []),
    };

    const masterEnabled =
      this.hass?.states?.["switch.presence_simulation"]?.state === "on" || sim.enabled;
    const isActive =
      this.hass?.states?.["switch.simulate_presence_away_mode"]?.state === "on" || sim.is_on;
    const configuredLights = sim.configured_lights || [];
    const activeSimSet = new Set(sim.active_simulated_lights || []);
    const statusText = sim.status ? String(sim.status) : (isActive ? "simulating" : "idle");

    return html`
      <div class="modal-scroll-area thin-scroll">
        <div class="away-hero-card ${isActive ? "active" : ""}">
          <div class="away-hero-left">
            <div class="light-zone-icon-wrap ${isActive ? "lit" : ""}">
              <ha-icon icon="mdi:shield-home" style="--mdc-icon-size:20px;"></ha-icon>
            </div>
            <div>
              <div class="away-hero-title">Presence Simulation: ${statusText}</div>
              <div class="away-hero-sub">
                ${sim.next_event
                  ? this._formatNextEventText(sim.next_event)
                  : isActive
                    ? `${activeSimSet.size} simulated light${activeSimSet.size === 1 ? "" : "s"} active`
                    : "Standby until Home State switches to Away"}
              </div>
            </div>
          </div>
          <button
            type="button"
            class="away-toggle-btn ${isActive ? "active" : ""}"
            @click=${() => this._toggleSubsystemEntity("switch.simulate_presence_away_mode")}
          >
            ${isActive ? "Stop Sim" : "Start Sim"}
          </button>
        </div>

        <div class="subsystem-toggle-grid two-col">
          <button
            type="button"
            class="subsystem-toggle-tile ${masterEnabled ? "green" : ""}"
            @click=${() => this._toggleSubsystemEntity("switch.presence_simulation")}
          >
            <span class="subsys-title">Simulation Function</span>
            <span class="subsys-state">${masterEnabled ? "ON" : "OFF"}</span>
          </button>
          <button
            type="button"
            class="subsystem-toggle-tile ${isActive ? "amber" : ""}"
            @click=${() => this._toggleSubsystemEntity("switch.simulate_presence_away_mode")}
          >
            <span class="subsys-title">Simulate Away Mode</span>
            <span class="subsys-state">${isActive ? "ACTIVE" : "IDLE"}</span>
          </button>
        </div>

        <div class="away-meta-chips">
          <span class="zone-inline-chip neutral">Mode: ${sim.mode || "hybrid"}</span>
          <span class="zone-inline-chip neutral">Lookback: ${sim.lookback_days ?? 7}d</span>
          <span class="zone-inline-chip neutral">Jitter: ±${sim.jitter_minutes ?? 15}m</span>
          ${sim.label ? html`<span class="zone-inline-chip neutral">Label: ${sim.label}</span>` : ""}
        </div>

        <div class="passable-section-card">
          <div class="passable-section-header">
            <span class="passable-section-title">Participating Lights (${configuredLights.length})</span>
          </div>
          ${configuredLights.length > 0
            ? html`
                <div class="away-lights-grid">
                  ${configuredLights.map((eid) => {
                    const simLit = activeSimSet.has(eid) || (isActive && this._isLightOn(eid));
                    return html`
                      <button
                        type="button"
                        class="away-light-chip ${simLit ? "lit" : ""}"
                        @click=${(ev) => this._showMoreInfo(eid, ev)}
                      >
                        <span class="away-light-dot ${simLit ? "lit" : ""}"></span>
                        <span class="away-light-name">${this._getLightName(eid)}</span>
                      </button>
                    `;
                  })}
                </div>
              `
            : html`<div class="drawer-empty">Tag lights with label "${sim.label || "lights_presence_simulation"}" to include them.</div>`}
        </div>
      </div>
    `;
  }

  _renderModal(floors, allLeaves, leafToRoom, leafGroupName, metrics) {
    if (!this._modalOpen) return "";
    const anyOn = metrics.onLights > 0;
    const tabs = [
      { id: "lights", label: "Lights", icon: "mdi:lightbulb-group" },
      { id: "engine", label: "Engine", icon: "mdi:brain" },
      { id: "holiday", label: "Holiday & Ext", icon: "mdi:calendar-star" },
      { id: "away", label: "Away Sim", icon: "mdi:shield-home" },
    ];

    return html`
      <div
        class="popup-overlay"
        @click=${(ev) => {
          if (ev.target === ev.currentTarget && Date.now() - (this._modalOpenedAt || 0) >= 250) {
            this._closeModal();
          }
        }}
      >
        <div
          class="popup-content"
          @touchstart=${this._handlePopupTouchStart}
          @touchmove=${this._handlePopupTouchMove}
          @touchend=${this._handlePopupTouchEnd}
          @touchcancel=${this._handlePopupTouchCancel}
        >
          <div class="drag-handle"></div>

          <div class="popup-header">
            <div class="popup-header-left">
              <button
                type="button"
                class="close-button"
                @click=${() => this._closeModal()}
                aria-label="Close"
                title="Close"
              >
                <ha-icon icon="mdi:close"></ha-icon>
              </button>
              <div class="light-zone-icon-wrap ${anyOn ? "lit" : ""}">
                <ha-icon icon="mdi:lightbulb-multiple" style="--mdc-icon-size:20px;"></ha-icon>
              </div>
              <div>
                <h3>Lighting Command Center</h3>
                <div class="popup-header-sub">
                  ${metrics.onLights}/${metrics.totalLights} on
                  ${metrics.totalRooms > 0 ? ` • ${metrics.autoRooms}/${metrics.totalRooms} Auto` : ""}
                  ${metrics.circadianKelvin ? ` • ${metrics.circadianKelvin}K` : ""}
                </div>
              </div>
            </div>
            <div class="popup-header-actions">
              ${anyOn
                ? html`
                    <button
                      type="button"
                      class="all-off-pill-btn"
                      @click=${() => this._turnOffAllLights(allLeaves)}
                    >
                      <ha-icon icon="mdi:power" style="--mdc-icon-size:14px;"></ha-icon>
                      <span>All Off</span>
                    </button>
                  `
                : ""}
              ${this.config?.show_stats_button !== false
                ? html`
                    <button
                      type="button"
                      class="icon-circle-btn"
                      @click=${() => {
                        if (this.config?.stats_tap_action?.action) {
                          this._closeModal();
                          this._executeActionConfig(this.config.stats_tap_action);
                        } else {
                          this._openStatsModal();
                        }
                      }}
                      title="Switch to Light Stats"
                      aria-label="Switch to Light Stats"
                    >
                      <ha-icon icon="mdi:chart-line" style="--mdc-icon-size:18px;"></ha-icon>
                    </button>
                  `
                : ""}
            </div>
          </div>

          <div class="popup-tabs">
            ${tabs.map(
              (t) => html`
                <button
                  type="button"
                  class="popup-tab ${this._modalTab === t.id ? "active-tab" : ""}"
                  @click=${() => {
                    this._fireHaptic("light");
                    if (this._modalTab !== t.id) {
                      this._editingOutageSettings = false;
                      this._outageSettingsDraft = null;
                      this._outageSettingsError = null;
                    }
                    this._modalTab = t.id;
                  }}
                >
                  <ha-ripple></ha-ripple>
                  <ha-icon icon="${t.icon}"></ha-icon>
                  <span>${t.label}</span>
                </button>
              `
            )}
          </div>

          ${this._modalTab === "lights"
            ? this._renderModalLightsTab(floors, allLeaves, leafToRoom, leafGroupName, metrics)
            : this._modalTab === "engine"
              ? this._renderModalEngineTab(metrics)
              : this._modalTab === "holiday"
                ? this._renderModalHolidayTab(leafToRoom, leafGroupName)
                : this._renderModalAwayTab()}
        </div>
      </div>
    `;
  }

  // ==========================================
  // LIGHT STATS MODAL & SVG ANALYTICS
  // ==========================================

  _formatStatsAxisTime(tsMs, hours) {
    if (!tsMs) return "";
    const d = new Date(tsMs);
    if (hours >= 168) {
      return d.toLocaleDateString([], { weekday: "short" });
    }
    if (hours <= 6) {
      return d
        .toLocaleTimeString([], { hour: "numeric", minute: "2-digit" })
        .replace(":00 ", " ");
    }
    return d.toLocaleTimeString([], { hour: "numeric" });
  }

  _formatStatsTooltipTime(tsMs, hours) {
    if (!tsMs) return "";
    const d = new Date(tsMs);
    if (hours >= 168) {
      return d.toLocaleString([], {
        weekday: "short",
        hour: "numeric",
        minute: "2-digit",
      });
    }
    return d.toLocaleTimeString([], { hour: "numeric", minute: "2-digit" });
  }

  _formatHoursShort(hrs) {
    const n = Number(hrs);
    if (isNaN(n) || n <= 0) return "0.0h";
    if (n < 1) {
      return `${Math.max(1, Math.round(n * 60))}m`;
    }
    return `${n.toFixed(1)}h`;
  }

  _formatCompactNum(val) {
    if (val === null || val === undefined || isNaN(Number(val))) return "--";
    const n = Number(val);
    if (n >= 1000) {
      const k = n / 1000;
      return Number.isInteger(k) ? `${k}k` : `${k.toFixed(1)}k`;
    }
    const r = Math.round(n * 10) / 10;
    return Number.isInteger(r) ? String(r) : r.toFixed(1).replace(/\.0$/, "");
  }

  _computeNiceAxis(maxVal, steps = 4) {
    const safeMax = Math.max(1, Number(maxVal) || 1);
    const rawStep = safeMax / steps;
    const niceSteps = [
      0.5, 1, 2, 2.5, 5, 10, 15, 20, 25, 40, 50, 75, 100, 150, 200, 250, 500, 1000, 2000,
    ];
    const step =
      niceSteps.find((v) => v >= rawStep) ?? Math.ceil(rawStep / 500) * 500;
    const yMax = step * steps;
    const ticks = [];
    for (let i = 0; i <= steps; i++) {
      ticks.push(Math.round(step * i * 10) / 10);
    }
    return { yMax, ticks };
  }

  _getStatsModeColor(mode) {
    return (
      STATS_MODE_COLORS[String(mode || "vacant").toLowerCase()] ||
      "rgba(148,163,184,0.28)"
    );
  }

  _getStatsModeLabel(mode) {
    const key = String(mode || "vacant").toLowerCase();
    return MODE_LABELS[key] || key.replace(/_/g, " ").replace(/\b\w/g, (c) => c.toUpperCase());
  }

  _getModeAtTimestamp(segments, tsMs, fallbackMode = "vacant") {
    if (!Array.isArray(segments) || segments.length === 0 || tsMs == null) {
      return fallbackMode;
    }
    for (const seg of segments) {
      if (tsMs >= seg.start_ms && tsMs <= seg.end_ms) {
        return seg.mode || fallbackMode;
      }
    }
    return fallbackMode;
  }

  _buildSegmentedPolylines(values, timestampsMs, toX, toY) {
    const segments = [];
    const points = [];
    let curSeg = [];
    for (let i = 0; i < timestampsMs.length; i++) {
      const val = values?.[i];
      if (val === null || val === undefined || isNaN(Number(val))) {
        if (curSeg.length > 0) {
          segments.push(curSeg);
          curSeg = [];
        }
        points.push(null);
        continue;
      }
      const x = toX(timestampsMs[i]);
      const y = toY(Number(val));
      const pt = { x, y, val: Number(val), idx: i };
      curSeg.push(pt);
      points.push(pt);
    }
    if (curSeg.length > 0) segments.push(curSeg);

    const polylines = segments
      .filter((seg) => seg.length >= 2)
      .map((seg) => seg.map((p) => `${p.x.toFixed(1)},${p.y.toFixed(1)}`).join(" "));
    return { polylines, points, segments };
  }

  _buildAreaPaths(values, timestampsMs, toX, toY, yBase) {
    const { segments } = this._buildSegmentedPolylines(values, timestampsMs, toX, toY);
    return segments
      .filter((seg) => seg.length >= 2)
      .map((seg) => {
        const first = seg[0];
        const last = seg[seg.length - 1];
        return (
          `M ${first.x.toFixed(1)} ${yBase.toFixed(1)} ` +
          seg.map((p) => `L ${p.x.toFixed(1)} ${p.y.toFixed(1)}`).join(" ") +
          ` L ${last.x.toFixed(1)} ${yBase.toFixed(1)} Z`
        );
      });
  }

  _handleChartScrub(chartKey, ev, padLeft, plotW, svgW, data) {
    const timestamps = data?.timestamps_ms || [];
    const count = timestamps.length;
    if (!count) return;
    const rect = ev.currentTarget?.getBoundingClientRect?.();
    if (!rect || rect.width <= 0) return;

    const clientX =
      ev.touches && ev.touches.length > 0
        ? ev.touches[0].clientX
        : ev.changedTouches && ev.changedTouches.length > 0
          ? ev.changedTouches[0].clientX
          : ev.clientX;
    if (clientX === undefined) return;

    const svgX = ((clientX - rect.left) / rect.width) * svgW;
    const clamped = Math.max(padLeft, Math.min(padLeft + plotW, svgX));
    const frac = (clamped - padLeft) / plotW;
    const startMs = data.start_ms ?? timestamps[0];
    const endMs = data.end_ms ?? timestamps[count - 1];
    const targetMs = startMs + frac * Math.max(1, endMs - startMs);

    let bestIdx = 0;
    let bestDist = Infinity;
    for (let i = 0; i < count; i++) {
      const dist = Math.abs(timestamps[i] - targetMs);
      if (dist < bestDist) {
        bestDist = dist;
        bestIdx = i;
      }
    }
    if (this._statsHoverIdx?.[chartKey] !== bestIdx) {
      this._statsHoverIdx = { ...this._statsHoverIdx, [chartKey]: bestIdx };
    }
  }

  _clearChartScrub(chartKey) {
    if (this._statsHoverIdx?.[chartKey] != null) {
      this._statsHoverIdx = { ...this._statsHoverIdx, [chartKey]: null };
    }
  }

  _renderTimeGridSvg(data, padLeft, plotW, padTop, y0, labelY, toTimeX) {
    const startMs = data.start_ms;
    const endMs = data.end_ms;
    const hours = data.hours || 24;
    const spanMs = Math.max(1, endMs - startMs);
    const nightBands = Array.isArray(data.night_bands) ? data.night_bands : [];

    const tickFracs = hours >= 168 ? [0, 1 / 7, 2 / 7, 3 / 7, 4 / 7, 5 / 7, 6 / 7, 1] : [0, 0.25, 0.5, 0.75, 1];

    return svg`
      ${nightBands.map((band) => {
        const x1 = toTimeX(Math.max(startMs, band.start_ms));
        const x2 = toTimeX(Math.min(endMs, band.end_ms));
        const w = x2 - x1;
        if (w <= 0.5) return "";
        return svg`
          <rect
            x="${x1.toFixed(1)}"
            y="${padTop}"
            width="${w.toFixed(1)}"
            height="${(y0 - padTop).toFixed(1)}"
            fill="rgba(99, 102, 241, 0.08)"
          ></rect>
        `;
      })}

      ${tickFracs.map((frac, idx) => {
        const ts = startMs + frac * spanMs;
        const x = toTimeX(ts);
        const anchor = idx === 0 ? "start" : idx === tickFracs.length - 1 ? "end" : "middle";
        return svg`
          <line
            x1="${x.toFixed(1)}"
            y1="${padTop}"
            x2="${x.toFixed(1)}"
            y2="${y0}"
            stroke="rgba(148, 163, 184, 0.14)"
            stroke-dasharray="3 3"
            stroke-width="1"
          ></line>
          <text
            x="${x.toFixed(1)}"
            y="${labelY}"
            text-anchor="${anchor}"
            fill="var(--secondary-text-color)"
            font-size="9.5"
          >${this._formatStatsAxisTime(ts, hours)}</text>
        `;
      })}
    `;
  }

  _renderSunPrefsSvg(room, currentSunElev) {
    const sunPrefs = room?.sun_prefs || {};
    const samples = Array.isArray(sunPrefs.samples) ? sunPrefs.samples : [];
    const curve = Array.isArray(sunPrefs.curve) ? sunPrefs.curve : [];
    const seedLux = Number(sunPrefs.seed_lux ?? room?.seed_target_lux ?? 40);
    const blendedLux = Number(sunPrefs.blended_lux ?? room?.blended_target_lux ?? seedLux);

    const allLuxVals = [
      seedLux,
      blendedLux,
      ...samples.map((s) => Number(s.lux)).filter((v) => !isNaN(v)),
      ...curve.map(([, l]) => Number(l)).filter((v) => !isNaN(v)),
    ];
    const maxLux = Math.max(10, ...allLuxVals);
    const { yMax, ticks: yTicks } = this._computeNiceAxis(maxLux * 1.15, 4);

    const svgW = 560;
    const svgH = 158;
    const padLeft = 44;
    const padRight = 18;
    const padTop = 14;
    const padBottom = 32;
    const plotW = svgW - padLeft - padRight;
    const plotH = svgH - padTop - padBottom;
    const y0 = padTop + plotH;

    const minElev = -30;
    const maxElev = 70;
    const toX = (elev) =>
      padLeft +
      (Math.max(0, Math.min(1, (Number(elev) - minElev) / (maxElev - minElev)))) * plotW;
    const toY = (lux) =>
      padTop + plotH - Math.max(0, Math.min(1, Number(lux) / yMax)) * plotH;

    const curvePts = curve
      .map(([elev, lux]) => `${toX(elev).toFixed(1)},${toY(lux).toFixed(1)}`)
      .join(" ");
    const xTicks = [-30, -15, 0, 15, 30, 45, 60];
    const horizonX = toX(0);
    const seedY = toY(seedLux);
    const nowElev = Number(currentSunElev ?? 0);
    const nowX = toX(nowElev);
    const nowY = toY(blendedLux);

    return html`
      <div class="passable-section-card">
        <div class="stats-chart-header">
          <div class="stats-chart-title-wrap">
            <span class="stats-chart-title">Sun-Elevation Target Learning</span>
            <span class="zone-inline-chip neutral">
              ${samples.length} sample${samples.length === 1 ? "" : "s"}
            </span>
          </div>
          <div class="stats-chart-submeta">
            Seed ${Math.round(seedLux)} lx • Now ${this._formatCompactNum(blendedLux)} lx
          </div>
        </div>

        <svg
          viewBox="0 0 ${svgW} ${svgH}"
          class="stats-svg"
          role="img"
          aria-label="Learned target lux across sun elevation"
        >
          <rect
            x="${padLeft}"
            y="${padTop}"
            width="${Math.max(0, horizonX - padLeft).toFixed(1)}"
            height="${plotH}"
            fill="rgba(99, 102, 241, 0.08)"
          ></rect>

          ${yTicks.map((val) => {
            const y = toY(val);
            return svg`
              <line
                x1="${padLeft}"
                y1="${y.toFixed(1)}"
                x2="${padLeft + plotW}"
                y2="${y.toFixed(1)}"
                stroke="${val === 0 ? "rgba(148,163,184,0.32)" : "rgba(148,163,184,0.14)"}"
                stroke-dasharray="${val === 0 ? "none" : "3 3"}"
                stroke-width="1"
              ></line>
              <text
                x="${padLeft - 6}"
                y="${(y + 3.5).toFixed(1)}"
                text-anchor="end"
                fill="var(--secondary-text-color)"
                font-size="9.5"
              >${this._formatCompactNum(val)} lx</text>
            `;
          })}

          ${xTicks.map((deg) => {
            const x = toX(deg);
            const isHorizon = deg === 0;
            return svg`
              <line
                x1="${x.toFixed(1)}"
                y1="${padTop}"
                x2="${x.toFixed(1)}"
                y2="${y0}"
                stroke="${isHorizon ? "rgba(148,163,184,0.38)" : "rgba(148,163,184,0.12)"}"
                stroke-dasharray="${isHorizon ? "4 2" : "3 3"}"
                stroke-width="1"
              ></line>
              <text
                x="${x.toFixed(1)}"
                y="${y0 + 13}"
                text-anchor="middle"
                fill="var(--secondary-text-color)"
                font-size="9.5"
              >${deg}°</text>
            `;
          })}

          <text
            x="${padLeft + plotW / 2}"
            y="${y0 + 27}"
            text-anchor="middle"
            fill="var(--secondary-text-color)"
            font-size="9.5"
            font-weight="600"
          >Sun Elevation (Night &lt; 0° • Daylight &gt; 0°)</text>

          <line
            x1="${padLeft}"
            y1="${seedY.toFixed(1)}"
            x2="${padLeft + plotW}"
            y2="${seedY.toFixed(1)}"
            stroke="rgba(148, 163, 184, 0.55)"
            stroke-dasharray="5 3"
            stroke-width="1.3"
          ></line>

          ${curvePts
            ? svg`
                <polyline
                  fill="none"
                  stroke="#38bdf8"
                  stroke-width="2.2"
                  stroke-linecap="round"
                  stroke-linejoin="round"
                  points="${curvePts}"
                ></polyline>
              `
            : ""}

          ${samples.map((s) => {
            const cx = toX(s.elev);
            const cy = toY(s.lux);
            return svg`
              <circle
                cx="${cx.toFixed(1)}"
                cy="${cy.toFixed(1)}"
                r="3.2"
                fill="rgba(245, 158, 11, 0.55)"
                stroke="#f59e0b"
                stroke-width="1"
              ></circle>
            `;
          })}

          <line
            x1="${nowX.toFixed(1)}"
            y1="${padTop}"
            x2="${nowX.toFixed(1)}"
            y2="${y0}"
            stroke="#a855f7"
            stroke-dasharray="3 3"
            stroke-width="1.3"
          ></line>

          <circle
            cx="${nowX.toFixed(1)}"
            cy="${nowY.toFixed(1)}"
            r="4.5"
            fill="#38bdf8"
            stroke="#ffffff"
            stroke-width="1.6"
          ></circle>
        </svg>

        <div class="stats-legend-row">
          <span class="stats-legend-item">
            <span class="stats-legend-line" style="background:#38bdf8;"></span>Learned Target
          </span>
          <span class="stats-legend-item">
            <span class="stats-legend-dash" style="border-color:rgba(148,163,184,0.7);"></span>Seed (${Math.round(seedLux)} lx)
          </span>
          <span class="stats-legend-item">
            <span class="stats-legend-dot" style="background:#f59e0b;"></span>Pref Samples
          </span>
          <span class="stats-legend-item">
            <span class="stats-legend-dot" style="background:#a855f7;"></span>Now (${Math.round(nowElev)}°)
          </span>
        </div>

        ${samples.length === 0
          ? html`
              <div class="stats-muted-note">
                No manual preference samples yet — using ${Math.round(seedLux)} lx seed until manual adjustments are learned.
              </div>
            `
          : ""}
      </div>
    `;
  }

  _renderStatsInspectorTab(data) {
    const rooms = data?.rooms || [];
    if (rooms.length === 0) {
      return html`
        <div class="modal-empty-state">No Smart Light Engine rooms configured yet.</div>
      `;
    }

    const room =
      rooms.find((r) => r.room_id === this._statsSelectedRoom) || rooms[0];
    const timestamps = data.timestamps_ms || [];
    const startMs = data.start_ms;
    const endMs = data.end_ms;
    const spanMs = Math.max(1, endMs - startMs);

    const svgW = 560;
    const svgH = 232;
    const padLeft = 44;
    const padRight = 38;
    const padTop = 14;
    const plotH = 152;
    const y0 = padTop + plotH; // 166
    const plotW = svgW - padLeft - padRight; // 478
    const ribbonY = 176;
    const ribbonH = 14;
    const axisLabelY = 212;

    const toTimeX = (ms) =>
      padLeft + Math.max(0, Math.min(1, (ms - startMs) / spanMs)) * plotW;
    const toPctY = (pct) =>
      padTop + plotH - (Math.max(0, Math.min(100, Number(pct) || 0)) / 100) * plotH;

    const luxVals = (room.lux_series || []).filter((v) => v !== null && !isNaN(v));
    const tgtVals = (room.target_lux_series || []).filter((v) => v !== null && !isNaN(v));
    const maxLux = Math.max(
      10,
      room.blended_target_lux || 40,
      ...luxVals,
      ...tgtVals
    );
    const { yMax: luxYMax, ticks: luxTicks } = this._computeNiceAxis(maxLux * 1.12, 4);
    const toLuxY = (lux) =>
      padTop + plotH - Math.max(0, Math.min(1, Number(lux) / luxYMax)) * plotH;

    const brightAreaPaths = this._buildAreaPaths(
      room.brightness_series || [],
      timestamps,
      toTimeX,
      toPctY,
      y0
    );
    const brightLines = this._buildSegmentedPolylines(
      room.brightness_series || [],
      timestamps,
      toTimeX,
      toPctY
    );
    const luxLines = room.has_lux_sensor
      ? this._buildSegmentedPolylines(room.lux_series || [], timestamps, toTimeX, toLuxY)
      : { polylines: [], points: [] };

    const modeSegments = Array.isArray(room.mode_segments) ? room.mode_segments : [];
    const mediaSegs = modeSegments.filter((s) => s.mode === "media");
    const lateNightSegs = modeSegments.filter((s) => s.mode === "late_night");
    const activeTgtLuxSeries = (room.target_lux_series || []).map((val, idx) => {
      const m = this._getModeAtTimestamp(modeSegments, timestamps[idx], room.active_mode);
      return m === "media" || m === "late_night" ? null : val;
    });
    const tgtLinesDim = room.has_lux_sensor
      ? this._buildSegmentedPolylines(
          room.target_lux_series || [],
          timestamps,
          toTimeX,
          toLuxY
        )
      : { polylines: [], points: [] };
    const tgtLinesActive = room.has_lux_sensor
      ? this._buildSegmentedPolylines(
          activeTgtLuxSeries,
          timestamps,
          toTimeX,
          toLuxY
        )
      : { polylines: [], points: [] };

    const seenModes = new Set(
      modeSegments.map((s) => String(s.mode || "").toLowerCase()).filter(Boolean)
    );
    if (seenModes.size === 0) {
      seenModes.add(String(room.active_mode || "vacant").toLowerCase());
    }
    const presentModes = [
      ...STATS_INSPECTOR_MODE_ORDER.filter((m) => seenModes.has(m)),
      ...[...seenModes].filter((m) => !STATS_INSPECTOR_MODE_ORDER.includes(m)),
    ];

    const hoverIdx = this._statsHoverIdx?.inspector;
    const hasHover =
      hoverIdx !== null &&
      hoverIdx !== undefined &&
      hoverIdx >= 0 &&
      hoverIdx < timestamps.length;
    const hoverTs = hasHover ? timestamps[hoverIdx] : null;
    const hoverLux = hasHover ? room.lux_series?.[hoverIdx] : null;
    const hoverTgt = hasHover ? room.target_lux_series?.[hoverIdx] : null;
    const hoverPct = hasHover ? room.brightness_series?.[hoverIdx] ?? 0 : null;
    const hoverMode = hasHover
      ? this._getModeAtTimestamp(room.mode_segments, hoverTs, room.active_mode)
      : room.active_mode;
    const hoverX = hasHover ? toTimeX(hoverTs) : 0;

    const clipId = `statsModeClip-${String(room.room_id || "room").replace(/[^a-zA-Z0-9_-]/g, "_")}`;

    return html`
      <div class="stats-room-pills thin-scroll">
        ${rooms.map((r) => {
          const isSel = r.room_id === room.room_id;
          return html`
            <button
              type="button"
              class="stats-room-pill ${isSel ? "active" : ""}"
              @click=${() => {
                this._fireHaptic("light");
                this._statsSelectedRoom = r.room_id;
                this._clearChartScrub("inspector");
              }}
            >
              <span class="away-light-dot ${r.is_light_on ? "lit" : ""}"></span>
              <span class="stats-room-pill-name">${r.name}</span>
              <span class="stats-room-pill-meta">
                ${r.has_lux_sensor
                  ? `${r.ambient_lux ?? "--"}/${Math.round(r.blended_target_lux)} lx`
                  : "No lux"}
              </span>
            </button>
          `;
        })}
      </div>

      <div class="passable-section-card">
        <div class="stats-chart-header">
          <div class="stats-chart-title-wrap">
            <span class="stats-chart-title">${room.name}</span>
            <span
              class="stats-mode-chip"
              style="color:${this._getStatsModeColor(room.active_mode)}; border-color:color-mix(in srgb, ${this._getStatsModeColor(room.active_mode)} 40%, transparent); background:color-mix(in srgb, ${this._getStatsModeColor(room.active_mode)} 14%, transparent);"
            >
              ${this._getStatsModeLabel(room.active_mode)}
            </span>
          </div>
          <button
            type="button"
            class="stats-tune-btn"
            @click=${() => this._openModal("engine", null, room.room_id)}
          >
            Tune Room →
          </button>
        </div>

        <div class="stats-scrub-bar">
          ${hasHover
            ? html`
                <span class="stats-scrub-time">
                  ${this._formatStatsTooltipTime(hoverTs, data.hours)}
                </span>
                ${room.has_lux_sensor
                  ? html`
                      <span class="stats-scrub-item">
                        <span class="stats-legend-dot" style="background:#10b981;"></span>
                        Lux: <strong>${hoverLux != null ? `${hoverLux} lx` : "--"}</strong>
                      </span>
                    `
                  : ""}
                ${hoverMode === "media" && room.media_target_pct != null
                  ? html`
                      <span class="stats-scrub-item">
                        <span class="stats-legend-dot" style="background:#a855f7;"></span>
                        Media Target: <strong>${room.media_target_pct}%</strong>
                      </span>
                    `
                  : hoverMode === "late_night" && room.late_night_target_pct != null
                    ? html`
                        <span class="stats-scrub-item">
                          <span class="stats-legend-dot" style="background:#6366f1;"></span>
                          Night Target: <strong>${room.late_night_target_pct}%</strong>
                        </span>
                      `
                    : room.has_lux_sensor
                      ? html`
                          <span class="stats-scrub-item">
                            <span class="stats-legend-dot" style="background:#38bdf8;"></span>
                            Target: <strong>${hoverTgt != null ? `${hoverTgt} lx` : "--"}</strong>
                          </span>
                        `
                      : ""}
                <span class="stats-scrub-item">
                  <span class="stats-legend-dot" style="background:#f59e0b;"></span>
                  ${room.brightness_source === "estimated" ? "On:" : "Dim:"}
                  <strong>${hoverPct}%</strong>
                </span>
                <span class="stats-scrub-item">
                  <span
                    class="stats-legend-dot"
                    style="background:${this._getStatsModeColor(hoverMode)};${hoverMode === "vacant" ? " border:1px solid rgba(148,163,184,0.55);" : ""}"
                  ></span>
                  Mode: <strong>${this._getStatsModeLabel(hoverMode)}</strong>
                </span>
              `
            : html`
                <span class="stats-scrub-hint">Hover or drag chart to inspect</span>
                <span class="stats-scrub-summary">
                  ${room.active_mode === "media" && room.media_target_pct != null
                    ? `Media Target: ${room.media_target_pct}%${room.has_lux_sensor ? ` • Live: ${room.ambient_lux ?? "--"} lx` : ""}`
                    : room.active_mode === "late_night" && room.late_night_target_pct != null
                      ? `Night Target: ${room.late_night_target_pct}%${room.has_lux_sensor ? ` • Live: ${room.ambient_lux ?? "--"} lx` : ""}`
                      : room.has_lux_sensor
                        ? `Live: ${room.ambient_lux ?? "--"} lx • Target: ${room.blended_target_lux} lx`
                        : "No lux sensor — showing brightness & mode"}
                </span>
              `}
        </div>

        <svg
          viewBox="0 0 ${svgW} ${svgH}"
          class="stats-svg stats-chart-interactive"
          role="img"
          aria-label="Room illuminance, brightness, and mode timeline"
          @mousemove=${(ev) =>
            this._handleChartScrub("inspector", ev, padLeft, plotW, svgW, data)}
          @mouseleave=${() => this._clearChartScrub("inspector")}
          @touchstart=${(ev) =>
            this._handleChartScrub("inspector", ev, padLeft, plotW, svgW, data)}
          @touchmove=${(ev) =>
            this._handleChartScrub("inspector", ev, padLeft, plotW, svgW, data)}
          @touchend=${() => this._clearChartScrub("inspector")}
          @touchcancel=${() => this._clearChartScrub("inspector")}
        >
          <defs>
            <linearGradient id="statsBrightGrad" x1="0" y1="0" x2="0" y2="1">
              <stop offset="0%" stop-color="#f59e0b" stop-opacity="0.34" />
              <stop offset="100%" stop-color="#f59e0b" stop-opacity="0.04" />
            </linearGradient>
            <clipPath id="${clipId}">
              <rect
                x="${padLeft}"
                y="${ribbonY}"
                width="${plotW}"
                height="${ribbonH}"
                rx="4"
              ></rect>
            </clipPath>
          </defs>

          ${this._renderTimeGridSvg(data, padLeft, plotW, padTop, y0, axisLabelY, toTimeX)}

          ${room.has_lux_sensor
            ? luxTicks.map((val) => {
                const y = toLuxY(val);
                return svg`
                  <line
                    x1="${padLeft}"
                    y1="${y.toFixed(1)}"
                    x2="${padLeft + plotW}"
                    y2="${y.toFixed(1)}"
                    stroke="${val === 0 ? "rgba(148,163,184,0.32)" : "rgba(148,163,184,0.14)"}"
                    stroke-dasharray="${val === 0 ? "none" : "3 3"}"
                    stroke-width="1"
                  ></line>
                  <text
                    x="${padLeft - 6}"
                    y="${(y + 3.5).toFixed(1)}"
                    text-anchor="end"
                    fill="var(--secondary-text-color)"
                    font-size="9.5"
                  >${this._formatCompactNum(val)} lx</text>
                `;
              })
            : [0, 50, 100].map((pct) => {
                const y = toPctY(pct);
                return svg`
                  <line
                    x1="${padLeft}"
                    y1="${y.toFixed(1)}"
                    x2="${padLeft + plotW}"
                    y2="${y.toFixed(1)}"
                    stroke="${pct === 0 ? "rgba(148,163,184,0.32)" : "rgba(148,163,184,0.14)"}"
                    stroke-dasharray="${pct === 0 ? "none" : "3 3"}"
                    stroke-width="1"
                  ></line>
                `;
              })}

          ${[0, 50, 100].map((pct) => {
            const y = toPctY(pct);
            return svg`
              <text
                x="${padLeft + plotW + 6}"
                y="${(y + 3.5).toFixed(1)}"
                text-anchor="start"
                fill="rgba(245, 158, 11, 0.85)"
                font-size="9"
              >${pct}%</text>
            `;
          })}

          ${brightAreaPaths.map(
            (d) => svg`<path d="${d}" fill="url(#statsBrightGrad)"></path>`
          )}
          ${brightLines.polylines.map(
            (pts) => svg`
              <polyline
                fill="none"
                stroke="rgba(245, 158, 11, 0.72)"
                stroke-width="1.5"
                stroke-linejoin="round"
                points="${pts}"
              ></polyline>
            `
          )}

          ${tgtLinesDim.polylines.map(
            (pts) => svg`
              <polyline
                fill="none"
                stroke="#38bdf8"
                stroke-opacity="0.24"
                stroke-width="1.4"
                stroke-dasharray="5 3"
                stroke-linejoin="round"
                points="${pts}"
              ></polyline>
            `
          )}

          ${tgtLinesActive.polylines.map(
            (pts) => svg`
              <polyline
                fill="none"
                stroke="#38bdf8"
                stroke-width="1.6"
                stroke-dasharray="5 3"
                stroke-linejoin="round"
                points="${pts}"
              ></polyline>
            `
          )}

          ${room.media_target_pct != null
            ? mediaSegs.map((seg) => {
                const x1 = toTimeX(Math.max(startMs, seg.start_ms));
                const x2 = toTimeX(Math.min(endMs, seg.end_ms));
                if (x2 - x1 < 1.5) return "";
                const y = toPctY(room.media_target_pct);
                return svg`
                  <line
                    x1="${x1.toFixed(1)}"
                    y1="${y.toFixed(1)}"
                    x2="${x2.toFixed(1)}"
                    y2="${y.toFixed(1)}"
                    stroke="#a855f7"
                    stroke-width="1.8"
                    stroke-dasharray="4 3"
                  ></line>
                `;
              })
            : ""}

          ${room.late_night_target_pct != null
            ? lateNightSegs.map((seg) => {
                const x1 = toTimeX(Math.max(startMs, seg.start_ms));
                const x2 = toTimeX(Math.min(endMs, seg.end_ms));
                if (x2 - x1 < 1.5) return "";
                const y = toPctY(room.late_night_target_pct);
                return svg`
                  <line
                    x1="${x1.toFixed(1)}"
                    y1="${y.toFixed(1)}"
                    x2="${x2.toFixed(1)}"
                    y2="${y.toFixed(1)}"
                    stroke="#6366f1"
                    stroke-width="1.8"
                    stroke-dasharray="4 3"
                  ></line>
                `;
              })
            : ""}

          ${luxLines.polylines.map(
            (pts) => svg`
              <polyline
                fill="none"
                stroke="#10b981"
                stroke-width="2.2"
                stroke-linecap="round"
                stroke-linejoin="round"
                points="${pts}"
              ></polyline>
            `
          )}

          <text
            x="${padLeft - 6}"
            y="${ribbonY + 10.5}"
            text-anchor="end"
            fill="var(--secondary-text-color)"
            font-size="9"
            font-weight="600"
          >Mode</text>

          <g clip-path="url(#${clipId})">
            <rect
              x="${padLeft}"
              y="${ribbonY}"
              width="${plotW}"
              height="${ribbonH}"
              fill="rgba(148, 163, 184, 0.14)"
            ></rect>
            ${(room.mode_segments || []).map((seg) => {
              const x1 = toTimeX(Math.max(startMs, seg.start_ms));
              const x2 = toTimeX(Math.min(endMs, seg.end_ms));
              const w = x2 - x1;
              if (w <= 0.3) return "";
              return svg`
                <rect
                  x="${x1.toFixed(1)}"
                  y="${ribbonY}"
                  width="${w.toFixed(1)}"
                  height="${ribbonH}"
                  fill="${this._getStatsModeColor(seg.mode)}"
                ></rect>
              `;
            })}
          </g>

          ${hasHover
            ? svg`
                <line
                  x1="${hoverX.toFixed(1)}"
                  y1="${padTop}"
                  x2="${hoverX.toFixed(1)}"
                  y2="${ribbonY + ribbonH}"
                  stroke="var(--primary-text-color)"
                  stroke-opacity="0.45"
                  stroke-width="1.2"
                ></line>
                ${hoverPct !== null
                  ? svg`
                      <circle
                        cx="${hoverX.toFixed(1)}"
                        cy="${toPctY(hoverPct).toFixed(1)}"
                        r="3.2"
                        fill="#f59e0b"
                        stroke="#ffffff"
                        stroke-width="1.3"
                      ></circle>
                    `
                  : ""}
                ${hoverMode === "media" && room.media_target_pct != null
                  ? svg`
                      <circle
                        cx="${hoverX.toFixed(1)}"
                        cy="${toPctY(room.media_target_pct).toFixed(1)}"
                        r="3.2"
                        fill="#a855f7"
                        stroke="#ffffff"
                        stroke-width="1.3"
                      ></circle>
                    `
                  : hoverMode === "late_night" && room.late_night_target_pct != null
                    ? svg`
                        <circle
                          cx="${hoverX.toFixed(1)}"
                          cy="${toPctY(room.late_night_target_pct).toFixed(1)}"
                          r="3.2"
                          fill="#6366f1"
                          stroke="#ffffff"
                          stroke-width="1.3"
                        ></circle>
                      `
                    : room.has_lux_sensor && hoverTgt != null
                      ? svg`
                          <circle
                            cx="${hoverX.toFixed(1)}"
                            cy="${toLuxY(hoverTgt).toFixed(1)}"
                            r="3.2"
                            fill="#38bdf8"
                            stroke="#ffffff"
                            stroke-width="1.3"
                          ></circle>
                        `
                      : ""}
                ${room.has_lux_sensor && hoverLux != null
                  ? svg`
                      <circle
                        cx="${hoverX.toFixed(1)}"
                        cy="${toLuxY(hoverLux).toFixed(1)}"
                        r="4"
                        fill="#10b981"
                        stroke="#ffffff"
                        stroke-width="1.5"
                      ></circle>
                    `
                  : ""}
              `
            : ""}
        </svg>

        <div class="stats-legend-row">
          ${room.has_lux_sensor
            ? html`
                <span class="stats-legend-item">
                  <span class="stats-legend-line" style="background:#10b981;"></span>Ambient Lux
                </span>
                <span class="stats-legend-item">
                  <span class="stats-legend-dash" style="border-color:#38bdf8;"></span>Target Lux
                </span>
              `
            : ""}
          <span class="stats-legend-item">
            <span class="stats-legend-dot" style="background:#f59e0b;"></span>${room.brightness_source === "estimated" ? "Light On % (est.)" : "Brightness %"}
          </span>
          ${mediaSegs.length > 0 && room.media_target_pct != null
            ? html`
                <span class="stats-legend-item">
                  <span class="stats-legend-dash" style="border-color:#a855f7;"></span>Media Target (${room.media_target_pct}%)
                </span>
              `
            : ""}
          ${lateNightSegs.length > 0 && room.late_night_target_pct != null
            ? html`
                <span class="stats-legend-item">
                  <span class="stats-legend-dash" style="border-color:#6366f1;"></span>Night Target (${room.late_night_target_pct}%)
                </span>
              `
            : ""}
          <span class="stats-legend-item">
            <span class="stats-legend-swatch" style="background:rgba(99,102,241,0.22); border:1px solid rgba(99,102,241,0.45);"></span>Night Shade
          </span>
        </div>

        <div class="stats-legend-row stats-mode-legend">
          <span class="stats-legend-prefix">Mode</span>
          ${presentModes.map((m) => {
            const hrs = Number(room.mode_hours?.[m] || 0);
            return html`
              <span class="stats-legend-item">
                <span
                  class="stats-legend-swatch ${m === "vacant" ? "vacant" : ""}"
                  style="background:${this._getStatsModeColor(m)};"
                ></span>
                <span>${this._getStatsModeLabel(m)}</span>
                ${hrs > 0
                  ? html`<span class="stats-legend-dur">${this._formatHoursShort(hrs)}</span>`
                  : ""}
              </span>
            `;
          })}
        </div>

        <div class="stats-mini-metrics">
          <div class="stats-mini-metric">
            <span class="mini-label">Lit Time</span>
            <span class="mini-val">${this._formatHoursShort(room.lit_hours)}</span>
          </div>
          <div class="stats-mini-metric">
            <span class="mini-label">Lux Min / Avg / Max</span>
            <span class="mini-val">
              ${room.has_lux_sensor && room.lux_avg != null
                ? `${this._formatCompactNum(room.lux_min)} / ${this._formatCompactNum(room.lux_avg)} / ${this._formatCompactNum(room.lux_max)}`
                : "--"}
            </span>
          </div>
          <div class="stats-mini-metric">
            <span class="mini-label">Overrides</span>
            <span class="mini-val">
              ${room.override_events} (${this._formatHoursShort(room.override_hours)})
            </span>
          </div>
          <div class="stats-mini-metric">
            <span class="mini-label">Daylight Met</span>
            <span class="mini-val">
              ${room.daylight_harvest_pct != null ? `${room.daylight_harvest_pct}%` : "--"}
            </span>
          </div>
        </div>

        ${Array.isArray(room.fixtures) && room.fixtures.length > 1
          ? html`
              <div class="stats-fixtures-strip">
                <span class="stats-fixtures-label">Fixtures</span>
                <div class="stats-fixtures-chips">
                  ${room.fixtures.map(
                    (f) => html`
                      <span class="stats-fixture-chip" title="${f.entity_id}">
                        <span class="away-light-dot ${f.is_on ? "lit" : ""}"></span>
                        <span class="stats-fixture-name">${f.name}</span>
                        ${f.role === "secondary"
                          ? html`<span class="stats-fixture-role">Aux</span>`
                          : ""}
                        <span class="stats-fixture-hrs">${this._formatHoursShort(f.lit_hours)}</span>
                      </span>
                    `
                  )}
                </div>
              </div>
            `
          : ""}
      </div>

      ${this._renderSunPrefsSvg(room, data.current_sun_elev)}
    `;
  }

  _renderStatsCompareTab(data) {
    const allRooms = data?.rooms || [];
    if (allRooms.length === 0) {
      return html`
        <div class="modal-empty-state">No Smart Light Engine rooms configured yet.</div>
      `;
    }

    const floors = Array.isArray(data.floors) ? data.floors : [];
    const colorByRoom = {};
    allRooms.forEach((r, idx) => {
      colorByRoom[r.room_id] = STATS_SERIES_COLORS[idx % STATS_SERIES_COLORS.length];
    });

    const luxRooms = allRooms.filter((r) => r.has_lux_sensor);
    const noLuxRooms = allRooms.filter((r) => !r.has_lux_sensor);
    const filteredRooms =
      this._statsCompareFloor === "all"
        ? luxRooms
        : luxRooms.filter((r) => r.floor_id === this._statsCompareFloor);
    const visibleRooms = filteredRooms.filter(
      (r) => !this._statsHiddenRooms?.[r.room_id]
    );

    const scale = this._statsCompareScale || "raw";
    const transformVal = (rawVal, room) => {
      if (rawVal === null || rawVal === undefined || isNaN(Number(rawVal))) return null;
      const v = Math.max(0, Number(rawVal));
      if (scale === "log") {
        return Math.log10(v + 1);
      }
      if (scale === "pct_target") {
        const tgt = Math.max(1, Number(room.blended_target_lux || room.seed_target_lux || 40));
        return (v / tgt) * 100;
      }
      return v;
    };

    const transformedByRoom = {};
    const allTransformed = [];
    let maxRawObserved = 10;
    for (const r of visibleRooms) {
      const arr = (r.lux_series || []).map((v) => {
        if (v !== null && !isNaN(Number(v))) {
          maxRawObserved = Math.max(maxRawObserved, Number(v));
        }
        const tv = transformVal(v, r);
        if (tv !== null) allTransformed.push(tv);
        return tv;
      });
      transformedByRoom[r.room_id] = arr;
    }

    const svgW = 560;
    const svgH = 242;
    const padLeft = 46;
    const padRight = 16;
    const padTop = 14;
    const padBottom = 30;
    const plotW = svgW - padLeft - padRight;
    const plotH = svgH - padTop - padBottom;
    const y0 = padTop + plotH;

    const timestamps = data.timestamps_ms || [];
    const startMs = data.start_ms;
    const endMs = data.end_ms;
    const spanMs = Math.max(1, endMs - startMs);
    const toTimeX = (ms) =>
      padLeft + Math.max(0, Math.min(1, (ms - startMs) / spanMs)) * plotW;

    let yMax = 100;
    let yTicks = [];
    if (scale === "log") {
      const candidates = [0, 1, 5, 10, 25, 50, 100, 250, 500, 1000, 2000];
      const cap = candidates.find((c) => c >= Math.max(50, maxRawObserved)) || 2000;
      yMax = Math.log10(cap + 1);
      const rawTicks = candidates.filter((c) => c <= cap);
      const minPixelGap = 17;
      let lastY = Infinity;
      yTicks = [];
      for (const tickLux of rawTicks) {
        const ty = padTop + plotH - (Math.log10(tickLux + 1) / yMax) * plotH;
        if (lastY - ty >= minPixelGap || tickLux === cap) {
          yTicks.push({
            pos: Math.log10(tickLux + 1),
            label: `${this._formatCompactNum(tickLux)} lx`,
            isZero: tickLux === 0,
          });
          lastY = ty;
        }
      }
    } else if (scale === "pct_target") {
      const peakPct = Math.max(120, ...(allTransformed.length ? allTransformed : [120]));
      const nice = this._computeNiceAxis(peakPct * 1.08, 4);
      yMax = Math.max(100, nice.yMax);
      yTicks = nice.ticks.map((t) => ({
        pos: t,
        label: `${this._formatCompactNum(t)}%`,
        isZero: t === 0,
      }));
    } else {
      const peakLux = Math.max(10, ...(allTransformed.length ? allTransformed : [40]));
      const nice = this._computeNiceAxis(peakLux * 1.12, 4);
      yMax = nice.yMax;
      yTicks = nice.ticks.map((t) => ({
        pos: t,
        label: `${this._formatCompactNum(t)} lx`,
        isZero: t === 0,
      }));
    }

    const toY = (val) =>
      padTop + plotH - Math.max(0, Math.min(1, Number(val) / yMax)) * plotH;

    const hoverIdx = this._statsHoverIdx?.compare;
    const hasHover =
      hoverIdx !== null &&
      hoverIdx !== undefined &&
      hoverIdx >= 0 &&
      hoverIdx < timestamps.length;
    const hoverTs = hasHover ? timestamps[hoverIdx] : null;
    const hoverX = hasHover ? toTimeX(hoverTs) : 0;

    const hoverEntries = hasHover
      ? visibleRooms
          .map((r) => {
            const raw = r.lux_series?.[hoverIdx];
            const trans = transformedByRoom[r.room_id]?.[hoverIdx];
            return { room: r, raw, trans };
          })
          .filter((e) => e.raw !== null && e.raw !== undefined)
          .sort((a, b) => (b.trans ?? -1) - (a.trans ?? -1))
      : [];

    return html`
      <div class="stats-compare-toolbar">
        ${floors.length > 0
          ? html`
              <div class="modal-filter-pills">
                <button
                  type="button"
                  class="modal-filter-pill ${this._statsCompareFloor === "all" ? "active" : ""}"
                  @click=${() => {
                    this._fireHaptic("light");
                    this._statsCompareFloor = "all";
                  }}
                >
                  All
                </button>
                ${floors.map(
                  (f) => html`
                    <button
                      type="button"
                      class="modal-filter-pill ${this._statsCompareFloor === f.id ? "active" : ""}"
                      @click=${() => {
                        this._fireHaptic("light");
                        this._statsCompareFloor = f.id;
                      }}
                    >
                      ${f.name}
                    </button>
                  `
                )}
              </div>
            `
          : html`<span></span>`}

        <div class="stats-segmented">
          ${[
            { id: "raw", label: "Raw (lx)" },
            { id: "log", label: "Log (lx)" },
            { id: "pct_target", label: "% Target" },
          ].map(
            (opt) => html`
              <button
                type="button"
                class="stats-seg-btn ${scale === opt.id ? "active" : ""}"
                @click=${() => {
                  this._fireHaptic("light");
                  this._statsCompareScale = opt.id;
                }}
              >
                ${opt.label}
              </button>
            `
          )}
        </div>
      </div>

      <div class="passable-section-card">
        <div class="stats-scrub-bar">
          ${hasHover
            ? html`
                <span class="stats-scrub-time">
                  ${this._formatStatsTooltipTime(hoverTs, data.hours)}
                </span>
                ${hoverEntries.length > 0
                  ? hoverEntries.slice(0, 4).map(
                      (entry) => html`
                        <span class="stats-scrub-item">
                          <span
                            class="stats-legend-dot"
                            style="background:${colorByRoom[entry.room.room_id]};"
                          ></span>
                          ${entry.room.name}:
                          <strong>
                            ${scale === "pct_target"
                              ? `${Math.round(entry.trans)}%`
                              : `${entry.raw} lx`}
                          </strong>
                        </span>
                      `
                    )
                  : html`<span class="stats-scrub-hint">No sensor readings</span>`}
              `
            : html`
                <span class="stats-scrub-hint">
                  Tap a room chip below to toggle visibility, or → to inspect
                </span>
              `}
        </div>

        <svg
          viewBox="0 0 ${svgW} ${svgH}"
          class="stats-svg stats-chart-interactive"
          role="img"
          aria-label="Multi-room illuminance comparison"
          @mousemove=${(ev) =>
            this._handleChartScrub("compare", ev, padLeft, plotW, svgW, data)}
          @mouseleave=${() => this._clearChartScrub("compare")}
          @touchstart=${(ev) =>
            this._handleChartScrub("compare", ev, padLeft, plotW, svgW, data)}
          @touchmove=${(ev) =>
            this._handleChartScrub("compare", ev, padLeft, plotW, svgW, data)}
          @touchend=${() => this._clearChartScrub("compare")}
          @touchcancel=${() => this._clearChartScrub("compare")}
        >
          ${this._renderTimeGridSvg(data, padLeft, plotW, padTop, y0, y0 + 14, toTimeX)}

          ${yTicks.map((t) => {
            const y = toY(t.pos);
            return svg`
              <line
                x1="${padLeft}"
                y1="${y.toFixed(1)}"
                x2="${padLeft + plotW}"
                y2="${y.toFixed(1)}"
                stroke="${t.isZero ? "rgba(148,163,184,0.32)" : "rgba(148,163,184,0.14)"}"
                stroke-dasharray="${t.isZero ? "none" : "3 3"}"
                stroke-width="1"
              ></line>
              <text
                x="${padLeft - 6}"
                y="${(y + 3.5).toFixed(1)}"
                text-anchor="end"
                fill="var(--secondary-text-color)"
                font-size="9.5"
              >${t.label}</text>
            `;
          })}

          ${scale === "pct_target"
            ? svg`
                <line
                  x1="${padLeft}"
                  y1="${toY(100).toFixed(1)}"
                  x2="${padLeft + plotW}"
                  y2="${toY(100).toFixed(1)}"
                  stroke="#38bdf8"
                  stroke-dasharray="5 3"
                  stroke-width="1.4"
                ></line>
                <text
                  x="${padLeft + plotW - 4}"
                  y="${(toY(100) - 4).toFixed(1)}"
                  text-anchor="end"
                  fill="#38bdf8"
                  font-size="9"
                  font-weight="700"
                >100% Target</text>
              `
            : ""}

          ${visibleRooms.map((r) => {
            const color = colorByRoom[r.room_id];
            const series = transformedByRoom[r.room_id] || [];
            const { polylines } = this._buildSegmentedPolylines(
              series,
              timestamps,
              toTimeX,
              toY
            );
            return polylines.map(
              (pts) => svg`
                <polyline
                  fill="none"
                  stroke="${color}"
                  stroke-width="2"
                  stroke-linecap="round"
                  stroke-linejoin="round"
                  points="${pts}"
                ></polyline>
              `
            );
          })}

          ${hasHover
            ? svg`
                <line
                  x1="${hoverX.toFixed(1)}"
                  y1="${padTop}"
                  x2="${hoverX.toFixed(1)}"
                  y2="${y0}"
                  stroke="var(--primary-text-color)"
                  stroke-opacity="0.45"
                  stroke-width="1.2"
                ></line>
                ${hoverEntries.map((entry) => {
                  const cy = toY(entry.trans);
                  return svg`
                    <circle
                      cx="${hoverX.toFixed(1)}"
                      cy="${cy.toFixed(1)}"
                      r="3.4"
                      fill="${colorByRoom[entry.room.room_id]}"
                      stroke="#ffffff"
                      stroke-width="1.3"
                    ></circle>
                  `;
                })}
              `
            : ""}
        </svg>

        ${visibleRooms.length === 0
          ? html`
              <div class="stats-muted-note">
                ${filteredRooms.length === 0
                  ? "No illuminance sensors on this floor."
                  : "All rooms hidden — tap a room chip below to show."}
              </div>
            `
          : ""}

        <div class="stats-compare-legend">
          ${filteredRooms.map((r) => {
            const hidden = Boolean(this._statsHiddenRooms?.[r.room_id]);
            const color = colorByRoom[r.room_id];
            const liveVal =
              scale === "pct_target" && r.ambient_lux != null
                ? `${Math.round((r.ambient_lux / Math.max(1, r.blended_target_lux || 40)) * 100)}%`
                : r.ambient_lux != null
                  ? `${r.ambient_lux} lx`
                  : "--";
            return html`
              <div class="stats-compare-chip ${hidden ? "hidden-series" : ""}">
                <button
                  type="button"
                  class="stats-compare-toggle"
                  @click=${() => {
                    this._fireHaptic("light");
                    this._statsHiddenRooms = {
                      ...this._statsHiddenRooms,
                      [r.room_id]: !hidden,
                    };
                  }}
                >
                  <span class="stats-legend-dot" style="background:${color};"></span>
                  <span class="stats-compare-name">${r.name}</span>
                  <span class="stats-compare-val">${liveVal}</span>
                </button>
                <button
                  type="button"
                  class="stats-compare-jump"
                  title="Inspect ${r.name}"
                  @click=${() => {
                    this._fireHaptic("light");
                    this._statsSelectedRoom = r.room_id;
                    this._statsTab = "inspector";
                    this._clearChartScrub("inspector");
                  }}
                >
                  →
                </button>
              </div>
            `;
          })}
        </div>

        ${noLuxRooms.length > 0
          ? html`
              <div class="stats-muted-note">
                Without lux sensor: ${noLuxRooms.map((r) => r.name).join(", ")}
              </div>
            `
          : ""}
      </div>
    `;
  }

  _renderStatsUsageTab(data) {
    if (!data) {
      return html`
        <div class="modal-empty-state">No lighting telemetry available yet.</div>
      `;
    }
    const rooms = data.rooms || [];
    const timeline = data.lights_on_timeline || {
      counts: [],
      peak_on: 0,
      avg_on: 0,
      total_tracked: 0,
    };
    const sortBy = this._statsUsageSort || "lit";

    const sortedRooms = [...rooms].sort((a, b) => {
      if (sortBy === "overrides") {
        if (b.override_hours !== a.override_hours) {
          return b.override_hours - a.override_hours;
        }
        if (b.override_events !== a.override_events) {
          return b.override_events - a.override_events;
        }
      }
      return (b.lit_hours || 0) - (a.lit_hours || 0);
    });

    const roomActiveTotal = (r) =>
      STATS_USAGE_MODE_ORDER.reduce(
        (sum, mode) => sum + Number(r.mode_hours?.[mode] || 0),
        0
      );
    const maxScaleHrs = Math.max(
      0.5,
      ...sortedRooms.map((r) => Math.max(roomActiveTotal(r), r.lit_hours || 0))
    );

    const usedModes = STATS_USAGE_MODE_ORDER.filter((m) =>
      sortedRooms.some((r) => Number(r.mode_hours?.[m] || 0) > 0)
    );
    const legendModes = usedModes.length > 0 ? usedModes : ["occupied", "manual_override"];

    // Whole-home lights ON chart geometry
    const timestamps = data.timestamps_ms || [];
    const counts = Array.isArray(timeline.counts) ? timeline.counts : [];
    const svgW = 560;
    const svgH = 155;
    const padLeft = 36;
    const padRight = 14;
    const padTop = 14;
    const padBottom = 28;
    const plotW = svgW - padLeft - padRight;
    const plotH = svgH - padTop - padBottom;
    const y0 = padTop + plotH;

    const startMs = data.start_ms || 0;
    const endMs = data.end_ms || 1;
    const spanMs = Math.max(1, endMs - startMs);
    const toTimeX = (ms) =>
      padLeft + Math.max(0, Math.min(1, (ms - startMs) / spanMs)) * plotW;

    const maxCount = Math.max(2, timeline.peak_on || 0, ...counts);
    const { yMax, ticks: yTicks } = this._computeNiceAxis(maxCount, 4);
    const toY = (val) =>
      padTop + plotH - Math.max(0, Math.min(1, Number(val) / yMax)) * plotH;

    const areaPaths = this._buildAreaPaths(counts, timestamps, toTimeX, toY, y0);
    const countLines = this._buildSegmentedPolylines(counts, timestamps, toTimeX, toY);

    const hoverIdx = this._statsHoverIdx?.homeLights;
    const hasHover =
      hoverIdx !== null &&
      hoverIdx !== undefined &&
      hoverIdx >= 0 &&
      hoverIdx < timestamps.length;
    const hoverTs = hasHover ? timestamps[hoverIdx] : null;
    const hoverCount = hasHover ? counts[hoverIdx] ?? 0 : null;
    const hoverX = hasHover ? toTimeX(hoverTs) : 0;

    return html`
      ${sortedRooms.length > 0
        ? html`
            <div class="passable-section-card">
              <div class="stats-chart-header">
                <span class="stats-chart-title">Room Activity & Mode Breakdown</span>
                <div class="stats-segmented">
                  <button
                    type="button"
                    class="stats-seg-btn ${sortBy === "lit" ? "active" : ""}"
                    @click=${() => {
                      this._fireHaptic("light");
                      this._statsUsageSort = "lit";
                    }}
                  >
                    Lit Time
                  </button>
                  <button
                    type="button"
                    class="stats-seg-btn ${sortBy === "overrides" ? "active" : ""}"
                    @click=${() => {
                      this._fireHaptic("light");
                      this._statsUsageSort = "overrides";
                    }}
                  >
                    Overrides
                  </button>
                </div>
              </div>

              <div class="stats-usage-list">
                ${sortedRooms.map((r) => {
                  const totalModeHrs = roomActiveTotal(r);
                  const denom = maxScaleHrs;
                  return html`
                    <button
                      type="button"
                      class="stats-usage-row"
                      @click=${() => {
                        this._fireHaptic("light");
                        this._statsSelectedRoom = r.room_id;
                        this._statsTab = "inspector";
                        this._clearChartScrub("inspector");
                      }}
                    >
                      <div class="stats-usage-row-top">
                        <div class="stats-usage-name-wrap">
                          <span class="stats-usage-name">${r.name}</span>
                          <span class="zone-inline-chip neutral">${r.auto_pct ?? 100}% Auto</span>
                          ${r.override_events > 0
                            ? html`
                                <span class="zone-inline-chip warning">
                                  ${r.override_events} ovr
                                </span>
                              `
                            : ""}
                        </div>
                        <span class="stats-usage-lit">
                          Lit ${this._formatHoursShort(r.lit_hours)}
                          ${totalModeHrs > 0
                            ? ` · Act ${this._formatHoursShort(totalModeHrs)}`
                            : ""}
                        </span>
                      </div>

                      <div class="stats-stacked-track">
                        ${STATS_USAGE_MODE_ORDER.map((mode) => {
                          const hrs = Number(r.mode_hours?.[mode] || 0);
                          if (hrs <= 0) return "";
                          const widthPct = Math.max(1.5, (hrs / denom) * 100);
                          return html`
                            <span
                              class="stats-stacked-seg"
                              style="width:${widthPct.toFixed(2)}%; background:${this._getStatsModeColor(mode)};"
                              title="${this._getStatsModeLabel(mode)}: ${this._formatHoursShort(hrs)}"
                            ></span>
                          `;
                        })}
                      </div>
                    </button>
                  `;
                })}
              </div>

              <div class="stats-legend-row">
                ${legendModes.map(
                  (mode) => html`
                    <span class="stats-legend-item">
                      <span
                        class="stats-legend-dot"
                        style="background:${this._getStatsModeColor(mode)};"
                      ></span>
                      ${this._getStatsModeLabel(mode)}
                    </span>
                  `
                )}
              </div>
            </div>
          `
        : ""}

      <div class="passable-section-card">
        <div class="stats-chart-header">
          <div class="stats-chart-title-wrap">
            <span class="stats-chart-title">Whole-Home Lights On</span>
            <span class="zone-inline-chip neutral">Peak ${timeline.peak_on ?? 0}</span>
            <span class="zone-inline-chip neutral">Avg ${timeline.avg_on ?? 0}</span>
          </div>
          <span class="stats-chart-submeta">${timeline.total_tracked ?? 0} lights tracked</span>
        </div>

        <div class="stats-scrub-bar">
          ${hasHover
            ? html`
                <span class="stats-scrub-time">
                  ${this._formatStatsTooltipTime(hoverTs, data.hours)}
                </span>
                <span class="stats-scrub-item">
                  <span class="stats-legend-dot" style="background:#f59e0b;"></span>
                  <strong>${hoverCount}</strong> light${hoverCount === 1 ? "" : "s"} on
                </span>
              `
            : html`
                <span class="stats-scrub-hint">
                  Hover or drag to inspect concurrent lights ON
                </span>
              `}
        </div>

        <svg
          viewBox="0 0 ${svgW} ${svgH}"
          class="stats-svg stats-chart-interactive"
          role="img"
          aria-label="Whole-home concurrent lights on timeline"
          @mousemove=${(ev) =>
            this._handleChartScrub("homeLights", ev, padLeft, plotW, svgW, data)}
          @mouseleave=${() => this._clearChartScrub("homeLights")}
          @touchstart=${(ev) =>
            this._handleChartScrub("homeLights", ev, padLeft, plotW, svgW, data)}
          @touchmove=${(ev) =>
            this._handleChartScrub("homeLights", ev, padLeft, plotW, svgW, data)}
          @touchend=${() => this._clearChartScrub("homeLights")}
          @touchcancel=${() => this._clearChartScrub("homeLights")}
        >
          <defs>
            <linearGradient id="statsHomeLightsGrad" x1="0" y1="0" x2="0" y2="1">
              <stop offset="0%" stop-color="#f59e0b" stop-opacity="0.34" />
              <stop offset="100%" stop-color="#f59e0b" stop-opacity="0.03" />
            </linearGradient>
          </defs>

          ${this._renderTimeGridSvg(data, padLeft, plotW, padTop, y0, y0 + 14, toTimeX)}

          ${yTicks.map((val) => {
            const y = toY(val);
            return svg`
              <line
                x1="${padLeft}"
                y1="${y.toFixed(1)}"
                x2="${padLeft + plotW}"
                y2="${y.toFixed(1)}"
                stroke="${val === 0 ? "rgba(148,163,184,0.32)" : "rgba(148,163,184,0.14)"}"
                stroke-dasharray="${val === 0 ? "none" : "3 3"}"
                stroke-width="1"
              ></line>
              <text
                x="${padLeft - 6}"
                y="${(y + 3.5).toFixed(1)}"
                text-anchor="end"
                fill="var(--secondary-text-color)"
                font-size="9.5"
              >${Math.round(val)}</text>
            `;
          })}

          ${areaPaths.map(
            (d) => svg`<path d="${d}" fill="url(#statsHomeLightsGrad)"></path>`
          )}
          ${countLines.polylines.map(
            (pts) => svg`
              <polyline
                fill="none"
                stroke="#f59e0b"
                stroke-width="2"
                stroke-linejoin="round"
                points="${pts}"
              ></polyline>
            `
          )}

          ${hasHover
            ? svg`
                <line
                  x1="${hoverX.toFixed(1)}"
                  y1="${padTop}"
                  x2="${hoverX.toFixed(1)}"
                  y2="${y0}"
                  stroke="var(--primary-text-color)"
                  stroke-opacity="0.45"
                  stroke-width="1.2"
                ></line>
                <circle
                  cx="${hoverX.toFixed(1)}"
                  cy="${toY(hoverCount).toFixed(1)}"
                  r="4"
                  fill="#f59e0b"
                  stroke="#ffffff"
                  stroke-width="1.5"
                ></circle>
              `
            : ""}
        </svg>
      </div>
    `;
  }

  _renderStatsModal(metrics) {
    if (!this._statsModalOpen) return "";

    const data = this._statsData;
    const kpis = data?.kpis || {};
    const hoursLabel =
      this._statsHours === 168 ? "7d" : `${this._statsHours || 24}h`;
    const roomCount = kpis.total_rooms ?? metrics.totalRooms ?? 0;
    const kelvin =
      kpis.current_circadian_kelvin ?? metrics.circadianKelvin ?? null;

    const tabs = [
      { id: "inspector", label: "Room Inspector", icon: "mdi:chart-areaspline" },
      { id: "compare", label: "All Rooms", icon: "mdi:chart-multiple" },
      { id: "usage", label: "Usage & Overrides", icon: "mdi:chart-bar-stacked" },
    ];

    return html`
      <div
        class="popup-overlay"
        @click=${(ev) => {
          if (ev.target === ev.currentTarget) this._closeStatsModal();
        }}
      >
        <div
          class="popup-content stats-modal"
          @touchstart=${this._handlePopupTouchStart}
          @touchmove=${this._handlePopupTouchMove}
          @touchend=${this._handlePopupTouchEnd}
          @touchcancel=${this._handlePopupTouchCancel}
        >
          <div class="drag-handle"></div>

          <div class="popup-header">
            <div class="popup-header-left">
              <button
                type="button"
                class="close-button"
                @click=${() => this._closeStatsModal()}
                aria-label="Close"
                title="Close"
              >
                <ha-icon icon="mdi:close"></ha-icon>
              </button>
              <div class="light-zone-icon-wrap lit">
                <ha-icon icon="mdi:chart-line" style="--mdc-icon-size:20px;"></ha-icon>
              </div>
              <div>
                <h3>Light Stats</h3>
                <div class="popup-header-sub">
                  Last ${hoursLabel}
                  ${roomCount > 0 ? ` • ${roomCount} Room${roomCount === 1 ? "" : "s"}` : ""}
                  ${kelvin ? ` • ${kelvin}K` : ""}
                </div>
              </div>
            </div>

            <div class="popup-header-actions">
              <div class="stats-segmented">
                ${[
                  { h: 6, label: "6h" },
                  { h: 24, label: "24h" },
                  { h: 168, label: "7d" },
                ].map(
                  (opt) => html`
                    <button
                      type="button"
                      class="stats-seg-btn ${this._statsHours === opt.h ? "active" : ""}"
                      @click=${() => {
                        this._fireHaptic("light");
                        if (this._statsHours !== opt.h) {
                          this._statsHours = opt.h;
                          this._statsHoverIdx = {};
                          this._fetchStats(opt.h, false);
                        }
                      }}
                    >
                      ${opt.label}
                    </button>
                  `
                )}
              </div>

              <button
                type="button"
                class="icon-circle-btn ${this._statsLoading ? "spinning" : ""}"
                @click=${() => {
                  this._fireHaptic("light");
                  this._fetchStats(this._statsHours, true);
                }}
                title="Refresh stats"
                aria-label="Refresh stats"
              >
                <ha-icon icon="mdi:refresh" style="--mdc-icon-size:18px;"></ha-icon>
              </button>

              <button
                type="button"
                class="icon-circle-btn"
                @click=${() => this._openModal(this._returnModalTab || "lights")}
                title="Switch to Lighting Command Center"
                aria-label="Switch to Lighting Command Center"
              >
                <ha-icon icon="mdi:tune-variant" style="--mdc-icon-size:18px;"></ha-icon>
              </button>
            </div>
          </div>

          ${this._statsLoading && !data
            ? html`
                <div class="stats-loading-state">
                  <ha-icon icon="mdi:chart-timeline-variant" style="--mdc-icon-size:28px; color:var(--primary-color);"></ha-icon>
                  <span>Loading ${hoursLabel} lighting telemetry...</span>
                </div>
              `
            : this._statsError && !data
              ? html`
                  <div class="stats-error-state">
                    <span>${this._statsError}</span>
                    <button
                      type="button"
                      class="primary-action-btn"
                      @click=${() => this._fetchStats(this._statsHours, true)}
                    >
                      Retry
                    </button>
                  </div>
                `
              : !data
                ? html`
                    <div class="stats-loading-state">
                      <span>Waiting for lighting telemetry...</span>
                    </div>
                  `
                : html`
                    ${data.recorder_available === false
                    ? html`
                        <div class="stats-warn-banner">
                          Recorder history unavailable — showing live snapshots only.
                        </div>
                      `
                    : ""}

                  <div class="light-kpi-grid">
                    <div class="light-kpi-card">
                      <span class="kpi-label">LIT TIME</span>
                      <span class="kpi-val">
                        ${this._formatHoursShort(kpis.total_lit_hours)}
                      </span>
                      <span class="kpi-sub">
                        ${kpis.busiest_room_name
                          ? `Top: ${kpis.busiest_room_name} (${this._formatHoursShort(kpis.busiest_room_hours)})`
                          : "All idle"}
                      </span>
                    </div>

                    <div class="light-kpi-card">
                      <span class="kpi-label">AUTOMATION</span>
                      <span
                        class="kpi-val ${(kpis.auto_pct ?? 100) >= 90 ? "green" : "amber"}"
                      >
                        ${kpis.auto_pct ?? 100}%
                      </span>
                      <span class="kpi-sub">
                        ${kpis.override_events > 0
                          ? `${kpis.override_events} ovr (${this._formatHoursShort(kpis.override_hours)})`
                          : "0 overrides"}
                      </span>
                    </div>

                    <div class="light-kpi-card">
                      <span class="kpi-label">DAYLIGHT</span>
                      <span class="kpi-val sky">
                        ${kpis.daylight_harvest_pct != null
                          ? `${kpis.daylight_harvest_pct}%`
                          : "--"}
                      </span>
                      <span class="kpi-sub">Occupied w/o lights</span>
                    </div>

                    <div class="light-kpi-card">
                      <span class="kpi-label">LEARNING</span>
                      <span class="kpi-val">
                        ${kpis.calibrated_rooms ?? 0}/${kpis.total_rooms ?? 0}
                      </span>
                      <span class="kpi-sub">
                        ${kpis.total_pref_samples ?? 0} pref sample${kpis.total_pref_samples === 1 ? "" : "s"}
                      </span>
                    </div>
                  </div>

                  <div class="popup-tabs three-col">
                    ${tabs.map(
                      (t) => html`
                        <button
                          type="button"
                          class="popup-tab ${this._statsTab === t.id ? "active-tab" : ""}"
                          @click=${() => {
                            this._fireHaptic("light");
                            this._statsTab = t.id;
                          }}
                        >
                          <ha-ripple></ha-ripple>
                          <ha-icon icon="${t.icon}"></ha-icon>
                          <span>${t.label}</span>
                        </button>
                      `
                    )}
                  </div>

                  <div class="modal-scroll-area thin-scroll">
                    ${this._statsTab === "inspector"
                      ? this._renderStatsInspectorTab(data)
                      : this._statsTab === "compare"
                        ? this._renderStatsCompareTab(data)
                        : this._renderStatsUsageTab(data)}
                  </div>
                `}
        </div>
      </div>
    `;
  }

  render() {
    if (!this.hass || !this.config) return html``;

    const c = this.config;
    if (c.display_mode === "room_embed") {
      const embedEntities = Array.isArray(c.embed_entities)
        ? c.embed_entities.filter((eid) => Boolean(this.hass?.states?.[eid]))
        : [];
      const { leafToRoom } = this._buildEngineRoomMaps();
      const leafGroupName = {};
      if (c.room_name) {
        embedEntities.forEach((eid) => {
          if (!leafToRoom[eid]) {
            leafGroupName[eid] = c.room_name;
          }
        });
      }
      return html`
        <div class="room-embed-list">
          ${embedEntities.length > 0
            ? embedEntities.map((lid) => this._renderLightRow(lid, leafToRoom, leafGroupName, false))
            : html`<div class="drawer-empty">No lights in this room.</div>`}
          ${this._toastMsg ? html`<div class="card-toast">${this._toastMsg}</div>` : ""}
        </div>
      `;
    }

    const floors = this._resolveFloors();
    const allLeaves = this._getAllLeafLights(floors);
    const { leafToRoom } = this._buildEngineRoomMaps();
    const leafGroupName = this._buildLeafSubgroupLabels(floors);
    const metrics = this._getSummaryMetrics(allLeaves);
    const layout = c.layout || "tiles";

    return html`
      <ha-card>
        ${c.show_header !== false
          ? html`
              <div class="header">
                <div class="header-top-row">
                  <h1 class="title">
                    <ha-icon
                      icon="mdi:lightbulb-multiple-outline"
                      style="margin-right:8px; color: var(--primary-color);"
                    ></ha-icon>
                    ${c.title || "Lighting"}
                  </h1>
                </div>
                <div class="header-subtitle-row">
                  <p class="subtitle">
                    ${metrics.onLights} of ${metrics.totalLights} lights on
                    ${metrics.totalRooms > 0 ? ` • ${metrics.autoRooms}/${metrics.totalRooms} Auto` : ""}
                  </p>
                </div>
              </div>
            `
          : ""}

        <div class="card-content ${c.show_header === false ? "no-header" : ""}">
          ${c.show_summary_strip !== false
            ? this._renderSummaryStrip(metrics, floors, leafToRoom)
            : ""}

          ${this._renderHolidayBanner()}

          ${this._renderMasterDimmer(metrics, allLeaves)}

          ${floors.length > 0
            ? layout === "bento"
              ? this._renderFloorBentoPills(floors, leafToRoom)
              : layout === "capsules"
                ? this._renderFloorCapsules(floors, leafToRoom)
                : layout === "rings"
                  ? this._renderFloorRings(floors, leafToRoom)
                  : layout === "rows"
                    ? this._renderFloorRows(floors, leafToRoom)
                    : this._renderFloorTiles(floors, leafToRoom)
            : html`<div class="drawer-empty">No lights discovered yet.</div>`}

          ${c.detail_mode !== "popup"
            ? this._renderInlineDrawer(floors, allLeaves, leafToRoom, leafGroupName)
            : ""}

          ${this._renderFooterStrip()}
        </div>

        ${this._toastMsg ? html`<div class="card-toast">${this._toastMsg}</div>` : ""}

        ${this._renderModal(floors, allLeaves, leafToRoom, leafGroupName, metrics)}
        ${this._renderStatsModal(metrics)}
      </ha-card>
    `;
  }

  static get styles() {
    return css`
      :host {
        display: block;
        font-family: var(--ha-font-family-body, var(--font-family, inherit));

        /* Material 3 Expressive Surface Hierarchy (Nerwyn Material You v5 + HA fallbacks) */
        --m3-surface-low: var(--md-sys-color-surface-container-low, var(--card-background-color, #fff));
        --m3-surface: var(--md-sys-color-surface-container, rgba(128, 128, 128, 0.08));
        --m3-surface-high: var(--md-sys-color-surface-container-high, rgba(128, 128, 128, 0.12));
        --m3-surface-highest: var(--md-sys-color-surface-container-highest, rgba(128, 128, 128, 0.16));
        --m3-on-surface: var(--md-sys-color-on-surface, var(--primary-text-color));
        --m3-on-surface-variant: var(--md-sys-color-on-surface-variant, var(--secondary-text-color));
        --m3-outline-variant: var(--md-sys-color-outline-variant, var(--divider-color, rgba(128, 128, 128, 0.22)));

        /* Material 3 Accent Roles */
        --m3-primary: var(--md-sys-color-primary, var(--primary-color, #03a9f4));
        --m3-on-primary: var(--md-sys-color-on-primary, var(--text-primary-color, #fff));
        --m3-primary-container: var(--md-sys-color-primary-container, color-mix(in srgb, var(--m3-primary) 18%, transparent));
        --m3-on-primary-container: var(--md-sys-color-on-primary-container, var(--m3-primary));
        --m3-secondary-container: var(--md-sys-color-secondary-container, color-mix(in srgb, var(--m3-primary) 14%, var(--m3-surface-high)));
        --m3-on-secondary-container: var(--md-sys-color-on-secondary-container, var(--m3-on-surface));
        --m3-tertiary: var(--md-sys-color-tertiary, #8b5cf6);
        --m3-tertiary-container: var(--md-sys-color-tertiary-container, color-mix(in srgb, var(--m3-tertiary) 18%, transparent));
        --m3-on-tertiary-container: var(--md-sys-color-on-tertiary-container, var(--m3-tertiary));
        --m3-error: var(--md-sys-color-error, var(--error-color, #dc2626));
        --m3-error-container: var(--md-sys-color-error-container, color-mix(in srgb, var(--m3-error) 18%, transparent));
        --m3-on-error-container: var(--md-sys-color-on-error-container, var(--m3-error));

        /* Harmonized Semantic & Lighting Colors */
        --m3-good: var(--success-color, #16a34a);
        --m3-warn: var(--warning-color, #d97706);
        --m3-danger: var(--error-color, #dc2626);
        --m3-info: var(--info-color, #0284c7);
        --m3-amber: var(--state-light-active-color, var(--amber-color, var(--warning-color, #f59e0b)));

        /* Material 3 Expressive Shape Scale */
        --m3-radius-card: var(--ha-card-border-radius, var(--md-sys-shape-corner-extra-large, 28px));
        --m3-radius-inner: clamp(16px, calc(var(--ha-card-border-radius, 28px) - 8px), 20px);
        --m3-radius-lg: var(--md-sys-shape-corner-large, 16px);
        --m3-radius-md: var(--md-sys-shape-corner-medium, 12px);
        --m3-radius-sm: var(--md-sys-shape-corner-small, 8px);
        --m3-radius-full: var(--md-sys-shape-corner-full, 9999px);

        /* Material 3 Expressive Spring Motion */
        --m3-spatial-fast: var(--md-sys-motion-expressive-spatial-fast, 350ms cubic-bezier(0.42, 1.67, 0.21, 0.90));
        --m3-spatial-default: var(--md-sys-motion-expressive-spatial-default, 500ms cubic-bezier(0.38, 1.21, 0.22, 1.00));
        --m3-effects-fast: var(--md-sys-motion-expressive-effects-fast, 150ms cubic-bezier(0.31, 0.94, 0.34, 1.00));
        --m3-effects-default: var(--md-sys-motion-expressive-effects-default, 200ms cubic-bezier(0.34, 0.80, 0.34, 1.00));

        /* State Layers & Focus */
        --m3-state-hover: color-mix(in srgb, var(--m3-on-surface) 8%, transparent);
        --m3-state-press: color-mix(in srgb, var(--m3-on-surface) 12%, transparent);
        --m3-focus-ring: var(--wa-focus-ring, 3px solid var(--md-sys-color-secondary, var(--m3-primary)));
      }

      button:focus-visible,
      .light-zone-card:focus-visible,
      .bento-pill:focus-visible,
      .capsule-tile:focus-visible,
      .passable-accordion-header:focus-visible,
      .holiday-banner:focus-visible,
      .holiday-light-ov-head:focus-visible,
      .stats-usage-row:focus-visible,
      input:focus-visible,
      select:focus-visible {
        outline: var(--m3-focus-ring);
        outline-offset: 2px;
      }

      ha-card {
        border-radius: var(--m3-radius-card);
        background: var(--ha-card-background, var(--m3-surface-low));
        box-shadow: var(--ha-card-box-shadow, var(--md-sys-elevation-level1, 0 2px 4px rgba(0, 0, 0, 0.1)));
        overflow: hidden;
        color: var(--m3-on-surface);
        position: relative;
      }

      /* HEADER (matches passable-hvac-card) */
      .header {
        padding: 16px 16px 14px;
        display: flex;
        flex-direction: column;
        border-bottom: 1px solid var(--m3-outline-variant);
        margin-bottom: 12px;
        gap: 4px;
      }
      .header-top-row {
        display: flex;
        justify-content: space-between;
        align-items: center;
        width: 100%;
      }
      .title {
        font-family: var(--ha-font-family-heading, var(--font-family, inherit));
        font-size: var(--md-sys-typescale-emphasized-headline-small-size, 22px);
        font-weight: var(--md-sys-typescale-emphasized-headline-small-weight, 600);
        line-height: var(--md-sys-typescale-headline-small-line-height, 28px);
        letter-spacing: var(--md-sys-typescale-headline-small-tracking, -0.01em);
        margin: 0;
        display: flex;
        align-items: center;
        white-space: nowrap;
        overflow: hidden;
        text-overflow: ellipsis;
        color: var(--m3-on-surface);
      }
      .header-subtitle-row {
        display: flex;
        justify-content: space-between;
        align-items: center;
        width: 100%;
        margin-top: 2px;
      }
      .subtitle {
        color: var(--m3-on-surface-variant);
        font-size: var(--md-sys-typescale-body-medium-size, 14px);
        line-height: var(--md-sys-typescale-body-medium-line-height, 20px);
        font-weight: var(--md-sys-typescale-body-medium-weight, 400);
        margin: 0;
      }

      .card-content {
        padding: 10px 12px;
        display: flex;
        flex-direction: column;
        gap: 8px;
        container-type: inline-size;
      }
      .card-content.no-header {
        padding: 10px;
      }
      .header + .card-content {
        padding-top: 0;
      }

      /* SUMMARY STRIP (sibling of .hvac-summary-strip) */
      .light-summary-strip {
        display: flex;
        flex-direction: column;
        gap: 6px;
        padding: 7px 10px;
        border-radius: var(--m3-radius-inner);
        min-height: 40px;
        background: var(--m3-surface);
        border: 1px solid color-mix(in srgb, var(--m3-outline-variant) 55%, transparent);
        box-sizing: border-box;
      }
      .summary-strip-main {
        display: flex;
        flex-wrap: nowrap;
        align-items: center;
        justify-content: space-between;
        gap: 6px;
        min-height: 30px;
        min-width: 0;
        width: 100%;
      }
      .summary-strip-left {
        display: flex;
        align-items: center;
        flex-wrap: nowrap;
        gap: 6px;
        min-width: 0;
        overflow: hidden;
      }
      .summary-strip-right {
        display: flex;
        align-items: center;
        flex-wrap: nowrap;
        gap: 5px;
        flex-shrink: 0;
      }
      .summary-alert-substrip,
      .unit-alert-strip {
        display: flex;
        flex-wrap: wrap;
        align-items: center;
        gap: 5px;
        padding-top: 6px;
        margin-top: 1px;
        border-top: 1px solid color-mix(in srgb, var(--m3-outline-variant) 42%, transparent);
      }
      @container (max-width: 420px) {
        .strip-secondary-metric { display: none; }
      }
      .summary-status-dot {
        width: 8px;
        height: 8px;
        border-radius: var(--m3-radius-full);
        flex-shrink: 0;
        background: var(--m3-on-surface-variant);
        opacity: 0.55;
      }
      .summary-status-dot.on {
        background: var(--m3-amber);
        opacity: 1;
        box-shadow: 0 0 6px color-mix(in srgb, var(--m3-amber) 60%, transparent);
      }
      .summary-sep {
        opacity: 0.4;
        font-size: 12px;
      }
      .strip-active-pill {
        padding: 4px 10px;
        min-height: 28px;
        border-radius: var(--m3-radius-full);
        font-size: 12px;
        font-weight: 700;
        font-variant-numeric: tabular-nums;
        border: 1px solid color-mix(in srgb, var(--m3-outline-variant) 65%, transparent);
        background: var(--m3-surface-high);
        color: var(--m3-on-surface-variant);
        cursor: pointer;
        transition: border-radius var(--m3-spatial-fast), transform var(--m3-spatial-fast), background var(--m3-effects-fast), border-color var(--m3-effects-fast), color var(--m3-effects-fast);
      }
      .strip-active-pill:hover {
        background: color-mix(in srgb, var(--m3-surface-high) 90%, var(--m3-on-surface));
      }
      .strip-active-pill:active {
        border-radius: var(--m3-radius-sm);
        transform: scale(0.95);
      }
      .strip-active-pill.lit {
        background: color-mix(in srgb, var(--m3-amber) 15%, transparent);
        border-color: color-mix(in srgb, var(--m3-amber) 42%, transparent);
        color: var(--m3-amber);
      }
      .strip-active-pill.drawer-open {
        background: color-mix(in srgb, var(--m3-amber) 24%, transparent);
        border-color: var(--m3-amber);
      }
      .strip-link-btn {
        background: none;
        border: none;
        padding: 2px 4px;
        border-radius: var(--m3-radius-sm);
        font-family: inherit;
        font-size: 13px;
        font-weight: 700;
        font-variant-numeric: tabular-nums;
        color: var(--m3-on-surface);
        cursor: pointer;
        transition: color var(--m3-effects-fast), background var(--m3-effects-fast), transform var(--m3-spatial-fast);
      }
      .strip-link-btn:hover {
        color: var(--m3-primary);
        background: var(--m3-state-hover);
      }
      .strip-link-btn:active {
        transform: scale(0.96);
      }
      .strip-metric-text {
        font-size: 12.5px;
        font-weight: 600;
        font-variant-numeric: tabular-nums;
        color: var(--m3-on-surface-variant);
      }

      .zone-inline-chip {
        display: inline-flex;
        align-items: center;
        padding: 3px 9px;
        border-radius: var(--m3-radius-full);
        font-size: 12px;
        font-weight: 700;
        line-height: 1.25;
        white-space: nowrap;
        flex-shrink: 0;
        transition: border-radius var(--m3-spatial-fast), transform var(--m3-spatial-fast), background var(--m3-effects-fast);
      }
      .zone-inline-chip.info {
        background: color-mix(in srgb, var(--m3-info) 16%, transparent);
        color: var(--m3-info);
        border: 1px solid color-mix(in srgb, var(--m3-info) 32%, transparent);
      }
      .zone-inline-chip.warning {
        background: color-mix(in srgb, var(--m3-warn) 16%, transparent);
        color: var(--m3-warn);
        border: 1px solid color-mix(in srgb, var(--m3-warn) 36%, transparent);
      }
      .zone-inline-chip.neutral {
        background: var(--m3-surface-high);
        color: var(--m3-on-surface-variant);
        border: 1px solid color-mix(in srgb, var(--m3-outline-variant) 60%, transparent);
      }
      .zone-inline-chip.clickable {
        cursor: pointer;
      }
      .zone-inline-chip.clickable:active {
        border-radius: var(--m3-radius-sm);
        transform: scale(0.95);
      }
      .zone-inline-chip.info.clickable:hover {
        background: color-mix(in srgb, var(--m3-info) 24%, transparent);
      }
      .zone-inline-chip.warning.clickable:hover {
        background: color-mix(in srgb, var(--m3-warn) 24%, transparent);
      }

      .alert-pill-btn,
      .all-off-pill-btn {
        display: inline-flex;
        align-items: center;
        gap: 4px;
        padding: 5px 11px;
        min-height: 32px;
        border-radius: var(--m3-radius-full);
        font-family: inherit;
        font-size: 12px;
        font-weight: 700;
        cursor: pointer;
        white-space: nowrap;
        border: 1px solid transparent;
        transition: border-radius var(--m3-spatial-fast), transform var(--m3-spatial-fast), background var(--m3-effects-fast), border-color var(--m3-effects-fast);
      }
      .alert-pill-btn:active,
      .all-off-pill-btn:active {
        border-radius: var(--m3-radius-sm);
        transform: scale(0.95);
      }
      .all-off-pill-btn {
        background: color-mix(in srgb, var(--m3-amber) 16%, transparent);
        color: var(--m3-amber);
        border-color: color-mix(in srgb, var(--m3-amber) 38%, transparent);
      }
      .all-off-pill-btn:hover {
        background: color-mix(in srgb, var(--m3-amber) 24%, transparent);
      }
      .icon-circle-btn.all-off-btn {
        background: color-mix(in srgb, var(--m3-amber) 16%, transparent);
        color: var(--m3-amber);
        border-color: color-mix(in srgb, var(--m3-amber) 38%, transparent);
      }
      .icon-circle-btn.all-off-btn:hover {
        background: color-mix(in srgb, var(--m3-amber) 24%, transparent);
        border-color: color-mix(in srgb, var(--m3-amber) 55%, transparent);
      }
      .icon-circle-btn.badge-anchor,
      .light-zone-icon-wrap {
        position: relative;
        overflow: visible;
      }
      .icon-corner-badge {
        position: absolute;
        top: -4px;
        right: -4px;
        min-width: 17px;
        height: 17px;
        padding: 0 4px;
        border-radius: var(--m3-radius-full);
        font-size: 10.5px;
        font-weight: 800;
        line-height: 17px;
        display: inline-flex;
        align-items: center;
        justify-content: center;
        box-shadow: 0 0 0 2px var(--m3-surface);
        pointer-events: none;
        z-index: 2;
      }
      .icon-corner-badge.danger { background: var(--m3-danger); color: var(--m3-on-error, #fff); }
      .icon-corner-badge.warning { background: var(--m3-warn); color: var(--m3-on-surface, #111); }
      .icon-corner-badge.info { background: var(--m3-info, var(--m3-primary)); color: var(--m3-on-primary, #fff); }
      .icon-corner-badge.neutral { background: var(--m3-surface-highest); color: var(--m3-on-surface); }
      .icon-corner-badge.narrow-fallback { display: none; }
      @container (max-width: 340px) {
        .zone-inline-chip.compact-inline,
        .alert-pill-btn.compact-inline { display: none; }
        .icon-corner-badge.narrow-fallback { display: inline-flex; }
      }
      .icon-circle-btn {
        width: 36px;
        height: 36px;
        border-radius: var(--m3-radius-full);
        display: inline-flex;
        align-items: center;
        justify-content: center;
        background: var(--m3-surface-high);
        border: 1px solid color-mix(in srgb, var(--m3-outline-variant) 60%, transparent);
        color: var(--m3-on-surface);
        cursor: pointer;
        flex-shrink: 0;
        transition: border-radius var(--m3-spatial-fast), transform var(--m3-spatial-fast), background var(--m3-effects-fast), border-color var(--m3-effects-fast);
      }
      .icon-circle-btn:hover {
        background: var(--m3-state-hover);
        border-color: var(--m3-primary);
      }
      .icon-circle-btn:active {
        background: var(--m3-state-press);
        border-radius: var(--m3-radius-md);
        transform: scale(0.92);
      }

      /* HOLIDAY ACCENT BANNER */
      .holiday-banner {
        display: flex;
        align-items: center;
        justify-content: space-between;
        gap: 10px;
        padding: 8px 11px;
        border-radius: var(--m3-radius-inner);
        border: 1.5px solid transparent;
        cursor: pointer;
        transition: background var(--m3-effects-default), border-color var(--m3-effects-fast), transform var(--m3-spatial-fast);
      }
      .holiday-banner:active {
        transform: scale(0.99);
      }
      .holiday-banner-left {
        display: flex;
        align-items: center;
        gap: 9px;
        min-width: 0;
        flex: 1;
      }
      .holiday-icon-badge {
        width: 32px;
        height: 32px;
        border-radius: var(--m3-radius-sm);
        display: flex;
        align-items: center;
        justify-content: center;
        flex-shrink: 0;
      }
      .holiday-text-wrap {
        min-width: 0;
        flex: 1;
      }
      .holiday-phrase {
        font-size: 13px;
        font-weight: 700;
        white-space: nowrap;
        overflow: hidden;
        text-overflow: ellipsis;
      }
      .holiday-sub {
        font-size: 12px;
        opacity: 0.85;
        white-space: nowrap;
        overflow: hidden;
        text-overflow: ellipsis;
      }
      .holiday-action-btn {
        padding: 5px 12px;
        min-height: 32px;
        border-radius: var(--m3-radius-full);
        border: 1px solid currentColor;
        font-family: inherit;
        font-size: 12px;
        font-weight: 700;
        cursor: pointer;
        flex-shrink: 0;
        transition: border-radius var(--m3-spatial-fast), transform var(--m3-spatial-fast), background var(--m3-effects-fast);
      }
      .holiday-action-btn:active {
        border-radius: var(--m3-radius-sm);
        transform: scale(0.95);
      }

      /* MASTER DIMMER & SLIDERS */
      .master-dimmer-row {
        display: flex;
        align-items: center;
        gap: 10px;
        padding: 2px 4px;
      }
      .master-label {
        font-size: 12.5px;
        font-weight: 600;
        color: var(--m3-on-surface-variant);
        flex-shrink: 0;
      }
      .master-pct {
        width: 34px;
        text-align: right;
        font-size: 12.5px;
        font-weight: 700;
        font-variant-numeric: tabular-nums;
        color: var(--m3-on-surface-variant);
        flex-shrink: 0;
      }
      .master-pct.lit {
        color: var(--m3-amber);
      }
      .slider-track {
        position: relative;
        flex: 1;
        height: 16px;
        border-radius: 8px;
        background: var(--md-sys-color-secondary-container, var(--m3-surface-highest));
        display: flex;
        align-items: center;
      }
      .slider-track::after {
        content: "";
        position: absolute;
        right: 6px;
        top: 50%;
        transform: translateY(-50%);
        width: 4px;
        height: 4px;
        border-radius: 50%;
        background: var(--m3-primary);
        pointer-events: none;
        z-index: 1;
      }
      .slider-track.small {
        width: 76px;
        flex: none;
      }
      .slider-fill {
        height: 100%;
        border-radius: 8px 2px 2px 8px;
        background: var(--m3-amber);
        pointer-events: none;
        z-index: 1;
      }
      .slider-fill.master {
        background: linear-gradient(90deg, var(--m3-amber), color-mix(in srgb, var(--m3-amber) 75%, #fff));
      }
      .dimmer-range {
        position: absolute;
        inset: 0;
        width: 100%;
        height: 100%;
        margin: 0;
        -webkit-appearance: none;
        appearance: none;
        background: transparent;
        cursor: pointer;
        z-index: 2;
      }
      .dimmer-range:disabled {
        cursor: default;
        opacity: 0.45;
      }
      .dimmer-range::-webkit-slider-thumb {
        -webkit-appearance: none;
        appearance: none;
        width: 4px;
        height: 26px;
        border-radius: var(--m3-radius-full);
        background: var(--m3-amber);
        border: none;
        box-shadow: 0 0 0 3px var(--m3-surface-low);
        transition: width var(--m3-effects-fast), height var(--m3-effects-fast);
      }
      .dimmer-range:active::-webkit-slider-thumb {
        width: 2px;
        height: 30px;
      }
      .dimmer-range::-moz-range-thumb {
        width: 4px;
        height: 26px;
        border-radius: var(--m3-radius-full);
        background: var(--m3-amber);
        border: none;
        box-shadow: 0 0 0 3px var(--m3-surface-low);
      }
      .dimmer-range:active::-moz-range-thumb {
        width: 2px;
        height: 30px;
      }

      /* FLOOR LAYOUTS (TILES, RINGS, ROWS) */
      .floor-tiles-grid {
        display: grid;
        grid-template-columns: repeat(2, minmax(0, 1fr));
        gap: 7px;
      }
      .light-zone-card {
        position: relative;
        overflow: hidden;
        border-radius: var(--m3-radius-inner);
        background: var(--m3-surface);
        border: 1px solid color-mix(in srgb, var(--m3-outline-variant) 55%, transparent);
        cursor: pointer;
        transition: background var(--m3-effects-default), border-color var(--m3-effects-fast), box-shadow var(--m3-effects-default), transform var(--m3-spatial-fast);
      }
      .light-zone-card:hover {
        background: color-mix(in srgb, var(--m3-surface) 92%, var(--m3-on-surface));
        border-color: color-mix(in srgb, var(--m3-primary) 42%, transparent);
      }
      .light-zone-card:active {
        transform: scale(0.985);
      }
      .light-zone-card.lit {
        background: color-mix(in srgb, var(--m3-amber) 12%, var(--m3-surface));
        border-color: color-mix(in srgb, var(--m3-amber) 42%, transparent);
        box-shadow: 0 3px 10px color-mix(in srgb, var(--m3-amber) 14%, transparent);
      }
      .light-zone-card.selected {
        border-color: var(--m3-primary);
        box-shadow: 0 0 0 1px var(--m3-primary);
      }
      .light-zone-card.tile {
        padding: 9px 10px;
      }
      .light-zone-card.tile.span-2 {
        grid-column: span 2;
      }
      .tile-main {
        display: flex;
        align-items: center;
        justify-content: space-between;
        gap: 6px;
      }
      .tile-identity {
        display: flex;
        align-items: center;
        gap: 8px;
        min-width: 0;
        flex: 1;
      }
      .light-zone-icon-wrap {
        width: 38px;
        height: 38px;
        border-radius: var(--m3-radius-md);
        display: flex;
        align-items: center;
        justify-content: center;
        flex-shrink: 0;
        background: var(--m3-surface-high);
        color: var(--m3-on-surface-variant);
        border: 1px solid color-mix(in srgb, var(--m3-outline-variant) 55%, transparent);
        transition: background var(--m3-effects-default), color var(--m3-effects-fast), border-color var(--m3-effects-fast), box-shadow var(--m3-effects-default);
      }
      .light-zone-icon-wrap.compact {
        width: 34px;
        height: 34px;
        border-radius: var(--m3-radius-sm);
      }
      .light-zone-icon-wrap.lit {
        background: color-mix(in srgb, var(--m3-amber) 20%, transparent);
        color: var(--m3-amber);
        border-color: color-mix(in srgb, var(--m3-amber) 45%, transparent);
        box-shadow: 0 0 8px color-mix(in srgb, var(--m3-amber) 20%, transparent);
      }
      .tile-text {
        min-width: 0;
        flex: 1;
      }
      .tile-name-row {
        display: flex;
        align-items: center;
        gap: 5px;
        min-width: 0;
      }
      .tile-name {
        font-size: 13px;
        font-weight: 700;
        color: var(--m3-on-surface);
        white-space: nowrap;
        overflow: hidden;
        text-overflow: ellipsis;
      }
      .override-dot {
        width: 6px;
        height: 6px;
        border-radius: var(--m3-radius-full);
        background: var(--m3-amber);
        display: inline-block;
        flex-shrink: 0;
      }
      .notify-dot {
        width: 6px;
        height: 6px;
        border-radius: var(--m3-radius-full);
        background: var(--m3-info);
        display: inline-block;
        flex-shrink: 0;
      }
      .tile-sub {
        display: flex;
        align-items: center;
        gap: 3px;
        font-size: 12px;
        font-variant-numeric: tabular-nums;
        color: var(--m3-on-surface-variant);
      }
      .tile-sub.lit {
        color: var(--m3-amber);
        font-weight: 600;
      }
      .tile-controls {
        display: flex;
        align-items: center;
        gap: 6px;
        flex-shrink: 0;
      }
      .tile-pct {
        font-size: 13.5px;
        font-weight: 800;
        font-variant-numeric: tabular-nums;
        color: var(--m3-on-surface-variant);
      }
      .tile-pct.lit {
        color: var(--m3-on-surface);
      }
      .floor-power-btn {
        width: 34px;
        height: 34px;
        border-radius: var(--m3-radius-full);
        display: inline-flex;
        align-items: center;
        justify-content: center;
        border: 1px solid color-mix(in srgb, var(--m3-outline-variant) 65%, transparent);
        background: var(--m3-surface-high);
        color: var(--m3-on-surface-variant);
        cursor: pointer;
        flex-shrink: 0;
        transition: border-radius var(--m3-spatial-fast), transform var(--m3-spatial-fast), background var(--m3-effects-fast), border-color var(--m3-effects-fast), color var(--m3-effects-fast);
      }
      .floor-power-btn:hover {
        background: var(--m3-surface-highest);
        color: var(--m3-on-surface);
      }
      .floor-power-btn:active {
        border-radius: var(--m3-radius-sm);
        transform: scale(0.9);
      }
      .floor-power-btn.lit {
        background: var(--m3-amber);
        border-color: var(--m3-amber);
        color: #ffffff;
      }
      .tile-hairline {
        position: absolute;
        left: 0;
        right: 0;
        bottom: 0;
        height: 2.5px;
        background: color-mix(in srgb, var(--m3-on-surface-variant) 15%, transparent);
      }
      .tile-hairline-fill {
        height: 100%;
        background: var(--m3-amber);
        transition: width var(--m3-effects-default);
      }

      /* SLIM BENTO PILLS LAYOUT */
      .floor-bento-grid {
        display: grid;
        grid-template-columns: repeat(6, minmax(0, 1fr));
        gap: 6px;
      }
      .bento-pill {
        position: relative;
        overflow: hidden;
        display: flex;
        align-items: center;
        gap: 8px;
        min-height: 46px;
        min-width: 0;
        padding: 6px 8px;
        border-radius: 14px;
        background: var(--m3-surface);
        border: 1px solid color-mix(in srgb, var(--m3-outline-variant) 55%, transparent);
        font-family: inherit;
        text-align: left;
        user-select: none;
        -webkit-user-select: none;
        cursor: pointer;
        box-sizing: border-box;
        transition: background var(--m3-effects-default), border-color var(--m3-effects-fast), transform var(--m3-spatial-fast);
      }
      .bento-pill.span-2 { grid-column: span 2; }
      .bento-pill.span-3 { grid-column: span 3; }
      .bento-pill.span-6 { grid-column: span 6; }
      @container (max-width: 340px) {
        .floor-bento-grid { grid-template-columns: repeat(2, minmax(0, 1fr)); }
        .bento-pill.span-2,
        .bento-pill.span-3,
        .bento-pill.span-6 { grid-column: span 1; }
        .bento-pill.bento-odd-last { grid-column: span 2; }
      }
      .bento-pill:hover {
        background: color-mix(in srgb, var(--m3-surface) 92%, var(--m3-on-surface));
        border-color: color-mix(in srgb, var(--m3-primary) 42%, transparent);
      }
      .bento-pill:active {
        transform: scale(0.97);
      }
      .bento-pill.lit {
        background: color-mix(in srgb, var(--m3-amber) 11%, var(--m3-surface));
        border-color: color-mix(in srgb, var(--m3-amber) 40%, transparent);
      }
      .bento-pill.selected {
        border-color: var(--m3-primary);
        box-shadow: 0 0 0 1px var(--m3-primary);
      }
      .bento-icon-wrap {
        width: 28px;
        height: 28px;
        border-radius: 10px;
        flex-shrink: 0;
        display: inline-flex;
        align-items: center;
        justify-content: center;
        padding: 0;
        background: var(--m3-surface-high);
        border: 1px solid color-mix(in srgb, var(--m3-outline-variant) 55%, transparent);
        color: var(--m3-on-surface-variant);
        pointer-events: none;
        transition: background var(--m3-effects-fast), border-color var(--m3-effects-fast), color var(--m3-effects-fast);
      }
      .bento-icon-wrap.lit {
        background: color-mix(in srgb, var(--m3-amber) 20%, transparent);
        border-color: color-mix(in srgb, var(--m3-amber) 45%, transparent);
        color: var(--m3-amber);
      }
      .bento-text {
        min-width: 0;
        flex: 1;
        display: flex;
        flex-direction: column;
        gap: 1px;
        line-height: 1.2;
      }
      .bento-name-row {
        display: flex;
        align-items: center;
        gap: 4px;
        min-width: 0;
      }
      .bento-name {
        font-size: 12px;
        font-weight: 600;
        color: var(--m3-on-surface-variant);
        white-space: nowrap;
        overflow: hidden;
        text-overflow: ellipsis;
      }
      .bento-pill.lit .bento-name,
      .bento-pill.selected .bento-name {
        color: var(--m3-on-surface);
      }
      .bento-sub {
        font-size: 12px;
        font-variant-numeric: tabular-nums;
        color: var(--m3-on-surface-variant);
        white-space: nowrap;
        overflow: hidden;
        text-overflow: ellipsis;
      }
      .bento-sub.lit {
        color: var(--m3-amber);
        font-weight: 600;
      }
      .bento-hairline {
        position: absolute;
        left: 0;
        right: 0;
        bottom: 0;
        height: 2.5px;
        background: transparent;
      }
      .bento-hairline.lit {
        background: color-mix(in srgb, var(--m3-on-surface-variant) 14%, transparent);
      }
      .bento-hairline-fill {
        height: 100%;
        background: var(--m3-amber);
        transition: width var(--m3-effects-default);
      }

      /* AMBIENT LEVEL CAPSULES LAYOUT */
      .floor-capsules-grid {
        display: grid;
        gap: 6px;
      }
      .capsule-tile {
        position: relative;
        overflow: hidden;
        height: 84px;
        min-width: 0;
        padding: 8px 4px;
        border-radius: var(--m3-radius-lg);
        display: flex;
        flex-direction: column;
        align-items: center;
        justify-content: space-between;
        background: var(--m3-surface);
        border: 1px solid color-mix(in srgb, var(--m3-outline-variant) 55%, transparent);
        font-family: inherit;
        text-align: center;
        user-select: none;
        -webkit-user-select: none;
        cursor: pointer;
        box-sizing: border-box;
        transition: background var(--m3-effects-default), border-color var(--m3-effects-fast), transform var(--m3-spatial-fast);
      }
      .capsule-tile:hover {
        background: color-mix(in srgb, var(--m3-surface) 92%, var(--m3-on-surface));
        border-color: color-mix(in srgb, var(--m3-primary) 42%, transparent);
      }
      .capsule-tile:active {
        transform: scale(0.96);
      }
      .capsule-tile.lit {
        border-color: color-mix(in srgb, var(--m3-amber) 42%, transparent);
      }
      .capsule-tile.selected {
        border-color: var(--m3-primary);
        box-shadow: 0 0 0 1px var(--m3-primary);
      }
      .capsule-fill {
        position: absolute;
        left: 0;
        right: 0;
        bottom: 0;
        background: linear-gradient(
          180deg,
          color-mix(in srgb, var(--m3-amber) 24%, transparent) 0%,
          color-mix(in srgb, var(--m3-amber) 10%, transparent) 100%
        );
        border-top: 2px solid var(--m3-amber);
        pointer-events: none;
        transition: height var(--m3-effects-default);
      }
      .capsule-icon-wrap {
        position: relative;
        z-index: 1;
        width: 28px;
        height: 28px;
        border-radius: var(--m3-radius-full);
        flex-shrink: 0;
        display: inline-flex;
        align-items: center;
        justify-content: center;
        padding: 0;
        background: var(--m3-surface-high);
        border: 1px solid color-mix(in srgb, var(--m3-outline-variant) 55%, transparent);
        color: var(--m3-on-surface-variant);
        pointer-events: none;
        transition: background var(--m3-effects-fast), border-color var(--m3-effects-fast), color var(--m3-effects-fast);
      }
      .capsule-icon-wrap.lit {
        background: var(--m3-amber);
        border-color: var(--m3-amber);
        color: var(--m3-on-primary, #fff);
      }
      .capsule-name {
        position: relative;
        z-index: 1;
        font-size: 12px;
        font-weight: 600;
        color: var(--m3-on-surface-variant);
        max-width: 100%;
        white-space: nowrap;
        overflow: hidden;
        text-overflow: ellipsis;
        text-align: center;
        line-height: 1.2;
      }
      .capsule-name.lit {
        color: var(--m3-on-surface);
      }
      .capsule-count {
        position: relative;
        z-index: 1;
        font-size: 12px;
        font-weight: 700;
        font-variant-numeric: tabular-nums;
        color: var(--m3-on-surface-variant);
        display: inline-flex;
        align-items: center;
        gap: 3px;
        line-height: 1.2;
      }
      .capsule-count.lit {
        color: var(--m3-amber);
      }

      /* RINGS LAYOUT */
      .floor-rings-grid {
        display: grid;
        gap: 4px;
      }
      .ring-tile-btn {
        display: flex;
        flex-direction: column;
        align-items: center;
        gap: 2px;
        padding: 6px 3px;
        border-radius: var(--m3-radius-md);
        background: transparent;
        border: 1px solid transparent;
        font-family: inherit;
        cursor: pointer;
        transition: background var(--m3-effects-fast), border-color var(--m3-effects-fast), transform var(--m3-spatial-fast);
      }
      .ring-tile-btn:hover {
        background: var(--m3-surface);
      }
      .ring-tile-btn:active {
        transform: scale(0.96);
      }
      .ring-tile-btn.selected {
        background: var(--m3-surface-high);
        border-color: var(--m3-primary);
      }
      .ring-wrap {
        position: relative;
        width: 42px;
        height: 42px;
        display: flex;
        align-items: center;
        justify-content: center;
      }
      .ring-svg {
        width: 100%;
        height: 100%;
        transform: rotate(-90deg);
      }
      .ring-val {
        position: absolute;
        font-size: 12px;
        font-weight: 700;
        font-variant-numeric: tabular-nums;
        color: var(--m3-on-surface-variant);
      }
      .ring-val.lit {
        color: var(--m3-on-surface);
      }
      .ring-name {
        font-size: 12px;
        font-weight: 700;
        color: var(--m3-on-surface-variant);
        max-width: 100%;
        white-space: nowrap;
        overflow: hidden;
        text-overflow: ellipsis;
      }
      .ring-name.lit {
        color: var(--m3-on-surface);
      }
      .ring-count {
        font-size: 12px;
        font-variant-numeric: tabular-nums;
        color: var(--m3-on-surface-variant);
        display: flex;
        align-items: center;
        gap: 3px;
      }
      .ring-count.lit {
        color: var(--m3-amber);
        font-weight: 600;
      }

      /* ROWS LAYOUT */
      .floor-rows-stack {
        display: flex;
        flex-direction: column;
        gap: 7px;
      }
      .light-zone-card.row {
        padding: 9px 11px;
        display: flex;
        flex-direction: column;
        gap: 6px;
      }
      .row-main-line {
        display: flex;
        align-items: center;
        justify-content: space-between;
        gap: 8px;
        width: 100%;
        min-width: 0;
      }
      .row-left {
        display: flex;
        align-items: center;
        gap: 10px;
        min-width: 0;
        flex: 1;
        overflow: visible;
      }
      .row-text {
        min-width: 0;
        flex: 1;
        overflow: hidden;
      }
      .row-title-line {
        display: flex;
        align-items: center;
        flex-wrap: nowrap;
        gap: 6px;
        min-width: 0;
        overflow: hidden;
      }
      .row-title {
        font-size: 15px;
        font-weight: 700;
        color: var(--m3-on-surface);
        white-space: nowrap;
        overflow: hidden;
        text-overflow: ellipsis;
      }
      .row-sub {
        display: flex;
        align-items: center;
        gap: 4px;
        font-size: 12.5px;
        color: var(--m3-on-surface-variant);
      }
      .row-right {
        display: flex;
        align-items: center;
        gap: 8px;
        flex-shrink: 0;
      }
      .row-pct {
        font-size: 18px;
        font-weight: 800;
        font-variant-numeric: tabular-nums;
        color: var(--m3-on-surface-variant);
      }
      .row-pct.lit {
        color: var(--m3-on-surface);
      }

      /* INLINE DRAWER (mirrors .hvac-sensor-tray-grid) */
      @keyframes slideDown {
        from { opacity: 0; transform: translateY(-3px); }
        to { opacity: 1; transform: translateY(0); }
      }
      .light-drawer {
        border-top: 1px dashed var(--m3-outline-variant);
        padding-top: 8px;
        display: flex;
        flex-direction: column;
        gap: 6px;
        animation: slideDown var(--m3-effects-default) forwards;
      }
      .drawer-header {
        display: flex;
        align-items: center;
        justify-content: space-between;
        gap: 8px;
        flex-wrap: wrap;
      }
      .drawer-title-group {
        display: flex;
        align-items: center;
        gap: 6px;
        min-width: 0;
      }
      .drawer-title {
        font-size: 13px;
        font-weight: 700;
        color: var(--m3-on-surface);
      }
      .drawer-filter-btn {
        padding: 4px 10px;
        min-height: 28px;
        border-radius: var(--m3-radius-full);
        border: 1px solid color-mix(in srgb, var(--m3-outline-variant) 65%, transparent);
        background: transparent;
        color: var(--m3-on-surface-variant);
        font-family: inherit;
        font-size: 12px;
        font-weight: 600;
        cursor: pointer;
        transition: border-radius var(--m3-spatial-fast), transform var(--m3-spatial-fast), background var(--m3-effects-fast), color var(--m3-effects-fast);
      }
      .drawer-filter-btn:active {
        border-radius: var(--m3-radius-sm);
        transform: scale(0.95);
      }
      .drawer-filter-btn.active {
        border-color: color-mix(in srgb, var(--m3-amber) 45%, transparent);
        background: color-mix(in srgb, var(--m3-amber) 16%, transparent);
        color: var(--m3-amber);
      }
      .drawer-actions {
        display: flex;
        align-items: center;
        gap: 5px;
      }
      .floor-off-pill-btn {
        padding: 4px 10px;
        min-height: 30px;
        border-radius: var(--m3-radius-full);
        border: 1px solid color-mix(in srgb, var(--m3-amber) 40%, transparent);
        background: color-mix(in srgb, var(--m3-amber) 16%, transparent);
        color: var(--m3-amber);
        font-family: inherit;
        font-size: 12px;
        font-weight: 700;
        cursor: pointer;
        transition: border-radius var(--m3-spatial-fast), transform var(--m3-spatial-fast), background var(--m3-effects-fast);
      }
      .floor-off-pill-btn:active {
        border-radius: var(--m3-radius-sm);
        transform: scale(0.95);
      }
      .drawer-manage-btn {
        display: inline-flex;
        align-items: center;
        gap: 4px;
        padding: 4px 10px;
        min-height: 30px;
        border-radius: var(--m3-radius-full);
        border: 1px solid color-mix(in srgb, var(--m3-outline-variant) 65%, transparent);
        background: var(--m3-surface);
        color: var(--m3-on-surface);
        font-family: inherit;
        font-size: 12px;
        font-weight: 600;
        cursor: pointer;
        transition: border-radius var(--m3-spatial-fast), transform var(--m3-spatial-fast), border-color var(--m3-effects-fast), background var(--m3-effects-fast);
      }
      .drawer-manage-btn:hover {
        background: var(--m3-surface-high);
        border-color: var(--m3-primary);
      }
      .drawer-manage-btn:active {
        border-radius: var(--m3-radius-sm);
        transform: scale(0.95);
      }
      .drawer-close-btn {
        background: transparent;
        border: none;
        width: 34px;
        height: 34px;
        border-radius: var(--m3-radius-full);
        padding: 0;
        color: var(--m3-on-surface-variant);
        cursor: pointer;
        display: inline-flex;
        align-items: center;
        justify-content: center;
        transition: border-radius var(--m3-spatial-fast), transform var(--m3-spatial-fast), background var(--m3-effects-fast), color var(--m3-effects-fast);
      }
      .drawer-close-btn:hover {
        background: var(--m3-state-hover);
        color: var(--m3-on-surface);
      }
      .drawer-close-btn:active {
        background: var(--m3-state-press);
        border-radius: var(--m3-radius-md);
        transform: scale(0.92);
      }
      .drawer-list {
        max-height: 220px;
        overflow-y: auto;
        display: flex;
        flex-direction: column;
        gap: 5px;
        padding-right: 2px;
      }
      .drawer-empty {
        padding: 12px 8px;
        text-align: center;
        font-size: 12.5px;
        color: var(--m3-on-surface-variant);
      }

      /* LEAF LIGHT ROW */
      .room-embed-list {
        display: flex;
        flex-direction: column;
        gap: 8px;
        width: 100%;
        box-sizing: border-box;
      }
      .light-item-row {
        display: flex;
        flex-direction: column;
        gap: 6px;
        padding: 7px 9px;
        border-radius: var(--m3-radius-md);
        border: 1px solid color-mix(in srgb, var(--m3-outline-variant) 55%, transparent);
        background: var(--m3-surface);
        transition: background var(--m3-effects-fast), border-color var(--m3-effects-fast);
      }
      .light-item-row.lit {
        border-color: color-mix(in srgb, var(--m3-amber) 38%, transparent);
        background: color-mix(in srgb, var(--m3-amber) 12%, var(--m3-surface));
      }
      .light-item-main {
        display: flex;
        align-items: center;
        justify-content: space-between;
        gap: 8px;
        width: 100%;
      }
      .light-item-left {
        display: flex;
        align-items: center;
        gap: 8px;
        min-width: 0;
        flex: 1;
      }
      .bulb-toggle-btn {
        width: 34px;
        height: 34px;
        border-radius: var(--m3-radius-full);
        display: inline-flex;
        align-items: center;
        justify-content: center;
        flex-shrink: 0;
        border: 1px solid color-mix(in srgb, var(--m3-outline-variant) 65%, transparent);
        background: var(--m3-surface-high);
        color: var(--m3-on-surface-variant);
        cursor: pointer;
        transition: border-radius var(--m3-spatial-fast), transform var(--m3-spatial-fast), background var(--m3-effects-fast), border-color var(--m3-effects-fast), color var(--m3-effects-fast);
      }
      .bulb-toggle-btn:hover {
        background: var(--m3-surface-highest);
        color: var(--m3-on-surface);
      }
      .bulb-toggle-btn:active {
        border-radius: var(--m3-radius-sm);
        transform: scale(0.9);
      }
      .bulb-toggle-btn.lit {
        background: var(--m3-amber);
        border-color: var(--m3-amber);
        color: #ffffff;
      }
      .light-item-text {
        min-width: 0;
        flex: 1;
      }
      .light-item-name-row {
        display: flex;
        align-items: center;
        flex-wrap: wrap;
        gap: 5px;
        min-width: 0;
      }
      .light-name-btn {
        background: none;
        border: none;
        padding: 0;
        font-family: inherit;
        font-size: 12.5px;
        font-weight: 600;
        color: var(--m3-on-surface-variant);
        cursor: pointer;
        text-align: left;
        white-space: nowrap;
        overflow: hidden;
        text-overflow: ellipsis;
        max-width: 100%;
      }
      .light-name-btn.lit {
        color: var(--m3-on-surface);
      }
      .light-name-btn:hover {
        text-decoration: underline;
      }
      .light-item-sub {
        font-size: 12px;
        color: var(--m3-on-surface-variant);
        opacity: 0.85;
        white-space: nowrap;
        overflow: hidden;
        text-overflow: ellipsis;
      }
      .light-item-right {
        display: flex;
        align-items: center;
        gap: 7px;
        flex-shrink: 0;
      }
      .light-pct-label {
        width: 32px;
        text-align: right;
        font-size: 12px;
        font-weight: 700;
        font-variant-numeric: tabular-nums;
        color: var(--m3-on-surface-variant);
      }
      .light-pct-label.lit {
        color: var(--m3-amber);
      }
      .onoff-chip {
        padding: 4px 10px;
        min-height: 30px;
        border-radius: var(--m3-radius-full);
        border: 1px solid color-mix(in srgb, var(--m3-outline-variant) 65%, transparent);
        background: var(--m3-surface-high);
        color: var(--m3-on-surface-variant);
        font-family: inherit;
        font-size: 12px;
        font-weight: 700;
        cursor: pointer;
        transition: border-radius var(--m3-spatial-fast), transform var(--m3-spatial-fast), background var(--m3-effects-fast), color var(--m3-effects-fast);
      }
      .onoff-chip:active {
        border-radius: var(--m3-radius-sm);
        transform: scale(0.95);
      }
      .onoff-chip.lit {
        background: var(--m3-amber);
        border-color: var(--m3-amber);
        color: #ffffff;
      }

      /* HUE ROOM SCENES & BULB EFFECTS */
      button.zone-inline-chip {
        font-family: inherit;
      }
      .light-scenes-tray {
        display: flex;
        flex-direction: column;
        gap: 8px;
        padding: 8px 2px 2px;
        border-top: 1px dashed var(--m3-outline-variant);
        width: 100%;
        box-sizing: border-box;
      }
      .scenes-tray-group {
        display: flex;
        flex-direction: column;
        gap: 4px;
      }
      .scenes-tray-label {
        font-size: 0.68rem;
        font-weight: 700;
        text-transform: uppercase;
        letter-spacing: 0.04em;
        color: var(--m3-on-surface-variant);
      }
      .scenes-chip-row {
        display: flex;
        flex-wrap: wrap;
        gap: 5px;
      }
      .room-scenes-strip {
        display: flex;
        align-items: center;
        flex-wrap: wrap;
        gap: 5px;
        padding: 6px 10px 8px;
        border-bottom: 1px solid color-mix(in srgb, var(--m3-outline-variant) 55%, transparent);
        background: color-mix(in srgb, var(--m3-tertiary) 6%, transparent);
      }
      .scenes-strip-icon {
        font-size: 0.78rem;
        line-height: 1;
        margin-right: 2px;
      }
      .scene-chip {
        appearance: none;
        font-family: inherit;
        font-size: 0.72rem;
        font-weight: 600;
        padding: 5px 10px;
        min-height: 28px;
        border-radius: var(--m3-radius-full);
        border: 1px solid color-mix(in srgb, var(--m3-outline-variant) 65%, transparent);
        background: var(--m3-surface-high);
        color: var(--m3-on-surface);
        cursor: pointer;
        transition: border-radius var(--m3-spatial-fast), transform var(--m3-spatial-fast), background var(--m3-effects-fast), border-color var(--m3-effects-fast);
        white-space: nowrap;
      }
      .scene-chip:hover {
        border-color: color-mix(in srgb, var(--m3-tertiary) 55%, transparent);
        background: color-mix(in srgb, var(--m3-tertiary) 14%, transparent);
      }
      .scene-chip:active {
        border-radius: var(--m3-radius-sm);
        transform: scale(0.95);
      }
      .scene-chip.active {
        background: color-mix(in srgb, var(--m3-amber) 18%, transparent);
        border-color: color-mix(in srgb, var(--m3-amber) 65%, transparent);
        color: var(--m3-amber);
        font-weight: 700;
      }
      .wled-studio-tray {
        gap: 10px;
        padding: 10px 4px 4px;
      }
      .wled-status-bar {
        display: flex;
        flex-wrap: wrap;
        align-items: center;
        justify-content: space-between;
        gap: 6px;
      }
      .wled-status-pills {
        display: flex;
        flex-wrap: wrap;
        align-items: center;
        gap: 5px;
      }
      .wled-status-pill {
        font-size: 0.68rem;
        font-weight: 700;
        padding: 3px 8px;
        border-radius: var(--m3-radius-full);
        background: var(--m3-surface-highest);
        color: var(--m3-on-surface);
      }
      .wled-status-pill.palette {
        background: var(--m3-tertiary-container);
        color: var(--m3-on-tertiary-container);
      }
      .wled-status-pill.synced {
        background: color-mix(in srgb, var(--m3-primary) 16%, transparent);
        color: var(--m3-primary);
      }
      .wled-status-pill.meta {
        color: var(--m3-on-surface-variant);
      }
      .wled-white-bar {
        display: flex;
        flex-wrap: wrap;
        gap: 4px;
      }
      .wled-group-head {
        display: flex;
        align-items: center;
        justify-content: space-between;
        gap: 8px;
        flex-wrap: wrap;
      }
      .wled-inline-link {
        appearance: none;
        border: none;
        background: transparent;
        color: var(--m3-primary);
        font-family: inherit;
        font-size: 0.72rem;
        font-weight: 700;
        cursor: pointer;
        padding: 2px 4px;
      }
      .wled-theme-chip {
        display: inline-flex;
        align-items: center;
        gap: 6px;
      }
      .wled-swatch-dot {
        width: 8px;
        height: 8px;
        border-radius: 50%;
        flex-shrink: 0;
        box-shadow: 0 0 0 1px color-mix(in srgb, var(--m3-on-surface) 20%, transparent);
      }
      .wled-search-input {
        width: 148px;
        max-width: 100%;
        padding: 4px 10px;
        border-radius: var(--m3-radius-full);
        border: 1px solid color-mix(in srgb, var(--m3-outline-variant) 75%, transparent);
        background: var(--m3-surface);
        color: var(--m3-on-surface);
        font-family: inherit;
        font-size: 0.72rem;
        outline: none;
      }
      .wled-search-input:focus {
        border-color: var(--m3-primary);
      }
      .wled-picker-scroll {
        max-height: 112px;
        overflow-y: auto;
        padding-right: 2px;
      }
      .wled-empty-note {
        font-size: 0.72rem;
        color: var(--m3-on-surface-variant);
        padding: 4px 2px;
      }
      .wled-sliders-grid {
        display: grid;
        grid-template-columns: repeat(2, minmax(0, 1fr));
        gap: 10px;
        padding-top: 2px;
      }
      .wled-slider-col {
        display: flex;
        flex-direction: column;
        gap: 4px;
        min-width: 0;
      }
      .wled-slider-head {
        display: flex;
        align-items: center;
        justify-content: space-between;
        gap: 6px;
      }
      .wled-slider-val {
        font-size: 0.72rem;
        font-weight: 700;
        color: var(--m3-on-surface);
        font-variant-numeric: tabular-nums;
      }
      .wled-theme-bar-box {
        padding: 8px 10px;
        border-radius: var(--m3-radius-md);
        background: color-mix(in srgb, var(--m3-tertiary) 7%, var(--m3-surface-high));
        border: 1px solid color-mix(in srgb, var(--m3-tertiary) 28%, transparent);
      }
      .wled-grad-pill {
        width: 22px;
        height: 8px;
        border-radius: 999px;
        flex-shrink: 0;
        box-shadow: inset 0 0 0 1px color-mix(in srgb, var(--m3-on-surface) 18%, transparent);
      }
      .wled-fx-chip {
        display: inline-flex;
        align-items: center;
        gap: 5px;
      }
      .wled-chip-mini-tag {
        font-size: 0.62rem;
        font-weight: 700;
        padding: 1px 5px;
        border-radius: 999px;
        background: color-mix(in srgb, var(--m3-on-surface) 9%, transparent);
        color: var(--m3-on-surface-variant);
      }
      .scene-chip.active .wled-chip-mini-tag,
      .holiday-mini-chip.active .wled-chip-mini-tag {
        background: color-mix(in srgb, currentColor 16%, transparent);
        color: inherit;
      }
      .wled-preview-card {
        display: flex;
        flex-direction: column;
        gap: 7px;
        padding: 9px 11px;
        border-radius: var(--m3-radius-md);
        background: var(--m3-surface);
        border: 1px solid color-mix(in srgb, var(--m3-outline-variant) 60%, transparent);
      }
      .wled-preview-strip {
        position: relative;
        height: 22px;
        border-radius: 999px;
        overflow: hidden;
        background: color-mix(in srgb, var(--m3-on-surface) 12%, var(--m3-surface-highest));
        display: flex;
        align-items: center;
        padding: 0 8px;
      }
      .wled-preview-glow {
        position: absolute;
        inset: 0;
        opacity: 0.34;
        background-size: 200% 100%;
      }
      .wled-preview-dots {
        position: relative;
        z-index: 1;
        width: 100%;
        display: flex;
        align-items: center;
        justify-content: space-between;
        gap: 4px;
      }
      .wled-preview-dot {
        width: 9px;
        height: 9px;
        border-radius: 50%;
        flex-shrink: 0;
      }
      .wled-preview-strip.motion-twinkle .wled-preview-dot {
        animation: wledTwinkle 2.2s ease-in-out infinite;
        animation-delay: calc(var(--dot-i) * 0.23s);
      }
      .wled-preview-strip.motion-wave .wled-preview-glow {
        animation: wledWaveShift 4.5s linear infinite;
      }
      .wled-preview-strip.motion-wave .wled-preview-dot {
        animation: wledWaveDot 2.8s ease-in-out infinite;
        animation-delay: calc(var(--dot-i) * 0.18s);
      }
      .wled-preview-strip.motion-chase .wled-preview-dot {
        animation: wledChaseDot 1.6s linear infinite;
        animation-delay: calc(var(--dot-i) * 0.14s);
      }
      .wled-preview-strip.motion-flicker .wled-preview-dot {
        animation: wledFlickerDot 1.4s ease-in-out infinite;
        animation-delay: calc(var(--dot-i) * 0.19s);
      }
      .wled-preview-strip.motion-sparkle .wled-preview-dot {
        animation: wledSparkleDot 1.8s ease-in-out infinite;
        animation-delay: calc(var(--dot-i) * 0.27s);
      }
      .wled-preview-strip.motion-burst .wled-preview-dot {
        animation: wledBurstDot 1.9s ease-out infinite;
        animation-delay: calc(var(--dot-i) * 0.15s);
      }
      .wled-preview-strip.motion-breathe .wled-preview-dot,
      .wled-preview-strip.motion-breathe .wled-preview-glow {
        animation: wledBreathe 3.2s ease-in-out infinite;
      }
      .wled-preview-strip.motion-sweep .wled-preview-dot {
        animation: wledChaseDot 2.1s ease-in-out infinite alternate;
        animation-delay: calc(var(--dot-i) * 0.12s);
      }
      @keyframes wledTwinkle {
        0%, 100% { opacity: 0.35; transform: scale(0.82); }
        50% { opacity: 1; transform: scale(1.18); }
      }
      @keyframes wledWaveShift {
        0% { background-position: 0% 50%; }
        100% { background-position: 200% 50%; }
      }
      @keyframes wledWaveDot {
        0%, 100% { opacity: 0.6; transform: scale(0.9); }
        50% { opacity: 1; transform: scale(1.12); }
      }
      @keyframes wledChaseDot {
        0%, 60%, 100% { opacity: 0.3; transform: scale(0.8); }
        25% { opacity: 1; transform: scale(1.2); }
      }
      @keyframes wledFlickerDot {
        0%, 100% { opacity: 0.85; transform: scale(1); }
        30% { opacity: 0.48; transform: scale(0.88); }
        65% { opacity: 1; transform: scale(1.12); }
      }
      @keyframes wledSparkleDot {
        0%, 75%, 100% { opacity: 0.65; transform: scale(0.95); }
        88% { opacity: 1; transform: scale(1.3); filter: brightness(1.5); }
      }
      @keyframes wledBurstDot {
        0% { opacity: 0.2; transform: scale(0.65); }
        22% { opacity: 1; transform: scale(1.28); }
        100% { opacity: 0.25; transform: scale(0.8); }
      }
      @keyframes wledBreathe {
        0%, 100% { opacity: 0.4; transform: scale(0.88); }
        50% { opacity: 1; transform: scale(1.08); }
      }
      .wled-preview-meta {
        display: flex;
        flex-direction: column;
        gap: 3px;
      }
      .wled-preview-title-row {
        display: flex;
        flex-wrap: wrap;
        align-items: center;
        gap: 5px;
      }
      .wled-preview-title {
        font-size: 0.78rem;
        font-weight: 700;
        color: var(--m3-on-surface);
      }
      .wled-preview-tag {
        font-size: 0.64rem;
        font-weight: 700;
        padding: 1px 7px;
        border-radius: 999px;
        background: var(--m3-primary-container);
        color: var(--m3-on-primary-container);
      }
      .wled-preview-tag.subtle {
        background: var(--m3-surface-highest);
        color: var(--m3-on-surface-variant);
      }
      .wled-preview-tag.palette {
        background: var(--m3-tertiary-container);
        color: var(--m3-on-tertiary-container);
      }
      .wled-preview-desc {
        font-size: 0.71rem;
        line-height: 1.35;
        color: var(--m3-on-surface-variant);
      }
      .wled-theme-cards-grid {
        display: grid;
        grid-template-columns: repeat(auto-fill, minmax(156px, 1fr));
        gap: 7px;
        max-height: 220px;
        overflow-y: auto;
        padding-right: 2px;
      }
      .wled-theme-card-btn {
        appearance: none;
        font-family: inherit;
        text-align: left;
        display: flex;
        flex-direction: column;
        gap: 3px;
        padding: 8px 9px;
        border-radius: var(--m3-radius-md);
        border: 1px solid color-mix(in srgb, var(--m3-outline-variant) 60%, transparent);
        background: var(--m3-surface);
        color: var(--m3-on-surface);
        cursor: pointer;
        transition: border-color var(--m3-effects-fast), background var(--m3-effects-fast), transform var(--m3-spatial-fast);
      }
      .wled-theme-card-btn:active {
        transform: scale(0.97);
      }
      .wled-theme-card-btn.active {
        border-color: var(--m3-primary);
        background: color-mix(in srgb, var(--m3-primary-container) 55%, var(--m3-surface));
      }
      .wled-theme-card-bar {
        width: 100%;
        height: 6px;
        border-radius: 999px;
        margin-bottom: 2px;
      }
      .wled-theme-card-name {
        font-size: 0.74rem;
        font-weight: 700;
        color: var(--m3-on-surface);
        line-height: 1.2;
      }
      .wled-theme-card-sub {
        font-size: 0.65rem;
        font-weight: 600;
        color: var(--m3-primary);
        line-height: 1.2;
      }
      .wled-theme-card-desc {
        font-size: 0.64rem;
        color: var(--m3-on-surface-variant);
        line-height: 1.25;
        display: -webkit-box;
        -webkit-line-clamp: 2;
        -webkit-box-orient: vertical;
        overflow: hidden;
      }
      .wled-slots-card {
        padding: 8px 10px;
        border-radius: var(--m3-radius-md);
        background: var(--m3-surface-high);
        border: 1px solid color-mix(in srgb, var(--m3-outline-variant) 55%, transparent);
      }
      .wled-color-slots-grid {
        display: grid;
        grid-template-columns: repeat(3, minmax(0, 1fr));
        gap: 8px;
      }
      .wled-color-slot-box {
        display: flex;
        flex-direction: column;
        gap: 4px;
      }
      .wled-slot-off-pill {
        display: inline-flex;
        align-items: center;
        justify-content: center;
        min-height: 34px;
        border-radius: var(--m3-radius-sm);
        border: 1px dashed color-mix(in srgb, var(--m3-outline-variant) 75%, transparent);
        font-size: 0.68rem;
        font-weight: 600;
        color: var(--m3-on-surface-variant);
      }
      @media (prefers-reduced-motion: reduce) {
        .wled-preview-strip .wled-preview-dot,
        .wled-preview-strip .wled-preview-glow {
          animation: none !important;
        }
      }

      /* FOOTER STRIP */
      .engine-footer-strip {
        padding-top: 6px;
        border-top: 1px solid color-mix(in srgb, var(--m3-outline-variant) 60%, transparent);
        display: flex;
        flex-wrap: nowrap;
        align-items: center;
        justify-content: space-between;
        gap: 6px;
        min-width: 0;
      }
      .footer-chips {
        display: flex;
        align-items: center;
        flex-wrap: nowrap;
        gap: 5px;
        min-width: 0;
        flex: 1;
        overflow-x: auto;
        scrollbar-width: none;
        -ms-overflow-style: none;
      }
      .footer-chips::-webkit-scrollbar {
        display: none;
      }
      .footer-chip {
        display: inline-flex;
        align-items: center;
        gap: 4px;
        padding: 4px 10px;
        min-height: 28px;
        border-radius: var(--m3-radius-full);
        border: 1px solid color-mix(in srgb, var(--m3-outline-variant) 60%, transparent);
        background: var(--m3-surface);
        color: var(--m3-on-surface-variant);
        font-family: inherit;
        font-size: 12px;
        font-weight: 600;
        white-space: nowrap;
        flex-shrink: 0;
        cursor: pointer;
        transition: border-radius var(--m3-spatial-fast), transform var(--m3-spatial-fast), background var(--m3-effects-fast), border-color var(--m3-effects-fast);
      }
      .footer-chip:active {
        border-radius: var(--m3-radius-sm);
        transform: scale(0.95);
      }
      .footer-chip.sky {
        background: color-mix(in srgb, var(--m3-info) 15%, transparent);
        border-color: color-mix(in srgb, var(--m3-info) 35%, transparent);
        color: var(--m3-info);
      }
      .footer-chip.amber {
        background: color-mix(in srgb, var(--m3-warn) 15%, transparent);
        border-color: color-mix(in srgb, var(--m3-warn) 38%, transparent);
        color: var(--m3-warn);
      }
      .footer-chip.amber-strong {
        background: color-mix(in srgb, var(--m3-amber) 20%, transparent);
        border-color: color-mix(in srgb, var(--m3-amber) 48%, transparent);
        color: var(--m3-amber);
        font-weight: 700;
      }
      .footer-command-link {
        display: inline-flex;
        align-items: center;
        gap: 2px;
        flex-shrink: 0;
        white-space: nowrap;
        background: none;
        border: none;
        padding: 4px 6px;
        border-radius: var(--m3-radius-sm);
        font-family: inherit;
        font-size: 12px;
        font-weight: 700;
        color: var(--m3-primary);
        cursor: pointer;
        transition: background var(--m3-effects-fast);
      }
      .footer-command-link:hover {
        background: var(--m3-state-hover);
        text-decoration: underline;
      }

      /* TOAST (M3 SNACKBAR) */
      .card-toast {
        position: fixed;
        bottom: 16px;
        left: 50%;
        transform: translateX(-50%);
        z-index: 10001;
        padding: 10px 16px;
        border-radius: 4px;
        background: var(--md-sys-color-inverse-surface, #303030);
        color: var(--md-sys-color-inverse-on-surface, #f5f5f5);
        font-size: 13px;
        font-weight: 500;
        max-width: calc(100vw - 32px);
        box-sizing: border-box;
        box-shadow: var(--md-sys-elevation-level3, 0 8px 24px rgba(0, 0, 0, 0.35));
        pointer-events: none;
      }

      /* MODAL COMMAND CENTER (matches passable-hvac-card) */
      @keyframes ha-popup-backdrop-fade-in { from { opacity: 0; } to { opacity: 1; } }
      @keyframes ha-popup-backdrop-fade-out { from { opacity: 1; } to { opacity: 0; } }
      @keyframes ha-popup-dialog-in {
        from { opacity: 0; transform: translateY(20px) scale(0.96); }
        to { opacity: 1; transform: translateY(0) scale(1); }
      }
      @keyframes ha-popup-dialog-out {
        from { opacity: 1; transform: translateY(0) scale(1); }
        to { opacity: 0; transform: translateY(12px) scale(0.97); }
      }
      @keyframes ha-popup-sheet-in {
        from { transform: translateY(100%); opacity: 0.5; }
        to { transform: translateY(0); opacity: 1; }
      }
      @keyframes ha-popup-sheet-out {
        from { transform: translateY(0); opacity: 1; }
        to { transform: translateY(100%); opacity: 0; }
      }

      .popup-overlay {
        position: fixed;
        inset: 0;
        background-color: var(--mdc-dialog-scrim-color, var(--dialog-backdrop-background, rgba(0, 0, 0, 0.32)));
        backdrop-filter: var(--ha-dialog-scrim-backdrop-filter, var(--dialog-backdrop-filter, none));
        -webkit-backdrop-filter: var(--ha-dialog-scrim-backdrop-filter, var(--dialog-backdrop-filter, none));
        display: flex;
        justify-content: center;
        align-items: center;
        padding: 16px;
        box-sizing: border-box;
        overscroll-behavior: contain;
        z-index: 9999;
        animation: ha-popup-backdrop-fade-in var(--m3-effects-default) forwards;
        will-change: opacity;
      }
      .popup-overlay.closing {
        animation: ha-popup-backdrop-fade-out var(--m3-effects-fast) forwards;
      }
      .popup-content {
        background-color: var(--ha-dialog-surface-background, var(--m3-surface-high));
        padding: 16px 18px 20px;
        border-radius: var(--ha-dialog-border-radius, var(--m3-radius-card));
        width: 100%;
        max-width: 520px;
        max-height: 90vh;
        overflow: hidden;
        overscroll-behavior: contain;
        touch-action: pan-y;
        color: var(--m3-on-surface);
        display: flex;
        flex-direction: column;
        gap: 10px;
        box-shadow: var(--md-sys-elevation-level3, 0 16px 40px rgba(0, 0, 0, 0.35));
        border: none;
        box-sizing: border-box;
        animation: ha-popup-dialog-in var(--m3-spatial-default) forwards;
        will-change: transform, opacity;
      }
      .popup-content.closing {
        animation: ha-popup-dialog-out var(--m3-effects-fast) forwards;
      }
      .drag-handle {
        display: none;
      }
      .popup-header {
        display: flex;
        align-items: center;
        justify-content: space-between;
        gap: 10px;
        padding-bottom: 10px;
        border-bottom: 1px solid var(--m3-outline-variant);
        flex-shrink: 0;
      }
      .popup-header-left {
        display: flex;
        align-items: center;
        gap: 10px;
        min-width: 0;
      }
      .popup-header h3 {
        margin: 0;
        font-family: var(--ha-font-family-heading, var(--font-family, inherit));
        font-size: var(--md-sys-typescale-title-large-size, 1.15rem);
        font-weight: var(--md-sys-typescale-emphasized-title-large-weight, 600);
        line-height: var(--md-sys-typescale-title-large-line-height, 1.3);
        color: var(--ha-dialog-header-title-color, var(--m3-on-surface));
      }
      .popup-header-sub {
        font-size: 12px;
        color: var(--m3-on-surface-variant);
        font-variant-numeric: tabular-nums;
      }
      .popup-header-actions {
        display: flex;
        align-items: center;
        gap: 6px;
        flex-shrink: 0;
      }
      .close-button {
        background: transparent;
        border: none;
        width: 40px;
        height: 40px;
        padding: 0;
        cursor: pointer;
        color: var(--m3-on-surface-variant);
        display: flex;
        align-items: center;
        justify-content: center;
        border-radius: var(--m3-radius-full);
        flex-shrink: 0;
        transition: border-radius var(--m3-spatial-fast), transform var(--m3-spatial-fast), background var(--m3-effects-fast), color var(--m3-effects-fast);
      }
      .close-button:hover {
        background-color: var(--m3-state-hover);
        color: var(--m3-on-surface);
      }
      .close-button:active {
        background-color: var(--m3-state-press);
        border-radius: var(--m3-radius-md);
        transform: scale(0.92);
      }
      .close-button ha-icon {
        --mdc-icon-size: 20px;
      }

      .popup-tabs {
        display: grid;
        grid-template-columns: repeat(4, minmax(0, 1fr));
        background: transparent;
        padding: 0;
        gap: 2px;
        width: 100%;
        box-sizing: border-box;
      }
      .popup-tab {
        position: relative;
        overflow: hidden;
        min-width: 0;
        display: flex;
        flex-direction: column;
        align-items: center;
        justify-content: center;
        gap: 3px;
        padding: 8px 4px;
        min-height: 40px;
        border-radius: 8px;
        background: var(--m3-surface-highest);
        border: 1px solid color-mix(in srgb, var(--m3-outline-variant) 45%, transparent);
        color: var(--m3-on-surface-variant);
        font-family: inherit;
        font-size: 0.72rem;
        line-height: 1.15;
        font-weight: 600;
        text-align: center;
        cursor: pointer;
        user-select: none;
        box-sizing: border-box;
        transition: border-radius var(--m3-spatial-fast), transform var(--m3-spatial-fast), background var(--m3-effects-fast), color var(--m3-effects-fast), border-color var(--m3-effects-fast);
      }
      .popup-tab:first-child {
        border-start-start-radius: var(--m3-radius-full);
        border-end-start-radius: var(--m3-radius-full);
      }
      .popup-tab:last-child {
        border-start-end-radius: var(--m3-radius-full);
        border-end-end-radius: var(--m3-radius-full);
      }
      .popup-tab:hover {
        color: var(--m3-on-surface);
        background: var(--m3-state-hover);
      }
      .popup-tab:active {
        border-radius: 10px;
        transform: scale(0.96);
      }
      .popup-tab ha-icon {
        --mdc-icon-size: 16px;
        flex-shrink: 0;
      }
      .popup-tab.active-tab {
        border-radius: var(--m3-radius-full);
        background: var(--m3-secondary-container);
        color: var(--m3-on-secondary-container);
        border-color: color-mix(in srgb, var(--m3-primary) 40%, transparent);
        font-weight: 700;
        box-shadow: var(--md-sys-elevation-level1, 0 2px 6px rgba(0, 0, 0, 0.14));
      }
      .popup-tab.active-tab ha-icon {
        color: var(--m3-on-secondary-container);
      }
      @media (max-width: 460px) {
        .popup-tabs {
          grid-template-columns: repeat(4, minmax(0, 1fr));
        }
        .popup-tabs.three-col {
          grid-template-columns: repeat(3, minmax(0, 1fr));
        }
        .popup-tab {
          padding: 7px 3px;
          font-size: 0.68rem;
        }
        .popup-tab ha-icon {
          --mdc-icon-size: 15px;
        }
      }

      .modal-filter-pills {
        display: flex;
        flex-wrap: wrap;
        gap: 5px;
      }
      .modal-filter-pill {
        position: relative;
        overflow: hidden;
        padding: 6px 12px;
        min-height: 34px;
        border-radius: var(--m3-radius-full);
        border: 1px solid color-mix(in srgb, var(--m3-outline-variant) 65%, transparent);
        background: var(--m3-surface);
        color: var(--m3-on-surface-variant);
        font-family: inherit;
        font-size: 12px;
        font-weight: 600;
        cursor: pointer;
        transition: border-radius var(--m3-spatial-fast), transform var(--m3-spatial-fast), background var(--m3-effects-fast), border-color var(--m3-effects-fast), color var(--m3-effects-fast);
      }
      .modal-filter-pill:active {
        border-radius: var(--m3-radius-sm);
        transform: scale(0.95);
      }
      .modal-filter-pill.active {
        background: var(--m3-primary);
        border-color: var(--m3-primary);
        color: var(--m3-on-primary);
      }
      .modal-filter-pill.dimmer-toggle {
        display: inline-flex;
        align-items: center;
        gap: 4px;
        margin-left: auto;
      }
      .modal-filter-pill.active-amber {
        background: color-mix(in srgb, var(--m3-amber) 16%, transparent);
        border-color: color-mix(in srgb, var(--m3-amber) 65%, transparent);
        color: var(--m3-amber);
      }

      .modal-scope-dimmer-card {
        display: flex;
        flex-direction: column;
        gap: 8px;
        padding: 10px 12px;
        border-radius: var(--m3-radius-md);
        border: 1px solid color-mix(in srgb, var(--m3-amber) 35%, transparent);
        background: color-mix(in srgb, var(--m3-amber) 10%, var(--m3-surface));
        margin-bottom: 10px;
      }
      .modal-scope-dimmer-header {
        display: flex;
        align-items: center;
        justify-content: space-between;
        gap: 8px;
      }
      .modal-scope-dimmer-title {
        font-size: 0.78rem;
        font-weight: 700;
        color: var(--m3-on-surface);
      }
      .modal-scope-dimmer-sub {
        font-size: 0.72rem;
        font-weight: 600;
        color: var(--m3-on-surface-variant);
      }

      .modal-scroll-area {
        overflow-y: auto;
        overscroll-behavior: contain;
        -webkit-overflow-scrolling: touch;
        touch-action: pan-y;
        max-height: 55vh;
        display: flex;
        flex-direction: column;
        gap: 10px;
        padding-right: 3px;
      }
      .modal-empty-state {
        padding: 28px 12px;
        text-align: center;
        font-size: 13px;
        color: var(--m3-on-surface-variant);
      }

      .passable-section-card {
        background: var(--m3-surface);
        border: 1px solid color-mix(in srgb, var(--m3-outline-variant) 55%, transparent);
        border-radius: var(--m3-radius-lg);
        padding: 11px 12px;
        display: flex;
        flex-direction: column;
        gap: 8px;
      }
      .passable-section-header {
        display: flex;
        justify-content: space-between;
        align-items: center;
      }
      .passable-section-title {
        font-size: 12px;
        font-weight: 800;
        letter-spacing: 0.04em;
        text-transform: uppercase;
        color: var(--m3-on-surface);
      }

      .room-card-header {
        display: flex;
        flex-wrap: wrap;
        align-items: center;
        justify-content: space-between;
        gap: 6px;
      }
      .room-card-title-group {
        display: flex;
        align-items: center;
        gap: 8px;
        min-width: 0;
      }
      .room-card-title {
        font-size: 13.5px;
        font-weight: 700;
        color: var(--m3-on-surface);
      }
      .room-lux-readout {
        font-size: 12px;
        font-variant-numeric: tabular-nums;
        color: var(--m3-on-surface-variant);
      }
      .room-card-controls {
        display: flex;
        align-items: center;
        flex-wrap: wrap;
        gap: 5px;
      }
      .room-pill-toggle {
        padding: 4px 10px;
        min-height: 30px;
        border-radius: var(--m3-radius-full);
        border: 1px solid color-mix(in srgb, var(--m3-outline-variant) 65%, transparent);
        background: var(--m3-surface-high);
        color: var(--m3-on-surface-variant);
        font-family: inherit;
        font-size: 12px;
        font-weight: 600;
        cursor: pointer;
        transition: border-radius var(--m3-spatial-fast), transform var(--m3-spatial-fast), background var(--m3-effects-fast), border-color var(--m3-effects-fast), color var(--m3-effects-fast);
      }
      .room-pill-toggle:active {
        border-radius: var(--m3-radius-sm);
        transform: scale(0.95);
      }
      .room-pill-toggle.green {
        border-color: color-mix(in srgb, var(--m3-good) 40%, transparent);
        background: color-mix(in srgb, var(--m3-good) 15%, transparent);
        color: var(--m3-good);
      }
      .room-pill-toggle.sky {
        border-color: color-mix(in srgb, var(--m3-info) 40%, transparent);
        background: color-mix(in srgb, var(--m3-info) 15%, transparent);
        color: var(--m3-info);
      }
      .room-lights-list {
        display: flex;
        flex-direction: column;
        gap: 5px;
      }

      /* ENGINE TAB: KPI GRID & ACCORDIONS */
      .light-kpi-grid {
        display: grid;
        grid-template-columns: repeat(4, minmax(0, 1fr));
        gap: 7px;
      }
      .outage-status-card {
        display: flex;
        align-items: center;
        justify-content: space-between;
        gap: 10px;
        flex-wrap: wrap;
        padding: 10px 12px;
        border-radius: var(--m3-radius-md);
        background: var(--md-sys-color-surface-container-low, var(--m3-surface));
        border: 1px solid color-mix(in srgb, var(--m3-outline-variant) 55%, transparent);
        transition: background var(--m3-effects-fast), border-color var(--m3-effects-fast);
      }
      .outage-status-card.active {
        background: color-mix(in srgb, var(--warning-color, #f59e0b) 14%, var(--md-sys-color-surface-container-low, var(--m3-surface)));
        border-color: color-mix(in srgb, var(--warning-color, #f59e0b) 55%, transparent);
      }
      .outage-status-left {
        display: flex;
        align-items: center;
        gap: 10px;
        min-width: 0;
        flex: 1 1 200px;
      }
      .outage-icon-wrap {
        width: 34px;
        height: 34px;
        border-radius: 50%;
        display: flex;
        align-items: center;
        justify-content: center;
        flex-shrink: 0;
        background: color-mix(in srgb, var(--m3-primary) 12%, transparent);
        color: var(--m3-primary);
      }
      .outage-icon-wrap.active {
        background: color-mix(in srgb, var(--warning-color, #f59e0b) 24%, transparent);
        color: var(--warning-color, #f59e0b);
      }
      .outage-status-text {
        display: flex;
        flex-direction: column;
        gap: 2px;
        min-width: 0;
      }
      .outage-status-title-row {
        display: flex;
        align-items: center;
        gap: 6px;
        flex-wrap: nowrap;
        min-width: 0;
        overflow: hidden;
      }
      .outage-status-title {
        font-size: 0.86rem;
        font-weight: 700;
        color: var(--primary-text-color);
        white-space: nowrap;
        overflow: hidden;
        text-overflow: ellipsis;
      }
      .outage-status-sub {
        font-size: 0.72rem;
        color: var(--secondary-text-color);
        white-space: nowrap;
        overflow: hidden;
        text-overflow: ellipsis;
      }
      .outage-status-actions {
        display: flex;
        align-items: center;
        gap: 8px;
        flex-shrink: 0;
      }
      .compact-cfg-btn {
        display: inline-flex;
        align-items: center;
        gap: 4px;
        padding: 5px 10px;
        font-size: 0.74rem;
      }
      .light-kpi-card {
        display: flex;
        flex-direction: column;
        gap: 2px;
        padding: 8px 9px;
        border-radius: var(--m3-radius-md);
        background: var(--m3-surface);
        border: 1px solid color-mix(in srgb, var(--m3-outline-variant) 55%, transparent);
        text-align: left;
        font-family: inherit;
        transition: background var(--m3-effects-fast), border-color var(--m3-effects-fast), transform var(--m3-spatial-fast);
      }
      .light-kpi-card.clickable {
        cursor: pointer;
      }
      .light-kpi-card.clickable:active {
        transform: scale(0.97);
      }
      .light-kpi-card.warn {
        border-color: color-mix(in srgb, var(--m3-warn) 45%, transparent);
        background: color-mix(in srgb, var(--m3-warn) 12%, var(--m3-surface));
      }
      .kpi-label {
        font-size: 12px;
        font-weight: 700;
        color: var(--m3-on-surface-variant);
      }
      .kpi-val {
        font-size: 16px;
        font-weight: 800;
        font-variant-numeric: tabular-nums;
        color: var(--m3-on-surface);
      }
      .kpi-val.green { color: var(--m3-good); }
      .kpi-val.amber { color: var(--m3-amber); }
      .kpi-val.sky { color: var(--m3-info); }

      .engine-accordions-list {
        display: flex;
        flex-direction: column;
        gap: 7px;
      }
      .passable-accordion-card {
        background: var(--m3-surface);
        border: 1px solid color-mix(in srgb, var(--m3-outline-variant) 55%, transparent);
        border-radius: var(--m3-radius-md);
        overflow: hidden;
        transition: border-color var(--m3-effects-fast);
      }
      .passable-accordion-card.expanded {
        border-color: color-mix(in srgb, var(--m3-primary) 45%, transparent);
      }
      .passable-accordion-header {
        display: flex;
        flex-wrap: wrap;
        align-items: center;
        justify-content: space-between;
        gap: 6px;
        padding: 9px 11px;
        cursor: pointer;
      }
      .accordion-room-left {
        display: flex;
        align-items: center;
        gap: 6px;
        min-width: 160px;
        flex: 1 1 180px;
      }
      .accordion-room-left .accordion-chevron {
        flex-shrink: 0;
      }
      .accordion-main-text {
        font-size: 13px;
        font-weight: 700;
        color: var(--m3-on-surface);
        white-space: nowrap;
        overflow: hidden;
        text-overflow: ellipsis;
      }
      .accordion-mode-sub {
        font-size: 12px;
        color: var(--m3-on-surface-variant);
        white-space: nowrap;
        flex-shrink: 0;
      }
      .accordion-room-controls {
        display: flex;
        align-items: center;
        gap: 5px;
        flex-shrink: 0;
      }
      @media (max-width: 560px) {
        .passable-accordion-header {
          flex-direction: column;
          align-items: stretch;
          gap: 8px;
          padding: 10px 12px;
        }
        .accordion-room-left {
          width: 100%;
          flex: none;
          min-width: 0;
        }
        .accordion-room-left .accordion-chevron {
          margin-left: auto;
        }
        .accordion-room-controls {
          width: 100%;
          justify-content: space-between;
          gap: 6px;
        }
      }
      .step-controller-pill {
        display: inline-flex;
        align-items: center;
        gap: 4px;
        background: var(--m3-surface-high);
        border: 1px solid color-mix(in srgb, var(--m3-outline-variant) 65%, transparent);
        border-radius: var(--m3-radius-full);
        padding: 2px 6px;
        min-height: 32px;
      }
      .pill-btn {
        background: none;
        border: none;
        color: var(--m3-on-surface);
        font-family: inherit;
        font-size: 15px;
        font-weight: 700;
        cursor: pointer;
        min-width: 28px;
        min-height: 28px;
        border-radius: var(--m3-radius-full);
        display: inline-flex;
        align-items: center;
        justify-content: center;
        padding: 0;
        transition: border-radius var(--m3-spatial-fast), transform var(--m3-spatial-fast), background var(--m3-effects-fast);
      }
      .pill-btn:hover {
        background: var(--m3-state-hover);
      }
      .pill-btn:active {
        background: var(--m3-state-press);
        border-radius: var(--m3-radius-sm);
        transform: scale(0.9);
      }
      .pill-value {
        font-size: 12px;
        font-weight: 700;
        font-variant-numeric: tabular-nums;
        color: var(--m3-on-surface);
      }

      .passable-accordion-body {
        padding: 10px 11px 12px;
        border-top: 1px solid color-mix(in srgb, var(--m3-outline-variant) 55%, transparent);
        background: var(--m3-surface-low);
        display: flex;
        flex-direction: column;
        gap: 8px;
      }
      .engine-detail-meta {
        display: flex;
        flex-wrap: wrap;
        align-items: center;
        justify-content: space-between;
        gap: 6px;
        font-size: 12px;
        color: var(--m3-on-surface-variant);
      }
      .detail-badges {
        display: flex;
        flex-wrap: wrap;
        gap: 4px;
      }
      .yield-chart-box {
        border-radius: var(--m3-radius-md);
        border: 1px solid color-mix(in srgb, var(--m3-outline-variant) 55%, transparent);
        background: var(--m3-surface);
        padding: 10px 12px;
        display: flex;
        flex-direction: column;
        gap: 6px;
      }
      .yield-chart-header {
        display: flex;
        align-items: center;
        justify-content: space-between;
        gap: 8px;
        flex-wrap: wrap;
      }
      .yield-chart-title {
        display: inline-flex;
        align-items: center;
        gap: 6px;
        font-size: 0.78rem;
        font-weight: 700;
        color: var(--m3-on-surface);
      }
      .yield-chart-legend {
        display: inline-flex;
        align-items: center;
        gap: 10px;
        font-size: 0.7rem;
        font-weight: 600;
        color: var(--m3-on-surface-variant);
      }
      .yield-legend-item {
        display: inline-flex;
        align-items: center;
        gap: 4px;
      }
      .yield-legend-dot {
        width: 7px;
        height: 7px;
        border-radius: var(--m3-radius-full);
        background: var(--m3-amber);
        display: inline-block;
      }
      .yield-legend-dash {
        width: 12px;
        height: 0;
        border-top: 2px dashed color-mix(in srgb, var(--m3-amber) 70%, transparent);
        display: inline-block;
      }
      .yield-svg {
        width: 100%;
        height: auto;
        aspect-ratio: 380 / 154;
        display: block;
      }
      .yield-points-strip {
        display: flex;
        flex-wrap: wrap;
        gap: 4px;
        padding-top: 2px;
      }
      .yield-point-pill {
        font-size: 0.68rem;
        font-weight: 600;
        padding: 2px 7px;
        border-radius: var(--m3-radius-full);
        background: var(--m3-surface-high);
        border: 1px solid color-mix(in srgb, var(--m3-outline-variant) 55%, transparent);
        color: var(--m3-on-surface-variant);
        font-variant-numeric: tabular-nums;
      }
      .yield-fallback-note {
        font-size: 0.72rem;
        color: var(--m3-on-surface-variant);
        text-align: center;
        margin-top: 2px;
      }
      .engine-detail-actions {
        display: flex;
        flex-wrap: wrap;
        align-items: center;
        justify-content: space-between;
        gap: 8px;
      }
      .primary-action-btn {
        padding: 7px 14px;
        min-height: 34px;
        border-radius: var(--m3-radius-full);
        border: none;
        background: var(--m3-primary);
        color: var(--m3-on-primary);
        font-family: inherit;
        font-size: 12px;
        font-weight: 700;
        cursor: pointer;
        transition: border-radius var(--m3-spatial-fast), transform var(--m3-spatial-fast), opacity var(--m3-effects-fast);
      }
      .primary-action-btn:active:not(:disabled) {
        border-radius: var(--m3-radius-sm);
        transform: scale(0.95);
      }
      .primary-action-btn:disabled {
        opacity: 0.6;
        cursor: default;
      }
      .reset-controls-group {
        display: flex;
        align-items: center;
        gap: 6px;
      }
      .compact-select {
        padding: 5px 10px;
        min-height: 34px;
        border-radius: var(--m3-radius-sm);
        border: 1px solid color-mix(in srgb, var(--m3-outline-variant) 65%, transparent);
        background: var(--m3-surface-high);
        color: var(--m3-on-surface);
        font-family: inherit;
        font-size: 12px;
      }
      .danger-action-btn {
        padding: 6px 12px;
        min-height: 34px;
        border-radius: var(--m3-radius-full);
        border: 1px solid color-mix(in srgb, var(--m3-danger) 40%, transparent);
        background: color-mix(in srgb, var(--m3-danger) 14%, transparent);
        color: var(--m3-danger);
        font-family: inherit;
        font-size: 12px;
        font-weight: 700;
        cursor: pointer;
        transition: border-radius var(--m3-spatial-fast), transform var(--m3-spatial-fast), background var(--m3-effects-fast), color var(--m3-effects-fast);
      }
      .danger-action-btn:active {
        border-radius: var(--m3-radius-sm);
        transform: scale(0.95);
      }
      .danger-action-btn.confirming {
        background: var(--m3-danger);
        color: #ffffff;
      }

      /* HOLIDAY & AWAY TABS */
      .subsystem-toggle-grid {
        display: grid;
        grid-template-columns: repeat(3, minmax(0, 1fr));
        gap: 7px;
      }
      .subsystem-toggle-grid.two-col {
        grid-template-columns: repeat(2, minmax(0, 1fr));
      }
      .subsystem-toggle-tile {
        padding: 9px 10px;
        border-radius: var(--m3-radius-md);
        border: 1px solid color-mix(in srgb, var(--m3-outline-variant) 55%, transparent);
        background: var(--m3-surface);
        text-align: left;
        font-family: inherit;
        cursor: pointer;
        display: flex;
        flex-direction: column;
        gap: 2px;
        transition: background var(--m3-effects-fast), border-color var(--m3-effects-fast), transform var(--m3-spatial-fast);
      }
      .subsystem-toggle-tile:active {
        transform: scale(0.97);
      }
      .subsys-title {
        font-size: 12px;
        font-weight: 700;
        color: var(--m3-on-surface);
      }
      .subsys-state {
        font-size: 12.5px;
        font-weight: 800;
        color: var(--m3-on-surface-variant);
      }
      .subsystem-toggle-tile.sky { border-color: color-mix(in srgb, var(--m3-info) 42%, transparent); background: color-mix(in srgb, var(--m3-info) 14%, var(--m3-surface)); }
      .subsystem-toggle-tile.sky .subsys-state { color: var(--m3-info); }
      .subsystem-toggle-tile.amber { border-color: color-mix(in srgb, var(--m3-amber) 45%, transparent); background: color-mix(in srgb, var(--m3-amber) 14%, var(--m3-surface)); }
      .subsystem-toggle-tile.amber .subsys-state { color: var(--m3-amber); }
      .subsystem-toggle-tile.green { border-color: color-mix(in srgb, var(--m3-good) 42%, transparent); background: color-mix(in srgb, var(--m3-good) 14%, var(--m3-surface)); }
      .subsystem-toggle-tile.green .subsys-state { color: var(--m3-good); }

      .holiday-hero-card {
        border-radius: var(--m3-radius-md);
        padding: 12px;
        display: flex;
        align-items: center;
        justify-content: space-between;
        gap: 10px;
      }
      .holiday-hero-kicker { font-size: 12px; font-weight: 700; opacity: 0.9; }
      .holiday-hero-phrase { font-size: 15px; font-weight: 800; }
      .holiday-hero-meta { font-size: 12px; opacity: 0.9; }
      .holiday-hero-btn {
        padding: 6px 14px;
        min-height: 34px;
        border-radius: var(--m3-radius-full);
        border: 1px solid rgba(255, 255, 255, 0.5);
        background: rgba(255, 255, 255, 0.18);
        color: #ffffff;
        font-family: inherit;
        font-size: 12px;
        font-weight: 700;
        cursor: pointer;
        flex-shrink: 0;
        transition: border-radius var(--m3-spatial-fast), transform var(--m3-spatial-fast);
      }
      .holiday-hero-btn:active {
        border-radius: var(--m3-radius-sm);
        transform: scale(0.95);
      }

      .holiday-catalog-list {
        display: flex;
        flex-direction: column;
        gap: 6px;
      }
      .holiday-catalog-row {
        display: flex;
        align-items: center;
        justify-content: space-between;
        gap: 8px;
        padding: 8px 10px;
        border-radius: var(--m3-radius-md);
        border: 1px solid color-mix(in srgb, var(--m3-outline-variant) 55%, transparent);
        background: var(--m3-surface);
      }
      .holiday-catalog-row.active {
        border-color: var(--m3-primary);
      }
      .holiday-cat-left {
        display: flex;
        align-items: center;
        gap: 9px;
        min-width: 0;
        flex: 1;
      }
      .holiday-swatch {
        width: 12px;
        height: 12px;
        border-radius: var(--m3-radius-full);
        flex-shrink: 0;
      }
      .holiday-cat-text { min-width: 0; flex: 1; }
      .holiday-cat-name { font-size: 12.5px; font-weight: 700; color: var(--m3-on-surface); }
      .holiday-cat-dates { font-weight: 500; color: var(--m3-on-surface-variant); }
      .holiday-cat-sub {
        font-size: 12px;
        color: var(--m3-on-surface-variant);
        white-space: nowrap;
        overflow: hidden;
        text-overflow: ellipsis;
      }
      .holiday-cat-actions { display: flex; gap: 5px; flex-shrink: 0; }
      .catalog-btn {
        padding: 5px 10px;
        min-height: 30px;
        border-radius: var(--m3-radius-full);
        border: 1px solid color-mix(in srgb, var(--m3-outline-variant) 65%, transparent);
        background: var(--m3-surface-high);
        color: var(--m3-on-surface);
        font-family: inherit;
        font-size: 12px;
        font-weight: 600;
        cursor: pointer;
        transition: border-radius var(--m3-spatial-fast), transform var(--m3-spatial-fast), background var(--m3-effects-fast);
      }
      .catalog-btn:active {
        border-radius: var(--m3-radius-sm);
        transform: scale(0.95);
      }
      .catalog-btn.primary {
        background: var(--m3-primary);
        border-color: var(--m3-primary);
        color: var(--m3-on-primary);
      }

      .away-hero-card {
        display: flex;
        align-items: center;
        justify-content: space-between;
        gap: 10px;
        padding: 10px 12px;
        border-radius: var(--m3-radius-md);
        border: 1px solid color-mix(in srgb, var(--m3-outline-variant) 55%, transparent);
        background: var(--m3-surface);
      }
      .away-hero-card.active {
        border-color: color-mix(in srgb, var(--m3-amber) 45%, transparent);
        background: color-mix(in srgb, var(--m3-amber) 14%, var(--m3-surface));
      }
      .away-hero-left { display: flex; align-items: center; gap: 10px; min-width: 0; }
      .away-hero-title { font-size: 13.5px; font-weight: 700; text-transform: capitalize; color: var(--m3-on-surface); }
      .away-hero-sub { font-size: 12px; color: var(--m3-on-surface-variant); }
      .away-toggle-btn {
        padding: 7px 14px;
        min-height: 34px;
        border-radius: var(--m3-radius-full);
        border: none;
        background: var(--m3-primary);
        color: var(--m3-on-primary);
        font-family: inherit;
        font-size: 12px;
        font-weight: 700;
        cursor: pointer;
        flex-shrink: 0;
        transition: border-radius var(--m3-spatial-fast), transform var(--m3-spatial-fast);
      }
      .away-toggle-btn:active {
        border-radius: var(--m3-radius-sm);
        transform: scale(0.95);
      }
      .away-toggle-btn.active {
        background: var(--m3-amber);
        color: #ffffff;
      }
      .away-meta-chips {
        display: flex;
        flex-wrap: wrap;
        gap: 5px;
      }
      .away-lights-grid {
        display: grid;
        grid-template-columns: repeat(auto-fill, minmax(140px, 1fr));
        gap: 6px;
      }
      .away-light-chip {
        display: flex;
        align-items: center;
        gap: 6px;
        padding: 6px 9px;
        min-height: 32px;
        border-radius: var(--m3-radius-sm);
        border: 1px solid color-mix(in srgb, var(--m3-outline-variant) 55%, transparent);
        background: var(--m3-surface-high);
        color: var(--m3-on-surface-variant);
        font-family: inherit;
        font-size: 12px;
        cursor: pointer;
        text-align: left;
        transition: border-radius var(--m3-spatial-fast), transform var(--m3-spatial-fast), background var(--m3-effects-fast);
      }
      .away-light-chip:active {
        transform: scale(0.97);
      }
      .away-light-chip.lit {
        border-color: color-mix(in srgb, var(--m3-amber) 42%, transparent);
        background: color-mix(in srgb, var(--m3-amber) 14%, transparent);
        color: var(--m3-on-surface);
        font-weight: 600;
      }
      .away-light-dot {
        width: 7px;
        height: 7px;
        border-radius: var(--m3-radius-full);
        background: var(--m3-on-surface-variant);
        opacity: 0.45;
        flex-shrink: 0;
      }
      .away-light-dot.lit {
        background: var(--m3-amber);
        opacity: 1;
      }
      .away-light-name {
        white-space: nowrap;
        overflow: hidden;
        text-overflow: ellipsis;
      }

      /* LIGHT STATS MODAL */
      .popup-content.stats-modal {
        max-width: 640px;
      }
      .popup-content.stats-modal .popup-header {
        flex-wrap: wrap;
        row-gap: 8px;
      }
      .popup-content.stats-modal .popup-header-actions {
        margin-left: auto;
      }
      .popup-content.stats-modal .modal-scroll-area {
        flex: 1 1 auto;
        min-height: 0;
        max-height: 60vh;
      }
      .popup-tabs.three-col {
        grid-template-columns: repeat(3, minmax(0, 1fr));
      }
      .kpi-sub {
        font-size: 11px;
        color: var(--m3-on-surface-variant);
        white-space: nowrap;
        overflow: hidden;
        text-overflow: ellipsis;
      }
      .stats-segmented {
        display: inline-flex;
        align-items: center;
        padding: 2px;
        border-radius: var(--m3-radius-full);
        background: var(--m3-surface);
        border: 1px solid color-mix(in srgb, var(--m3-outline-variant) 60%, transparent);
        gap: 2px;
        flex-shrink: 0;
      }
      .stats-seg-btn {
        border: none;
        background: transparent;
        color: var(--m3-on-surface-variant);
        font-family: inherit;
        font-size: 11.5px;
        font-weight: 700;
        padding: 5px 10px;
        min-height: 28px;
        border-radius: var(--m3-radius-full);
        cursor: pointer;
        transition: border-radius var(--m3-spatial-fast), transform var(--m3-spatial-fast), background var(--m3-effects-fast), color var(--m3-effects-fast);
        white-space: nowrap;
      }
      .stats-seg-btn:active {
        border-radius: var(--m3-radius-sm);
        transform: scale(0.95);
      }
      .stats-seg-btn.active {
        background: var(--m3-primary);
        color: var(--m3-on-primary);
        box-shadow: 0 1px 4px color-mix(in srgb, var(--m3-primary) 28%, transparent);
      }
      .icon-circle-btn.spinning ha-icon {
        animation: statsSpin 0.9s linear infinite;
      }
      @keyframes statsSpin {
        from { transform: rotate(0deg); }
        to { transform: rotate(360deg); }
      }
      .stats-loading-state,
      .stats-error-state {
        display: flex;
        flex-direction: column;
        align-items: center;
        justify-content: center;
        gap: 10px;
        padding: 36px 16px;
        text-align: center;
        font-size: 13px;
        color: var(--m3-on-surface-variant);
      }
      .stats-warn-banner {
        padding: 7px 11px;
        border-radius: var(--m3-radius-md);
        font-size: 12px;
        font-weight: 600;
        background: color-mix(in srgb, var(--m3-warn) 14%, transparent);
        border: 1px solid color-mix(in srgb, var(--m3-warn) 38%, transparent);
        color: var(--m3-warn);
      }
      .stats-room-pills {
        display: flex;
        align-items: center;
        gap: 6px;
        overflow-x: auto;
        padding-bottom: 3px;
        flex-shrink: 0;
      }
      .stats-room-pill {
        display: inline-flex;
        align-items: center;
        gap: 6px;
        padding: 5px 11px;
        min-height: 32px;
        border-radius: var(--m3-radius-full);
        border: 1px solid color-mix(in srgb, var(--m3-outline-variant) 60%, transparent);
        background: var(--m3-surface);
        color: var(--m3-on-surface);
        font-family: inherit;
        font-size: 12px;
        font-weight: 600;
        cursor: pointer;
        white-space: nowrap;
        flex-shrink: 0;
        transition: border-radius var(--m3-spatial-fast), transform var(--m3-spatial-fast), background var(--m3-effects-fast), border-color var(--m3-effects-fast);
      }
      .stats-room-pill:active {
        border-radius: var(--m3-radius-sm);
        transform: scale(0.95);
      }
      .stats-room-pill.active {
        background: var(--m3-primary);
        border-color: var(--m3-primary);
        color: var(--m3-on-primary);
      }
      .stats-room-pill-meta {
        font-size: 11px;
        opacity: 0.78;
        font-variant-numeric: tabular-nums;
      }
      .stats-chart-header {
        display: flex;
        flex-wrap: wrap;
        align-items: center;
        justify-content: space-between;
        gap: 6px;
      }
      .stats-chart-title-wrap {
        display: flex;
        align-items: center;
        flex-wrap: wrap;
        gap: 6px;
      }
      .stats-chart-title {
        font-size: 13.5px;
        font-weight: 700;
        color: var(--m3-on-surface);
      }
      .stats-chart-submeta {
        font-size: 11.5px;
        color: var(--m3-on-surface-variant);
        font-variant-numeric: tabular-nums;
      }
      .stats-mode-chip {
        display: inline-flex;
        align-items: center;
        padding: 2px 8px;
        border-radius: var(--m3-radius-full);
        border: 1px solid transparent;
        font-size: 11px;
        font-weight: 700;
      }
      .stats-tune-btn {
        border: 1px solid color-mix(in srgb, var(--m3-primary) 38%, transparent);
        background: var(--m3-primary-container);
        color: var(--m3-on-primary-container);
        border-radius: var(--m3-radius-full);
        padding: 4px 11px;
        min-height: 28px;
        font-family: inherit;
        font-size: 11.5px;
        font-weight: 700;
        cursor: pointer;
        transition: border-radius var(--m3-spatial-fast), transform var(--m3-spatial-fast);
      }
      .stats-tune-btn:active {
        border-radius: var(--m3-radius-sm);
        transform: scale(0.95);
      }
      .stats-scrub-bar {
        display: flex;
        flex-wrap: wrap;
        align-items: center;
        gap: 8px;
        min-height: 22px;
        padding: 5px 9px;
        border-radius: var(--m3-radius-sm);
        background: var(--m3-surface-high);
        border: 1px solid color-mix(in srgb, var(--m3-outline-variant) 55%, transparent);
        font-size: 11.5px;
        font-variant-numeric: tabular-nums;
      }
      .stats-scrub-time {
        font-weight: 800;
        color: var(--m3-on-surface);
      }
      .stats-scrub-item {
        display: inline-flex;
        align-items: center;
        gap: 4px;
        color: var(--m3-on-surface-variant);
      }
      .stats-scrub-item strong {
        color: var(--m3-on-surface);
      }
      .stats-scrub-hint {
        color: var(--m3-on-surface-variant);
        font-size: 11.5px;
      }
      .stats-scrub-summary {
        margin-left: auto;
        font-weight: 600;
        color: var(--m3-on-surface);
        font-size: 11.5px;
      }
      .stats-svg {
        width: 100%;
        height: auto;
        display: block;
        user-select: none;
        -webkit-user-select: none;
      }
      .stats-chart-interactive {
        cursor: crosshair;
        touch-action: pan-y;
      }
      .stats-legend-row {
        display: flex;
        flex-wrap: wrap;
        align-items: center;
        gap: 10px;
        font-size: 11px;
        font-weight: 600;
        color: var(--m3-on-surface-variant);
      }
      .stats-legend-item {
        display: inline-flex;
        align-items: center;
        gap: 4px;
      }
      .stats-legend-dot {
        width: 7px;
        height: 7px;
        border-radius: var(--m3-radius-full);
        display: inline-block;
        flex-shrink: 0;
      }
      .stats-legend-line {
        width: 12px;
        height: 2.5px;
        border-radius: 2px;
        display: inline-block;
        flex-shrink: 0;
      }
      .stats-legend-dash {
        width: 12px;
        height: 0;
        border-top: 2px dashed;
        display: inline-block;
        flex-shrink: 0;
      }
      .stats-mode-legend {
        padding-top: 2px;
        gap: 6px 10px;
      }
      .stats-legend-prefix {
        font-size: 10px;
        font-weight: 700;
        text-transform: uppercase;
        letter-spacing: 0.04em;
        color: var(--m3-on-surface-variant);
        opacity: 0.8;
      }
      .stats-legend-swatch {
        width: 9px;
        height: 9px;
        border-radius: 3px;
        display: inline-block;
        flex-shrink: 0;
      }
      .stats-legend-swatch.vacant {
        border: 1px solid var(--m3-outline-variant);
      }
      .stats-legend-dur {
        font-size: 10.5px;
        opacity: 0.75;
        font-variant-numeric: tabular-nums;
      }
      .stats-fixtures-strip {
        display: flex;
        flex-direction: column;
        gap: 5px;
        padding-top: 4px;
        border-top: 1px solid color-mix(in srgb, var(--m3-outline-variant) 55%, transparent);
      }
      .stats-fixtures-label {
        font-size: 10.5px;
        font-weight: 700;
        text-transform: uppercase;
        letter-spacing: 0.04em;
        color: var(--m3-on-surface-variant);
      }
      .stats-fixtures-chips {
        display: flex;
        flex-wrap: wrap;
        gap: 5px;
      }
      .stats-fixture-chip {
        display: inline-flex;
        align-items: center;
        gap: 5px;
        padding: 3px 8px;
        border-radius: var(--m3-radius-full);
        background: var(--m3-surface-high);
        border: 1px solid color-mix(in srgb, var(--m3-outline-variant) 55%, transparent);
        font-size: 11px;
        color: var(--m3-on-surface);
      }
      .stats-fixture-name {
        font-weight: 600;
      }
      .stats-fixture-role {
        font-size: 9.5px;
        font-weight: 700;
        text-transform: uppercase;
        padding: 0 5px;
        border-radius: var(--m3-radius-full);
        background: var(--m3-surface-highest);
        color: var(--m3-on-surface-variant);
      }
      .stats-fixture-hrs {
        color: var(--m3-on-surface-variant);
        font-variant-numeric: tabular-nums;
        font-weight: 600;
      }
      .stats-mini-metrics {
        display: grid;
        grid-template-columns: repeat(4, minmax(0, 1fr));
        gap: 6px;
        padding-top: 2px;
      }
      .stats-mini-metric {
        background: var(--m3-surface-high);
        border: 1px solid color-mix(in srgb, var(--m3-outline-variant) 55%, transparent);
        border-radius: var(--m3-radius-sm);
        padding: 6px 8px;
        display: flex;
        flex-direction: column;
        gap: 1px;
      }
      .mini-label {
        font-size: 10.5px;
        font-weight: 600;
        color: var(--m3-on-surface-variant);
      }
      .mini-val {
        font-size: 12px;
        font-weight: 700;
        color: var(--m3-on-surface);
        font-variant-numeric: tabular-nums;
      }
      .stats-compare-toolbar {
        display: flex;
        flex-wrap: wrap;
        align-items: center;
        justify-content: space-between;
        gap: 8px;
      }
      .stats-compare-legend {
        display: flex;
        flex-wrap: wrap;
        gap: 6px;
      }
      .stats-compare-chip {
        display: inline-flex;
        align-items: center;
        border-radius: var(--m3-radius-full);
        border: 1px solid color-mix(in srgb, var(--m3-outline-variant) 60%, transparent);
        background: var(--m3-surface-high);
        overflow: hidden;
        transition: opacity var(--m3-effects-fast);
      }
      .stats-compare-chip.hidden-series {
        opacity: 0.48;
      }
      .stats-compare-toggle {
        display: inline-flex;
        align-items: center;
        gap: 5px;
        border: none;
        background: transparent;
        color: var(--m3-on-surface);
        font-family: inherit;
        font-size: 11.5px;
        font-weight: 600;
        padding: 5px 7px 5px 10px;
        cursor: pointer;
      }
      .stats-compare-val {
        color: var(--m3-on-surface-variant);
        font-variant-numeric: tabular-nums;
        font-size: 11px;
      }
      .stats-compare-jump {
        border: none;
        border-left: 1px solid color-mix(in srgb, var(--m3-outline-variant) 60%, transparent);
        background: transparent;
        color: var(--m3-on-surface-variant);
        font-family: inherit;
        font-size: 12px;
        font-weight: 700;
        padding: 5px 9px 5px 7px;
        cursor: pointer;
      }
      .stats-compare-jump:hover {
        color: var(--m3-primary);
      }
      .stats-muted-note {
        font-size: 11.5px;
        color: var(--m3-on-surface-variant);
        text-align: center;
        padding-top: 2px;
      }
      .stats-usage-list {
        display: flex;
        flex-direction: column;
        gap: 7px;
      }
      .stats-usage-row {
        display: flex;
        flex-direction: column;
        gap: 5px;
        width: 100%;
        padding: 8px 10px;
        border-radius: var(--m3-radius-md);
        border: 1px solid color-mix(in srgb, var(--m3-outline-variant) 55%, transparent);
        background: var(--m3-surface-high);
        text-align: left;
        font-family: inherit;
        cursor: pointer;
        transition: border-color var(--m3-effects-fast), transform var(--m3-spatial-fast);
      }
      .stats-usage-row:hover {
        border-color: color-mix(in srgb, var(--m3-primary) 45%, transparent);
      }
      .stats-usage-row:active {
        transform: scale(0.99);
      }
      .stats-usage-row-top {
        display: flex;
        flex-wrap: wrap;
        align-items: center;
        justify-content: space-between;
        gap: 6px;
      }
      .stats-usage-name-wrap {
        display: flex;
        align-items: center;
        flex-wrap: wrap;
        gap: 5px;
      }
      .stats-usage-name {
        font-size: 12.5px;
        font-weight: 700;
        color: var(--m3-on-surface);
      }
      .stats-usage-lit {
        font-size: 11.5px;
        font-weight: 600;
        color: var(--m3-on-surface-variant);
        font-variant-numeric: tabular-nums;
      }
      .stats-stacked-track {
        width: 100%;
        height: 9px;
        border-radius: var(--m3-radius-full);
        background: var(--m3-surface-highest);
        overflow: hidden;
        display: flex;
        gap: 1px;
      }
      .stats-stacked-seg {
        height: 100%;
        display: block;
      }

      /* Room Configuration Editor */
      .room-gear-btn {
        display: inline-flex;
        align-items: center;
        justify-content: center;
        width: 34px;
        height: 34px;
        border-radius: var(--m3-radius-full);
        border: 1px solid color-mix(in srgb, var(--m3-outline-variant) 65%, transparent);
        background: var(--m3-surface-high);
        color: var(--m3-on-surface-variant);
        cursor: pointer;
        flex-shrink: 0;
        transition: border-radius var(--m3-spatial-fast), transform var(--m3-spatial-fast), border-color var(--m3-effects-fast), color var(--m3-effects-fast);
      }
      .room-gear-btn:hover {
        color: var(--m3-primary);
        border-color: var(--m3-primary);
      }
      .room-gear-btn:active {
        border-radius: var(--m3-radius-sm);
        transform: scale(0.92);
      }
      .secondary-action-btn {
        display: inline-flex;
        align-items: center;
        gap: 5px;
        padding: 7px 14px;
        min-height: 34px;
        border-radius: var(--m3-radius-full);
        border: 1px solid color-mix(in srgb, var(--m3-outline-variant) 65%, transparent);
        background: var(--m3-surface-high);
        color: var(--m3-on-surface);
        font-family: inherit;
        font-size: 12px;
        font-weight: 600;
        cursor: pointer;
        transition: border-radius var(--m3-spatial-fast), transform var(--m3-spatial-fast), border-color var(--m3-effects-fast);
      }
      .secondary-action-btn:hover {
        border-color: var(--m3-primary);
      }
      .secondary-action-btn:active {
        border-radius: var(--m3-radius-sm);
        transform: scale(0.95);
      }
      .room-config-topbar {
        display: flex;
        align-items: center;
        justify-content: space-between;
        gap: 10px;
        padding-bottom: 10px;
        border-bottom: 1px solid var(--m3-outline-variant);
        flex-shrink: 0;
      }
      .room-config-title-wrap {
        display: flex;
        flex-direction: column;
        align-items: center;
        min-width: 0;
      }
      .room-config-title {
        font-family: var(--ha-font-family-heading, var(--font-family, inherit));
        font-size: 14px;
        font-weight: 700;
        color: var(--m3-on-surface);
        white-space: nowrap;
        overflow: hidden;
        text-overflow: ellipsis;
      }
      .room-config-sub {
        font-size: 11px;
        color: var(--m3-on-surface-variant);
      }
      .room-cfg-error {
        padding: 8px 12px;
        border-radius: var(--m3-radius-md);
        background: var(--m3-error-container);
        border: 1px solid color-mix(in srgb, var(--m3-error) 40%, transparent);
        color: var(--m3-on-error-container);
        font-size: 12px;
        font-weight: 600;
        flex-shrink: 0;
      }
      .room-cfg-scroll {
        display: flex;
        flex-direction: column;
        gap: 12px;
        padding-top: 4px;
      }
      .room-cfg-card {
        display: flex;
        flex-direction: column;
        gap: 11px;
        padding: 12px;
        border-radius: var(--m3-radius-lg);
        border: 1px solid color-mix(in srgb, var(--m3-outline-variant) 55%, transparent);
        background: var(--m3-surface);
      }
      .room-cfg-card-title {
        font-size: 13px;
        font-weight: 700;
        color: var(--m3-on-surface);
      }
      .room-cfg-field {
        display: flex;
        flex-direction: column;
        gap: 5px;
      }
      .room-cfg-label-row {
        display: flex;
        align-items: center;
        justify-content: space-between;
        gap: 8px;
      }
      .room-cfg-label {
        font-size: 12px;
        font-weight: 600;
        color: var(--m3-on-surface);
      }
      .room-cfg-req {
        font-size: 10px;
        font-weight: 700;
        color: var(--m3-warn);
        text-transform: uppercase;
      }
      .room-cfg-val-badge {
        font-size: 12px;
        font-weight: 700;
        color: var(--m3-primary);
        font-variant-numeric: tabular-nums;
      }
      .room-cfg-help {
        font-size: 11px;
        line-height: 1.35;
        color: var(--m3-on-surface-variant);
      }
      .room-cfg-two-col {
        display: grid;
        grid-template-columns: repeat(2, minmax(0, 1fr));
        gap: 10px;
      }
      .room-cfg-input {
        width: 100%;
        min-height: 40px;
        box-sizing: border-box;
        padding: 8px 12px;
        border-radius: 4px;
        border: 1px solid var(--md-sys-color-outline, var(--m3-outline-variant, #79747e));
        background: transparent;
        color: var(--m3-on-surface);
        font-family: inherit;
        font-size: 12.5px;
        transition: border-color var(--m3-effects-fast), border-width var(--m3-effects-fast);
      }
      .room-cfg-input:focus,
      .room-cfg-input:focus-visible {
        outline: none;
        border-color: var(--m3-primary);
        border-width: 2px;
        padding: 7px 11px;
      }
      .room-cfg-color {
        width: 100%;
        height: 36px;
        padding: 2px;
        border-radius: var(--m3-radius-sm);
        border: 1px solid color-mix(in srgb, var(--m3-outline-variant) 70%, transparent);
        background: var(--m3-surface-highest);
        cursor: pointer;
      }
      .room-cfg-range {
        -webkit-appearance: none;
        appearance: none;
        width: 100%;
        height: 16px;
        border-radius: 8px;
        background: var(--md-sys-color-secondary-container, var(--m3-surface-highest));
        outline: none;
        cursor: pointer;
        margin: 6px 0;
      }
      .room-cfg-range::-webkit-slider-thumb {
        -webkit-appearance: none;
        appearance: none;
        width: 4px;
        height: 26px;
        border-radius: var(--m3-radius-full);
        background: var(--m3-primary);
        border: none;
        box-shadow: 0 0 0 3px var(--m3-surface-low);
        transition: width var(--m3-effects-fast), height var(--m3-effects-fast);
      }
      .room-cfg-range:active::-webkit-slider-thumb {
        width: 2px;
        height: 30px;
      }
      .room-cfg-range::-moz-range-thumb {
        width: 4px;
        height: 26px;
        border-radius: var(--m3-radius-full);
        background: var(--m3-primary);
        border: none;
        box-shadow: 0 0 0 3px var(--m3-surface-low);
      }
      .room-cfg-range:active::-moz-range-thumb {
        width: 2px;
        height: 30px;
      }
      .room-cfg-toggle-row {
        display: flex;
        align-items: center;
        justify-content: space-between;
        gap: 12px;
      }
      .room-cfg-toggle-text {
        display: flex;
        flex-direction: column;
        gap: 2px;
      }
      .cfg-switch-pill {
        position: relative;
        width: 52px;
        height: 32px;
        border-radius: var(--m3-radius-full);
        border: 2px solid var(--md-sys-color-outline, var(--m3-outline-variant, #79747e));
        background: var(--m3-surface-highest);
        box-sizing: border-box;
        cursor: pointer;
        flex-shrink: 0;
        transition: background var(--m3-effects-fast), border-color var(--m3-effects-fast);
      }
      .cfg-switch-pill.on {
        background: var(--m3-primary);
        border-color: var(--m3-primary);
      }
      .cfg-switch-knob {
        position: absolute;
        top: 50%;
        left: 6px;
        width: 16px;
        height: 16px;
        border-radius: var(--m3-radius-full);
        background: var(--md-sys-color-outline, var(--m3-outline-variant, #79747e));
        transform: translateY(-50%);
        transition: transform var(--m3-spatial-fast), width var(--m3-spatial-fast), height var(--m3-spatial-fast), background var(--m3-effects-fast);
      }
      .cfg-switch-pill:active .cfg-switch-knob {
        width: 28px;
        height: 28px;
        left: 0;
      }
      .cfg-switch-pill.on .cfg-switch-knob {
        width: 24px;
        height: 24px;
        background: var(--m3-on-primary, #ffffff);
        transform: translate(18px, -50%);
      }
      .cfg-switch-pill.on:active .cfg-switch-knob {
        width: 28px;
        height: 28px;
        left: 6px;
        transform: translate(16px, -50%);
      }
      .segmented-mode-row {
        display: flex;
        gap: 2px;
        background: transparent;
        width: 100%;
      }
      .segmented-mode-btn {
        position: relative;
        overflow: hidden;
        flex: 1;
        display: flex;
        align-items: center;
        justify-content: center;
        padding: 8px 6px;
        min-height: 38px;
        border-radius: 8px;
        border: none;
        background: var(--m3-surface-high);
        color: var(--m3-on-surface-variant);
        font-family: inherit;
        font-size: 11px;
        font-weight: 600;
        cursor: pointer;
        text-align: center;
        transition: border-radius var(--m3-spatial-fast), transform var(--m3-spatial-fast), background var(--m3-effects-fast), color var(--m3-effects-fast);
      }
      .segmented-mode-btn:first-child {
        border-top-left-radius: var(--m3-radius-full);
        border-bottom-left-radius: var(--m3-radius-full);
      }
      .segmented-mode-btn:last-child {
        border-top-right-radius: var(--m3-radius-full);
        border-bottom-right-radius: var(--m3-radius-full);
      }
      .segmented-mode-btn:active {
        transform: scale(0.96);
      }
      .segmented-mode-btn.active {
        border-radius: var(--m3-radius-full);
        background: var(--m3-secondary-container);
        color: var(--m3-on-secondary-container);
      }
      .room-cfg-info-banner {
        padding: 8px 10px;
        border-radius: var(--m3-radius-sm);
        background: color-mix(in srgb, var(--m3-info) 12%, transparent);
        border: 1px solid color-mix(in srgb, var(--m3-info) 28%, transparent);
        color: var(--m3-on-surface-variant);
        font-size: 11.5px;
        line-height: 1.35;
      }
      .entity-picker-box {
        display: flex;
        flex-direction: column;
        gap: 6px;
      }
      .entity-chip-wrap {
        display: flex;
        flex-wrap: wrap;
        gap: 5px;
      }
      .entity-chip {
        display: inline-flex;
        align-items: center;
        gap: 5px;
        padding: 4px 8px;
        border-radius: var(--m3-radius-full);
        background: var(--m3-primary-container);
        border: 1px solid color-mix(in srgb, var(--m3-primary) 30%, transparent);
        font-size: 11.5px;
        color: var(--m3-on-primary-container);
        max-width: 100%;
      }
      .entity-chip-name {
        font-weight: 600;
        overflow: hidden;
        text-overflow: ellipsis;
        white-space: nowrap;
      }
      .entity-chip-state {
        font-size: 10.5px;
        color: var(--m3-on-surface-variant);
        font-variant-numeric: tabular-nums;
      }
      .entity-chip-remove {
        border: none;
        background: transparent;
        color: var(--m3-on-surface-variant);
        cursor: pointer;
        padding: 2px 5px;
        border-radius: var(--m3-radius-full);
        font-size: 12px;
        font-weight: 700;
      }
      .entity-picker-trigger {
        display: flex;
        align-items: center;
        justify-content: space-between;
        padding: 8px 10px;
        min-height: 36px;
        border-radius: var(--m3-radius-sm);
        border: 1px dashed var(--m3-outline-variant);
        background: var(--m3-surface-high);
        color: var(--m3-on-surface-variant);
        font-family: inherit;
        font-size: 12px;
        cursor: pointer;
      }
      .entity-picker-dropdown {
        display: flex;
        flex-direction: column;
        gap: 6px;
        padding: 8px;
        border-radius: var(--m3-radius-md);
        border: 1px solid color-mix(in srgb, var(--m3-outline-variant) 70%, transparent);
        background: var(--m3-surface-highest);
      }
      .entity-picker-search {
        width: 100%;
        box-sizing: border-box;
        padding: 7px 9px;
        border-radius: var(--m3-radius-sm);
        border: 1px solid color-mix(in srgb, var(--m3-outline-variant) 65%, transparent);
        background: var(--m3-surface);
        color: var(--m3-on-surface);
        font-family: inherit;
        font-size: 12px;
      }
      .entity-picker-list {
        max-height: 170px;
        overflow-y: auto;
        display: flex;
        flex-direction: column;
        gap: 3px;
      }
      .entity-picker-option {
        display: flex;
        align-items: center;
        justify-content: space-between;
        gap: 8px;
        padding: 6px 8px;
        border-radius: var(--m3-radius-sm);
        border: none;
        background: transparent;
        color: var(--m3-on-surface);
        font-family: inherit;
        text-align: left;
        cursor: pointer;
      }
      .entity-picker-option:hover,
      .entity-picker-option.selected {
        background: var(--m3-primary-container);
      }
      .entity-opt-main {
        display: flex;
        flex-direction: column;
        min-width: 0;
      }
      .entity-opt-name {
        font-size: 12px;
        font-weight: 600;
        overflow: hidden;
        text-overflow: ellipsis;
        white-space: nowrap;
      }
      .entity-opt-id {
        font-size: 10.5px;
        color: var(--m3-on-surface-variant);
        overflow: hidden;
        text-overflow: ellipsis;
        white-space: nowrap;
      }
      .entity-opt-state {
        font-size: 11px;
        color: var(--m3-on-surface-variant);
        flex-shrink: 0;
      }
      .entity-picker-empty {
        padding: 10px;
        text-align: center;
        font-size: 11.5px;
        color: var(--m3-on-surface-variant);
      }
      .holiday-catalog-header {
        display: flex;
        align-items: center;
        justify-content: space-between;
        gap: 10px;
        margin: 4px 0 8px;
        font-size: 12px;
        font-weight: 700;
        color: var(--m3-on-surface-variant);
        text-transform: uppercase;
        letter-spacing: 0.04em;
      }
      .holiday-cat-ov-tag {
        color: var(--m3-primary);
        font-weight: 600;
        margin-left: 4px;
      }
      .holiday-mode-wrap {
        display: flex;
        flex-direction: column;
        gap: 10px;
      }
      .holiday-mode-grid {
        display: grid;
        grid-template-columns: repeat(4, minmax(0, 1fr));
        gap: 6px;
      }
      .holiday-chip-pick-row {
        display: flex;
        flex-wrap: wrap;
        gap: 5px;
        margin-bottom: 4px;
      }
      .holiday-mini-chip {
        padding: 5px 10px;
        min-height: 28px;
        border-radius: var(--m3-radius-full);
        border: 1px solid color-mix(in srgb, var(--m3-outline-variant) 65%, transparent);
        background: var(--m3-surface-high);
        color: var(--m3-on-surface);
        font-family: inherit;
        font-size: 11px;
        font-weight: 500;
        cursor: pointer;
        transition: border-radius var(--m3-spatial-fast), transform var(--m3-spatial-fast), background var(--m3-effects-fast);
      }
      .holiday-mini-chip:active {
        border-radius: var(--m3-radius-sm);
        transform: scale(0.95);
      }
      .holiday-mini-chip.active {
        border-color: var(--m3-primary);
        background: var(--m3-primary-container);
        color: var(--m3-on-primary-container);
        font-weight: 700;
      }
      .holiday-light-ov-list {
        display: flex;
        flex-direction: column;
        gap: 8px;
      }
      .holiday-light-ov-item {
        border-radius: var(--m3-radius-md);
        border: 1px solid color-mix(in srgb, var(--m3-outline-variant) 55%, transparent);
        background: var(--m3-surface);
        overflow: hidden;
      }
      .holiday-light-ov-item.customized {
        border-color: color-mix(in srgb, var(--m3-primary) 45%, transparent);
        background: color-mix(in srgb, var(--m3-primary) 8%, var(--m3-surface));
      }
      .holiday-light-ov-head {
        display: flex;
        align-items: center;
        justify-content: space-between;
        gap: 10px;
        padding: 9px 11px;
        cursor: pointer;
      }
      .holiday-light-ov-info {
        min-width: 0;
        display: flex;
        flex-direction: column;
        gap: 2px;
      }
      .holiday-light-ov-name {
        display: flex;
        align-items: center;
        gap: 6px;
        font-size: 12.5px;
        font-weight: 600;
        color: var(--m3-on-surface);
      }
      .holiday-light-ov-id {
        font-size: 10.5px;
        color: var(--m3-on-surface-variant);
        overflow: hidden;
        text-overflow: ellipsis;
        white-space: nowrap;
      }
      .holiday-light-ov-right {
        display: flex;
        align-items: center;
        gap: 6px;
        flex-shrink: 0;
      }
      .holiday-ov-pill {
        padding: 3px 8px;
        border-radius: var(--m3-radius-full);
        font-size: 11px;
        font-weight: 600;
        background: var(--m3-surface-highest);
        color: var(--m3-on-surface-variant);
        max-width: 170px;
        overflow: hidden;
        text-overflow: ellipsis;
        white-space: nowrap;
      }
      .holiday-ov-pill.active {
        background: var(--m3-primary-container);
        color: var(--m3-on-primary-container);
      }
      .holiday-cap-tag {
        padding: 1px 6px;
        border-radius: 6px;
        font-size: 9.5px;
        font-weight: 700;
        letter-spacing: 0.03em;
        background: var(--m3-tertiary-container);
        color: var(--m3-on-tertiary-container);
      }
      .holiday-cap-tag.wled {
        background: color-mix(in srgb, var(--m3-good) 18%, transparent);
        color: var(--m3-good);
      }
      .holiday-light-ov-body {
        padding: 10px 11px 12px;
        border-top: 1px solid color-mix(in srgb, var(--m3-outline-variant) 55%, transparent);
        display: flex;
        flex-direction: column;
        gap: 8px;
      }
      .holiday-reset-ov-btn {
        border: 1px solid color-mix(in srgb, var(--m3-danger) 35%, transparent);
        background: color-mix(in srgb, var(--m3-danger) 12%, transparent);
        color: var(--m3-danger);
        border-radius: var(--m3-radius-full);
        padding: 5px 10px;
        min-height: 28px;
        font-size: 11px;
        font-weight: 600;
        cursor: pointer;
        transition: border-radius var(--m3-spatial-fast), transform var(--m3-spatial-fast);
      }
      .holiday-reset-ov-btn:active {
        border-radius: var(--m3-radius-sm);
        transform: scale(0.95);
      }
      .holiday-delete-btn {
        border: 1px solid color-mix(in srgb, var(--m3-danger) 35%, transparent);
        background: color-mix(in srgb, var(--m3-danger) 12%, transparent);
        color: var(--m3-danger);
        border-radius: var(--m3-radius-full);
        padding: 6px 12px;
        min-height: 34px;
        font-size: 12px;
        font-weight: 600;
        cursor: pointer;
        transition: border-radius var(--m3-spatial-fast), transform var(--m3-spatial-fast), background var(--m3-effects-fast);
      }
      .holiday-delete-btn:active {
        border-radius: var(--m3-radius-sm);
        transform: scale(0.95);
      }
      .holiday-delete-btn.confirm {
        background: var(--m3-danger);
        border-color: var(--m3-danger);
        color: #ffffff;
      }

      @media (max-width: 768px) {
        .holiday-mode-grid {
          grid-template-columns: repeat(2, minmax(0, 1fr));
        }
        .popup-overlay {
          align-items: flex-end;
          padding: 0;
          overscroll-behavior: contain;
        }
        .popup-content {
          width: 100%;
          max-width: 100%;
          border-radius: var(--ha-dialog-border-radius, 28px) var(--ha-dialog-border-radius, 28px) 0 0;
          border-bottom: none;
          border-left: none;
          border-right: none;
          padding-bottom: max(24px, env(safe-area-inset-bottom, 24px));
          animation: ha-popup-sheet-in var(--m3-spatial-default) forwards;
        }
        .popup-content.closing {
          animation: ha-popup-sheet-out var(--m3-effects-fast) forwards;
        }
        .drag-handle {
          display: block;
          width: 32px;
          height: 4px;
          background-color: var(--ha-bottom-sheet-handle-color, var(--m3-on-surface-variant));
          opacity: 0.4;
          border-radius: var(--m3-radius-full);
          margin: -4px auto 10px auto;
          flex-shrink: 0;
          touch-action: none;
          cursor: grab;
        }
        .light-kpi-grid {
          grid-template-columns: repeat(2, minmax(0, 1fr));
        }
        .popup-content.stats-modal {
          max-width: 100%;
        }
        .popup-content.stats-modal .modal-scroll-area {
          max-height: none;
        }
        .stats-mini-metrics {
          grid-template-columns: repeat(2, minmax(0, 1fr));
        }
      }

      @media (max-width: 420px) {
        .floor-tiles-grid {
          grid-template-columns: 1fr;
        }
        .light-zone-card.tile.span-2 {
          grid-column: span 1;
        }
      }

      @media (prefers-reduced-motion: reduce) {
        *,
        *::before,
        *::after {
          animation-duration: 0.01ms !important;
          animation-iteration-count: 1 !important;
          transition-duration: 0.01ms !important;
        }
      }
    `;
  }
}

// ==========================================
// VISUAL CARD EDITOR
// ==========================================
class PassableLightingCardEditor extends LitElement {
  static get properties() {
    return {
      hass: {},
      config: {},
    };
  }

  setConfig(config) {
    this.config = config || {};
  }

  _updateConfig(newConfig) {
    this.config = newConfig;
    this.dispatchEvent(
      new CustomEvent("config-changed", {
        detail: { config: this.config },
        bubbles: true,
        composed: true,
      })
    );
    this.requestUpdate();
  }

  _onFieldChange(ev, explicitKey = null) {
    if (!this.config) return;
    const target = ev.target;
    const key = explicitKey || target.configValue || target.getAttribute("configValue");
    if (!key) return;

    const val =
      ev.detail && ev.detail.value !== undefined
        ? ev.detail.value
        : target.checked !== undefined
          ? target.checked
          : target.value;

    const next = { ...this.config };
    if (val === "" || val === undefined || val === null) {
      delete next[key];
    } else {
      next[key] = val;
    }
    this._updateConfig(next);
  }

  _updateAlert(index, patch) {
    const alerts = Array.isArray(this.config?.alerts) ? [...this.config.alerts] : [];
    const cur = { ...(alerts[index] || {}) };
    Object.entries(patch).forEach(([k, v]) => {
      if (v === "" || v === undefined || v === null) {
        delete cur[k];
      } else {
        cur[k] = v;
      }
    });
    alerts[index] = cur;
    this._updateConfig({ ...this.config, alerts });
  }

  _updateAlertAction(index, actionType, serviceStr, targetEntity, navPath) {
    const alerts = Array.isArray(this.config?.alerts) ? [...this.config.alerts] : [];
    const cur = { ...(alerts[index] || {}) };
    const prevAction = { ...(cur.tap_action || {}) };

    if (!actionType || actionType === "more-info") {
      cur.tap_action = { action: "more-info" };
    } else if (actionType === "perform-action") {
      const nextAction = {
        ...prevAction,
        action: "perform-action",
        perform_action: serviceStr || prevAction.perform_action || prevAction.service || "",
      };
      delete nextAction.service;
      if (targetEntity) {
        nextAction.target = { ...(prevAction.target || {}), entity_id: targetEntity };
      } else if (nextAction.target) {
        const t = { ...nextAction.target };
        delete t.entity_id;
        if (Object.keys(t).length === 0) delete nextAction.target;
        else nextAction.target = t;
      }
      cur.tap_action = nextAction;
    } else if (actionType === "navigate") {
      cur.tap_action = {
        action: "navigate",
        navigation_path: navPath || prevAction.navigation_path || "",
      };
    } else {
      cur.tap_action = { action: actionType };
    }

    alerts[index] = cur;
    this._updateConfig({ ...this.config, alerts });
  }

  _addAlert() {
    const alerts = Array.isArray(this.config?.alerts) ? [...this.config.alerts] : [];
    alerts.push({
      entity: "",
      state: "on",
      label: "Alert",
      icon: "mdi:bell-ring-outline",
      color: "var(--info-color)",
      tap_action: { action: "more-info" },
    });
    this._updateConfig({ ...this.config, alerts });
  }

  _removeAlert(index) {
    const alerts = Array.isArray(this.config?.alerts) ? [...this.config.alerts] : [];
    alerts.splice(index, 1);
    this._updateConfig({ ...this.config, alerts });
  }

  render() {
    if (!this.hass || !this.config) return html``;
    const c = this.config;
    const alerts = Array.isArray(c.alerts) ? c.alerts : [];

    return html`
      <div class="editor-container">
        <div class="section-box">
          <h3>Appearance & Layout</h3>

          <ha-textfield
            label="Card Title"
            .value=${c.title || "Lighting"}
            @input=${(ev) => this._onFieldChange(ev, "title")}
          ></ha-textfield>

          <div class="switch-row">
            <label class="form-label">Show Card Header</label>
            <ha-switch
              .checked=${c.show_header === true}
              @change=${(ev) => this._onFieldChange(ev, "show_header")}
            ></ha-switch>
          </div>

          <div class="form-group">
            <label class="form-label">Floor Layout</label>
            <select
              class="custom-select"
              .value=${c.layout || "tiles"}
              @change=${(ev) => this._onFieldChange(ev, "layout")}
            >
              <option value="tiles">Compact Floor Tiles (Default)</option>
              <option value="bento">Slim Bento Pills</option>
              <option value="capsules">Ambient Level Capsules</option>
              <option value="rings">5-Across Progress Rings</option>
              <option value="rows">Stacked Floor Rows</option>
            </select>
          </div>

          <div class="form-group">
            <label class="form-label">Item Click Behavior</label>
            <select
              class="custom-select"
              .value=${c.detail_mode || "expand"}
              @change=${(ev) => this._onFieldChange(ev, "detail_mode")}
            >
              <option value="expand">Expand Inline (Best for Phones)</option>
              <option value="popup">Open Popup (Best for Wall Dashboards)</option>
            </select>
          </div>

          <div class="form-group">
            <label class="form-label">Alert Chips Layout</label>
            <select
              class="custom-select"
              .value=${["auto", "strip", "compact", "badge"].includes(String(c.alert_layout || "auto").toLowerCase()) ? String(c.alert_layout || "auto").toLowerCase() : "auto"}
              @change=${(ev) => this._onFieldChange(ev, "alert_layout")}
            >
              <option value="auto">Auto (Follows Detail Mode)</option>
              <option value="strip">Full-Width Alert Strip</option>
              <option value="compact">Compact Priority Chip (+N)</option>
              <option value="badge">Icon Corner Badge</option>
            </select>
          </div>

          <div class="switch-row">
            <label class="form-label">Show Top Summary Strip</label>
            <ha-switch
              .checked=${c.show_summary_strip !== false}
              @change=${(ev) => this._onFieldChange(ev, "show_summary_strip")}
            ></ha-switch>
          </div>

          <div class="switch-row">
            <label class="form-label">Show Active Holiday Banner</label>
            <ha-switch
              .checked=${c.show_holiday_banner === true}
              @change=${(ev) => this._onFieldChange(ev, "show_holiday_banner")}
            ></ha-switch>
          </div>

          <div class="switch-row">
            <label class="form-label">Show Master Dimmer on Main Card</label>
            <ha-switch
              .checked=${c.show_master_dimmer === true}
              @change=${(ev) => this._onFieldChange(ev, "show_master_dimmer")}
            ></ha-switch>
          </div>

          <div class="switch-row">
            <label class="form-label">Show Subsystem Footer Strip</label>
            <ha-switch
              .checked=${c.show_engine_footer !== false}
              @change=${(ev) => this._onFieldChange(ev, "show_engine_footer")}
            ></ha-switch>
          </div>

          <div class="switch-row">
            <label class="form-label">Show Light Stats Button</label>
            <ha-switch
              .checked=${c.show_stats_button !== false}
              @change=${(ev) => this._onFieldChange(ev, "show_stats_button")}
            ></ha-switch>
          </div>
        </div>

        <div class="section-box">
          <h3>Light Discovery & Shortcuts</h3>

          <ha-selector
            .hass=${this.hass}
            .selector=${{ entity: { domain: "light" } }}
            .value=${c.master_light || "light.all_lights"}
            .label=${"Master Light / Floor Group Root"}
            @value-changed=${(ev) => this._onFieldChange(ev, "master_light")}
          ></ha-selector>

          <ha-selector
            .hass=${this.hass}
            .selector=${{ entity: { domain: "light", multiple: true } }}
            .value=${Array.isArray(c.exclude_entities) ? c.exclude_entities : []}
            .label=${"Excluded Light Entities"}
            @value-changed=${(ev) => this._onFieldChange(ev, "exclude_entities")}
          ></ha-selector>

          <ha-textfield
            label="Default Expanded Drawer (floor entity_id or 'active')"
            .value=${c.default_expanded_floor || ""}
            @input=${(ev) => this._onFieldChange(ev, "default_expanded_floor")}
          ></ha-textfield>

          <ha-textfield
            label="Legacy Stats Navigation Path (deprecated — built-in Light Stats popup used by default)"
            .value=${c.stats_navigation_path || ""}
            @input=${(ev) => this._onFieldChange(ev, "stats_navigation_path")}
          ></ha-textfield>
          <p class="form-help">
            The Light Stats button opens the built-in analytics popup with zero config (or configure stats_tap_action in YAML to override).
          </p>
        </div>

        <div class="section-box">
          <div class="switch-row">
            <h3 style="margin:0;">Summary Strip Alert Pills</h3>
            <button type="button" class="add-btn" @click=${() => this._addAlert()}>+ Add Alert</button>
          </div>
          <p class="form-help">
            Render conditional labeled pills (such as Laundry Reset) in the summary strip when an entity matches a state.
          </p>

          ${alerts.map((alert, idx) => {
            const tapAction = alert.tap_action || { action: "more-info" };
            const actionType =
              tapAction.action === "call-service" ? "perform-action" : (tapAction.action || "more-info");
            const serviceStr = tapAction.perform_action || tapAction.service || "";
            const targetEnt = tapAction.target?.entity_id || "";
            const navPath = tapAction.navigation_path || "";

            return html`
              <div class="alert-editor-box">
                <div class="switch-row">
                  <strong style="font-size:13px;">Alert #${idx + 1}</strong>
                  <button type="button" class="remove-btn" @click=${() => this._removeAlert(idx)}>
                    Remove
                  </button>
                </div>

                <ha-selector
                  .hass=${this.hass}
                  .selector=${{ entity: {} }}
                  .value=${alert.entity || ""}
                  .label=${"Alert Trigger Entity"}
                  @value-changed=${(ev) => this._updateAlert(idx, { entity: ev.detail.value })}
                ></ha-selector>

                <div class="two-col-row">
                  <ha-textfield
                    label="Trigger State"
                    .value=${alert.state ?? "on"}
                    @input=${(ev) => this._updateAlert(idx, { state: ev.target.value })}
                  ></ha-textfield>
                  <ha-textfield
                    label="Pill Label"
                    .value=${alert.label || ""}
                    @input=${(ev) => this._updateAlert(idx, { label: ev.target.value })}
                  ></ha-textfield>
                </div>

                <div class="two-col-row">
                  <ha-textfield
                    label="Icon (e.g. phu:rooms-laundry-room)"
                    .value=${alert.icon || ""}
                    @input=${(ev) => this._updateAlert(idx, { icon: ev.target.value })}
                  ></ha-textfield>
                  <ha-textfield
                    label="Color (e.g. var(--info-color))"
                    .value=${alert.color || ""}
                    @input=${(ev) => this._updateAlert(idx, { color: ev.target.value })}
                  ></ha-textfield>
                </div>

                <div class="form-group">
                  <label class="form-label">Tap Action</label>
                  <select
                    class="custom-select"
                    .value=${actionType}
                    @change=${(ev) =>
                      this._updateAlertAction(idx, ev.target.value, serviceStr, targetEnt, navPath)}
                  >
                    <option value="more-info">More Info</option>
                    <option value="perform-action">Perform Action (Service)</option>
                    <option value="toggle">Toggle Entity</option>
                    <option value="navigate">Navigate</option>
                  </select>
                </div>

                ${actionType === "perform-action"
                  ? html`
                      <div class="two-col-row">
                        <ha-textfield
                          label="Action (e.g. input_button.press)"
                          .value=${serviceStr}
                          @input=${(ev) =>
                            this._updateAlertAction(idx, "perform-action", ev.target.value, targetEnt, navPath)}
                        ></ha-textfield>
                        <ha-textfield
                          label="Target Entity ID"
                          .value=${targetEnt}
                          @input=${(ev) =>
                            this._updateAlertAction(idx, "perform-action", serviceStr, ev.target.value, navPath)}
                        ></ha-textfield>
                      </div>
                    `
                  : actionType === "navigate"
                    ? html`
                        <ha-textfield
                          label="Navigation Path"
                          .value=${navPath}
                          @input=${(ev) =>
                            this._updateAlertAction(idx, "navigate", serviceStr, targetEnt, ev.target.value)}
                        ></ha-textfield>
                      `
                    : ""}
              </div>
            `;
          })}
        </div>
      </div>
    `;
  }

  static get styles() {
    return css`
      :host {
        display: block;
        font-family: var(--ha-font-family-body, var(--font-family, inherit));
      }
      .editor-container {
        display: flex;
        flex-direction: column;
        gap: 14px;
        padding: 8px 0;
      }
      .section-box {
        background: var(--md-sys-color-surface-container, rgba(128, 128, 128, 0.08));
        border-radius: var(--md-sys-shape-corner-large, 16px);
        padding: 14px;
        border: 1px solid var(--md-sys-color-outline-variant, var(--divider-color, rgba(128, 128, 128, 0.18)));
        display: flex;
        flex-direction: column;
        gap: 10px;
      }
      .section-box h3 {
        margin: 0;
        font-family: var(--ha-font-family-heading, var(--font-family, inherit));
        font-size: 0.95rem;
        color: var(--md-sys-color-primary, var(--primary-color));
      }
      .form-group {
        display: flex;
        flex-direction: column;
        gap: 6px;
      }
      .form-label {
        font-size: 0.9rem;
        font-weight: 600;
        color: var(--md-sys-color-on-surface, var(--primary-text-color));
      }
      .form-help {
        margin: 0;
        font-size: 0.78rem;
        color: var(--md-sys-color-on-surface-variant, var(--secondary-text-color));
      }
      .switch-row {
        display: flex;
        align-items: center;
        justify-content: space-between;
        gap: 10px;
      }
      .two-col-row {
        display: grid;
        grid-template-columns: repeat(2, minmax(0, 1fr));
        gap: 8px;
      }
      .custom-select {
        width: 100%;
        min-height: 44px;
        padding: 10px 14px;
        border-radius: 4px;
        background: transparent;
        color: var(--md-sys-color-on-surface, var(--primary-text-color));
        border: 1px solid var(--md-sys-color-outline, var(--divider-color, #79747e));
        font-size: 0.9rem;
        box-sizing: border-box;
      }
      .custom-select:focus,
      .custom-select:focus-visible {
        outline: none;
        border-color: var(--md-sys-color-primary, var(--primary-color));
        border-width: 2px;
        padding: 9px 13px;
      }
      .custom-select:focus-visible,
      .add-btn:focus-visible,
      .remove-btn:focus-visible {
        outline: var(--wa-focus-ring, 3px solid var(--md-sys-color-secondary, var(--primary-color)));
        outline-offset: 2px;
      }
      .alert-editor-box {
        padding: 10px;
        border-radius: var(--md-sys-shape-corner-medium, 12px);
        border: 1px solid var(--md-sys-color-outline-variant, var(--divider-color, rgba(128, 128, 128, 0.2)));
        background: var(--md-sys-color-surface-container-high, rgba(128, 128, 128, 0.06));
        display: flex;
        flex-direction: column;
        gap: 8px;
      }
      .add-btn {
        padding: 6px 12px;
        min-height: 32px;
        border-radius: var(--md-sys-shape-corner-full, 9999px);
        border: none;
        background: var(--md-sys-color-primary, var(--primary-color));
        color: var(--md-sys-color-on-primary, var(--text-primary-color, #fff));
        font-weight: 600;
        cursor: pointer;
      }
      .remove-btn {
        padding: 5px 10px;
        min-height: 30px;
        border-radius: var(--md-sys-shape-corner-full, 9999px);
        border: 1px solid color-mix(in srgb, var(--md-sys-color-error, var(--error-color, #dc2626)) 40%, transparent);
        background: var(--md-sys-color-error-container, color-mix(in srgb, var(--error-color, #dc2626) 14%, transparent));
        color: var(--md-sys-color-on-error-container, var(--error-color, #dc2626));
        font-weight: 600;
        cursor: pointer;
      }
      ha-textfield,
      ha-selector {
        width: 100%;
      }
    `;
  }
}

PassableLightingCard.supportsRoomEmbed = true;

if (!customElements.get("passable-lighting-card")) {
  customElements.define("passable-lighting-card", PassableLightingCard);
}
if (!customElements.get("passable-lighting-card-editor")) {
  customElements.define("passable-lighting-card-editor", PassableLightingCardEditor);
}

window.customCards = window.customCards || [];
if (!window.customCards.some((card) => card.type === "passable-lighting-card")) {
  window.customCards.push({
    type: "passable-lighting-card",
    name: "Passable Lighting Card",
    preview: true,
    documentationURL: "https://github.com/GBear09/passable-smart-light-engine",
    description:
      "Whole-home lighting control with recursive floor drill-down and Passable Smart Light Engine Command Center.",
  });
}
