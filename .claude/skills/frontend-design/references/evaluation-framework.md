# UI Evaluation Framework

> **Source of Truth**: 3-dimension analysis, evaluation workflow, and verdict formats. Uses WCAG 2.2 (ISO/IEC 40500:2025) standard.
>
> **Cross-references**: [industry-conventions.md](industry-conventions.md), [component-states.md](component-states.md), [accessibility.md](accessibility.md)

## Table of Contents
1. [3-Dimension Analysis](#3-dimension-analysis)
2. [Evaluation Workflow](#evaluation-workflow)
3. [Accessibility Evaluation (WCAG 2.2)](#accessibility-evaluation-wcag-22)
4. [Component-Specific Checklists](#component-specific-checklists)
5. [Verdict Output Format](#verdict-output-format)
6. [Priority Classification](#priority-classification)

---

## 3-Dimension Analysis

**Core Value**: Prevents subjective design debates by grounding decisions in documented best practices.

For ANY UI component, evaluate these three dimensions:

| Dimension | What to Analyze | Key Questions |
|-----------|-----------------|---------------|
| **1. Position** | Location relative to other elements | Does position follow conventions? Is it discoverable? Is it where users expect? |
| **2. Visual Weight** | How prominent is it visually? | Does it compete with primary actions? Is hierarchy clear? Is importance reflected? |
| **3. Spacing** | Gap from adjacent elements | Is there adequate separation? Is spacing consistent? Does grouping make sense? |

---

## Evaluation Workflow

### Step 1: Gather Context

```
CONTEXT CHECKLIST:
├── What component is being evaluated?
├── What user feedback or concern triggered this?
├── Is there an external reference (article, guideline)?
├── What is the component's purpose?
│   ├── Primary CTA (most important action)
│   ├── Secondary action (supporting)
│   ├── Utility control (settings, preferences)
│   └── Navigation (movement between pages)
└── What user task does this support?
```

### Step 2: Analyze Current State

```
POSITION ANALYSIS:
├── Where is it in the layout? (left/center/right, top/middle/bottom)
├── What is it adjacent to?
├── Does position match conventions?
│   ├── Primary buttons: RIGHT side
│   ├── Secondary buttons: LEFT of primary
│   ├── Logo: LEFT
│   ├── Auth: RIGHT
│   └── Utilities: FAR RIGHT
└── Would users expect it here?

VISUAL WEIGHT ANALYSIS:
├── Is it filled, outline, or text-only?
├── What color is it? (brand, neutral, accent)
├── Does it have shadow, elevation?
├── Font weight? Size?
├── Does it stand out appropriately?
│   ├── Primary: Most prominent
│   ├── Secondary: Clearly subordinate
│   └── Utility: Minimal, doesn't compete
└── Does hierarchy match importance?

SPACING ANALYSIS:
├── What's the gap from adjacent elements? (measure in px)
├── Is spacing consistent with design system?
│   ├── Between buttons in group: 8-12px
│   ├── Between button groups: 24px+
│   └── From edges: matches container padding
├── Does proximity indicate relationship?
│   ├── Related items: close together
│   └── Unrelated items: more space
└── Is there breathing room?
```

### Step 3: Compare to Conventions

Reference industry standards:

```
CHECK AGAINST:
├── Industry conventions (see industry-conventions.md)
│   ├── GitHub pattern
│   ├── Stripe pattern
│   ├── Google pattern
│   └── Notion pattern
├── Component best practices (see component-states.md)
├── Accessibility requirements (see accessibility.md)
└── Design system rules (if exists)
```

### Step 4: Produce Verdict

```
VERDICT OPTIONS:
├── CORRECT: Follows all conventions, no issues
├── ACCEPTABLE: Minor deviations, not worth changing
└── NEEDS CHANGES: Clear violations, should be fixed
```

---

## Accessibility Evaluation (WCAG 2.2)

Every UI component must pass accessibility checks before other evaluations.

### Quick Accessibility Check

| Category | Key Checks |
|----------|------------|
| **Perceivable** | Contrast ≥ 4.5:1, no color-only info, alt text |
| **Operable** | Keyboard accessible, focus visible, touch targets ≥ 44px |
| **Understandable** | Labels on inputs, specific errors, consistent help |
| **Robust** | Semantic HTML, correct ARIA usage |

**For complete WCAG 2.2 checklists and testing procedures:** See [accessibility.md](accessibility.md)

### WCAG 2.2 New Criteria (Quick Reference)

| Criterion | Test |
|-----------|------|
| **2.4.11 Focus Not Obscured** | Tab through page - focus never hidden by sticky/modal |
| **2.5.7 Dragging** | Every drag has button alternative |
| **2.5.8 Target Size** | Interactive elements ≥ 24px (recommend 44px) |
| **3.2.6 Consistent Help** | Help link in same position across pages |
| **3.3.7 Redundant Entry** | Don't re-ask previously entered info |
| **3.3.8 Accessible Auth** | No cognitive tests (CAPTCHA puzzles, math) |

---

## Component-Specific Checklists

Apply 3-dimension analysis to each component type:

| Component | Position | Visual Weight | Spacing | Reference |
|-----------|----------|---------------|---------|-----------|
| **Button** | Primary RIGHT, Secondary LEFT | Primary: filled. Secondary: outline | 8-12px between, 44px touch target | [industry-conventions.md](industry-conventions.md), [component-states.md](component-states.md) |
| **Navigation** | Logo LEFT, Auth RIGHT, Help consistent | Current page indicated, balanced items | 16-32px between items, 44px targets | [industry-conventions.md](industry-conventions.md) |
| **Form** | Labels above, errors below, Submit bottom-right | Errors prominent (icon + color), required visible | Label-input: 4-8px, fields: 16-24px | [forms-inputs.md](forms-inputs.md) |
| **Modal** | Centered, close top-right, Cancel LEFT Confirm RIGHT | Title prominent, backdrop dims | Padding: 24-32px, actions: 24px+ from content | [component-states.md](component-states.md) |

### Quick Evaluation Checklist (All Components)

```
3-DIMENSION CHECK:
[ ] Position follows conventions (see industry-conventions.md)
[ ] Visual weight matches importance (primary > secondary > tertiary)
[ ] Spacing consistent with design system (8-point grid)

ACCESSIBILITY CHECK:
[ ] Focus visible (:focus-visible)
[ ] Touch targets ≥ 44px
[ ] Keyboard accessible
[ ] Focus not obscured
[ ] See accessibility.md for full WCAG 2.2 checks
```

---

## Verdict Output Format

Use this structured format for all evaluations:

```markdown
## [Component Name] Evaluation

### Context
- **Component**: [What is being evaluated]
- **Purpose**: [Primary CTA / Secondary / Utility / Navigation]
- **Trigger**: [User feedback / Review / Article reference]

### Current State
- **Position**: [Exact location description]
- **Visual Weight**: [Styling description - filled/outline, color, shadow]
- **Spacing**: [Measurements from adjacent elements]

### Analysis

| Dimension | Assessment | Rationale |
|-----------|------------|-----------|
| Position | OK / CHANGE | [Reference to convention] |
| Visual Weight | OK / CHANGE | [Reference to hierarchy principle] |
| Spacing | OK / CHANGE | [Reference to spacing system] |

### Verdict: [CORRECT / ACCEPTABLE / NEEDS CHANGES]

### Recommendations (if any)

| Priority | Issue | Current | Recommended | Rationale |
|----------|-------|---------|-------------|-----------|
| P1 | [Issue] | [Current state] | [Fix] | [Convention reference] |
| P2 | [Issue] | [Current state] | [Fix] | [Convention reference] |
| P3 | [Issue] | [Current state] | [Fix] | [Convention reference] |

### References
- [Link to convention or guideline that supports recommendation]
```

---

## Priority Classification

### P1: Critical - Must Fix

| Issue Type | Example | WCAG Reference |
|------------|---------|----------------|
| No focus states | Elements have no visible focus indicator | 2.4.7 Focus Visible |
| Focus obscured | Sticky header covers focused element | 2.4.11 Focus Not Obscured |
| Contrast failure | Text contrast < 4.5:1 | 1.4.3 Contrast |
| No keyboard access | Element not keyboard accessible | 2.1.1 Keyboard |
| Keyboard trap | Can't escape a component | 2.1.2 No Keyboard Trap |
| Touch target too small | Interactive element < 24×24px | 2.5.8 Target Size |
| Drag with no alternative | Dragging required, no buttons | 2.5.7 Dragging Movements |
| Cognitive auth test | Math problem or CAPTCHA transcription for login | 3.3.8 Accessible Auth |
| Missing labels | Form inputs without labels | 1.3.1 Info and Relationships |
| Color-only information | Status indicated by color alone | 1.4.1 Use of Color |
| Convention violation | Primary button on wrong side | Industry conventions |

### P2: Important - Should Fix

| Issue Type | Example | Reference |
|------------|---------|-----------|
| Suboptimal hierarchy | Primary doesn't stand out enough | Visual weight |
| Inconsistent spacing | Doesn't match design system | Spacing system |
| Missing state | No loading indicator | Component states |
| Redundant entry | Asking for email confirmation | WCAG 3.3.7 |
| Help inconsistent | Help link in different locations | WCAG 3.2.6 |
| Poor error messages | Generic "Error" text | Usability |
| Touch target borderline | 24-43px (meets minimum, not recommended) | Best practice |

### P3: Nice to Have - Consider Fixing

| Issue Type | Example |
|------------|---------|
| Polish | Transition could be smoother |
| Enhancement | Could add hover effect |
| Optimization | Could reduce visual noise |
| Preference | Alternative approach might work better |
| Documentation | Missing ARIA descriptions |

---

## Example Evaluation

```markdown
## Sign Up Button Evaluation

### Context
- **Component**: Sign Up button in header
- **Purpose**: Primary CTA
- **Trigger**: User reported button feels "hidden"

### Current State
- **Position**: LEFT of Sign In button
- **Visual Weight**: Outline style, gray color, no shadow
- **Spacing**: 8px from Sign In button, 24px from edge

### Analysis

| Dimension | Assessment | Rationale |
|-----------|------------|-----------|
| Position | CHANGE | Primary should be RIGHT. GitHub, Stripe, Google all place Sign Up right of Sign In |
| Visual Weight | CHANGE | Primary CTA should be filled, not outline. Currently looks like secondary action |
| Spacing | OK | 8px gap is appropriate for button group |

### Verdict: NEEDS CHANGES

### Recommendations

| Priority | Issue | Current | Recommended | Rationale |
|----------|-------|---------|-------------|-----------|
| P1 | Wrong position | Left of Sign In | Move to RIGHT of Sign In | Industry standard: Secondary LEFT, Primary RIGHT |
| P1 | Wrong visual weight | Outline, gray | Filled, brand color | Primary CTA must be most prominent |
| P2 | Missing states | No hover distinction | Add prominent hover | Reinforce clickability |

### References
- Industry Conventions: Button order (Secondary LEFT, Primary RIGHT)
- Balsamiq: "Primary and secondary should look different"
```

---

## Self-Monitoring Checklist

Before finalizing any evaluation:

```
COMPLETENESS:
[ ] All 3 dimensions analyzed (Position, Visual Weight, Spacing)
[ ] Current state documented with specifics (not vague)
[ ] Each recommendation has a rationale

ACCESSIBILITY (WCAG 2.2):
[ ] Focus states checked
[ ] Focus not obscured verified
[ ] Keyboard navigation tested
[ ] Touch targets measured (≥44px recommended, ≥24px required)
[ ] Color contrast verified
[ ] Dragging alternatives present (if applicable)
[ ] Form accessibility checked (labels, errors, auth)

OBJECTIVITY:
[ ] Compared against industry conventions
[ ] Referenced authoritative sources (WCAG, MDN, design systems)
[ ] Avoided subjective preferences

ACTIONABILITY:
[ ] Recommendations are specific
[ ] Priorities assigned (P1/P2/P3)
[ ] WCAG criteria referenced for accessibility issues
[ ] Verdict is clear
```
