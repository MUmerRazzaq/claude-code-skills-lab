# Component States Reference

> **Source of Truth**: Button states, input states, and interactive element patterns. Other files reference this document.

## Table of Contents
1. [State Overview](#state-overview)
2. [Button States](#button-states)
3. [Input States](#input-states)
4. [Checkbox/Radio States](#checkboxradio-states)
5. [Link States](#link-states)
6. [Card States](#card-states)
7. [State Transition Timing](#state-transition-timing)

---

## State Overview

Every interactive component must implement appropriate states:

| State | Trigger | Required For | Visual Change |
|-------|---------|--------------|---------------|
| **Default** | None (initial) | All | Base appearance |
| **Hover** | Mouse enters | Desktop elements | Subtle feedback |
| **Focus** | Keyboard/Tab | All interactive | Focus ring (WCAG 2.2) |
| **Focus-visible** | Keyboard only | All interactive | Focus ring without mouse |
| **Active/Pressed** | Mouse down/touch | Buttons, links | Pressed feedback |
| **Disabled** | Component prop | Conditionally | Muted, non-interactive |
| **Loading** | Async action | Buttons with async | Spinner, disabled |
| **Error** | Validation fail | Form inputs | Red border/message |
| **Success** | Validation pass | Form inputs | Green indicator |
| **Selected** | User selection | Multi-select items | Checked/highlighted |
| **Empty** | No data | Lists, tables | Empty state message |

### WCAG 2.2 Focus Requirements

**Focus Not Obscured (2.4.11)**: When any element receives focus, it must not be entirely hidden by sticky headers, modals, or other overlays.

```css
/* Ensure focused elements aren't hidden by sticky headers */
html {
  scroll-padding-top: 80px; /* Height of sticky header */
}

*:focus {
  scroll-margin-top: 80px;
}
```

**Target Size (2.5.8)**: Interactive elements need minimum 24×24px (WCAG 2.2 AA). This skill recommends 44×44px (exceeds AA, matches platform guidelines).

---

## Button States

### Primary Button

```css
/* Base/Default */
.btn-primary {
  background-color: var(--color-primary);
  color: var(--color-text-inverse);
  border: none;
  padding: 12px 24px;
  border-radius: 8px;
  font-weight: 600;
  cursor: pointer;
  transition: all var(--transition-fast);
  min-height: 44px;
  min-width: 44px;
}

/* Hover - Desktop only */
.btn-primary:hover:not(:disabled) {
  background-color: var(--color-primary-hover);
  transform: translateY(-1px);
  box-shadow: var(--shadow-md);
}

/* Focus - Keyboard navigation (CRITICAL for accessibility) */
.btn-primary:focus-visible {
  outline: none;
  box-shadow: var(--focus-ring);
}

/* Active/Pressed */
.btn-primary:active:not(:disabled) {
  transform: scale(0.98);
  box-shadow: none;
}

/* Disabled */
.btn-primary:disabled {
  opacity: 0.5;
  cursor: not-allowed;
  pointer-events: none;
}

/* Loading */
.btn-primary.is-loading {
  position: relative;
  color: transparent;
  pointer-events: none;
}

.btn-primary.is-loading::after {
  content: '';
  position: absolute;
  width: 20px;
  height: 20px;
  top: 50%;
  left: 50%;
  margin: -10px 0 0 -10px;
  border: 2px solid transparent;
  border-top-color: currentColor;
  border-radius: 50%;
  animation: spin 0.8s linear infinite;
}

@keyframes spin {
  to { transform: rotate(360deg); }
}
```

### Secondary Button

Same states as Primary, with these differences:

| Property | Primary | Secondary |
|----------|---------|-----------|
| Background | `var(--color-primary)` | `transparent` |
| Color | `var(--color-text-inverse)` | `var(--color-primary)` |
| Border | `none` | `2px solid var(--color-primary)` |
| Hover | Darken background | Light background fill |

### Ghost/Tertiary Button

Same states as Primary, with these differences:

| Property | Primary | Ghost |
|----------|---------|-------|
| Background | `var(--color-primary)` | `transparent` |
| Color | `var(--color-text-inverse)` | `var(--color-text-secondary)` |
| Border | `none` | `none` |
| Hover | Darken background | Subtle background + text darken |

### Icon Button

- Fixed size: `44px × 44px` (touch target)
- Centered content: `display: inline-flex; align-items: center; justify-content: center`
- Same hover/focus/active states as Ghost button
- **MUST have `aria-label` for accessibility**

---

## Input States

### Text Input

```css
/* Base/Default */
.input {
  width: 100%;
  padding: 12px 16px;
  font-size: 16px; /* Minimum to prevent iOS zoom */
  line-height: 1.5;
  border: 2px solid var(--color-border-default);
  border-radius: 8px;
  background-color: var(--color-background-page);
  transition: all var(--transition-fast);
}

/* Placeholder */
.input::placeholder {
  color: var(--color-text-tertiary);
}

/* Hover */
.input:hover:not(:disabled):not(:focus) {
  border-color: var(--color-border-strong);
}

/* Focus */
.input:focus {
  outline: none;
  border-color: var(--color-border-focus);
  box-shadow: var(--focus-ring);
}

/* Filled (has value) */
.input:not(:placeholder-shown) {
  border-color: var(--color-border-strong);
}

/* Disabled */
.input:disabled {
  background-color: var(--color-background-subtle);
  color: var(--color-text-disabled);
  cursor: not-allowed;
}

/* Error */
.input.is-error,
.input[aria-invalid="true"] {
  border-color: var(--color-error);
}

.input.is-error:focus {
  box-shadow: 0 0 0 3px color-mix(in srgb, var(--color-error) 40%, transparent);
}

/* Success */
.input.is-success {
  border-color: var(--color-success);
}

/* Read-only */
.input:read-only {
  background-color: var(--color-background-subtle);
}
```

### Form Field with Label and Error

```html
<div class="form-field">
  <label class="form-label" for="email">
    Email address
    <span class="required" aria-hidden="true">*</span>
  </label>
  <input
    type="email"
    id="email"
    class="input is-error"
    aria-invalid="true"
    aria-describedby="email-error"
  >
  <p class="form-error" id="email-error" role="alert">
    Please enter a valid email address
  </p>
</div>
```

```css
.form-field {
  display: flex;
  flex-direction: column;
  gap: var(--space-stack-xs);
}

.form-label {
  font-size: var(--font-size-body-sm);
  font-weight: var(--font-weight-medium);
  color: var(--color-text-primary);
}

.form-label .required {
  color: var(--color-error);
  margin-left: 2px;
}

.form-error {
  font-size: var(--font-size-body-sm);
  color: var(--color-error);
  margin: 0;
  display: flex;
  align-items: center;
  gap: var(--space-inline-xs);
}

.form-hint {
  font-size: var(--font-size-body-sm);
  color: var(--color-text-secondary);
  margin: 0;
}
```

---

## Checkbox/Radio States

**Structure:** Hidden native input + custom visual control

| State | Visual Change |
|-------|---------------|
| Default | Border only |
| Hover | Border color → primary |
| Focus | Focus ring on control |
| Checked | Primary background + checkmark |
| Disabled | 50% opacity |
| Indeterminate | Primary background + horizontal dash |

**Key implementation points:**
- Hide native input: `position: absolute; opacity: 0`
- Custom control: `20px × 20px` with border
- Use `:focus-visible + .control` for focus state
- Use `::after` pseudo-element for checkmark

---

## Link States

```css
.link {
  color: var(--color-primary);
  text-decoration: underline;
  text-underline-offset: 2px;
  cursor: pointer;
  transition: all var(--transition-fast);
}

/* Hover */
.link:hover {
  color: var(--color-primary-hover);
  text-decoration-thickness: 2px;
}

/* Focus */
.link:focus-visible {
  outline: none;
  box-shadow: var(--focus-ring);
  border-radius: 2px;
}

/* Active */
.link:active {
  color: var(--color-primary-active);
}

/* Visited (use sparingly) */
.link:visited {
  color: var(--color-secondary);
}
```

---

## Card States

```css
/* Base Card */
.card {
  background: var(--color-background-elevated);
  border: 1px solid var(--color-border-default);
  border-radius: 12px;
  padding: var(--space-stack-lg);
  transition: all var(--transition-normal);
}

/* Interactive Card */
.card.is-interactive {
  cursor: pointer;
}

.card.is-interactive:hover {
  border-color: var(--color-border-strong);
  box-shadow: var(--shadow-md);
  transform: translateY(-2px);
}

.card.is-interactive:focus-visible {
  outline: none;
  box-shadow: var(--focus-ring);
}

.card.is-interactive:active {
  transform: translateY(0);
  box-shadow: var(--shadow-sm);
}

/* Selected Card */
.card.is-selected {
  border-color: var(--color-primary);
  background-color: var(--color-primary-subtle);
}

/* Disabled Card */
.card.is-disabled {
  opacity: 0.6;
  pointer-events: none;
}
```

---

## State Transition Timing

### Recommended Durations

| State Transition | Duration | Easing |
|------------------|----------|--------|
| Hover in | 150ms | ease-out |
| Hover out | 150ms | ease-in |
| Focus ring appear | 0ms (instant) | none |
| Active/pressed | 100ms | ease-out |
| Disabled transition | 150ms | ease |
| Loading spinner | Continuous | linear |
| Color change | 150ms | ease |
| Transform (scale, translate) | 150ms | ease-out |
| Shadow change | 200ms | ease |
| Opacity change | 200ms | ease |

### Mobile Considerations

```css
/* Remove hover states on touch devices */
@media (hover: none) {
  .btn-primary:hover {
    /* Reset to default state */
    background-color: var(--color-primary);
    transform: none;
    box-shadow: none;
  }
}

/* Ensure active state is visible on mobile */
@media (hover: none) {
  .btn-primary:active {
    background-color: var(--color-primary-hover);
  }
}
```

---

## State Combinations Matrix

| Component | Default | Hover | Focus | Active | Disabled | Loading | Error | Success |
|-----------|---------|-------|-------|--------|----------|---------|-------|---------|
| Button Primary | Yes | Yes | Yes | Yes | Yes | Yes | - | - |
| Button Secondary | Yes | Yes | Yes | Yes | Yes | Yes | - | - |
| Text Input | Yes | Yes | Yes | - | Yes | - | Yes | Yes |
| Checkbox | Yes | Yes | Yes | - | Yes | - | Yes | - |
| Radio | Yes | Yes | Yes | - | Yes | - | Yes | - |
| Link | Yes | Yes | Yes | Yes | - | - | - | - |
| Card | Yes | If interactive | If interactive | If interactive | Optional | - | - | - |
