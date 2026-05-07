# Dashboard Aesthetic Rubric

The Evaluator's dashboard is itself a creative-output artifact. It is graded by the framework's own facade against this rubric on every release.

- **Total weight:** 100% across 12 criteria
- **Verdict thresholds:** PASS ≥ 4.0 · MARGINAL 3.0–3.9 · FAIL < 3.0
- **Hard caps:** see end of file

## Dimensions

| # | Criterion | Weight | 5 (excellent) | 3 (marginal) | 1 (failing) |
|---|---|---|---|---|---|
| 1 | Information density / signal-to-chrome ratio | 12% | Every pixel earns its place; ≥70% viewport is data, ≤30% chrome | Some breathing-room slack but readable | Mostly chrome, padding, decoration; dashboard feels empty |
| 2 | Numeric typography & tabular alignment | 12% | All scores in mono with `tnum`; decimals + signs vertically aligned; sort-stable | Mono used but numbers don't column-align | Proportional digits; misaligned columns |
| 3 | Status-color system rigor | 10% | 4 status colors used consistently with 10% bg + 30% border; never as large fills | Status used but inconsistent (e.g., pass is sometimes blue) | Status colors absent, overloaded, or used decoratively |
| 4 | Hierarchy via type, not color | 10% | Size + weight carry hierarchy; color reserved for status | Hierarchy works but mostly via color | All same size/weight, distinguished only by hue |
| 5 | Hover & focus affordances | 8% | Every interactive cell shows hover shift + visible focus ring (2px); cursor reflects state | Hover present, focus weak | No hover/focus; can't tell what's clickable |
| 6 | Side-by-side comparison legibility | 10% | Variant columns visually distinct; deltas inline (+0.3 green); diff highlighting subtle but unmissable | Side-by-side works but deltas hard to find | Columns blur together; can't compare without scrolling |
| 7 | Table density without claustrophobia | 8% | Row height 32-40px; horizontal `divide-y` only (no row borders); zebra optional and subtle | Tables work but over-bordered or over-padded | Bordered cells everywhere, or rows too tight to read |
| 8 | Accent restraint | 8% | One brand accent + status colors; no decorative gradients | Accent used 2-3 places where status would be more honest | Multiple competing accents; gradient backgrounds |
| 9 | Empty / loading / error states designed | 6% | All three states present; loading uses layout-shaped placeholders; empty uses typography not illustrations | Two of three present | Generic spinner; empty = blank; errors = stack traces |
| 10 | Card-vs-divider discipline | 6% | Cards used only for top-level summary tiles where elevation is functional; tables/details use `divide-y` and `border-t` | Some over-carded sections | Everything in nested cards; "card soup" |
| 11 | Cross-screen consistency | 5% | Header/nav/footer/tab-bar identical pixel-for-pixel across all views; same icon stroke, same column-header treatment | Minor drift across views | Each view looks like a different designer's work |
| 12 | Anti-slop reflex (no banned patterns from DESIGN.md §9) | 5% | Zero of the 24 banned patterns present | 1-2 minor `warn`-severity occurrences | 3+ banned patterns OR any `block`-severity |

## Hard caps

These caps apply regardless of weighted score:

- **Score ≤ 3** if any of dimensions {1, 4, 5, 6, 12} fall below 3.
- **Score ≤ 2** if more than one of those falls below 3 in the same view.
- **Cross-screen consistency = 1** if any view has different border treatment, icon stroke, or palette than the canonical (Round Detail) view.

## Self-evaluation procedure

On every release (or any time `dashboard.html` is regenerated for evaluation purposes), the bundle's CI runs:

```yaml
# Pseudocode
recipe: evaluator:recipes/api/evaluate.yaml
inputs:
  repo_path: <bundle root>
  rubric_path: design/AESTHETIC_RUBRIC.md
  scenarios_path: <synthesized — one scenario per dashboard view>
  judge_model: <cross-vendor — different from any model that produced this dashboard>
```

Result must score ≥ 4.0 overall AND ≥ 3.0 on every individual dimension. CI fails if either gate is missed; the build is blocked until fix-or-document is applied.

## Why this rubric exists

The v1.0 design (`design/DESIGN.md`) asserts at L212 that "the dashboard must be genuinely well-designed, not a functional afterthought." Without measurement, that assertion is unverifiable. This rubric is the measurement.

It is also a forcing function: the framework's own dashboard is reviewed by the framework's own facade. If the rubric does not produce reliable scores, the bundle's calibration is wrong — and that is itself a bug we want to surface.
