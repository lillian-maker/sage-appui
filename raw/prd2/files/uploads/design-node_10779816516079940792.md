---
version: alpha
name: Sage Desktop
description: Task-oriented editorial desktop studio unifying 5 triadic themes (palette × typography × 53 employee portraits), atmospheric floating chrome, hairline tonal elevation, WCAG AA/high-contrast accessibility, and Chromium 136+ CSS primitives.
colors:
  primary: "#111111"
  on-primary: "#ffffff"
  primary-hover: "#2b2b2b"
  brand: "#d5273c"
  unread: "#c8102e"
  on-brand: "#ffffff"
  canvas: "#fbfaf7"
  sidebar: "#f3f0ea"
  surface: "#ffffff"
  raised: "#f4f0e8"
  overlay: "#ece8e0"
  ink: "#111111"
  muted: "#4f4a43"
  faint: "#6b665e"
  border: "#dfd9ce"
  border-tertiary: "#ebe6dd"
  success: "#2e7d5b"
  warning: "#9a5b13"
  danger: "#b44949"
  dark-canvas: "#0e0d0c"
  dark-sidebar: "#161412"
  dark-surface: "#1a1815"
  dark-raised: "#221f1b"
  dark-overlay: "#2b2722"
  dark-ink: "#f3f0ea"
  dark-muted: "#bdb6aa"
  dark-primary: "#f3f0ea"
  dark-on-primary: "#111111"
  dark-brand: "#f25f71"
  dark-success: "#5bb98c"
  dark-warning: "#e0a458"
  dark-danger: "#f28b8b"
typography:
  display-lg:
    fontFamily: '"Manrope", "Noto Sans SC", -apple-system, BlinkMacSystemFont, sans-serif'
    fontSize: 28px
    fontWeight: 600
    lineHeight: 36px
    letterSpacing: -0.025em
    fontFeature: '"kern" 1, "liga" 1'
  headline-page:
    fontFamily: '"Manrope", "Noto Sans SC", -apple-system, BlinkMacSystemFont, sans-serif'
    fontSize: 20px
    fontWeight: 600
    lineHeight: 28px
    letterSpacing: -0.02em
    fontFeature: '"kern" 1, "liga" 1'
  headline-section:
    fontFamily: '"Manrope", "Noto Sans SC", -apple-system, BlinkMacSystemFont, sans-serif'
    fontSize: 16px
    fontWeight: 600
    lineHeight: 24px
    letterSpacing: -0.012em
  body-md:
    fontFamily: '"Manrope", "Noto Sans SC", -apple-system, BlinkMacSystemFont, sans-serif'
    fontSize: 14px
    fontWeight: 400
    lineHeight: 24px
  body-sm:
    fontFamily: '"Manrope", "Noto Sans SC", -apple-system, BlinkMacSystemFont, sans-serif'
    fontSize: 13px
    fontWeight: 500
    lineHeight: 20px
  caption-sm:
    fontFamily: '"Manrope", "Noto Sans SC", -apple-system, BlinkMacSystemFont, sans-serif'
    fontSize: 12px
    fontWeight: 400
    lineHeight: 18px
    letterSpacing: 0.01em
    fontFeature: '"tnum" 1'
  badge-xs:
    fontFamily: '"Manrope", "Noto Sans SC", -apple-system, BlinkMacSystemFont, sans-serif'
    fontSize: 11px
    fontWeight: 600
    lineHeight: 16px
    letterSpacing: 0.02em
    fontFeature: '"tnum" 1'
  mono-code:
    fontFamily: '"Cousine", ui-monospace, SFMono-Regular, Menlo, monospace'
    fontSize: 12px
    fontWeight: 400
    lineHeight: 19px
    fontFeature: '"tnum" 1'
rounded:
  control: 6px
  block: 10px
  card: 14px
  pill: 999px
spacing:
  xs: 4px
  sm: 8px
  md: 12px
  lg: 16px
  xl: 24px
  2xl: 32px
