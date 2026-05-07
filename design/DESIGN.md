# Evaluator Dashboard Design System

A data-dense developer tool aesthetic inspired by Sentry — dark theme, monospace scores, clear status colors, and information-rich layouts optimized for evaluation results.

---

## 1. Color Palette

### Foundation Colors

Dark theme tokens for all dashboard surfaces and text.

| Token               | Value     | Usage                              |
|---------------------|-----------|------------------------------------|
| `--bg-primary`      | `#1a1a2e` | Page background                    |
| `--bg-secondary`    | `#16213e` | Sidebar, navigation background     |
| `--bg-tertiary`     | `#0f3460` | Accent panels, highlighted regions |
| `--bg-surface`      | `#1f2940` | Cards, table rows, containers      |
| `--text-primary`    | `#e8e8e8` | Headings, body text                |
| `--text-secondary`  | `#a0a0b0` | Labels, descriptions               |
| `--text-muted`      | `#6b7280` | Timestamps, metadata               |
| `--border-default`  | `#2d3748` | Card borders, dividers             |
| `--border-focus`    | `#4a90d9` | Focus rings, active borders        |

### Semantic Status Colors

Each status has a solid color and a 10%-opacity background variant for badges and highlights.

| Token                  | Value     | Background Variant         | Usage          |
|------------------------|-----------|----------------------------|----------------|
| `--status-pass`        | `#10b981` | `rgba(16, 185, 129, 0.1)` | PASS verdict   |
| `--status-marginal`    | `#f59e0b` | `rgba(245, 158, 11, 0.1)` | MARGINAL verdict |
| `--status-fail`        | `#ef4444` | `rgba(239, 68, 68, 0.1)`  | FAIL verdict   |
| `--status-error`       | `#8b5cf6` | `rgba(139, 92, 246, 0.1)` | Error states   |

### Score Gradient

Continuous color mapping from score value to display color:

- **5.0** — `#10b981` (green) — Excellent
- **4.0** — `#34d399` (light green) — Good
- **3.0** — `#f59e0b` (amber) — Marginal
- **2.0** — `#f97316` (orange) — Below threshold
- **1.0** — `#ef4444` (red) — Failing

Interpolate linearly between these stops for intermediate values.

---

## 2. Typography

### Font Stack

| Role        | Font Family      | Fallback               |
|-------------|------------------|------------------------|
| Text        | Inter            | system-ui, sans-serif  |
| Scores/Data | JetBrains Mono   | monospace              |

### Size Scale

| Token         | Size  | Line Height | Usage                    |
|---------------|-------|-------------|--------------------------|
| `--text-xl`   | 24px  | 32px        | Page title               |
| `--text-lg`   | 18px  | 28px        | Section headings         |
| `--text-md`   | 14px  | 20px        | Body text, labels        |
| `--text-sm`   | 12px  | 16px        | Table cells, captions    |
| `--text-xs`   | 10px  | 14px        | Metadata, timestamps     |

### Special Tokens

| Token              | Definition           | Usage                         |
|--------------------|----------------------|-------------------------------|
| `--score-display`  | 32px / mono / bold   | Hero score numbers            |
| `--score-inline`   | 14px / mono / semibold | Inline scores in tables/text |

---

## 3. Layout & Spacing

### Grid System

- **Base unit**: 8px
- **Page padding**: 32px (4 units)
- **Card padding**: 24px (3 units)
- **Component gap**: 16px (2 units)
- **Max content width**: 1440px, centered

### Page Structure

```
┌──────────────────────────────────────────────────┐
│  Header: Project Name + Round Badge + Timestamp  │
├──────────────────────────────────────────────────┤
│  Tab Bar: [Overview] [Scenarios] [Dimensions]    │
├──────────────────────────────────────────────────┤
│                                                  │
│  Content Area                                    │
│  ┌────────────────────────────────────────────┐  │
│  │  (tab-specific content rendered here)      │  │
│  └────────────────────────────────────────────┘  │
│                                                  │
└──────────────────────────────────────────────────┘
```

### Summary Cards Layout

```
┌──────────┐  ┌──────────┐  ┌──────────┐  ┌──────────┐
│ Overall  │  │ Verdict  │  │  Delta   │  │ Scenarios│
│  Score   │  │  Badge   │  │ vs Prev  │  │  Count   │
│  4.2     │  │  PASS    │  │  +0.3    │  │  12/12   │
└──────────┘  └──────────┘  └──────────┘  └──────────┘
```

---

## 4. Components

### Score Badge

Rounded rectangle displaying a numeric score with color-coded background.

