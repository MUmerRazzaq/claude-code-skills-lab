# Design System Reference

> **Source of Truth**: Design tokens, atomic design, and token naming. Other files reference this document.

## Table of Contents
1. [Design Tokens](#design-tokens)
2. [Atomic Design Hierarchy](#atomic-design-hierarchy)
3. [Token Naming Conventions](#token-naming-conventions)
4. [Component Documentation Template](#component-documentation-template)

---

## Design Tokens

Design tokens are the atomic values that define your design system. They create a single source of truth.

### Token Categories

#### 1. Primitive Tokens (Raw Values)
Base values that form the foundation. Never use directly in components.

| Category | Pattern | Count | Example |
|----------|---------|-------|---------|
| **Colors** | `--primitive-{color}-{shade}` | 6-8 per hue | `--primitive-blue-500: #3b82f6` |
| **Spacing** | `--primitive-space-{n}` | ~12 values | 8-point grid: 4, 8, 12, 16, 24, 32, 48, 64px |
| **Typography** | `--primitive-font-size-{size}` | 9 values | xs (12px) → 5xl (48px) |
| **Radius** | `--primitive-radius-{size}` | 7 values | none, sm, md, lg, xl, 2xl, full |

**Color scale example:**
```css
--primitive-blue-50: #eff6ff;   /* Lightest - backgrounds */
--primitive-blue-500: #3b82f6;  /* Base - default state */
--primitive-blue-600: #2563eb;  /* Primary - buttons */
--primitive-blue-700: #1d4ed8;  /* Hover state */
--primitive-blue-900: #1e3a8a;  /* Darkest - text on light */
```

#### 2. Semantic Tokens (Contextual Meaning)
Map primitives to meaningful contexts. Use these in components.

| Category | Tokens | Maps From |
|----------|--------|-----------|
| **Primary colors** | `--color-primary`, `-hover`, `-active`, `-subtle` | Blue scale |
| **Feedback** | `--color-success`, `--color-warning`, `--color-error` + `-subtle` variants | Green, yellow, red |
| **Text** | `--color-text-primary`, `-secondary`, `-tertiary`, `-disabled`, `-inverse` | Gray scale |
| **Background** | `--color-background-page`, `-subtle`, `-elevated` | White, gray-50 |
| **Border** | `--color-border-default`, `-strong`, `-focus` | Gray scale, primary |
| **Spacing** | `--space-stack-{xs-xl}`, `--space-inline-{xs-lg}` | Primitive spacing |
| **Typography** | `--font-size-body-{sm,base,lg}`, `--font-size-heading-{sm-xl}` | Primitive sizes |
| **Effects** | `--shadow-{sm-xl}`, `--transition-{fast,normal,slow}` | Custom values |

**Mapping pattern:**
```css
/* Semantic references primitive */
--color-primary: var(--primitive-blue-600);
--color-primary-hover: var(--primitive-blue-700);
--space-stack-md: var(--primitive-space-4);

/* Focus ring (used across all interactive elements) */
--focus-ring: 0 0 0 3px color-mix(in srgb, var(--color-primary) 40%, transparent);
```

---

## Atomic Design Hierarchy

### Level 1: Atoms
Smallest building blocks. Cannot be broken down further.

```
ATOMS:
├── Button (base)
├── Input field
├── Label
├── Icon
├── Badge
├── Avatar
├── Checkbox
├── Radio
├── Toggle
├── Link
└── Divider
```

### Level 2: Molecules
Combinations of atoms that form functional units.

```
MOLECULES:
├── Search bar = Input + Button + Icon
├── Form field = Label + Input + Error message
├── Card header = Avatar + Text + Badge
├── Navigation item = Icon + Label + Badge
├── Toggle group = Multiple toggles
├── Input with icon = Icon + Input
└── Button group = Multiple buttons
```

### Level 3: Organisms
Complex components made of molecules and atoms.

```
ORGANISMS:
├── Navigation bar = Logo + Nav items + Search + User menu
├── Hero section = Heading + Description + CTA buttons + Image
├── Product card = Image + Title + Price + Rating + Add button
├── Comment = Avatar + Name + Time + Content + Actions
├── Data table = Headers + Rows + Pagination + Filters
├── Modal = Header + Content + Footer buttons
└── Form = Multiple form fields + Submit button
```

### Level 4: Templates
Page-level structures with placeholder content.

```
TEMPLATES:
├── Dashboard layout = Sidebar + Header + Main content area
├── Marketing page = Hero + Features + Testimonials + CTA
├── Settings page = Navigation + Form sections
├── List page = Filters + Cards/Table + Pagination
└── Detail page = Header + Content + Related items
```

### Level 5: Pages
Templates with real content.

---

## Token Naming Conventions

### Structure
```
--[category]-[property]-[variant]-[state]

Examples:
--color-background-primary
--color-text-secondary
--space-padding-md
--font-size-heading-lg
--shadow-elevation-high
```

### Naming Rules

| Convention | Good | Bad |
|------------|------|-----|
| Use semantic names | `--color-error` | `--color-red` |
| Be descriptive | `--space-stack-md` | `--space-3` |
| Use consistent prefixes | `--color-*`, `--space-*` | `--c-*`, `--s-*` |
| Indicate purpose | `--color-text-primary` | `--color-dark` |
| Use kebab-case | `--font-size-lg` | `--fontSizeLg` |

### Component Token Pattern
```css
/* Component-specific tokens reference semantic tokens */
.button {
  --button-padding-x: var(--space-inline-md);
  --button-padding-y: var(--space-stack-sm);
  --button-font-size: var(--font-size-body);
  --button-border-radius: var(--primitive-radius-lg);
  --button-min-height: 44px;

  padding: var(--button-padding-y) var(--button-padding-x);
  font-size: var(--button-font-size);
  border-radius: var(--button-border-radius);
  min-height: var(--button-min-height);
}
```

---

## Component Documentation Template

For each component in your system, document:

```markdown
# [Component Name]

## Purpose
[What problem does this component solve?]

## Anatomy
[Diagram or description of component parts]

## Variants
| Variant | Use Case |
|---------|----------|
| Primary | Main actions |
| Secondary | Supporting actions |
| Tertiary | Low-emphasis actions |

## States
| State | Description | Visual |
|-------|-------------|--------|
| Default | Normal state | [screenshot] |
| Hover | Mouse over | [screenshot] |
| Focus | Keyboard focus | [screenshot] |
| Active | Being clicked | [screenshot] |
| Disabled | Not available | [screenshot] |
| Loading | Processing | [screenshot] |

## Sizes
| Size | Height | Use Case |
|------|--------|----------|
| Small | 32px | Compact UI |
| Medium | 40px | Default |
| Large | 48px | Touch/prominent |

## Props/API
| Prop | Type | Default | Description |
|------|------|---------|-------------|
| variant | string | 'primary' | Visual style |
| size | string | 'medium' | Component size |
| disabled | boolean | false | Disable interaction |
| loading | boolean | false | Show loading state |

## Accessibility
- [ARIA attributes needed]
- [Keyboard interactions]
- [Screen reader considerations]

## Do's and Don'ts
| Do | Don't |
|----|-------|
| Use primary for main CTA | Use multiple primaries |
| Keep labels concise | Use vague labels |

## Examples
[Code examples for common use cases]
```
