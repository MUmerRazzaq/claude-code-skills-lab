# Industry Conventions Reference

## Table of Contents
1. [Button Conventions](#button-conventions)
2. [Navigation Conventions](#navigation-conventions)
3. [Form Conventions](#form-conventions)
4. [Modal Conventions](#modal-conventions)
5. [Data Display Conventions](#data-display-conventions)
6. [Major Site Patterns](#major-site-patterns)

---

## Button Conventions

### Button Order (Critical)

**Standard: Secondary LEFT, Primary RIGHT**

```
[Cancel] [Submit]        ← Correct
[Sign In] [Sign Up]      ← Correct
[Back] [Continue]        ← Correct
[No] [Yes]               ← Correct

[Submit] [Cancel]        ← WRONG
[Sign Up] [Sign In]      ← WRONG
```

### Evidence from Major Sites

| Site | Pattern | Example |
|------|---------|---------|
| GitHub | Secondary LEFT, Primary RIGHT | [Sign in] [Sign up] |
| Stripe | Secondary LEFT, Primary RIGHT | [Sign in] [Start now →] |
| Google | Secondary LEFT, Primary RIGHT | [Sign in] [Create account] |
| Notion | Secondary LEFT, Primary RIGHT | [Log in] [Get Notion free] |
| Figma | Secondary LEFT, Primary RIGHT | [Log in] [Get started] |
| Slack | Secondary LEFT, Primary RIGHT | [Sign in] [Get Started] |
| Linear | Secondary LEFT, Primary RIGHT | [Log in] [Start building] |

### Button Visual Hierarchy

| Type | Style | Use Case | Example |
|------|-------|----------|---------|
| **Primary** | Filled, brand color | Main CTA, important action | "Sign Up", "Submit", "Buy" |
| **Secondary** | Outline/ghost | Supporting action | "Cancel", "Sign In", "Learn more" |
| **Tertiary** | Text only | Low-emphasis action | "Skip", "Maybe later" |
| **Destructive** | Red/filled | Dangerous action | "Delete", "Remove" |
| **Utility** | Icon only, subtle | Settings, theme toggle | Sun/Moon icon |

### Button Label Conventions

| Convention | Good | Bad |
|------------|------|-----|
| Use expected labels | "Sign Up" | "Get Started", "Join", "Let's Go" |
| Be specific | "Delete Account" | "Proceed", "Continue" |
| Verb-first | "Create Project" | "New Project" |
| Keep short | "Save" (1 word) | "Save Your Changes" (3+ words) |
| Match action | "Send Message" | "Submit" |

### Button Sizing

| Size | Height | Use Case |
|------|--------|----------|
| Small | 32px | Compact UI, inline actions |
| Medium (Default) | 40px | Standard forms, general use |
| Large | 48px | Prominent CTAs, mobile |

---

## Navigation Conventions

### Header Layout (LTR Languages)

```
┌────────────────────────────────────────────────────────┐
│ [Logo]  [Nav Items...]        [Search] [Auth] [Utils]  │
│   ↑          ↑                   ↑       ↑      ↑      │
│  LEFT    CENTER/LEFT           RIGHT   RIGHT  FAR     │
│                                               RIGHT    │
└────────────────────────────────────────────────────────┘
```

### Position Rules

| Element | Position | Rationale |
|---------|----------|-----------|
| Logo | Far LEFT | First thing users see (LTR) |
| Primary nav | After logo (LEFT or CENTER) | Main navigation |
| Search | RIGHT of nav | Common utility |
| Auth buttons | RIGHT | Sign In, Sign Up |
| Theme toggle | FAR RIGHT (after auth) | Utility, not primary |
| User menu | FAR RIGHT | Personal actions |

### Evidence

| Site | Logo | Primary Nav | Search | Auth | Theme |
|------|------|-------------|--------|------|-------|
| GitHub | Left | Left (after logo) | Right | Right | Far right (in menu) |
| Stripe | Left | Center | - | Right | Far right (docs only) |
| Notion | Left | - | - | Right | In settings |
| Linear | Left | Left | Right | Right | Far right |
| VS Code Docs | Left | Left | Right | - | Far right |

### Mobile Navigation

```
Mobile Header:
┌─────────────────────────────────┐
│ [☰]  [Logo]        [Search] [?] │
│  ↑                              │
│ Hamburger menu                  │
└─────────────────────────────────┘

Mobile Nav Panel:
┌─────────────────────────────────┐
│ [X Close]                       │
│                                 │
│ Primary nav items               │
│ ─────────────                   │
│ Secondary items                 │
│ ─────────────                   │
│ [Sign In] [Sign Up]             │
└─────────────────────────────────┘
```

### Breadcrumbs

```
Home > Category > Subcategory > Current Page
  ↑        ↑           ↑              ↑
Links   Links       Links      Not a link (current)
```

---

## Form Conventions

### Label Position

| Position | Use Case | Example |
|----------|----------|---------|
| **Above** (Recommended) | Most forms | Standard layout |
| **Left-aligned** | Dense data entry | Admin panels |
| **Inline (placeholder)** | Never | BAD PRACTICE |

### Form Layout

```
┌─────────────────────────────────────────┐
│ Form Title                              │
├─────────────────────────────────────────┤
│ Label *                                 │
│ ┌─────────────────────────────────────┐ │
│ │ Input                               │ │
│ └─────────────────────────────────────┘ │
│ Helper text or error message            │
│                                         │
│ Label                                   │
│ ┌─────────────────────────────────────┐ │
│ │ Input                               │ │
│ └─────────────────────────────────────┘ │
│                                         │
│ Related fields (same row)               │
│ ┌───────────────┐ ┌───────────────────┐ │
│ │ First Name    │ │ Last Name         │ │
│ └───────────────┘ └───────────────────┘ │
│                                         │
├─────────────────────────────────────────┤
│                    [Cancel] [Submit]    │
│                        ↑         ↑      │
│                   Secondary  Primary    │
└─────────────────────────────────────────┘
```

### Error Message Position

| Position | Standard |
|----------|----------|
| Inline (below input) | Preferred |
| Summary (top of form) | For complex forms, in addition to inline |
| Toast | Only for submission success/failure |

### Required Field Indication

```html
<!-- Convention: asterisk for required -->
<label>
  Email
  <span class="required" aria-hidden="true">*</span>
</label>

<!-- Alternative: mark optional instead -->
<label>
  Phone number <span class="optional">(optional)</span>
</label>
```

---

## Modal Conventions

### Modal Structure

```
┌─────────────────────────────────────────────────────┐
│ Modal Title                              [X Close]  │
├─────────────────────────────────────────────────────┤
│                                                     │
│ Modal content goes here. Keep it focused on a      │
│ single task or decision.                           │
│                                                     │
├─────────────────────────────────────────────────────┤
│                           [Cancel] [Primary Action] │
└─────────────────────────────────────────────────────┘
                ↑                    ↑
           Secondary            Primary (RIGHT)
```

### Modal Best Practices

| Practice | Do | Don't |
|----------|-----|-------|
| Close methods | X button, Escape key, backdrop click | Require specific button |
| Focus | Trap focus inside | Allow focus to escape |
| Return focus | Return to trigger element | Leave focus nowhere |
| Size | Max 600px width for simple, 800px for complex | Full-screen unless necessary |
| Scroll | Scroll content, not modal | Extend beyond viewport |

### Confirmation Dialog Conventions

```
┌─────────────────────────────────────────┐
│ Delete Project?                         │
├─────────────────────────────────────────┤
│ This will permanently delete "Project   │
│ Name" and all its contents. This action │
│ cannot be undone.                       │
├─────────────────────────────────────────┤
│                    [Cancel] [Delete]    │
│                              ↑          │
│                         Red/Destructive │
└─────────────────────────────────────────┘
```

---

## Data Display Conventions

### Table Patterns

```
┌─────────┬──────────────┬──────────┬─────────┐
│ □ Name  │ Email        │ Status ▼ │ Actions │
├─────────┼──────────────┼──────────┼─────────┤
│ □ John  │ john@...     │ Active   │ ⋮       │
│ □ Jane  │ jane@...     │ Pending  │ ⋮       │
└─────────┴──────────────┴──────────┴─────────┘
  ↑                         ↑          ↑
Checkbox               Sortable    Actions menu
(optional)              column
```

### Card Grid

```
┌─────────┐  ┌─────────┐  ┌─────────┐
│  Image  │  │  Image  │  │  Image  │
│─────────│  │─────────│  │─────────│
│  Title  │  │  Title  │  │  Title  │
│  Desc   │  │  Desc   │  │  Desc   │
│ [CTA]   │  │ [CTA]   │  │ [CTA]   │
└─────────┘  └─────────┘  └─────────┘

Grid gaps: 16-24px
Card padding: 16-24px
```

### List with Actions

```
┌─────────────────────────────────────────┐
│ ○ Item title                        ⋮   │
│   Secondary text                        │
├─────────────────────────────────────────┤
│ ○ Item title                        ⋮   │
│   Secondary text                        │
└─────────────────────────────────────────┘
  ↑                                   ↑
Icon/Avatar                     Actions menu
```

---

## Major Site Patterns

### GitHub

| Element | Pattern |
|---------|---------|
| Header | Logo LEFT, Nav LEFT, Search CENTER, Auth RIGHT |
| Button order | [Sign in] [Sign up] - secondary left, primary right |
| Theme toggle | Far right, in user dropdown |
| Primary color | Green for positive actions, red for destructive |
| Modal actions | [Cancel] [Confirm] |

### Stripe

| Element | Pattern |
|---------|---------|
| Header | Logo LEFT, Nav CENTER, Auth RIGHT |
| Button order | [Sign in] [Start now →] |
| Primary style | Gradient button with arrow |
| Card style | White with subtle shadow |
| Typography | Custom font (Stripe's own) |

### Linear

| Element | Pattern |
|---------|---------|
| Header | Logo LEFT, Nav LEFT, Auth RIGHT |
| Theme | Dark-first design |
| Button order | Secondary left, Primary right |
| Accent | Purple/violet |
| Cards | Glassmorphism effects |

### Vercel

| Element | Pattern |
|---------|---------|
| Header | Logo LEFT, Nav CENTER, Auth RIGHT |
| Theme toggle | Available, far right |
| Primary button | Black (dark theme) / White (light theme) |
| Style | Minimal, high contrast |

### Notion

| Element | Pattern |
|---------|---------|
| Header | Logo LEFT, minimal nav, Auth RIGHT |
| Button order | [Log in] [Get Notion free] |
| Style | Clean, rounded corners |
| Theme | Primarily light, optional dark |

---

## Summary: Universal Conventions

| Convention | Standard | Exception |
|------------|----------|-----------|
| Button order | Secondary LEFT, Primary RIGHT | None - always follow |
| Logo position | LEFT | RTL languages: RIGHT |
| Nav position | After logo | Can be centered |
| Auth buttons | RIGHT side of header | None |
| Form labels | Above input | Dense admin UIs |
| Error messages | Below input | None |
| Required indicator | Asterisk (*) | "Optional" labels |
| Modal close | Top-right X | None |
| Modal actions | Cancel LEFT, Confirm RIGHT | None |
| Destructive actions | Red color | None |
| Primary CTA | Filled, prominent | None |
| Secondary CTA | Outline/ghost | None |