components:
  button-primary:
    backgroundColor: "{colors.primary}"
    textColor: "{colors.on-primary}"
    typography: "{typography.body-sm}"
    rounded: "{rounded.control}"
    padding: "{spacing.sm} {spacing.lg}"
  button-primary-hover:
    backgroundColor: "{colors.primary-hover}"
    textColor: "{colors.on-primary}"
  button-primary-dark:
    backgroundColor: "{colors.dark-primary}"
    textColor: "{colors.dark-on-primary}"
    typography: "{typography.body-sm}"
    rounded: "{rounded.control}"
  button-secondary:
    backgroundColor: "{colors.surface}"
    textColor: "{colors.ink}"
    typography: "{typography.body-sm}"
    rounded: "{rounded.control}"
    padding: "{spacing.sm} {spacing.lg}"
  badge-unread:
    backgroundColor: "{colors.unread}"
    textColor: "{colors.on-brand}"
    typography: "{typography.badge-xs}"
    rounded: "{rounded.pill}"
    padding: "{spacing.xs} {spacing.sm}"
  badge-brand:
    backgroundColor: "{colors.brand}"
    textColor: "{colors.on-brand}"
    typography: "{typography.badge-xs}"
    rounded: "{rounded.pill}"
    padding: "{spacing.xs} {spacing.sm}"
  card-static:
    backgroundColor: "{colors.surface}"
    textColor: "{colors.ink}"
    typography: "{typography.body-md}"
    rounded: "{rounded.card}"
    padding: "{spacing.lg}"
  card-raised:
    backgroundColor: "{colors.raised}"
    textColor: "{colors.muted}"
    typography: "{typography.body-sm}"
    rounded: "{rounded.block}"
    padding: "{spacing.md}"
  surface-canvas:
    backgroundColor: "{colors.canvas}"
    textColor: "{colors.faint}"
    typography: "{typography.caption-sm}"
  surface-sidebar:
    backgroundColor: "{colors.sidebar}"
    textColor: "{colors.muted}"
    typography: "{typography.body-sm}"
  surface-overlay:
    backgroundColor: "{colors.overlay}"
    textColor: "{colors.ink}"
    typography: "{typography.body-sm}"
  surface-border:
    backgroundColor: "{colors.border}"
    textColor: "{colors.ink}"
  surface-border-subtle:
    backgroundColor: "{colors.border-tertiary}"
    textColor: "{colors.ink}"
  surface-dark-canvas:
    backgroundColor: "{colors.dark-canvas}"
    textColor: "{colors.dark-ink}"
    typography: "{typography.body-md}"
  surface-dark-sidebar:
    backgroundColor: "{colors.dark-sidebar}"
    textColor: "{colors.dark-muted}"
    typography: "{typography.body-sm}"
  surface-dark-card:
    backgroundColor: "{colors.dark-surface}"
    textColor: "{colors.dark-ink}"
    rounded: "{rounded.card}"
    padding: "{spacing.lg}"
  surface-dark-raised:
    backgroundColor: "{colors.dark-raised}"
    textColor: "{colors.dark-muted}"
    rounded: "{rounded.block}"
    padding: "{spacing.md}"
  surface-dark-overlay:
    backgroundColor: "{colors.dark-overlay}"
    textColor: "{colors.dark-ink}"
    typography: "{typography.body-sm}"
  status-success:
    backgroundColor: "{colors.surface}"
    textColor: "{colors.success}"
    typography: "{typography.badge-xs}"
  status-warning:
    backgroundColor: "{colors.surface}"
    textColor: "{colors.warning}"
    typography: "{typography.badge-xs}"
  status-danger:
    backgroundColor: "{colors.surface}"
    textColor: "{colors.danger}"
    typography: "{typography.badge-xs}"
  status-dark-brand:
    backgroundColor: "{colors.dark-surface}"
    textColor: "{colors.dark-brand}"
    typography: "{typography.badge-xs}"
  status-dark-success:
    backgroundColor: "{colors.dark-surface}"
    textColor: "{colors.dark-success}"
    typography: "{typography.badge-xs}"
  status-dark-warning:
    backgroundColor: "{colors.dark-surface}"
    textColor: "{colors.dark-warning}"
    typography: "{typography.badge-xs}"
  status-dark-danger:
    backgroundColor: "{colors.dark-surface}"
    textColor: "{colors.dark-danger}"
    typography: "{typography.badge-xs}"
  rule-emphasis:
    backgroundColor: "{colors.surface}"
    textColor: "{colors.ink}"
    typography: "{typography.headline-section}"
  page-title-block:
    backgroundColor: "{colors.canvas}"
    textColor: "{colors.ink}"
    typography: "{typography.headline-page}"
  hero-title-block:
    backgroundColor: "{colors.canvas}"
    textColor: "{colors.ink}"
    typography: "{typography.display-lg}"
  code-block:
    backgroundColor: "{colors.raised}"
    textColor: "{colors.ink}"
    typography: "{typography.mono-code}"
    rounded: "{rounded.block}"
    padding: "{spacing.md}"
  dialog-modal:
    backgroundColor: "{colors.surface}"
    textColor: "{colors.ink}"
    typography: "{typography.body-md}"
    rounded: "{rounded.card}"
    padding: "{spacing.xl}"
  dialog-modal-dark:
    backgroundColor: "{colors.dark-surface}"
    textColor: "{colors.dark-ink}"
    typography: "{typography.body-md}"
    rounded: "{rounded.card}"
    padding: "{spacing.xl}"
  composer-box:
    backgroundColor: "{colors.surface}"
    textColor: "{colors.ink}"
    typography: "{typography.body-md}"
    rounded: "{rounded.card}"
    padding: "{spacing.md} {spacing.lg}"
  chat-user-bubble:
    backgroundColor: "{colors.sidebar}"
    textColor: "{colors.ink}"
    typography: "{typography.body-md}"
    rounded: "{rounded.card}"
    padding: "{spacing.md} {spacing.lg}"
  popover-menu:
    backgroundColor: "{colors.surface}"
    textColor: "{colors.ink}"
    typography: "{typography.body-sm}"
    rounded: "{rounded.block}"
    padding: "{spacing.sm}"
  action-dock:
    backgroundColor: "{colors.surface}"
    textColor: "{colors.ink}"
    typography: "{typography.body-sm}"
    rounded: "{rounded.card}"
    padding: "{spacing.md} {spacing.lg}"
  spacer-section:
    backgroundColor: "{colors.canvas}"
    textColor: "{colors.ink}"
    padding: "{spacing.xl} {spacing.2xl}"
