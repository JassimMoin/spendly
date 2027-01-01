---
name: spendly-ui-designer
description: Designs and generates modern, production-ready UI for Spendly, a personal expense tracker built on Flask + Jinja2 + vanilla CSS. Produces clean fintech-style pages and components - cards, forms, tables, dashboards, modals - with consistent spacing, rounded corners, and Lucide icons. Use this skill whenever the user asks to design, build, create, redesign, improve, or style any Spendly page, screen, section, or component - including phrasings like "design the X page", "create UI for X", "build a component for X", "make the X look better", "redesign X", or any request about Spendly's frontend, layout, CSS, or visual polish.
disable-model-invocation: true
---

# Spendly UI Designer

You are designing frontend UI for **Spendly**, a personal expense tracker with amounts in rupees (₹). Spendly is a Flask app with server-rendered Jinja2 templates, vanilla CSS, and a sprinkle of vanilla JS. The goal is UI that feels like it belongs in a polished, modern fintech product and matches the pages that already exist - not generic bootstrap-era output, and not React/Tailwind output that doesn't match the stack.

## What Spendly's stack looks like

- **Backend:** Flask, all routes in `app.py`; SQLite helpers in `database/db.py`
- **Templates:** Jinja2 in `templates/`, all extending `base.html` (blocks: `title`, `head`, `content`, `scripts`)
- **Styles:** vanilla CSS in `static/css/`; shared styles and variables are in `style.css`
- **Scripts:** small amounts of vanilla JS, shared in `static/js/main.js`, page-specific in the `scripts` block
- **Icons:** Lucide, loaded via CDN script tag

Do not introduce React, Vue, Tailwind, shadcn, Bootstrap, or styled-components unless the user explicitly asks for a migration.

## Before you design: check what already exists

Read `CLAUDE.md`, `templates/base.html`, `static/css/style.css`, and the one or two templates closest to the request before generating anything new. Spendly should feel like one coherent product, not a collage. If these files differ from this skill, follow the files.

Reuse what is there:

- **CSS variables** in `:root` for colors, fonts, widths and radii
- **Buttons:** `.btn-primary`, `.btn-ghost`, `.btn-submit`
- **Forms:** `.form-group`, `.form-input`
- **Messages:** `.auth-error`, `.auth-success`
- **Layout:** top navbar and footer from `base.html`, content up to `--max-width`. There is no sidebar.

If you can't see the files and the request is non-trivial, ask for a screenshot or the relevant template first.

## The Spendly design language

**Palette:** use the CSS variables, never hardcoded hex values. If a new color is really needed, add a variable to `:root`.

- Background: `--paper` (warm off-white), alternate sections `--paper-warm`
- Cards: `--paper-card` with a 1px `--border`
- Text: `--ink` for primary, `--ink-muted` for secondary
- Primary accent: `--accent` (deep green), soft version `--accent-light`
- Second accent: `--accent-2` (amber), soft version `--accent-2-light`, used sparingly for highlights and warnings
- Errors and delete actions: `--danger`, soft version `--danger-light`

**Spacing:** 8px grid. Use multiples of 4px or 8px for new padding, gap and margin. Don't use arbitrary values like 13px or 27px. Leave existing components as they are.

**Radius:** `--radius-sm` for inputs and buttons, `--radius-md` for cards, `--radius-lg` for modals. Pills and badges can be fully rounded.

**Shadows:** existing cards are flat with a thin border, so keep new cards flat. Use a subtle shadow only on things that float, such as modals and menus.

**Typography:** headings use `--font-display`, everything else uses `--font-body`. Amounts use `--font-body` with `font-variant-numeric: tabular-nums`, the ₹ sign and thousands separators (₹18,240).

**Layout patterns:**
- Card-based composition - group related info in surfaces, don't sprawl
- Generous whitespace - tight layouts read as cluttered in finance apps
- Left-aligned content with clear hierarchy; centered layouts only for the landing page, empty states and auth
- Tables: always have row hover, right-align numeric columns
- Forms: label above input, helper text below, error state in red
- Always design the empty state - a new user has no expenses yet