- **Shape**: `border-radius: 8px`
- **Padding**: `8px 16px`
- **Background**: Score gradient color at 10% opacity
- **Text**: Score value in `--score-display` font, colored with full score gradient
- **Border**: 1px solid score gradient color at 30% opacity

### Verdict Badge

Pill-shaped badge showing PASS, MARGINAL, or FAIL.

- **Shape**: `border-radius: 9999px` (full pill)
- **Padding**: `4px 12px`
- **Background**: Status color at 10% opacity
- **Text**: Verdict string in `--text-sm`, uppercase, `font-weight: 600`
- **Color**: Matching `--status-pass`, `--status-marginal`, or `--status-fail`

### Delta Indicator

Arrow with numeric change value showing score movement between rounds.

- **Positive**: `▲ +0.3` in `--status-pass` color
- **Negative**: `▼ -0.2` in `--status-fail` color
- **Neutral**: `— 0.0` in `--text-muted` color
- **Font**: `--score-inline`

### Data Table

Alternating-row table for scenario results and dimension scores.

- **Header row**: `--bg-secondary` background, `--text-secondary` text, `font-weight: 600`
- **Even rows**: `--bg-surface` background
- **Odd rows**: `--bg-primary` background
- **Hover state**: `--bg-tertiary` at 50% opacity, transition 150ms
- **Sort indicators**: `▲` / `▼` glyphs next to sortable column headers
- **Cell padding**: `12px 16px`
- **Border**: `1px solid --border-default` between rows

### Chart Container

Dark-theme Chart.js configuration for trend and radar charts.

- **Background**: `--bg-surface`
- **Border**: `1px solid --border-default`
- **Border radius**: `12px`
- **Padding**: `24px`
- **Grid lines**: `--border-default` at 40% opacity
- **Tick labels**: `--text-muted`, `--text-xs`
- **Dataset colors**: Use score gradient for data points
- **Tooltip**: `--bg-secondary` background, `--text-primary` text, `border-radius: 6px`

### Tab Bar

Horizontal tab navigation for switching between dashboard views.

- **Inactive tab**: `--text-secondary`, no border
- **Active tab**: `--text-primary`, `border-bottom: 2px solid --border-focus`
- **Hover**: `--text-primary`, transition 150ms
- **Tab padding**: `12px 20px`
- **Tab gap**: `0` (tabs are flush)
- **Container**: `border-bottom: 1px solid --border-default`

### Expandable Section

Collapsible section with chevron toggle for scenario details and justifications.

- **Header**: Flex row with title + chevron icon
- **Chevron**: `▶` when collapsed, `▼` when expanded, transition `transform 200ms ease`
- **Content**: Slide animation, `max-height` transition over 200ms
- **Padding**: Content area has `16px` top padding when expanded
- **Border**: `1px solid --border-default` around entire section

---

## 5. Depth & Elevation

Three shadow levels for layered UI elements.

| Level | Shadow                                    | Usage                     |
|-------|-------------------------------------------|---------------------------|
| 0     | none                                      | Flat elements, table rows |
| 1     | `0 1px 3px rgba(0, 0, 0, 0.3)`           | Cards, panels             |
| 2     | `0 4px 12px rgba(0, 0, 0, 0.4)`          | Dropdowns, modals         |
| 3     | `0 8px 24px rgba(0, 0, 0, 0.5)`          | Tooltips, popovers        |

---

## 6. Interaction & Motion

All transitions use `ease` timing function unless noted.

| Interaction            | Duration | Property                     |
|------------------------|----------|------------------------------|
| Tab switch             | 150ms    | `border-color`, `color`      |
| Row hover              | 150ms    | `background-color`           |
| Expand/collapse        | 200ms    | `max-height`, `transform`    |
| Chart tooltip          | 100ms    | `opacity`                    |
| Score change highlight | 2000ms   | `background-color` (pulse)   |

Score change highlight uses a keyframe pulse: brief flash of score gradient color at 20% opacity, then fade back to normal over 2000ms.

---

## 7. Responsive Behavior

| Breakpoint     | Layout                                              |
|----------------|-----------------------------------------------------|
| >= 1440px      | Full layout — side-by-side panels, full chart width |
| 1024 - 1439px  | Stacked panels — single column, full-width cards    |
| < 1024px       | Not supported — display minimum-width notice        |

At the stacked breakpoint, summary cards wrap to 2-per-row and charts fill full width.

---

## 8. Accessibility

