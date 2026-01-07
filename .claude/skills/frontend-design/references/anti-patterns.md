# UI/UX Anti-Patterns Reference

> **Purpose**: What NOT to do. For correct implementations, see referenced files.

## Table of Contents
1. [Critical Anti-Patterns (P1)](#critical-anti-patterns-p1)
2. [Important Anti-Patterns (P2)](#important-anti-patterns-p2)
3. [Common Mistakes (P3)](#common-mistakes-p3)
4. [AI-Generated Design Pitfalls](#ai-generated-design-pitfalls)
5. [Dark Patterns to Avoid](#dark-patterns-to-avoid)

---

## Critical Anti-Patterns (P1)

These break usability or accessibility. Must fix.

| Anti-Pattern | BAD | FIX | Reference |
|--------------|-----|-----|-----------|
| **No Focus States** | `*:focus { outline: none; }` | Add `:focus-visible` with box-shadow | component-states.md |
| **Touch Targets Too Small** | `width: 24px` | `min-width: 44px; min-height: 44px` | mobile-responsive.md |
| **Primary Button Wrong Position** | `[Submit] [Cancel]` | `[Cancel] [Submit]` | industry-conventions.md |
| **Placeholder as Label** | `<input placeholder="Email">` | `<label>` + `<input>` | forms-inputs.md |
| **Color-Only Information** | Status shown by color alone | Icon + text + color | accessibility.md |
| **Low Contrast Text** | `color: #999` (2.8:1 ratio) | `color: #595959` (7:1 ratio) | accessibility.md |
| **Missing Form Labels** | `<input>` without `<label>` | Associate label with `for` attribute | forms-inputs.md |
| **Keyboard Trap** | Can't escape modal with keyboard | Escape closes, focus returns | accessibility.md |
| **Focus Obscured** (WCAG 2.2) | Sticky header covers focus | `scroll-padding-top: [header-height]` | accessibility.md |
| **Drag-Only** (WCAG 2.2) | Drag required, no buttons | Add up/down buttons | accessibility.md |
| **Cognitive Auth** (WCAG 2.2) | Math problems, CAPTCHA text | Passkey, magic link, OTP paste | accessibility.md |

---

## Important Anti-Patterns (P2)

These create suboptimal UX. Should fix.

| Anti-Pattern | Problem | Fix |
|--------------|---------|-----|
| **Same styling primary/secondary** | No visual hierarchy | Primary: filled. Secondary: outline |
| **Mystery meat navigation** | Icon-only, users must guess | Add text labels to icons |
| **Disabled button, no explanation** | Users don't know why | Add `aria-describedby` with reason |
| **Infinite scroll, no anchor** | Can't return to position | Add "Load more" button, update URL |
| **Auto-playing media** | Startles users, wastes data | Use `controls` or `autoplay muted` |
| **Validation only on submit** | Errors discovered too late | Inline validation on blur |
| **Confirmation for non-destructive** | Unnecessary friction | Only confirm destructive actions |
| **Hidden primary action** | CTA buried in menu/below fold | Primary action prominent, above fold |

---

## Common Mistakes (P3)

These are polish issues. Nice to fix.

| Mistake | Problem | Fix |
|---------|---------|-----|
| **Inconsistent spacing** | Random margins (10px, 15px, 23px) | Use 8-point grid (8px, 16px, 24px, 32px) |
| **Too many font sizes** | 12px, 13px, 14px, 15px... | Limited scale (14px, 16px, 20px, 24px, 32px) |
| **Missing loading states** | Users don't know if action worked | Show spinner, change button text |
| **No empty states** | Blank screen is confusing | "No items yet" + CTA to create |
| **Inconsistent border radius** | 4px, 8px, 6px, 12px mixed | Consistent scale (4px, 8px, 12px, 16px) |
| **Generic button labels** | [OK] [Submit] [Next] | Specific: [Delete Account] [Save Changes] |
| **Too many competing CTAs** | Multiple primary buttons | One primary + one secondary |
| **Jarring transitions** | Instant or inconsistent | 150-250ms with consistent easing |

---

## AI-Generated Design Pitfalls

Avoid these tells of AI-generated "slop":

### 1. Overused Fonts

```
AVOID:
├── Inter (95% of AI designs use this)
├── Roboto (generic default)
├── Space Grotesk (becoming AI marker)
├── Poppins (overused)
└── System fonts for display text

USE INSTEAD:
├── Satoshi, Sora, Plus Jakarta Sans
├── Fraunces, Newsreader (serifs)
├── Atkinson Hyperlegible (body)
└── See typography-color.md for more
```

### 2. Purple Gradient on White

```
AVOID:
The "AI startup" look:
- Purple/blue gradients
- White background
- Generic card layouts
- Stock-looking illustrations

CREATE DISTINCTION:
- Choose unexpected color palettes
- Try dark themes, earth tones
- Use actual photography
- Create custom illustrations
```

### 3. Generic Component Patterns

```
AVOID:
├── Identical card grids everywhere
├── Hero with text-left, image-right
├── 3-column feature sections
├── Testimonial carousels
└── Generic pricing tables

CREATE DISTINCTION:
├── Asymmetric layouts
├── Unique grid structures
├── Custom component shapes
├── Unexpected visual treatments
└── Context-specific designs
```

### 4. No Personality

```
AVOID:
Generic, could-be-any-product design.
Forgettable, blends in.

CREATE DISTINCTION:
Ask: "What's the ONE thing users will remember?"
- Unique micro-interactions
- Distinctive illustration style
- Memorable color choice
- Unusual typography
- Branded patterns/textures
```

### 5. Over-Polished Sameness

```
AVOID:
Everything rounded, soft, and "safe".
No edge, no character.

CREATE DISTINCTION:
Commit to an aesthetic direction:
- Brutalist: Raw, honest, function-first
- Editorial: Bold, typographic, content-forward
- Playful: Bouncy, colorful, delightful
- Luxurious: Refined, spacious, elegant
```

---

## Dark Patterns to Avoid

Unethical patterns that harm users:

| Dark Pattern | BAD | ETHICAL |
|--------------|-----|---------|
| **Forced Continuity** | Auto-convert trial to paid, hide cancellation | Clear trial end date, easy cancel, reminder before charge |
| **Roach Motel** | Easy signup, impossible deletion | Deletion as easy as signup |
| **Trick Questions** | "Uncheck to not unsubscribe from not receiving..." | Clear language: "Check to receive emails" |
| **Misdirection** | "Decline" styled as primary, "Accept" hidden | Primary action = user's interest, both visible |
| **Hidden Costs** | Fees revealed only at checkout | Show total cost upfront |
| **Confirmshaming** | "No thanks, I don't want to save money" | Neutral: "No thanks" or "Dismiss" |
| **Disguised Ads** | Ads that look like content/navigation | Clearly label sponsored content |
| **Privacy Zuckering** | Confusing settings, sharing on by default | Privacy-first defaults, clear controls |

---

## Quick Reference Checklist

Before shipping, verify none of these exist:

```
CRITICAL - WCAG 2.2 (Must Fix):
[ ] Focus states present and visible
[ ] Focus not obscured by overlays/headers
[ ] Touch targets >= 44px (exceeds WCAG 2.2 AA 24px)
[ ] Button order: Secondary LEFT, Primary RIGHT
[ ] Labels on all form inputs
[ ] Color contrast >= 4.5:1
[ ] No color-only information
[ ] No keyboard traps
[ ] Drag actions have alternatives
[ ] No cognitive auth tests (CAPTCHA puzzles, math)
[ ] Help in consistent location
[ ] Don't re-ask entered information

IMPORTANT (Should Fix):
[ ] Primary/Secondary visually distinct
[ ] Icons have labels (or aria-label)
[ ] Disabled states explained
[ ] Loading states for async actions
[ ] Inline form validation
[ ] No auto-playing media

POLISH (Nice to Fix):
[ ] Consistent spacing (8-point grid)
[ ] Limited font sizes
[ ] Empty states designed
[ ] Transitions smooth and consistent
[ ] Button labels specific

AI SLOP (Avoid):
[ ] No Inter/Roboto for display
[ ] No purple gradients
[ ] Distinctive aesthetic chosen
[ ] Memorable design element exists
```