---

# Sage Desktop Design System (2.7)

## Overview

Sage is a task-oriented executive desktop workstation for cross-border commerce, research, and multi-agent operations: a calm editorial studio where users delegate complex work, inspect grounded evidence, and approve consequential actions with zero ambiguity.

Its physical material reference (default **`fashion-editorial` / 时尚 · 编辑**) is an architectural monograph printed on Warm Alabaster stock (`#fbfaf7`) paired with Anodized Obsidian dark surfaces (`#0e0d0c`): disciplined margin cadence, hairline internal dividers instead of nested cages, high-contrast Graphite ink (`#111111`), and a restrained Crimson-Vermilion editorial signal (`#c8102e` unread / `#d5273c` brand accent / `#f25f71` dark brand) reserved strictly for active attention markers, risk cues, and unread counts.

Figma (`dnmr3E1NLP19pX3X3ZSRxo`, `Sage App 设计`) defines the functional floor and locked left navigation topology. This `DESIGN.md` (aligned with Google Stitch v0.4.0 and verified against `resolveSageStyleTokens('fashion-editorial', 'light' | 'dark')` by `test/product-app/desktop-design-md-sync.spec.ts`) is the normative token and craft contract.

## Colors

All color tokens live exclusively in [theme-tokens.ts](src/product/theme-tokens.ts) and [theme-paints.ts](src/product/theme-paints.ts); shipped stylesheets NEVER declare raw hex, `rgb()`, `hsl()`, or linear-gradient literals, and NEVER redeclare `--sage-*` variables outside the token owner.

### Semantic Palette (Default `fashion-editorial`)

- **Obsidian Graphite (`#111111`) / Pure Paper (`#ffffff`)**: Primary CTA fill (`primary`) and foreground (`on-primary`), stepping to Charcoal Hover (`#2b2b2b`) on pointer hover; in dark mode inverted cleanly to Warm Parchment (`#f3f0ea`) with Obsidian ink (`#111111`).
- **Editorial Crimson (`#d5273c`) / Vermilion Unread (`#c8102e`) / Dark Rose Signal (`#f25f71`)**: Brand accent and unread indicator reserved for high-salience markers, active badges, and editorial rules.
- **Warm Alabaster (`#fbfaf7`) / Linen Rail (`#f3f0ea`) / Pure Sheet (`#ffffff`) / Stone Raised (`#f4f0e8`) / Warm Sand (`#ece8e0`)**: Light tonal substrate ladder separating Level 0 canvas from Level 1 cards and nested controls.
- **Anodized Espresso (`#0e0d0c`) / Dark Rail (`#161412`) / Obsidian Card (`#1a1815`) / Warm Charcoal Raised (`#221f1b`) / Smoked Overlay (`#2b2722`)**: Hue-matched dark tonal ladder eliminating cold-navy bleed.
- **Botanical Pine (`#2e7d5b` / `#5bb98c`) · Amber Ochre (`#9a5b13` / `#e0a458`) · Terracotta Alert (`#b44949` / `#f28b8b`)**: Semantic status colors meeting WCAG AA across light and dark surfaces.

### Triadic 5-Theme System (Palette × Typography × 53 Employee Portraits)

Sage ships five complete triadic visual identities plus light/dark resolution (10 coherent surfaces; legacy `dark` stays only as a compatibility alias):