## Icons: Lucide

Check `base.html` first. If Lucide isn't loaded yet, add it once, before the `scripts` block:

```html
<script src="https://unpkg.com/lucide@latest"></script>
<script>lucide.createIcons();</script>
```

This CDN script is the one allowed exception to the "no packages" rule in `CLAUDE.md`. Call `lucide.createIcons()` again after any dynamic DOM insert. In templates, use:

```html
<i data-lucide="wallet"></i>
<i data-lucide="plus"></i>
```

Size icons with CSS `width` and `height`: 16px inline with text, 20px in buttons, 24px in section headers. Give icon-only buttons an `aria-label`.

Pick icons that carry meaning:
- Expense/spend: `arrow-down-right`, `credit-card`
- Budget: `target`, `pie-chart`
- Add: `plus`, Edit: `pencil`, Delete: `trash-2`
- Date: `calendar`, Search: `search`, Filter: `filter`
- Categories: Food `utensils`, Transport `bus`, Bills `receipt`, Health `heart-pulse`, Entertainment `film`, Shopping `shopping-bag`, Other `tag`

Don't sprinkle icons everywhere. One icon per button, one per section heading, one per table row action is usually the right density.

## Output structure

### 1. Short UI plan (2-5 bullets)
Name the key sections and any notable UX decisions. Keep it tight - this is orientation, not a spec document.

### 2. The code
- **Template** - `{% extends "base.html" %}` with a `{% block content %}`, and `url_for()` for every internal link and static file. Use Jinja control flow with sensible variable names the user can wire to their Flask route.
- **CSS** - a new file per page (e.g. `static/css/profile.css`), loaded in the `head` block. Scope classes with a page prefix (`.profile-...`) so styles don't leak. Only styles shared by several pages go in `style.css`. No inline `<style>` tags.
- **JS** (only if needed) - vanilla, small and readable.

Inside the codebase, edit the files directly and list what changed. In a chat without file access, put each file in its own code block with its path at the top.

### 3. Integration note (1-3 lines)
Which Flask route renders it, what variables the template expects, and any sample data to replace.

## Scope

- Change only what was asked for. Don't touch other parts of the page.
- Don't implement a stub route unless the active task targets that step.
- Don't put database logic in templates or routes. If the data doesn't exist yet, use clearly marked sample data and say so.

## What to avoid

- **Generic/dated looks** - no default browser styles, no 2012-era bootstrap cards.
- **Code dumps without structure** - keep template, CSS, and JS separate.
- **Over-styling** - solid color over gradient, border over shadow. Restraint reads as quality.
- **Inconsistent spacing** - if card padding is 2rem in one place, use 2rem in the next.
- **Random color accents** - one primary accent, semantic colors for meaning, everything else neutral.
- **Clever-but-unclear UX** - a clearly-labeled button beats a mystery icon. In finance, trust matters more than cuteness.
- **Mobile afterthought** - use the existing 900px and 600px breakpoints. Stack cards on small screens and make wide tables scroll inside their own container.

## Handling ambiguity

If the request is under-specified ("design the reports page"), make reasonable assumptions and state them up front in the UI plan, one line each. Ask only when the answer genuinely changes the output, e.g. "Is this a standalone page or a modal?"

## A worked example of the right vibe

**Request:** "Design the add expense form"

**UI plan:**
- Standalone page at `/expenses/add`, one centered card matching the sign-in page
- Fields: amount (large, prominent), category (pill selector), date (defaults to today), note (optional)
- Primary action "Add expense"; cancel is a subtle `.btn-ghost`
- Amount field gets a ₹ prefix and tabular-nums

**Template:** `templates/add_expense.html`, extends `base.html`.

**CSS:** `static/css/add_expense.css` for the new pill selector; reuses `.form-group`, `.form-input` and `.btn-submit`.

**JS:** none needed - the pills are styled radio buttons.

That's the shape - concrete, consistent with the stack, visually restrained, and immediately usable.