- **Focus rings**: All interactive elements show `2px solid --border-focus` outline with `2px` offset on `:focus-visible`
- **Text labels**: Every color-coded element (badges, scores, deltas) includes a text label — never rely on color alone
- **Chart data table**: Every chart has an equivalent data table view toggled by a "View as table" button
- **Contrast ratios**: `--text-primary` on `--bg-primary` meets WCAG AA (minimum 4.5:1). `--text-secondary` on `--bg-primary` meets WCAG AA for large text (minimum 3:1)
- **Status colors**: All status colors (`--status-pass`, `--status-marginal`, `--status-fail`) are paired with text labels (PASS, MARGINAL, FAIL) so meaning is never conveyed by color alone

---

## 9. Anti-Pattern Catalog

The reporter pre-flights every dashboard against this catalog. Findings are emitted at three severities: `info` (cosmetic), `warn` (should fix), `block` (halts dashboard generation). Block-severity findings are listed in the Severity column.

Sources: local `no-ai-slop` skill, ui-studio aesthetic-brief, taste-skill anti-card / lila-ban rules, awesome-design-md best practices.

### UI element bans

| # | Pattern | Severity | Why |
|---|---|---|---|
| 1 | Rounded card + inner left-accent border | block | Outer curve fights inner vertical line; signature AI-dashboard slop |
| 2 | Uniform 16px+ radius on all containers | warn | Toy-like; destroys hierarchy variation |
| 3 | `box-shadow` on >50% of containers | block | Visual noise; obscures actual elevation hierarchy |
| 4 | ≥2 stacked `backdrop-filter: blur()` layers | warn | Cumulative blur kills legibility |
| 5 | Stock gradient backgrounds (purple→blue, pink→orange, teal→green) | block | The single most-trained AI-image bias; reads as default-template |
| 6 | Heavy drop-shadows for elevation in dark theme | warn | Shadows fail on dark — use surface-color stepping |
| 7 | Bright saturated large color fills | warn | Accents must be small (2px top-border, dot, 6-10% opacity tag) |
| 8 | Generic 3-column equal-width feature grid | warn | Asymmetric or count≠3 |
| 9 | Decorative blob/wave SVG illustrations | block | No information content; pure chrome |
| 10 | Mixed icon libraries / outlined+filled mixed | warn | One library, one stroke weight, one fill style |
| 11 | Emoji used as UI icons | block | Hard ban — Radix/Phosphor/Lucide SVG only |
| 12 | Skeleton/spinner generic loaders | warn | Use layout-shaped skeletons or 200-300ms fade-in |

### Typography bans

| # | Pattern | Severity | Why |
|---|---|---|---|
| 13 | Inter / Roboto / system-ui as the brand voice | warn | Default fonts read as "I gave up" |
| 14 | Serif fonts in software UI body text | warn | Banned for dashboards; use Geist/Inter + JetBrains/Geist Mono |
| 15 | Proportional digits in tabular data | block | Numbers must use `font-feature-settings: 'tnum'` for column alignment |
| 16 | Justified body text on narrow widths | warn | Ragged-right reads better |

### Composition bans

| # | Pattern | Severity | Why |
|---|---|---|---|
| 17 | Centered hero when DESIGN_VARIANCE > 4 | warn | Split / left-content + right-asset / asymmetric whitespace |
| 18 | Generic card containers at high density | warn | At VISUAL_DENSITY > 7 use `divide-y` / `border-t` / negative space |
| 19 | Saturated colors at full saturation on dark bg | warn | Vibrate; desaturate accents ~20% |
| 20 | `h-screen` for hero sections | block | iOS Safari layout-jump; use `min-h-[100dvh]` |
| 21 | Flex percentage math for grids | warn | Use CSS Grid |
| 22 | Predictable section order (hero → 3-col → testimonials → 3-tier pricing → CTA) | warn | Order by user narrative |

### Copy bans

| # | Pattern | Severity | Why |
|---|---|---|---|
| 23 | Generic CTAs ("Get Started", "Learn More", "Try It Free") | block | Action+outcome required ("View 12 scenarios", "Download scores.json") |
| 24 | Buzzwords ("seamless", "powerful", "supercharge", "next-gen") | warn | Specific measurable claims only |

### Pre-flight workflow

The reporter agent's pre-flight (Task 37) runs these 24 checks against the planned dashboard.html before emitting it. For each `block`-severity finding, the reporter:

1. Writes findings to `<round_dir>/dashboard-preflight.json` with line/element context
2. Emits a stub `dashboard.html` containing only the findings list (no false dashboard)
3. Surfaces a clear next-step message: "Fix the X block-severity findings, then re-run."

`warn` and `info` findings are recorded but do not halt generation.
