# Forms & Inputs Reference

> **Source of Truth**: Form structure, input patterns, validation, and autocomplete attributes. Other files reference this document.

## Table of Contents
1. [Form Design Principles](#form-design-principles)
2. [Input Types & Patterns](#input-types--patterns)
3. [Validation & Error Handling](#validation--error-handling)
4. [Form Layout Patterns](#form-layout-patterns)
5. [Accessibility Requirements](#accessibility-requirements)
6. [Conversion Optimization](#conversion-optimization)

---

## Form Design Principles

### Core Rules

| Principle | Do | Don't |
|-----------|-----|-------|
| **Single column** | Stack fields vertically | Side-by-side unrelated fields |
| **Labels above** | Place labels above inputs | Use only placeholders |
| **Progressive disclosure** | Show fields as needed | Overwhelm with all fields |
| **Inline validation** | Validate as user types/blurs | Validate only on submit |
| **Clear errors** | Specific error messages | Generic "Error" messages |
| **Smart defaults** | Pre-fill known values | Empty fields always |

### Information Hierarchy

```
FORM STRUCTURE:
├── Form title/heading
├── Section grouping (if needed)
│   ├── Section label
│   └── Related fields
├── Required vs optional indication
├── Helper text where needed
├── Error messages (inline)
└── Submit action
    ├── Primary: Submit/Save
    └── Secondary: Cancel/Reset
```

---

## Input Types & Patterns

### Text Inputs

```html
<!-- Standard text input -->
<div class="form-field">
  <label for="name">Full name</label>
  <input
    type="text"
    id="name"
    name="name"
    autocomplete="name"
    required
  >
</div>

<!-- With helper text -->
<div class="form-field">
  <label for="username">Username</label>
  <input
    type="text"
    id="username"
    name="username"
    aria-describedby="username-hint"
    pattern="[a-z0-9_]+"
  >
  <p id="username-hint" class="hint">
    Lowercase letters, numbers, and underscores only
  </p>
</div>

<!-- With prefix/suffix -->
<div class="form-field">
  <label for="website">Website</label>
  <div class="input-group">
    <span class="input-prefix">https://</span>
    <input type="text" id="website" name="website">
  </div>
</div>
```

### Input Types Reference

| Type | Use Case | Mobile Keyboard | Autocomplete |
|------|----------|-----------------|--------------|
| `text` | General text | Standard | Varies |
| `email` | Email addresses | Email keyboard | `email` |
| `tel` | Phone numbers | Numeric | `tel` |
| `url` | URLs | URL keyboard | `url` |
| `number` | Numeric values | Numeric | - |
| `password` | Passwords | Standard | `current-password`, `new-password` |
| `search` | Search queries | Standard with clear | - |
| `date` | Date selection | Date picker | `bday` |
| `time` | Time selection | Time picker | - |

### Select / Dropdown

```html
<div class="form-field">
  <label for="country">Country</label>
  <select id="country" name="country" autocomplete="country">
    <option value="">Select a country</option>
    <option value="us">United States</option>
    <option value="uk">United Kingdom</option>
    <!-- ... -->
  </select>
</div>
```

**When to use:**
- 5-15 options
- Options are well-known
- Single selection

**Alternative patterns:**
- Radio buttons: 2-5 mutually exclusive options
- Combobox/Autocomplete: Many options (countries, cities)
- Segmented control: 2-4 options, frequently toggled

### Checkbox & Radio

```html
<!-- Single checkbox -->
<label class="checkbox">
  <input type="checkbox" name="terms" required>
  <span>I agree to the Terms of Service</span>
</label>

<!-- Checkbox group -->
<fieldset>
  <legend>Notifications</legend>
  <label class="checkbox">
    <input type="checkbox" name="notify" value="email">
    <span>Email</span>
  </label>
  <label class="checkbox">
    <input type="checkbox" name="notify" value="sms">
    <span>SMS</span>
  </label>
</fieldset>

<!-- Radio group -->
<fieldset>
  <legend>Subscription plan</legend>
  <label class="radio">
    <input type="radio" name="plan" value="monthly" required>
    <span>Monthly - $10/mo</span>
  </label>
  <label class="radio">
    <input type="radio" name="plan" value="yearly">
    <span>Yearly - $100/yr (save 17%)</span>
  </label>
</fieldset>
```

### Textarea

```html
<div class="form-field">
  <label for="message">Message</label>
  <textarea
    id="message"
    name="message"
    rows="4"
    maxlength="500"
    aria-describedby="message-count"
  ></textarea>
  <p id="message-count" class="hint">
    <span class="char-count">0</span>/500 characters
  </p>
</div>
```

---

## Validation & Error Handling

### Validation Timing

| Approach | When | Best For |
|----------|------|----------|
| **On blur** | User leaves field | Most fields |
| **On input** | As user types | Formatting (phone, credit card) |
| **On submit** | Form submission | Server validation, final check |
| **Debounced** | 300-500ms after typing stops | Username availability |

### Error Message Guidelines

| Guideline | Good | Bad |
|-----------|------|-----|
| Be specific | "Email must include @" | "Invalid email" |
| Be helpful | "Password needs 8+ characters" | "Password too short" |
| Be human | "Please enter your email" | "Error: email required" |
| Suggest fix | "Try a different username" | "Username taken" |
| No blame | "Please enter a valid date" | "You entered wrong date" |

### Error/Success State Implementation

**Key attributes for error state:**
- `aria-invalid="true"` on input
- `aria-describedby="[error-id]"` linking to error message
- `role="alert"` on error message for screen reader announcement

**For complete CSS implementations:** See [component-states.md](component-states.md#input-states) → Form Field with Label and Error section.

---

## Form Layout Patterns

### Single Column (Recommended)

```
┌────────────────────────────────────────┐
│ Form Title                             │
├────────────────────────────────────────┤
│ Label                                  │
│ [Input________________________]        │
│                                        │
│ Label                                  │
│ [Input________________________]        │
│                                        │
│ Label                                  │
│ [Input________________________]        │
│                                        │
│              [Cancel] [Submit]         │
└────────────────────────────────────────┘
```

### Related Fields (Same Row)

```
Only group logically related fields:

┌────────────────────────────────────────┐
│ First name          Last name          │
│ [______________]    [______________]   │
│                                        │
│ City          State       ZIP          │
│ [__________]  [____]      [_______]    │
└────────────────────────────────────────┘
```

### Multi-Step Form

```
Step indicator:
[1]──[2]──[3]
 ●    ○    ○
Active Incomplete

┌────────────────────────────────────────┐
│ Step 1 of 3: Personal Info             │
├────────────────────────────────────────┤
│ Fields for this step...                │
│                                        │
├────────────────────────────────────────┤
│ [Back]                    [Continue]   │
└────────────────────────────────────────┘
```

### Inline Form

```
Search or quick actions:

┌─────────────────────────────────────────┐
│ [Search input______________] [Search]   │
└─────────────────────────────────────────┘

Or:

┌─────────────────────────────────────────┐
│ [Email input_______________] [Subscribe]│
└─────────────────────────────────────────┘
```

---

## Accessibility Requirements

### Form-Specific Requirements

| Requirement | Implementation |
|-------------|----------------|
| **Labels** | Every input needs `<label for="id">` or wrapping `<label>` |
| **Required fields** | `required` attribute + visual indicator (`*`) with `aria-hidden="true"` |
| **Error messages** | `aria-invalid="true"` on input, `role="alert"` on message |
| **Error linking** | `aria-describedby="error-id"` connects input to error |
| **Live regions** | `aria-live="polite"` container for dynamic error summaries |
| **Keyboard order** | Logical tab order: fields → submit → cancel |

### WCAG 2.2 Form-Specific Criteria

| Criterion | Requirement | Example |
|-----------|-------------|---------|
| **3.3.7 Redundant Entry** (A) | Don't re-ask entered info | Use "Same as billing" checkbox instead of re-entering address |
| **3.3.8 Accessible Auth** (AA) | No cognitive tests | Use passkey/magic link instead of CAPTCHA puzzles |

**For complete accessibility patterns:** See [accessibility.md](accessibility.md)

---

## Conversion Optimization

### Reduce Friction

| Technique | Implementation |
|-----------|----------------|
| **Smart defaults** | Pre-select most common option |
| **Autofill support** | Use correct `autocomplete` attributes |
| **Inline validation** | Don't wait for submit |
| **Progress indication** | Show steps completed |
| **Save progress** | Auto-save drafts |

### Autocomplete Attributes

```html
<!-- Personal -->
<input autocomplete="name">           <!-- Full name -->
<input autocomplete="given-name">     <!-- First name -->
<input autocomplete="family-name">    <!-- Last name -->
<input autocomplete="email">          <!-- Email -->
<input autocomplete="tel">            <!-- Phone -->

<!-- Address -->
<input autocomplete="street-address"> <!-- Full address -->
<input autocomplete="address-line1">  <!-- Address line 1 -->
<input autocomplete="city">           <!-- City -->
<input autocomplete="state">          <!-- State/Province -->
<input autocomplete="postal-code">    <!-- ZIP/Postal -->
<input autocomplete="country">        <!-- Country -->

<!-- Payment -->
<input autocomplete="cc-name">        <!-- Card name -->
<input autocomplete="cc-number">      <!-- Card number -->
<input autocomplete="cc-exp">         <!-- Expiry -->
<input autocomplete="cc-csc">         <!-- CVC -->

<!-- Auth -->
<input autocomplete="username">        <!-- Username -->
<input autocomplete="current-password"><!-- Existing password -->
<input autocomplete="new-password">    <!-- New password -->
```

### Field Optimization

| Field | Optimization |
|-------|--------------|
| Phone | Format as user types: (555) 555-5555 |
| Credit card | Show card type icon, format with spaces |
| Password | Show/hide toggle, strength meter |
| Date | Date picker or smart text parsing |
| Address | Autocomplete with Places API |

### Trust Signals

```html
<!-- Security indicators near sensitive fields -->
<div class="form-field">
  <label for="card">Card number</label>
  <div class="input-with-badge">
    <input type="text" id="card" inputmode="numeric">
    <span class="security-badge">
      <svg><!-- Lock icon --></svg>
      Secured
    </span>
  </div>
</div>

<!-- Privacy notice -->
<p class="privacy-note">
  <svg><!-- Shield icon --></svg>
  Your information is encrypted and secure
</p>
```

---

## Form Pattern Summary

**Complete form structure combines:**
- Title + description at top
- `<label>` + `<input>` pairs with proper `for`/`id` association
- Helper text via `aria-describedby`
- Required indicators with `required` attribute + visual asterisk
- Inline validation with `aria-invalid` and error messages
- Action buttons at bottom: `[Cancel] [Submit]` (Secondary LEFT, Primary RIGHT)
- `autocomplete` attributes for all standard fields (see Autocomplete Attributes above)