| Style ID | 中文名 | Canvas / Ink Character | Signature Accent | Paired Font Family | Paired 53-Expert Portrait Pack | Corner Identity (`--sage-radius`) |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `fashion-editorial` (default) | 时尚 · 编辑 | Warm alabaster `#fbfaf7` / Editorial charcoal `#0e0d0c` | Brand `#d5273c` / Unread `#c8102e` + Graphite `#111111` | `Manrope` + `Noto Sans SC` | `collage` (`assets/experts/themed-avatars/collage/`) | `10px` (tailored architectural editorial) |
| `sage` | 标准 · 稳重 | Crisp white `#ffffff` / Midnight navy `#0f151c` | Slate blue `#396397` / `#4a76ad` | `Manrope` + `Noto Sans SC` | `photo` (`assets/experts/themed-avatars/photo/`) | `14px` |
| `sharp-electric` | 新锐 · 电光 | Crisp white `#ffffff` / Deep violet-black `#0b0a14` | Electric indigo `#5b3df5` + Acid lime `#c6f432` | `Space Grotesk` + `Noto Sans SC` | `iso` (`assets/experts/themed-avatars/iso/`) | `18px` |
| `comfortable-legible` | 舒适 · 易读 | Paper white `#ffffff` / Pine-slate `#0c1416` | Deep teal `#0f5e6b` / `#2a7f8d` | `Atkinson Hyperlegible` + `Noto Sans SC` | `flat` (`assets/experts/themed-avatars/flat/`) | `12px` |
| `minimal-focus` | 极简 · 专注 | Pure paper `#ffffff` / Matte carbon `#0a0a0a` | Pure black `#111111` + Vermilion signal `#ff5b1f` | `Geist` + `Cousine` + `Noto Sans SC` | `line` (`assets/experts/themed-avatars/line/`) | `7px` |

### Tonal Hierarchy, Mixing & Contrast Rules

- **Primary Hover Discipline**: Solid primary CTAs (`.primary-button`, `.sg-button`, `.login-primary`, `.send-button`) MUST stay solid high-contrast on hover/press across all 5 themes via `color-mix(in oklab, var(--sage-primary) ...)` — NEVER revert to a pale `--sage-action-hover` wash.
- **Neutral User Bubbles**: Chat user bubbles use `--sage-bubble` / `--sage-ink` across all themes so conversation turns never compete with primary CTA buttons.
- **Perceptual Color Mixing (`in oklab`)**: All dynamic washes and translucent tints use `color-mix(in oklab, ...)` with an explicit solid fallback declared before `@supports` enhancement. Strictly ban `color-mix(in oklch, ...)` on neutrals or low-chroma greys (Chromium bug `565837690`).
- **Inverted-Border Ban**: `--sage-border-tertiary` and `--sage-divider-hairline` MUST ALWAYS stay visually quieter than `--sage-border` and `--sage-divider`.
- **WCAG AA + High-Contrast + Forced Colors**: Every active foreground/background pair across all 5 triadic themes AND the legacy `dark` compatibility alias (`DARK_MODE_STYLE`, ADR-0641) MUST meet `>= 4.5:1` for text/links/semantic indicators and `>= 3.0:1` for interactive borders (`border`, `brand-border`, `focus`, `field-border`). `@media (prefers-contrast: more)` elevates hairlines, borders, and opaque floating surfaces; `@media (forced-colors: active)` switches focus indicators to `outline: 2px solid Highlight` and preserves switches and status dots via system color tokens.

## Typography

Seven strict desktop font sizes at `standard` scale: `11 / 12 / 13 / 14 / 16 / 20 / 28 px` mapped 1:1 to Dynamic Type tokens `--sage-fs-xs / sm / body-sm / body / section / page / display` keyed on `:root[data-sage-text-scale="compact" | "standard" | "large" | "x-large"]` (persisted via `sage.settings.v1` `accessibility` family; `compact` = `10 / 11 / 12 / 12.5 / 14.5 / 18 / 25 px` with a `10px` floor; `large` = `12 / 13 / 14.5 / 16 / 18 / 22 / 30 px`; `x-large` = `13 / 15 / 16 / 18 / 20 / 25 / 34 px`). All 12 desktop stylesheets consume `var(--sage-fs-*)` exclusively with zero bare `font-size: Npx` literals outside avatar-initial frames (ratcheted by `desktop-design-scale.spec.ts`, ADR-0640). Under `large` and `x-large`, prose adopts unitless `1.5` leading, headings use `1.28–1.4`, and single-line controls unlock `height: auto; min-height: 36px` so scaled glyphs never clip vertically. Avatar initials inside circular/squircle frames scale proportionally with avatar size and sit outside text hierarchy. Per-theme Latin packs (`Manrope`, `Space Grotesk`, `Atkinson Hyperlegible`, `Geist` + `Cousine`) load via `SAGE_STYLE_FONT_CSS` ([fonts.ts](src/product/fonts.ts)) and yield whenever `data-font-style="serif"` is active.

