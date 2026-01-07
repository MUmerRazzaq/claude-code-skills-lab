# Typography & Color Reference

## Table of Contents
1. [Typography Fundamentals](#typography-fundamentals)
2. [Font Pairing](#font-pairing)
3. [Type Scale](#type-scale)
4. [Color Psychology](#color-psychology)
5. [Color Systems](#color-systems)
6. [Distinctive Font Recommendations](#distinctive-font-recommendations)

---

## Typography Fundamentals

### Readability Requirements

| Property | Minimum | Recommended | Maximum |
|----------|---------|-------------|---------|
| Body text size | 16px | 16-18px | 21px |
| Line height | 1.4 | 1.5-1.7 | 2.0 |
| Line length | 45 chars | 65-75 chars | 90 chars |
| Paragraph spacing | 0.5em | 1em | 1.5em |

### Font Weight Usage

| Weight | Value | Use Case |
|--------|-------|----------|
| Regular | 400 | Body text, descriptions |
| Medium | 500 | UI labels, emphasis |
| Semibold | 600 | Subheadings, buttons |
| Bold | 700 | Headings, strong emphasis |

### Do Not Use (Overused/Generic)

```
AVOID THESE FONTS:
├── Inter (massively overused in tech)
├── Roboto (default Android, generic)
├── Arial (dated, system font)
├── Helvetica (overused, bland)
├── Open Sans (too common)
├── Lato (overused in corporate)
├── Montserrat (overused in marketing)
└── Space Grotesk (becoming AI-associated)
```

---

## Font Pairing

### Pairing Strategies

| Strategy | Display Font | Body Font | Example |
|----------|--------------|-----------|---------|
| **Contrast** | Serif | Sans-serif | Playfair Display + Source Sans |
| **Harmony** | Geometric sans | Humanist sans | Futura + Proxima Nova |
| **Same family** | Bold weight | Regular weight | Manrope Bold + Manrope Regular |
| **Era match** | Art Deco | Art Deco body | Poiret One + Josefin Sans |

### Recommended Pairings

```
PREMIUM/LUXURY:
Display: Playfair Display, Cormorant, Libre Baskerville
Body: Source Serif Pro, Crimson Text, Lora

MODERN/TECH:
Display: Satoshi, General Sans, Switzer
Body: Atkinson Hyperlegible, IBM Plex Sans, DM Sans

EDITORIAL/MAGAZINE:
Display: Fraunces, Newsreader, Literata
Body: Charter, PT Serif, Source Serif

PLAYFUL/CREATIVE:
Display: Righteous, Archivo Black, Rubik
Body: Nunito, Quicksand, Comfortaa

MINIMAL/CLEAN:
Display: Sora, Plus Jakarta Sans, Outfit
Body: Work Sans, Be Vietnam Pro, Figtree

BRUTALIST/RAW:
Display: Space Mono, JetBrains Mono, IBM Plex Mono
Body: Same (monospace throughout)
```

---

## Type Scale

### Modular Scale (1.25 ratio)

```css
/* Based on 16px base, 1.25 ratio (Major Third) */
--font-size-xs: 0.64rem;   /* 10.24px - captions */
--font-size-sm: 0.8rem;    /* 12.8px - small text */
--font-size-base: 1rem;    /* 16px - body */
--font-size-md: 1.25rem;   /* 20px - large body */
--font-size-lg: 1.563rem;  /* 25px - h4 */
--font-size-xl: 1.953rem;  /* 31.25px - h3 */
--font-size-2xl: 2.441rem; /* 39px - h2 */
--font-size-3xl: 3.052rem; /* 48.8px - h1 */
--font-size-4xl: 3.815rem; /* 61px - display */
--font-size-5xl: 4.768rem; /* 76.3px - hero */
```

### Responsive Typography

```css
/* Fluid typography using clamp() */
:root {
  /* Min: 16px at 320px viewport, Max: 18px at 1200px viewport */
  --font-size-body: clamp(1rem, 0.95rem + 0.25vw, 1.125rem);

  /* Min: 32px at 320px, Max: 64px at 1200px */
  --font-size-hero: clamp(2rem, 1rem + 5vw, 4rem);

  /* Min: 24px at 320px, Max: 40px at 1200px */
  --font-size-h1: clamp(1.5rem, 1rem + 2.5vw, 2.5rem);
}

h1 { font-size: var(--font-size-h1); }
.hero-text { font-size: var(--font-size-hero); }
body { font-size: var(--font-size-body); }
```

---

## Color Psychology

### Color Meanings & Use Cases

| Color | Psychology | UI Use Case | Caution |
|-------|------------|-------------|---------|
| **Red** | Urgency, danger, passion, error | Errors, destructive actions, alerts | Can cause anxiety |
| **Orange** | Energy, warmth, attention | Warnings, CTAs, highlights | Can feel cheap |
| **Yellow** | Optimism, caution, attention | Warnings, highlights, badges | Low contrast issues |
| **Green** | Success, growth, nature, go | Success states, confirmations, eco | Overused for "good" |
| **Blue** | Trust, stability, calm, professional | Primary brand, links, info | Can feel cold |
| **Purple** | Luxury, creativity, wisdom | Premium features, creative tools | Can feel dated |
| **Pink** | Playful, feminine, youthful | Consumer apps, highlights | Limits audience |
| **Black** | Sophistication, power, elegance | Premium, fashion, dark themes | Can feel heavy |
| **White** | Clean, pure, spacious | Backgrounds, minimalism | Can feel sterile |
| **Gray** | Neutral, professional, balanced | Text, borders, backgrounds | Can feel boring |

### Color in Context

```
ERROR STATES:
├── Background: Light red (#FEE2E2 / red-100)
├── Border: Medium red (#F87171 / red-400)
├── Text: Dark red (#B91C1C / red-700)
└── Icon: Red (#EF4444 / red-500)

SUCCESS STATES:
├── Background: Light green (#DCFCE7 / green-100)
├── Border: Medium green (#4ADE80 / green-400)
├── Text: Dark green (#15803D / green-700)
└── Icon: Green (#22C55E / green-500)

WARNING STATES:
├── Background: Light yellow (#FEF9C3 / yellow-100)
├── Border: Medium yellow (#FACC15 / yellow-400)
├── Text: Dark amber (#B45309 / amber-700)
└── Icon: Yellow (#EAB308 / yellow-500)

INFO STATES:
├── Background: Light blue (#DBEAFE / blue-100)
├── Border: Medium blue (#60A5FA / blue-400)
├── Text: Dark blue (#1D4ED8 / blue-700)
└── Icon: Blue (#3B82F6 / blue-500)
```

---

## Color Systems

### Building a Palette

```
CORE STRUCTURE:
├── Primary (brand color)
│   ├── 50: Lightest tint (backgrounds)
│   ├── 100-200: Light (hover states, subtle)
│   ├── 300-400: Medium (borders, accents)
│   ├── 500-600: Base (buttons, links)
│   ├── 700-800: Dark (hover on buttons)
│   └── 900: Darkest (text on light)
│
├── Neutral (grays)
│   ├── 50: Off-white background
│   ├── 100-200: Subtle backgrounds
│   ├── 300-400: Borders, dividers
│   ├── 500: Placeholder text
│   ├── 600: Secondary text
│   ├── 700: Body text
│   └── 900: Headings
│
├── Semantic
│   ├── Success (green shades)
│   ├── Warning (yellow/amber shades)
│   ├── Error (red shades)
│   └── Info (blue shades)
│
└── Accent (optional)
    └── Complementary or contrasting color for highlights
```

### Contrast Requirements

| Combination | Minimum Ratio | Check |
|-------------|---------------|-------|
| Body text on background | 4.5:1 | AA |
| Large text (18pt+) on background | 3:1 | AA |
| UI components (buttons, inputs) | 3:1 | AA |
| Focus indicators | 3:1 | AA |
| Decorative elements | None | N/A |

### Dark Mode Considerations

```css
/* Light theme */
:root {
  --color-background: #FFFFFF;
  --color-surface: #F9FAFB;
  --color-text-primary: #111827;
  --color-text-secondary: #6B7280;
  --color-border: #E5E7EB;
}

/* Dark theme - don't just invert! */
:root[data-theme="dark"] {
  --color-background: #0F172A;     /* Not pure black */
  --color-surface: #1E293B;        /* Elevated surfaces lighter */
  --color-text-primary: #F1F5F9;   /* Not pure white */
  --color-text-secondary: #94A3B8;
  --color-border: #334155;

  /* Reduce saturation of colors */
  --color-primary: #60A5FA;        /* Lighter, less saturated */
  --color-error: #F87171;          /* Softer red */
}
```

---

## Distinctive Font Recommendations

### Free Google Fonts (Underused)

```
DISPLAY / HEADINGS:
├── Fraunces - Variable, editorial, expressive
├── Newsreader - Classic editorial serif
├── Literata - Book-inspired, refined
├── Sora - Modern geometric sans
├── Outfit - Contemporary, clean
├── Plus Jakarta Sans - Friendly, modern
├── Manrope - Geometric, distinctive
├── General Sans (on FontShare) - Modern classic

BODY TEXT:
├── Atkinson Hyperlegible - Optimized for readability
├── Figtree - Friendly, readable
├── Be Vietnam Pro - Modern, Vietnamese origin
├── Lexend - Designed for reading ease
├── Source Serif Pro - Professional serif
├── Crimson Pro - Elegant serif
├── DM Sans - Geometric, readable

MONOSPACE:
├── JetBrains Mono - Developer favorite
├── Fira Code - Ligatures
├── Source Code Pro - Adobe's mono
├── IBM Plex Mono - Corporate but distinctive
```

### Premium Fonts (Paid)

```
WORTH INVESTING IN:
├── Söhne (Klim) - Premium sans
├── Neue Haas Grotesk - Original Helvetica
├── GT America - Modern workhorse
├── Graphik - Clean, professional
├── Circular (Lineto) - Spotify's font
├── Untitled Sans - Minimal perfection
└── Tiempos (Klim) - Modern serif
```

### Font Loading Best Practices

```css
/* Preload critical fonts */
<link rel="preload" href="/fonts/display.woff2" as="font" type="font/woff2" crossorigin>

/* Use font-display for performance */
@font-face {
  font-family: 'Display Font';
  src: url('/fonts/display.woff2') format('woff2');
  font-display: swap; /* Show fallback immediately, swap when loaded */
}

/* System font stack fallback */
--font-fallback: -apple-system, BlinkMacSystemFont, "Segoe UI", system-ui, sans-serif;
```
