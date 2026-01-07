# Mobile & Responsive Design Reference

> **Source of Truth**: Breakpoints, touch targets, and responsive patterns. Other files reference this document for mobile/responsive requirements.

## Table of Contents
1. [Mobile-First Principles](#mobile-first-principles)
2. [Breakpoints](#breakpoints)
3. [Touch Targets](#touch-targets)
4. [Responsive Patterns](#responsive-patterns)
5. [Mobile-Specific Considerations](#mobile-specific-considerations)
6. [Performance Optimization](#performance-optimization)

---

## Mobile-First Principles

### Why Mobile-First?

```
MOBILE-FIRST BENEFITS:
├── Forces content prioritization
├── Progressive enhancement approach
├── Better performance (load less by default)
├── Covers majority of users (60%+ mobile)
└── Easier to add than to remove
```

### The Approach

```css
/* Mobile-first: Start with mobile styles */
.container {
  padding: 16px;
  display: flex;
  flex-direction: column;
}

/* Then add complexity for larger screens */
@media (min-width: 768px) {
  .container {
    padding: 24px;
    flex-direction: row;
  }
}

@media (min-width: 1024px) {
  .container {
    padding: 32px;
    max-width: 1200px;
    margin: 0 auto;
  }
}
```

### Content Priority

```
MOBILE CONTENT HIERARCHY:
1. Primary action (what users came to do)
2. Essential content (key information)
3. Navigation (to other sections)
4. Secondary content (nice to have)
5. Tertiary content (hide or defer)

EXAMPLE - E-commerce Product Page:
Mobile shows:
├── Product image (swipeable)
├── Title & price
├── Add to cart button
├── Key specs
└── Reviews summary

Desktop adds:
├── Multiple images visible
├── Full specifications table
├── Related products
└── Extended reviews
```

---

## Breakpoints

### Standard Breakpoints

```css
/* Mobile-first breakpoint system */
:root {
  --breakpoint-sm: 640px;   /* Large phones, small tablets */
  --breakpoint-md: 768px;   /* Tablets */
  --breakpoint-lg: 1024px;  /* Laptops, landscape tablets */
  --breakpoint-xl: 1280px;  /* Desktops */
  --breakpoint-2xl: 1536px; /* Large desktops */
}

/* Usage */
/* Mobile: 0 - 639px (default styles) */
@media (min-width: 640px) { /* sm and up */ }
@media (min-width: 768px) { /* md and up */ }
@media (min-width: 1024px) { /* lg and up */ }
@media (min-width: 1280px) { /* xl and up */ }
@media (min-width: 1536px) { /* 2xl and up */ }
```

### Breakpoint Usage Guide

| Breakpoint | Width | Target | Typical Layout |
|------------|-------|--------|----------------|
| Default | 0-639px | Phones | 1 column |
| sm | 640px+ | Large phones | 1-2 columns |
| md | 768px+ | Tablets | 2-3 columns |
| lg | 1024px+ | Laptops | Multi-column |
| xl | 1280px+ | Desktops | Full layout |
| 2xl | 1536px+ | Large screens | Max-width container |

### Device-Specific Queries

```css
/* Portrait phones */
@media (max-width: 639px) and (orientation: portrait) { }

/* Landscape phones */
@media (max-width: 896px) and (orientation: landscape) { }

/* Tablets */
@media (min-width: 768px) and (max-width: 1023px) { }

/* High-DPI screens (retina) */
@media (-webkit-min-device-pixel-ratio: 2), (min-resolution: 192dpi) { }

/* Hover-capable devices only */
@media (hover: hover) { }

/* Touch devices */
@media (hover: none) and (pointer: coarse) { }

/* Reduced motion preference */
@media (prefers-reduced-motion: reduce) { }

/* Dark mode preference */
@media (prefers-color-scheme: dark) { }
```

---

## Touch Targets

### Minimum Sizes

| Standard | Minimum | Notes |
|----------|---------|-------|
| **WCAG 2.2 AA** | 24×24px | New minimum for compliance |
| **WCAG 2.2 AAA** | 44×44px | Enhanced target size |
| iOS HIG | 44×44pt | Apple recommendation |
| Android Material | 48×48dp | Google recommendation |
| **This skill** | 44×44px | Exceeds AA, matches platform guidelines |

**Note**: WCAG 2.2 introduced Target Size (Minimum) 2.5.8 at AA level requiring 24×24px. This skill recommends 44×44px which exceeds WCAG AA and matches platform guidelines.

### Implementation

```css
/* Ensure all interactive elements meet minimum */
button,
a,
input[type="checkbox"],
input[type="radio"],
[role="button"],
.clickable {
  min-height: 44px;
  min-width: 44px;
}

/* For smaller visual elements, extend touch area */
.icon-button {
  /* Visual size */
  width: 24px;
  height: 24px;

  /* Touch target padding */
  padding: 10px;
  margin: -10px;
  box-sizing: content-box;
}

/* Or use pseudo-element for larger hit area */
.small-link {
  position: relative;
}

.small-link::after {
  content: '';
  position: absolute;
  top: -10px;
  right: -10px;
  bottom: -10px;
  left: -10px;
}
```

### Touch Target Spacing

```css
/* Minimum 8px between touch targets */
.button-group {
  gap: 8px;
}

/* List items */
.list-item {
  padding: 12px 16px;
  min-height: 48px;
  /* Creates natural spacing */
}

/* Navigation items */
.nav-item {
  padding: 12px 16px;
  /* Adequate touch area */
}
```

### Thumb Zone

```
THUMB REACHABILITY ON PHONE:
┌─────────────────────┐
│    Hard to reach    │  ← Put less-used actions here
│─────────────────────│
│   OK to reach       │  ← Secondary actions
│─────────────────────│
│   Easy to reach     │  ← Primary actions, nav
│─────────────────────│
│  [Primary actions]  │  ← FAB, bottom nav
└─────────────────────┘
        👍

DESIGN IMPLICATIONS:
├── Primary actions at bottom
├── Navigation at bottom (mobile)
├── Important content in center
└── Dismiss/close in easy reach
```

---

## Responsive Patterns

### Navigation

```css
/* Mobile: Hamburger menu */
@media (max-width: 767px) {
  .nav-desktop { display: none; }
  .nav-toggle { display: flex; }
  .nav-mobile {
    position: fixed;
    top: 0;
    left: 0;
    right: 0;
    bottom: 0;
    background: var(--color-background);
    transform: translateX(-100%);
    transition: transform 0.3s ease;
  }
  .nav-mobile.is-open {
    transform: translateX(0);
  }
}

/* Desktop: Horizontal nav */
@media (min-width: 768px) {
  .nav-toggle { display: none; }
  .nav-mobile { display: none; }
  .nav-desktop {
    display: flex;
    gap: 32px;
  }
}
```

### Cards Grid

```css
.card-grid {
  display: grid;
  gap: 16px;

  /* Mobile: 1 column */
  grid-template-columns: 1fr;
}

@media (min-width: 640px) {
  .card-grid {
    /* 2 columns */
    grid-template-columns: repeat(2, 1fr);
  }
}

@media (min-width: 1024px) {
  .card-grid {
    /* 3-4 columns */
    grid-template-columns: repeat(auto-fit, minmax(280px, 1fr));
    gap: 24px;
  }
}
```

### Tables

```css
/* Option 1: Horizontal scroll */
.table-wrapper {
  overflow-x: auto;
  -webkit-overflow-scrolling: touch;
}

/* Option 2: Stack on mobile */
@media (max-width: 767px) {
  .responsive-table thead { display: none; }

  .responsive-table tr {
    display: block;
    margin-bottom: 16px;
    border: 1px solid var(--color-border);
    border-radius: 8px;
  }

  .responsive-table td {
    display: flex;
    justify-content: space-between;
    padding: 12px 16px;
    border-bottom: 1px solid var(--color-border);
  }

  .responsive-table td::before {
    content: attr(data-label);
    font-weight: 600;
  }
}
```

### Hero Section

```css
.hero {
  padding: 48px 16px;
  text-align: center;
}

.hero-title {
  font-size: clamp(2rem, 5vw, 4rem);
  line-height: 1.1;
}

.hero-description {
  font-size: clamp(1rem, 2vw, 1.25rem);
  max-width: 600px;
  margin: 0 auto;
}

@media (min-width: 768px) {
  .hero {
    padding: 80px 24px;
    display: grid;
    grid-template-columns: 1fr 1fr;
    text-align: left;
    align-items: center;
  }
}
```

---

## Mobile-Specific Considerations

### No Hover States

```css
/* Hover only on devices that support it */
@media (hover: hover) {
  .btn:hover {
    background-color: var(--color-primary-hover);
    transform: translateY(-1px);
  }
}

/* Active state for touch feedback */
.btn:active {
  transform: scale(0.98);
  background-color: var(--color-primary-active);
}
```

### Input Handling

```css
/* Prevent iOS zoom on input focus */
input, select, textarea {
  font-size: 16px; /* Minimum to prevent zoom */
}

/* Better touch input styling */
input, textarea {
  /* Remove default iOS styling */
  -webkit-appearance: none;
  appearance: none;
  border-radius: 0; /* iOS adds rounded corners */
}

/* Larger checkboxes/radios for touch */
input[type="checkbox"],
input[type="radio"] {
  width: 24px;
  height: 24px;
}
```

### Gestures

```
COMMON MOBILE GESTURES:
├── Tap: Primary action
├── Long press: Context menu
├── Swipe horizontal: Navigate, dismiss, reveal actions
├── Swipe down: Refresh, dismiss modal
├── Pinch: Zoom images/maps
└── Double tap: Zoom in

IMPLEMENTATION CONSIDERATIONS:
├── Provide visual affordances for swipeable content
├── Don't rely solely on gestures (provide alternatives)
├── Show hints for non-obvious gestures
└── Support both gesture AND button for accessibility

WCAG 2.2 DRAGGING REQUIREMENT (2.5.7):
├── Any drag action MUST have a single-pointer alternative
├── Add move up/down buttons for sortable lists
├── Provide tap-to-select then tap-to-place option
└── Include keyboard shortcuts for reordering
```

**Dragging Alternatives Example (WCAG 2.2):**
```html
<!-- GOOD: Drag + button alternatives -->
<li draggable="true" class="sortable-item">
  <span class="content">Item text</span>
  <div class="actions">
    <button aria-label="Move up">↑</button>
    <button aria-label="Move down">↓</button>
  </div>
</li>
```

### Bottom Navigation

```css
.bottom-nav {
  position: fixed;
  bottom: 0;
  left: 0;
  right: 0;
  display: flex;
  justify-content: space-around;
  background: var(--color-background);
  border-top: 1px solid var(--color-border);
  padding: 8px 0;
  padding-bottom: env(safe-area-inset-bottom); /* iPhone X+ notch */
}

.bottom-nav-item {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 4px;
  padding: 8px 12px;
  min-width: 64px;
  min-height: 48px;
}
```

### Safe Areas (Notch/Dynamic Island)

```css
/* Account for iPhone notch and Android cutouts */
.app-container {
  padding-top: env(safe-area-inset-top);
  padding-bottom: env(safe-area-inset-bottom);
  padding-left: env(safe-area-inset-left);
  padding-right: env(safe-area-inset-right);
}

/* Or use viewport units */
.hero {
  min-height: 100svh; /* Small viewport height (excludes browser UI) */
}
```

---

## Performance Optimization

### Image Optimization

```html
<!-- Responsive images -->
<img
  src="image-800.jpg"
  srcset="
    image-400.jpg 400w,
    image-800.jpg 800w,
    image-1200.jpg 1200w
  "
  sizes="(max-width: 600px) 100vw, 50vw"
  alt="Description"
  loading="lazy"
>

<!-- Art direction with picture -->
<picture>
  <source media="(max-width: 639px)" srcset="mobile.jpg">
  <source media="(max-width: 1023px)" srcset="tablet.jpg">
  <img src="desktop.jpg" alt="Description">
</picture>
```

### CSS Optimization

```css
/* Use will-change sparingly */
.animated-element {
  will-change: transform; /* Only when animating */
}

/* Prefer transform over position */
.slide-in {
  transform: translateX(-100%); /* GPU accelerated */
  /* Not: left: -100%; */
}

/* Reduce paint areas */
.fixed-header {
  position: fixed;
  backface-visibility: hidden; /* Isolate layer */
}
```

### Loading Strategy

```html
<!-- Critical CSS inline -->
<style>
  /* Inline critical above-fold styles */
</style>

<!-- Defer non-critical CSS -->
<link rel="preload" href="styles.css" as="style" onload="this.onload=null;this.rel='stylesheet'">

<!-- Lazy load images -->
<img loading="lazy" src="below-fold-image.jpg" alt="">

<!-- Preload critical resources -->
<link rel="preload" href="hero-image.jpg" as="image">
<link rel="preload" href="main-font.woff2" as="font" type="font/woff2" crossorigin>
```

### Skeleton Loading

```html
<!-- While content loads -->
<div class="card skeleton">
  <div class="skeleton-image"></div>
  <div class="skeleton-text"></div>
  <div class="skeleton-text short"></div>
</div>
```

```css
.skeleton {
  animation: pulse 1.5s infinite;
}

.skeleton-image {
  height: 200px;
  background: var(--color-background-subtle);
  border-radius: 8px;
}

.skeleton-text {
  height: 16px;
  background: var(--color-background-subtle);
  border-radius: 4px;
  margin-top: 12px;
}

.skeleton-text.short {
  width: 60%;
}

@keyframes pulse {
  0%, 100% { opacity: 1; }
  50% { opacity: 0.5; }
}
```

---

## Testing Checklist

```
MOBILE TESTING:
[ ] Test on real devices (not just emulator)
[ ] Check touch targets (44px minimum)
[ ] Verify no horizontal scroll
[ ] Test with virtual keyboard visible
[ ] Check safe area handling (notch)
[ ] Test both orientations
[ ] Verify loading performance (3G throttle)
[ ] Test with accessibility settings enabled
[ ] Check contrast in outdoor lighting
[ ] Verify offline/slow network behavior

RESPONSIVE TESTING:
[ ] Test all breakpoints
[ ] Check content reflow
[ ] Verify navigation at each size
[ ] Test images at different sizes
[ ] Check typography scaling
[ ] Verify form usability at each size
[ ] Test tables/data display
[ ] Check modal/overlay behavior
```