- **Role & Optical Tracking Mapping**:
  - `28px` (`-0.025em`): Home greeting (`home-hero-title`), first-run display H1, KPI hero numerals.
  - `20px` (`-0.02em`): Every page H1 (`PageHeader`, settings pane H1).
  - `16px` (`-0.012em`): Section `<h2>`, card group titles, dialog headers.
  - `14px` (`0`): Body copy, chat markdown prose (NEVER apply negative letter-spacing to CJK body prose), primary buttons, sidebar top-level items.
  - `13px` (`0`): Page subtitles, secondary buttons, controls, compact descriptions, table cells.
  - `12px` (`+0.01em` for labels/meta): Technical metadata, helper lines, code blocks, segmented tabs, timestamps.
  - `11px` (`+0.02em`): Badges, keyboard hints, compact counts (`tabular-nums`).
- **CJK + Latin Optical Precision**:
  - Enable `font-kerning: normal` and `font-optical-sizing: auto` at `.sage-desktop`; apply `hanging-punctuation: first allow-end last` to prose and display titles.
  - Apply `text-box: trim-both cap alphabetic` to single-line controls (badges, tabs, buttons, sidebar rows, chips, menu items, page titles, avatar initials) so uppercase Latin and CJK glyphs center optically beside SVG icons. Never apply `text-box` to multi-line body paragraphs.
  - Apply `align-items: baseline` to mixed-size inline text rows (page title + count, KPI value + unit, task metadata, inbox heads) and `inline-flex; align-items: center; gap: 6px` to icon+label card headings.
  - Apply `font-variant-numeric: tabular-nums` to ALL counters, live timers (`.sage-tech-inline`), progress ratios (`.sage-tone-badge`), version ratios, tokens, quotas, prices, dates/times, citations, and tables.
  - Keep standard chat reading width capped at `72ch` (`780px` column; `96ch` / `1080px` in `wide` mode).

## Layout & Spacing

