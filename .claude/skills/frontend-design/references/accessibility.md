# Accessibility Reference (WCAG 2.2)

> **Source of Truth**: WCAG 2.2 criteria, focus management, and accessibility patterns. Other files reference this document.

## Table of Contents
1. [Quick Checklist](#quick-checklist)
2. [WCAG 2.2 New Criteria](#wcag-22-new-criteria)
3. [Color & Contrast](#color--contrast)
4. [Keyboard Navigation](#keyboard-navigation)
5. [Focus Management](#focus-management)
6. [Screen Readers](#screen-readers)
7. [Forms & Inputs](#forms--inputs)
8. [Images & Media](#images--media)
9. [ARIA Patterns](#aria-patterns)
10. [Security Considerations](#security-considerations)

---

## Quick Checklist

### WCAG 2.2 Level AA Requirements

| Category | Requirement | Test |
|----------|-------------|------|
| **Contrast** | 4.5:1 normal text, 3:1 large text | Use contrast checker |
| **Focus Visible** | Focus indicator visible on all elements | Tab through page |
| **Focus Not Obscured** | Focus not completely hidden by other content | Check overlays, sticky headers |
| **Keyboard** | All functionality available via keyboard | Unplug mouse |
| **Labels** | All form inputs have associated labels | Inspect HTML |
| **Alt text** | All informative images have alt text | Check img tags |
| **Headings** | Logical heading hierarchy (h1 → h2 → h3) | Check structure |
| **Target Size** | 24×24px minimum (AA), 44×44px recommended | Measure elements |
| **Dragging** | Single-pointer alternative to drag actions | Test without drag |
| **Consistent Help** | Help in same relative location across pages | Navigate site |
| **Redundant Entry** | Don't re-ask same information | Check form flow |
| **Accessible Auth** | No cognitive function tests for login | Review auth flow |
| **Motion** | Respect prefers-reduced-motion | Check media query |
| **Zoom** | Page works at 200% zoom | Zoom browser |

---

## WCAG 2.2 New Criteria

WCAG 2.2 added 9 new success criteria. Here are the key ones for UI development:

### Focus Not Obscured (2.4.11 - Level AA)

When an element receives keyboard focus, it must not be entirely hidden by other content.

```css
/* Ensure sticky headers don't cover focused content */
html {
  scroll-padding-top: 80px; /* Height of sticky header */
}

[tabindex]:focus,
a:focus,
button:focus,
input:focus {
  scroll-margin-top: 80px;
}

/* Ensure modals don't cover focused elements outside */
.modal-open {
  /* Disable interaction with background content */
  overflow: hidden;
}
```

### Dragging Movements (2.5.7 - Level AA)

For any action that uses dragging, provide a single-pointer alternative.

```html
<!-- BAD: Drag only -->
<div draggable="true">Drag to reorder</div>

<!-- GOOD: Drag + button alternatives -->
<div class="list-item" draggable="true">
  <span>Item content</span>
  <button aria-label="Move up" onclick="moveUp(this)">↑</button>
  <button aria-label="Move down" onclick="moveDown(this)">↓</button>
</div>

<!-- GOOD: Slider with input alternative -->
<input type="range" id="volume" min="0" max="100">
<input type="number" id="volume-input" min="0" max="100" aria-label="Volume">
```

### Target Size Minimum (2.5.8 - Level AA)

Interactive elements must be at least 24×24 CSS pixels.

```css
/* WCAG 2.2 AA Minimum: 24px */
.interactive-element {
  min-width: 24px;
  min-height: 24px;
}

/* Recommended (exceeds AA, meets AAA): 44px */
.touch-target {
  min-width: 44px;
  min-height: 44px;
}

/* Exception: Inline links in text don't need to meet target size */
p a {
  /* Target size requirement doesn't apply */
}

/* For small visual elements, extend touch area */
.icon-button {
  width: 24px;
  height: 24px;
  padding: 10px; /* Extends touch area to 44px */
  margin: -10px;
}
```

### Consistent Help (3.2.6 - Level A)

Help mechanisms must appear in the same relative location across pages.

```html
<!-- GOOD: Help always in header, far right -->
<header>
  <nav><!-- Primary navigation --></nav>
  <div class="header-actions">
    <a href="/help">Help</a>  <!-- Same position on every page -->
  </div>
</header>

<!-- Help mechanisms include: -->
<!-- - Contact information (email, phone) -->
<!-- - Live chat widget -->
<!-- - FAQ/Help page links -->
<!-- - Human contact options -->
```

### Redundant Entry (3.3.7 - Level A)

Don't require users to re-enter information they've already provided.

```html
<!-- BAD: Asking for same info twice -->
<input name="email" placeholder="Email">
<input name="confirm-email" placeholder="Confirm email">

<!-- GOOD: Auto-populate from earlier entry -->
<p>Billing email: user@example.com</p>
<label>
  <input type="checkbox" checked> Use same email for shipping
</label>

<!-- GOOD: Show previously entered data -->
<input name="shipping-email" value="user@example.com" readonly>
<button type="button">Edit</button>

<!-- Exception: Re-entry for security (password confirmation) is allowed -->
```

### Accessible Authentication (3.3.8 - Level AA)

Authentication must not require cognitive function tests.

```html
<!-- BAD: Cognitive tests -->
<label>What is 7 + 3?</label>
<input type="text" name="captcha">

<label>Type these characters: XK7M2P</label>
<input type="text" name="captcha">

<!-- GOOD: No cognitive requirement -->
<button type="button">Sign in with passkey</button>
<button type="button">Send magic link to email</button>
<button type="button">Use authenticator app</button>

<!-- GOOD: Copy-paste allowed (not transcription) -->
<p>Enter the code sent to your email:</p>
<input type="text" name="code" autocomplete="one-time-code">

<!-- GOOD: If CAPTCHA needed, provide alternatives -->
<div class="captcha">
  <img src="captcha.png" alt="CAPTCHA image">
  <button type="button">Listen to audio</button>
  <button type="button">Get new image</button>
</div>
```

### Removed: 4.1.1 Parsing (Obsolete)

This criterion was removed in WCAG 2.2 because modern browsers handle HTML parsing robustly. No longer required for conformance.

---

## Color & Contrast

### Contrast Ratios

| Text Type | Minimum Ratio | Example |
|-----------|---------------|---------|
| Normal text (< 18pt) | 4.5:1 | Body copy |
| Large text (>= 18pt or 14pt bold) | 3:1 | Headings |
| UI components & graphics | 3:1 | Buttons, icons |
| Disabled elements | No requirement | Grayed out |

### Testing Contrast

**Tools (don't calculate programmatically):**
- Browser DevTools → Inspect element → Styles panel shows contrast
- WebAIM Contrast Checker: https://webaim.org/resources/contrastchecker/
- Chrome DevTools Accessibility tab

### Color Independence

Never use color alone to convey information:

```html
<!-- BAD: Color only -->
<span class="status-red">Error</span>
<span class="status-green">Success</span>

<!-- GOOD: Color + icon + text -->
<span class="status status-error">
  <svg aria-hidden="true"><!-- X icon --></svg>
  Error: Invalid email
</span>
<span class="status status-success">
  <svg aria-hidden="true"><!-- Check icon --></svg>
  Success: Saved
</span>
```

---

## Keyboard Navigation

### Required Keyboard Support

| Key | Action |
|-----|--------|
| Tab | Move to next focusable element |
| Shift + Tab | Move to previous focusable element |
| Enter | Activate buttons, links |
| Space | Activate buttons, toggle checkboxes |
| Arrow keys | Navigate within components (menus, tabs) |
| Escape | Close modals, dropdowns, cancel |
| Home/End | Jump to first/last item in lists |

### Focus Order

Focus must follow logical reading order:

```html
<!-- GOOD: Natural DOM order -->
<header>
  <nav><!-- Tab stops here first --></nav>
</header>
<main><!-- Then here --></main>
<footer><!-- Then here --></footer>

<!-- BAD: Visual order differs from DOM -->
<div style="display: flex; flex-direction: row-reverse;">
  <!-- DOM order: A, B, C -->
  <!-- Visual order: C, B, A -->
  <!-- Focus order: A, B, C (confusing!) -->
</div>
```

### Skip Links

```html
<body>
  <a href="#main-content" class="skip-link">
    Skip to main content
  </a>
  <header><!-- navigation --></header>
  <main id="main-content" tabindex="-1">
    <!-- main content -->
  </main>
</body>
```

```css
.skip-link {
  position: absolute;
  top: -40px;
  left: 0;
  background: var(--color-primary);
  color: white;
  padding: 8px 16px;
  z-index: 100;
}

.skip-link:focus {
  top: 0;
}
```

---

## Focus Management

### Focus Visible

```css
/* Use :focus-visible for keyboard-only focus */
button:focus-visible,
a:focus-visible,
input:focus-visible,
select:focus-visible,
textarea:focus-visible {
  outline: none;
  box-shadow: 0 0 0 3px var(--color-focus);
}

/* Don't remove outline without replacement */
/* BAD */
*:focus { outline: none; }

/* GOOD */
*:focus-visible {
  outline: none;
  box-shadow: var(--focus-ring);
}
```

### Focus Trap (Modals)

**Recommended approach:** Use native `<dialog>` element or established library (Radix UI, Headless UI, React Aria).

**If implementing custom:**
- Trap Tab key within modal (cycle first ↔ last focusable)
- Move focus into modal on open
- Return focus to trigger element on close
- Support Escape key to close
- Use `inert` attribute on background content

### Managing Focus on Route Change (SPA)

After navigation in SPAs:
- Focus the `<main>` element (with `tabindex="-1"`)
- Announce page change to screen readers via live region
- Update document title

---

## Screen Readers

### Semantic HTML

```html
<!-- Use semantic elements -->
<header>  <!-- Not <div class="header"> -->
<nav>     <!-- Not <div class="nav"> -->
<main>    <!-- Not <div class="main"> -->
<article> <!-- For self-contained content -->
<section> <!-- For thematic grouping -->
<aside>   <!-- For tangentially related -->
<footer>  <!-- Not <div class="footer"> -->

<!-- Use correct heading hierarchy -->
<h1>Page Title</h1>
  <h2>Section</h2>
    <h3>Subsection</h3>
  <h2>Another Section</h2>

<!-- Use lists for lists -->
<ul> or <ol> <!-- Not <div><div><div> -->

<!-- Use buttons for actions, links for navigation -->
<button>Submit</button>  <!-- Actions -->
<a href="/page">Go to page</a>  <!-- Navigation -->
```

### Live Regions

```html
<!-- Announce dynamic content changes -->
<div aria-live="polite" aria-atomic="true">
  <!-- Content changes here will be announced -->
</div>

<!-- For urgent announcements -->
<div aria-live="assertive" role="alert">
  Error: Payment failed
</div>

<!-- Status messages -->
<div role="status" aria-live="polite">
  3 items in cart
</div>
```

### Hiding Content

| Method | Use When | Result |
|--------|----------|--------|
| `.visually-hidden` | Screen reader only | `position: absolute; width: 1px; clip: rect(0,0,0,0)` |
| `display: none` | Hide from everyone | Not in accessibility tree |
| `aria-hidden="true"` | Decorative elements | Visible but not announced |

**Common patterns:**
- `<svg aria-hidden="true">` - hide decorative icons
- `<span class="visually-hidden">context</span>` - add screen reader context
- `[hidden]` attribute - hide from everyone

---

## Forms & Inputs (Accessibility)

**For form structure, layout, and validation:** See [forms-inputs.md](forms-inputs.md)

### Labels (Required)

```html
<!-- GOOD: Explicit association -->
<label for="email">Email</label>
<input type="email" id="email">

<!-- BAD: Placeholder only (disappears, no association) -->
<input type="email" placeholder="Email">
```

### Error States

```html
<input type="email" id="email" aria-invalid="true" aria-describedby="email-error">
<p id="email-error" role="alert">Please enter valid email</p>
```

### Required Fields

```html
<label for="name">Name <span aria-hidden="true">*</span></label>
<input type="text" id="name" required aria-required="true">
```

### Fieldsets (Group Related Fields)

```html
<fieldset>
  <legend>Payment Method</legend>
  <label><input type="radio" name="pay" value="card"> Credit Card</label>
  <label><input type="radio" name="pay" value="paypal"> PayPal</label>
</fieldset>
```

---

## Images & Media

### Alt Text Guidelines

| Image Type | Alt Text |
|------------|----------|
| Informative | Describe the content/purpose |
| Decorative | Use `alt=""` |
| Functional (in button/link) | Describe the action |
| Complex (charts, diagrams) | Provide detailed description |

```html
<!-- Informative -->
<img src="chart.png" alt="Sales increased 25% from Q1 to Q2">

<!-- Decorative -->
<img src="decorative-border.png" alt="">

<!-- Functional -->
<a href="/search">
  <img src="search-icon.png" alt="Search">
</a>

<!-- Complex - use figure + figcaption or long description -->
<figure>
  <img src="org-chart.png" alt="Company organization chart"
       aria-describedby="org-desc">
  <figcaption id="org-desc">
    The CEO reports to the Board. Three VPs (Engineering,
    Sales, Marketing) report to the CEO...
  </figcaption>
</figure>
```

### Video & Audio

```html
<video controls>
  <source src="video.mp4" type="video/mp4">
  <track kind="captions" src="captions.vtt" srclang="en" label="English">
  <track kind="descriptions" src="descriptions.vtt" srclang="en"
         label="Audio descriptions">
</video>
```

---

## ARIA Patterns

### Common ARIA Attributes

| Attribute | Purpose | Example |
|-----------|---------|---------|
| `aria-label` | Label when no visible text | `<button aria-label="Close">X</button>` |
| `aria-labelledby` | Reference visible label | `<div aria-labelledby="dialog-title">` |
| `aria-describedby` | Reference description | `<input aria-describedby="hint">` |
| `aria-expanded` | Expandable state | `<button aria-expanded="false">` |
| `aria-hidden` | Hide from AT | `<svg aria-hidden="true">` |
| `aria-live` | Announce changes | `<div aria-live="polite">` |
| `aria-invalid` | Validation state | `<input aria-invalid="true">` |
| `aria-required` | Required field | `<input aria-required="true">` |
| `aria-disabled` | Disabled state | `<button aria-disabled="true">` |
| `aria-current` | Current item | `<a aria-current="page">` |

### Modal Dialog Pattern

```html
<div
  role="dialog"
  aria-modal="true"
  aria-labelledby="dialog-title"
  aria-describedby="dialog-desc"
>
  <h2 id="dialog-title">Confirm Delete</h2>
  <p id="dialog-desc">Are you sure you want to delete this item?</p>

  <button>Cancel</button>
  <button>Delete</button>
</div>
```

### Tab Panel Pattern

```html
<div class="tabs">
  <div role="tablist" aria-label="Account settings">
    <button role="tab" aria-selected="true" aria-controls="panel-1" id="tab-1">
      Profile
    </button>
    <button role="tab" aria-selected="false" aria-controls="panel-2" id="tab-2">
      Security
    </button>
  </div>

  <div role="tabpanel" id="panel-1" aria-labelledby="tab-1">
    Profile content...
  </div>
  <div role="tabpanel" id="panel-2" aria-labelledby="tab-2" hidden>
    Security content...
  </div>
</div>
```

### Disclosure Pattern

```html
<button
  aria-expanded="false"
  aria-controls="details-content"
>
  Show details
</button>
<div id="details-content" hidden>
  Additional content here...
</div>
```

---

## Motion & Animation

### Reduced Motion

```css
/* Respect user preference */
@media (prefers-reduced-motion: reduce) {
  *,
  *::before,
  *::after {
    animation-duration: 0.01ms !important;
    animation-iteration-count: 1 !important;
    transition-duration: 0.01ms !important;
    scroll-behavior: auto !important;
  }
}

/* Or provide alternative */
@media (prefers-reduced-motion: reduce) {
  .hero-animation {
    animation: none;
    opacity: 1;
  }
}
```

### Safe Animation Patterns

```css
/* Safe: opacity and transform */
.animate-safe {
  transition: opacity 0.2s, transform 0.2s;
}

/* Avoid: large movements, flashing */
.animate-unsafe {
  animation: flash 0.1s infinite; /* BAD: flashing */
  animation: bounce 0.5s infinite; /* BAD: continuous motion */
}
```

---

## Security Considerations

Security and accessibility work together to protect users.

### Input Handling (XSS Prevention)

```javascript
// SAFE: Use textContent for user input
element.textContent = userInput;

// UNSAFE: innerHTML with user input = XSS vulnerability
element.innerHTML = userInput; // DON'T DO THIS

// If HTML is needed, sanitize first
import DOMPurify from 'dompurify';
element.innerHTML = DOMPurify.sanitize(userInput);
```

### Form Security

```html
<!-- CSRF protection -->
<form method="POST" action="/submit">
  <input type="hidden" name="csrf_token" value="[server-generated-token]">
  <!-- form fields -->
</form>

<!-- Secure form attributes -->
<form
  method="POST"
  autocomplete="off"  <!-- For sensitive forms -->
  novalidate          <!-- If using custom validation -->
>
```

```javascript
// Server-side: Set secure cookie attributes
// Set-Cookie: session=abc123; Secure; HttpOnly; SameSite=Strict
```

### Secure Storage

```javascript
// DON'T store sensitive data in localStorage (accessible to XSS)
localStorage.setItem('authToken', token); // BAD

// DO use httpOnly cookies for auth tokens
// (Set by server, not accessible to JavaScript)

// If you must use client storage, encrypt sensitive data
// and use sessionStorage for temporary data
sessionStorage.setItem('tempData', encryptedData);
```

### Password Fields

```html
<!-- Accessible AND secure password input -->
<div class="form-field">
  <label for="password">Password</label>
  <div class="input-wrapper">
    <input
      type="password"
      id="password"
      name="password"
      autocomplete="current-password"
      aria-describedby="password-requirements"
    >
    <button
      type="button"
      aria-label="Show password"
      onclick="togglePasswordVisibility()"
    >
      <!-- Eye icon -->
    </button>
  </div>
  <p id="password-requirements" class="hint">
    Minimum 8 characters
  </p>
</div>
```