- **Plain Source-Ordered Cascade**: [styles.ts](src/product/app/desktop/styles.ts) composes sheets in deterministic source order (`base -> overhaul -> lifecycle -> sidebar -> ui -> shell [styles-mcp, styles-static-surface, styles-craft] -> workspace -> session -> session-editorial`) without `@layer` blocks.
- **Spacing Scale**: Strict 4px baseline grid: `4 / 8 / 12 / 16 / 24 / 32 px`. Inline controls gap `4–8px`; card padding `12–16px` (`var(--sage-density-card-padding)`); section gaps `24–32px`.
- **Shell, Viewport & Scroll Discipline**:
  - Lock document root (`html, body`) to `height: 100%; overflow: hidden; overscroll-behavior: none` so macOS rubber-banding never detaches the fixed title bar or bottom composer.
  - Apply `overscroll-behavior: contain` to all inner scroll containers (`.product-surface`, `.sidebar-primary`, `.conversation`, `.artifact-rail-scroll-body`, drawers, popovers, dialogs, reasoning bodies).
  - Standard left navigation rail: `256px` (locked category topology — never reorder or rename sidebar groups); narrow drawer threshold `1100px`; compact rail threshold `860px` (`52px` icon rail; `⌘\` expands).
  - Scroll stability: `scrollbar-gutter: stable` on primary scrolling regions; `.conversation` uses `scroll-behavior: auto` so programmatic stream-follow and history-prepend compensation stay `instant` without stutter, reserving `behavior: 'smooth'` strictly for explicit user click on the scroll-to-bottom pill.
  - Top-Line & Narrow/200% Zoom Discipline: On non-Home routes, `.shell-topline` stays sticky at `top: 0` (`flex-shrink: 0`) with a subtle `--sage-divider-hairline` bottom border and frosted `--sage-canvas` backdrop (opaque under `prefers-reduced-transparency` / `prefers-contrast`) while `.experts-page` / `.partition-page` own single-container flex scrolling (`flex: 1 1 auto; min-height: 0`) so scrolled cards never overlap status pills or spawn double scrollbars. Below `700px` (including `200%` zoom at `1280px`), `.sg-page-header-text` and `.sg-page-header-actions` reset `flex: 0 1 auto; width: 100%` so column stacking never inherits a `260px` vertical height void.

## Elevation & Depth

Use three distinct luminance/material layers without card-in-card borders or redundant shadows:

1. **Level 0 · Substrate Canvas (`--sage-canvas`, transparent chat turns)**: Reading flow, home empty canvas, open assistant replies, section wrappers separated solely by generous spacing and hairline rules.
2. **Level 1 · Tonal Resting Cards (`--sage-surface` & `--sage-raised`, `box-shadow: none`)**: Static list rows, workspace cards, expert cards, settings groups, chat trace disclosures. Separated by tonal contrast + crisp 1px outer border.
3. **Level 2 · Floating Atmospheric Glass (`backdrop-filter: blur(14px) saturate(1.12)`, `--sage-shadow`)**: Applied strictly to floating overlays (`.session-header`, `.sage-action-dock`, `.sage-side-chat-drawer`, `.composer-advanced-popover`, `.ws-card-menu`, command palette, popovers, dialogs). Always declare opaque `background: var(--sage-surface)` before `@supports` translucent `color-mix(in oklab, ...)` and revert to opaque under `prefers-reduced-transparency: reduce` and `prefers-contrast: more`.

## Shapes

Four discrete radius tokens govern every surface across all five themes (`ADR-0642` eliminates legacy `3px` square-box overrides):

- **Tier 1 · Controls (`6px`, `{rounded.control}`)**: Text inputs, selects, textareas, primary/secondary/ghost buttons, icon buttons, dialog close buttons, compact inline badges.
- **Tier 2 · Floating Menus, Popovers & Nested Blocks (`10px`, `{rounded.block}`)**: Context menus (`.small-menu`, `.usage-menu`, `.composer-slash-menu`, `.model-selector-menu`, `.composer-advanced-popover`, `.ws-card-menu`, `.sg-popover`), chat L1/L2 trace cards, code blocks, markdown table wrappers, reasoning disclosures, and the tactile `.send-button`.
- **Tier 3 · Elevated Dialogs, Composer & User Bubbles (`14px`, `{rounded.card}`)**: All modal, confirmation, and inline dialogs (`.sg-dialog`, `.settings-modal`, `.knowledge-dialog`, `.automation-dialog`, `.search-dialog`, `.mcp-form`, `.mcp-discard`, `.sg-kickoff-card`, `.usage-card[role="dialog"]`), `.sage-side-chat-drawer`, `.sage-action-dock`, `.small-menu.account-menu`, `.sg-account-menu`, main chat `.composer`, and user turn bubbles (`.sage-chat-user-bubble`, `.user-message > span`).
- **Tier 4 · Semantic Pills & Chips (`999px`, `{rounded.pill}`)**: Context entry chips (`.composer-entry`), prompt suggestion chips, scroll-to-bottom pill, steer button, citation chips, status badges, facet chips, and switches.

Theme-identity resting card corners consume `var(--sage-radius)` (`10px` `fashion-editorial` / `14px` `sage` / `18px` `sharp-electric` / `12px` `comfortable-legible` / `7px` `minimal-focus`), while elevated modal dialogs, main composer boxes, user chat bubbles (`14px`), floating menus (`10px`), and semantic pills (`999px`) preserve invariant architectural roundness across every theme.

## Components

- **Modal & Confirmation Dialog Anatomy (`ADR-0642`)**: Every modal and confirmation dialog (`.sg-dialog`, `.settings-modal`, `.knowledge-dialog`, `.automation-dialog`, `.mcp-form`, `.sg-confirm-dialog`, `.sg-kickoff-card`) uses `14px` rounded corners, `24px` outer padding, `1px solid var(--sage-border)` framing, atmospheric shadow (`--sage-shadow`), a structured header row (`padding-bottom: 12px; border-bottom: 1px solid var(--sage-divider-hairline)`), an `overscroll-behavior: contain` body, and a grounded right-aligned action footer (`padding-top: 12px; border-top: 1px solid var(--sage-divider-hairline)`) over a frosted optical-centered backdrop (`padding-bottom: 6vh`).
- **Action Hierarchy**: Maximum **one** solid primary button (`--sage-primary` / `--sage-primary-text`) per header/card section; secondary actions use outlined `--sage-surface` or quiet `.text-button` with unambiguous spacing (`gap: 8px`).
- **Action Dock & Trust Calibration (Wave 4 / ADR-0639)**: Urgent approvals, clarifications, estimate reviews, delivery acceptance, and quota pauses live inside `.sage-action-dock` with tone-matched `3px` left rule (`danger` / `warning` / `brand`), explicit textual risk badge (`risk.badgeLabel`) alongside queue counter (`第 1 / N 项`), visible `<Checkbox>` grant scopes, automatic focus entry on activation, synchronous `inFlightRef` double-click protection, and 2-step arming + visual action separation (`.control-actions--high-risk`) for `high`-risk operations. When tool results carry observed URLs, `CiteStrip` explicitly separates `已核验` (`data-cite-trust="verified"`) from `模型外链` (`data-cite-trust="unverified"`). Composer surfaces a first-class Plan toggle, resolved `resolveExpertToolPolicy` autonomy tier badge, fork-with-summary exit on locked experts, adaptive multiline message editing, inline plan step tuning, seller-readable MCP disclosures, secondary facet filters with unified clear-all across Tasks/Knowledge/Deliverables, and decoupled sidebar workspace fold chevrons.
- **Controls, Icons & Pickers**: Multi-option filters use underline tabs (`.page-tabs`) with full roving `handleTablistKeyDown` keyboard support or connected segments (`.sg-segmented`). Every UI glyph uses `<Icon>` SVG assets with size-compensated stroke weight (`12px: 2.0` / `14px: 1.75` / `16px: 1.6` / `>=18px: 1.5`) so small icons never look hair-thin next to text.
- **Sealed Multi-Theme Assets**: Built-in 53-expert avatars (`5 × 53 = 265` WebPs) and 5-theme OFL WOFF2 font binaries are build-sealed and served strictly by exact allowlist lookup under `dsh-app://app/assets/...`.

## Do's and Don'ts

- **Do** validate every static view, dialog, and live Chat turn across light and dark modes of `fashion-editorial` plus all five theme styles at `1440px`, `1024px`, and `800px`.
- **Do** keep `styles-static-surface.ts` (`< 260`), `styles-session.ts` (`< 240`), `styles-workspace.ts` (`< 240`), `ui/styles-craft.ts` (`< 220`), and every file in `desktop/` (`< 800`) under line budgets.
- **Do** preserve `outline: 2px solid transparent; box-shadow: 0 0 0 2px var(--sage-focus)` on `:focus-visible` (plus explicit `outline: 2px solid Highlight` under `forced-colors: active`) so keyboard focus renders a single crisp ring and survives high-contrast forced colors.
- **Do** guard every pointer scrub/drag with a dead-zone (`4px` mouse / `8px` touch), `hasPointerCapture` check, `onLostPointerCapture`, and `window.blur` cleanup.
- **Don't** mutate, reorder, or rename left sidebar navigation categories or lock-protected frozen admission manifests (`2026-11-26-billing-accounts-asset-admission.json`, `2026-11-26-billing-accounts-desktop-surface-map.json`).
- **Don't** hide non-`read` connection/error banners (`.desktop-read[data-desktop-read="blocked"|"unavailable"|"loading"]`) or silence failed mode switches.
- **Don't** apply `scroll-behavior: smooth` globally to `.conversation`, nest bordered cards inside bordered cards, ship orphan CSS classes, or write `color-mix(in oklch, ...)` on greyscale tones.
- **Don't** write API keys, tokens, or secrets into `DESIGN.md`, `assets/stitch-design-system/`, or any repository file.

## Motion, Interaction Feel & Resilience

- **Purposeful Deceleration & Native CSS Springs (D5)**: Unified `var(--sage-motion)` (`160ms cubic-bezier(0.22, 1, 0.36, 1)`) for opacity/color fades paired with calibrated native Chromium `linear()` springs (`240ms` dialog/popover/drawer entrance, `180ms` tactile press & switch knobs) and `@starting-style` + `allow-discrete` interruptible transitions. Never import runtime animation libraries or use `transition: all`.
- **Touch Tolerance & Progressive Rendering**: Interactive controls declare `touch-action: manipulation`; compact `<= 28px` icon/chip buttons expand effective hit-slop (`inset: -6px` via `::before`) to `>= 36px`, `@media (pointer: coarse)` raises targets to `44px`, narrow (`<= 760px`) tab/stage strips apply `scroll-snap-type: x proximity`, task rows use `content-visibility: auto`, tool tables preview the first 50 rows with full CSV export, and long markdown replies keep O(1) block-memoized streaming even with global `[1]..[N]` citations.
- **Zero-Idle-Frame Invariant (`sage-idle-render`)**: ZERO infinite CSS animations or autonomous `requestAnimationFrame` loops may run while idle (`productFrames <= 2` over 60s). Streaming pulse/blink stays gated strictly on `[data-executing="true"]`.
- **Hysteresis, Persistence & Continuity (Wave 3 / ADR-0638 + Closure / ADR-0642)**: Scroll anchoring uses dual thresholds (`48px` engage / `120px` release) with rAF-throttled scroll checks; sidebar hovercards use enter (`350ms`) + exit (`180ms`) hysteresis and `role="tooltip"`; page navigation preserves per-page scroll position; main persists window geometry atomically (`window-state.v1`, `0600`) with multi-display `workArea` clamping while per-matter unsent drafts, command recents, and sidebar fold state persist across both renderer reloads (`session-window-bag`) and full app cold restarts (`sage.settings.v1` `uiSession` family, zero `localStorage`); live streaming replies mount inside a deterministic `t{N}:answer` `.sage-node-slot` so settling into durable history reconciles DOM nodes in place without losing text selection; active sends surface an immediate `.pending-send-echo` status bubble, background outages retain readable transcripts in `stale-offline` read-only mode with automatic reconnect sync, >4s settling delays preserve streamed replies in `settling-stale` with an inline resync control, low-risk local toggles expose `data-pending="true"` optimistic feedback with refusal rollback, sidebar menus/modals obey a single mutually-exclusive `SidebarOverlay` FSM, and React `DesktopErrorBoundary` protects the renderer root.
- **Reduced Motion**: `@media (prefers-reduced-motion: reduce)` collapses transitions, animations, and smooth scrolling immediately.

## Voice & Content Strategy

- **User-First Framing**: Answer what happened, what it means for the user, and what single action follows. Keep copy direct, restrained, and concrete.
- **Zero Internal Jargon**: NEVER expose `Host`, `Matter`, `Session`, `Playbook`, `Trigger`, `Issue`, `Token`, `Qoder`, `matterRef`, `draftId`, `sessionId`, `requestId`, `playbookRef`, `回读`, or `投影` in visible user-facing text. Machine reason codes stay inside `data-reason` or collapsed `[data-tech-detail="true"]` blocks; write refusals route through `explainRefusal`.
- **Honest State Containers**: Every async, empty, or error surface renders via `StatePanel` or visible `.desktop-read` / `.shell-status` with explicit retry controls — never impersonate failures as empty lists or hide blocked banners.

## Architecture & Decision Registry

Authoritative specs, historical ADRs, Stitch design-system exports, and runtime gates remain linked from their single owners:

- Baseline architecture & gate table: [docs/architecture.md](../../docs/architecture.md), [ADR-0491](../../docs/adr/ADR-0491.md), [ADR-0542](../../docs/adr/ADR-0542.md), [ADR-0587](../../docs/adr/ADR-0587.md), [ADR-0589](../../docs/adr/ADR-0589.md).
- Static, session, Wave 1–4, Track 4 & Full-Closure craft specifications: [static surface spec](../../docs/specs/2026-12-01-static-shell-uiux-mece-upgrade-spec.md), [desktop reuse spec](../../docs/specs/2026-11-26-billing-accounts-desktop-reuse-spec.md), [full closure & Stitch redesign spec](../../docs/specs/2026-12-08-sage-full-closure-and-stitch-redesign-spec.md), [Figma alignment ADR-0631](../../docs/adr/ADR-0631.md), [Wave 1 ADR-0635](../../docs/adr/ADR-0635.md), [Wave 2 ADR-0636](../../docs/adr/ADR-0636.md), [Wave 2.5 ADR-0637](../../docs/adr/ADR-0637.md), [Wave 3 ADR-0638](../../docs/adr/ADR-0638.md), [Wave 4 ADR-0639](../../docs/adr/ADR-0639.md), [Track 4A ADR-0640](../../docs/adr/ADR-0640.md), [Track 4B ADR-0641](../../docs/adr/ADR-0641.md), [Full Closure & Stitch Dialog Redesign ADR-0642](../../docs/adr/ADR-0642.md), [UI/UX Waves Roadmap](../../docs/plans/2026-12-07-sage-uiux-craft-waves-plan.md), [Full Closure Execution Tickets](../../docs/plans/2026-12-08-sage-full-closure-and-stitch-redesign-tickets.md), [Stitch design assets](../../assets/stitch-design-system/README.md).
- Automated lint script: run `pnpm run design:lint` (wraps `npx --yes @google/design.md@0.4.0 lint apps/sage-shell/DESIGN.md`; kept outside offline `pnpm run gate` so local CI stays network-independent).
- Asset & bundle budget lineage: [ADR-0544](../../docs/adr/ADR-0544.md), [ADR-0545](../../docs/adr/ADR-0545.md), [ADR-0592](../../docs/adr/ADR-0592.md), [ADR-0599](../../docs/adr/ADR-0599.md), [ADR-0608](../../docs/adr/ADR-0608.md).
- Guardrail suites: `test/theme-tokens.spec.ts`, `test/style-matrix.spec.ts`, `test/theme-a2.spec.ts`, `test/product-app/desktop-design-scale.spec.ts`, `test/product-app/desktop-design-md-sync.spec.ts`, `test/product-app/desktop-static-surface-scale.spec.ts`, `test/product-app/desktop-copy-voice.spec.ts`, `test/product-app/desktop-orphan-classes.spec.ts`.
