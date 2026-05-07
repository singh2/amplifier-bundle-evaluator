# Amplifier Evaluator Bundle Design — Experiments & Self-Eval Addendum

> **Addendum to:** `docs/plans/2026-04-14-evaluator-bundle-design.md` (the v1.0 design)
>
> **Companion:** `docs/plans/2026-05-05-evaluator-bundle-experiments-and-self-eval-implementation.md` (forthcoming)
>
> This document is **additive**. The original design's surfaces, contracts, and architecture remain valid. References of the form *(DESIGN L###)* and *(IMPL L###)* point to the v1.0 plan files.

## Goal

Extend the Evaluator with five capabilities the v1.0 design did not cover, while preserving every contract the v1.0 facade promised:

1. **Experiment framework** — vary `{orchestrator_model × generator_model × judge_model}` as independent dimensions and run a matrix of variant cells against the same scenarios. The user gesture is "I want to compare GPT-5.5 + gpt-image-2 + Claude vs Claude + nano-banana + Gemini," authored as a YAML manifest in the target repo, executed by one recipe.
2. **Prompt-aware drill-down dashboard** — capture the SUT prompt and judge prompt for every (scenario × variant) cell, surface them as hover/click affordances, and add a fifth "Variant Matrix" view (scenarios × variants).
3. **Self-evaluating dashboard quality** — anti-pattern catalog enforced by the reporter as a pre-flight check, plus a 12-criterion `AESTHETIC_RUBRIC.md` the dashboard can be evaluated against by feeding the rubric into the bundle's own `evaluate.yaml` facade. The Evaluator eats its own dog food.
4. **Ambient discovery (the primary discovery path).** When a user says "how should I evaluate this?" / "come up with an eval strategy" / "did the new model actually help?" / "what should I try next?" in any conversation, the model proactively pulls the Evaluator in — without the user knowing the framework exists. Implemented through three pieces: trigger phrases in the always-on awareness file, strong WHEN/PROACTIVE language in every agent's `meta.description`, and an agent-loadable `eval-strategy` skill that loads methodology into the current session (mirrors the `crusty-old-engineer`, `brainstorming`, `systematic-debugging` pattern).
5. **Explicit user-invocable entry-point** — a `/evaluate` slash command that smart-routes to the right recipe based on what's in the target repo. Complementary to ambient discovery, used when the user knows they want to run evals.

The companion `amplifier-bundle-improvement-loop` remains the home for auto-research / ratchet loops / convergence guards / SUT mutation. This addendum stops short of that boundary by design.

## Background

### What changed since v1.0

- **New model launches** (GPT-5, GPT-5.5, Claude 4-7, Gemini 2.5 Pro, Gemini 3.1 Pro Preview, GPT-Image-2) created an immediate need to compare model triples. The v1.0 design treated model selection as a single value per role; the practical need is a matrix.
- **A peer-bundle survey** (infographic-builder, nanoppt, diagram-beautifier, presentation-builder) surfaced several mature patterns worth lifting:
  - nanoppt's declarative `eval/config.yaml` with first-class `suts:` registry and explicit `orchestrator_model` separate from `generation_model` *(adopted as default model-triple shape)*
  - diagram-beautifier's two-judge cross-vendor adversarial pair with `|G − C| > 1` bias flag *(adopted as the bias-detection convention)*
  - infographic-builder's `triple_comparison_viewer.py` with Same-Family / Adversarial / Cross-Vendor toggle UX *(adopted as the multi-judge UI pattern)*
  - presentation-builder's `verdict-gate.py` mechanical override of LLM verdicts on deterministic-check failure *(adopted as the anti-pattern enforcement pattern)*
- **Design intelligence consolidation** from awesome-design-md (Sentry, Vercel, ClickHouse, Cohere DESIGN.md exemplars), the local `no-ai-slop` skill, and Leonxlnx/taste-skill produced an enforceable 24-pattern Anti-Pattern Catalog and a 12-criterion Dashboard Aesthetic Rubric.
- **Foundation-expert consultation** locked in the user-invocable-skill entry-point shape and confirmed the bundle's includability story (composition contract additions only — no structural restructure).

### Gaps in v1.0 this addendum closes

| v1.0 plan reference | Reality | Addendum disposition |
|---|---|---|
| DESIGN L325–329 *promises* "Dispatches to the judge agent N times with different model configurations, aggregates by majority vote" for `multi-jury.yaml` and "Dispatches specialized critic agents in parallel" for `adversarial-critics.yaml` | IMPL L1749–1808 specify both as single `delegate_to: evaluator:judge` calls with embedded prompts that *describe* fan-out. No actual iteration; no parallel dispatch. | **Fulfill** the v1.0 design intent. Re-author both strategy recipes with real `foreach` over jury_models / critic-roles, real aggregation. |
| DESIGN L331–351 reserves a System Under Test Hook with options A (`agent`), B (`recipe`), C (`command`) | IMPL L1693–1697 declare `run-sut` as a step **without `delegate_to`**. The slot is reserved; no dispatcher exists. | **Fill** the reserved slot. Implement `type: recipe` first, then `agent`, then `command`. |
| DESIGN L468–479 Open Question #4: *"Should the jury strategy support a 'sample' mode where only a subset of scenarios get the full jury treatment?"* | Open since v1.0 | **Supersede.** Experiment manifests can declare scenario subsets per cell. The "sample mode" question dissolves into the manifest schema. |
| IMPL L1278–1324 (Round Results schema) and L1343–1359 (Judge Output Contract) | Per-scenario rows have `verdict`, `overall_score`, `dimensions[]` with justification + evidence — but no `sut_prompt` or `judge_prompt` fields | **Add** prompt-capture fields. Hover affordance is a downstream consumer. |
| IMPL Task 20 (L1853–1893) prescribes `design/DESIGN.md` §1–§8 with §8 = Accessibility | No anti-pattern catalog; no enforcement loop in the reporter | **Add** §9 Anti-Pattern Catalog. Keep §8 Accessibility unchanged. Add a reporter pre-flight step. |
| DESIGN L462–466 Dashboard Testing checks HTML validity, data accuracy, four-view rendering | Aesthetic quality is asserted (DESIGN L212: *"the dashboard must be genuinely well-designed, not a functional afterthought"*) but not measured | **Add** `design/AESTHETIC_RUBRIC.md` with 12 weighted criteria. Self-eval loop runs the bundle's own facade against the bundle's own dashboard. |
| `behaviors/evaluator.yaml:28` references `git+https://github.com/anthropics/amplifier-bundle-evaluator@main` for the skills source | Wrong organization. Bundle is local/microsoft, not anthropics. | **Fix.** Change to bundle-relative reference (`"evaluator:skills"`). |

### Boundary discipline (re-affirmed)

The companion `amplifier-bundle-improvement-loop` remains the future home for ratchet loops, convergence guards, plateau detection, and SUT mutation. This addendum stops short:

- `experiment-proposer` **proposes**, never **executes**. It ranks candidate experiments by expected information gain; the user accepts or rejects via approval gate.
- `run-experiment` matrices are **explicit and user-authored** (a YAML manifest), never inferred from prior rounds.
- No auto-revert, no plateau detection, no prompt-bloat guard, no automatic SUT mutation in this bundle.
- The facade output contract gains `experiment_id` and `variant_id` so the future loop can act on richer signal — but acting on it is not this bundle's job.

The relevant v1.0 deferral language (DESIGN L7, L323, L397, L411, L440) remains correct and unchanged.

## Approach

### Decision principles

1. **Additive only.** No existing surface is removed or renamed. The five `evaluator:*` agent names, the `recipes/api/evaluate.yaml` facade, the `eval/` directory convention, and the four dashboard views all remain valid.
2. **Mechanism not policy.** Variant content (which models, which scenarios, which adversarial pairings) lives in the *target repo's* `eval/experiments/`. The schema and the runner live in the bundle. The bundle does not know about specific model names.
3. **Fulfill before extend.** Wire fan-out for real in the existing strategy recipes before adding any new strategy. Implement `run-sut` for real before adding new SUT types.
4. **Two discovery paths, both first-class.** *Ambient discovery* is the primary path: the model proactively pulls the Evaluator in when conversational triggers fire ("how should I evaluate this?", "did the new model help?"). *Explicit invocation* via `/evaluate` is the deterministic backup for users who know they want to run evals. Pattern lifted from `crusty-old-engineer` (agent-loadable strategy skill) and `design-intelligence` (agents discoverable via strong meta.descriptions).
5. **Eat your own dog food.** The Evaluator's dashboard is itself a creative-output artifact. Score it with the framework's own facade, against an aesthetic rubric, on every release.

### Foundation-expert decisions (adopted)

| # | Question | Decision |
|---|---|---|
| 1 | Where does "point at any repo and run" live? | User-invocable skill `/evaluate` that orchestrates the existing recipes (peer pattern: `/code-review`, `/mass-change`) |
| 2 | How do target repos declare evals? | The presence of `eval/rubric.yaml` IS the declaration. `eval/config.yaml` is the per-repo adapter. No separate frontmatter, no separate adapter file. |
| 3 | Non-bundle repos | `repo-scanner`'s file-reading order already degrades gracefully. Add one explicit "no bundle.md" paragraph for `pyproject.toml` / `package.json` / `Cargo.toml` / `go.mod` projects. No new agent. |
| 4 | Where do experiment manifests live? | In the target repo's `eval/experiments/*.yaml`. Bundle provides schema (`docs/EXPERIMENT_FORMAT.md`) and runner (`recipes/run-experiment.yaml`). |
| 5 | Foundation include URI | Keep `git+https://github.com/microsoft/amplifier-foundation@main` unchanged. Pin to a tag at v1.x release time. |
| 6 | Includability into other bundles | Current shape is structurally correct. Tighten by trimming `evaluator-awareness.md` and adding a `COMPOSITION.md` documenting stable surface. |

## Architecture

### Surfaces summary

**New (9):**
- `agents/experiment-proposer.md` — 6th stable agent name (Composition Contract 1 extended)
- `skills/evaluate/SKILL.md` — user-invocable slash command (explicit discovery path)
- `skills/eval-strategy/SKILL.md` — agent-loadable methodology skill (ambient discovery path)
- `recipes/run-experiment.yaml` — matrix runner
- `docs/EXPERIMENT_FORMAT.md` — manifest schema
- `docs/COMPOSITION.md` — stable-surface contract for downstream bundles
- `design/AESTHETIC_RUBRIC.md` — 12-criterion dashboard self-eval
- `tests/fixtures/sample-project/` — end-to-end fixture
- `design/DESIGN.md §9 Anti-Pattern Catalog` (additive section, leaves §8 Accessibility intact)

**Modified (9):**
- `recipes/api/evaluate.yaml` — input contract additive bump to v1.1.0
- `recipes/strategies/multi-jury.yaml` — real fan-out over `jury_models`
- `recipes/strategies/adversarial-critics.yaml` — real fan-out over critic roles
- `recipes/run-evals.yaml` — `run-sut` step gains a dispatcher
- `agents/{repo-scanner,rubric-designer,scenario-generator,judge,reporter,experiment-proposer}.md` — all six agent `meta.description` fields hardened with strong WHEN/PROACTIVE language so the LLM dispatcher reaches for them automatically (pattern: `crusty-old-engineer`'s description, `brainstorming`'s "MUST use" language)
- `agents/repo-scanner.md` — non-bundle-repo paragraph
- `agents/reporter.md` — Variant Matrix view, hover-prompt, anti-pattern pre-flight, self-eval loop
- `context/evaluator-awareness.md` — re-authored as a ~22-line trigger-phrase + delegation map (not a thin pointer; the awareness file *teaches* the dispatcher when to invoke evaluator capabilities). Composes safely into parent bundles' sessions while remaining proactive.
- `behaviors/evaluator.yaml` — fix wrong-org skills source URL
- `docs/OUTPUT_SCHEMAS.md` — `experiment_id` / `variant_id` columns, prompt-capture fields, default model triple in config

### Bundle structure (delta from DESIGN L66–103)

```
amplifier-bundle-evaluator/
├── agents/
│   ├── experiment-proposer.md             # NEW — 6th stable agent
│   └── ... (5 existing agents)
├── skills/
│   ├── evaluate/SKILL.md                  # NEW — user-invocable (explicit path)
│   ├── eval-strategy/SKILL.md             # NEW — agent-loadable (ambient path)
│   └── ... (2 existing skills)
├── recipes/
│   ├── run-experiment.yaml                # NEW — matrix runner
│   └── ... (existing recipes)
├── docs/
│   ├── EXPERIMENT_FORMAT.md               # NEW — manifest schema
│   ├── COMPOSITION.md                     # NEW — stable surface for downstream
│   └── ... (existing docs)
├── design/
│   ├── AESTHETIC_RUBRIC.md                # NEW — 12-criterion self-eval rubric
│   └── DESIGN.md                          # MODIFIED — adds §9
└── tests/
    └── fixtures/sample-project/           # NEW — end-to-end fixture
```

## Components

### Agent 6: `evaluator:experiment-proposer`

**Role:** Reasoning — given the latest scorecard and any open questions about the SUT, propose a ranked list of candidate experiments by expected information gain.

**Input:** Path to `eval/scorecard.csv`, optional path to a recent `eval/rounds/round-NN/results.yaml`, optional user-stated focus area (e.g., "we just got access to GPT-5.5", "narrative-coherence dimension is plateauing").

**Output:** A YAML block conforming to `docs/EXPERIMENT_FORMAT.md`, with 3–7 ranked candidate experiments. Each candidate carries: `id`, `hypothesis` (one sentence), `expected_signal` (which dimensions/scenarios should move), `variants[]` (model triples to compare), `cost_estimate` (cells × scenarios × judges), and `priority` (info-gain rank).

**Key behaviors:**
- Reads scorecard and finds dimensions with high variance across rounds (worth probing) or sustained plateaus (worth swapping a model).
- Proposes adversarial pairings — never lets a candidate's judge family equal its generator family.
- Caps each proposal at the lesser of N=10 cells or user's stated cost budget.
- Always proposes at least one candidate that holds two axes constant and varies a third (clean ablation).
- **Hard boundary:** never modifies SUT prompts, never executes a proposal, never claims convergence. Ranks and stops.

### Skill: `evaluator:evaluate` (user-invocable)

**Role:** Smart-router. The single human-facing entry-point.

**Frontmatter:** `user_invocable: true`, no auto-trigger keywords (the skill never auto-fires when included by another bundle).

**Detection logic:**

| Target repo state | Skill dispatches to |
|---|---|
| `eval/` does not exist OR `eval/rubric.yaml` missing | `recipes/define-evals.yaml` (3-stage with approval gates) |
| `eval/rubric.yaml` exists, no `eval/experiments/` | `recipes/run-evals.yaml` (foreach over scenarios) |
| `eval/experiments/<manifest>.yaml` specified by user (`/evaluate experiments/foo.yaml`) | `recipes/run-experiment.yaml` |
| User passes explicit strategy override (`/evaluate --strategy adversarial-critics`) | `recipes/api/evaluate.yaml` directly with overrides |

**User gestures supported:**
- `/evaluate` — auto-detect mode
- `/evaluate experiments/2026-05-claude-vs-gpt.yaml` — run a specific experiment
- `/evaluate --define` — force the define flow even if `eval/` exists
- `/evaluate --strategy multi-jury --judge-models gpt-5,claude-opus-4-7,gemini-3.1` — direct facade call

**Composition discipline:**
- Never silently fires on session start (no auto-trigger).
- Composes safely into other bundles' sessions: a `presentation-builder` user gets `/evaluate` as a slash command for evaluating their presentation-builder bundle.
- Skill body carries the detailed routing logic for the explicit path; ambient routing lives in the awareness file and the `eval-strategy` skill.

### Skill: `evaluator:eval-strategy` (agent-loadable, ambient discovery path)

**Role:** Methodology consultant. Loads evaluation methodology into the current session when the model is helping a user think through *how to evaluate something* — not running an existing eval, but reasoning about rubrics, scenarios, judges, and bias mitigation in conversation. Mirrors the `crusty-old-engineer` / `brainstorming` / `systematic-debugging` pattern: the agent loads the skill via `load_skill()` when it recognizes the conversational shape, then uses the loaded methodology to ask better questions and propose better next steps.

**Frontmatter:**

```yaml
---
name: eval-strategy
description: |
  Use when the user asks broad questions about HOW to evaluate something —
  "come up with an eval strategy", "what dimensions matter for X", "is this a
  good rubric", "how do I know if my agent is improving", "should I use
  multi-jury or single-judge here". Loads evaluation methodology into the
  current session so the agent can reason about rubric design, scenario
  coverage, judge selection, and bias mitigation in conversation.

  Pairs with delegation: after using this skill to think through strategy,
  delegate to evaluator:repo-scanner for actual scanning, evaluator:rubric-
  designer for rubric authorship, or recommend /evaluate for execution.

  Don't use for: running existing evals (use /evaluate), specific bug
  diagnosis (use systematic-debugging), or pure code review (use code-review).
---
```

**Body sections:**
1. **When this skill is loaded** — conversational shapes that indicate "user is thinking about evals"
2. **Methodology essentials** — distilled from `context/methodology.md` and `skills/eval-methodology/SKILL.md`: justification-before-score, adversarial-model selection, 60/25/15 scenario split, bias mitigation table, calibration targets
3. **Decision aids** — when single-judge vs jury vs adversarial-critics; when input-fairness mode (prescriptive/loose/independent) matters; how to pick model triples
4. **Hand-off pattern** — once the user has a sense of strategy, recommend the concrete next step (delegate to repo-scanner, run /evaluate, write an experiment manifest)
5. **Anti-patterns** — common mistakes the agent should help the user avoid (same-family judging, narrow scenario coverage, vague rubric definitions)

**NOT user-invocable.** This skill is loaded via `load_skill()` by the model when the awareness file or agent dispatcher recognizes the conversational shape.

**Composition discipline:**
- Loads only the methodology — does not execute anything, does not write files
- Hand-off to recipes/agents is explicit (the skill recommends, the user/agent invokes)
- Composes safely into parent bundles' sessions: when a `presentation-builder` user asks "how should I evaluate my deck?", the model loads `eval-strategy`, walks them through it, and can dispatch the relevant evaluator agents

### Strengthening agent `meta.description` for ambient discovery

The v1.0 agent descriptions describe *what* each agent does. That is sufficient for explicit delegation, but the LLM dispatcher needs strong *when* language to reach for them automatically. All six agents (the v1.0 five plus `experiment-proposer`) get `meta.description` lifts following the pattern of `crusty-old-engineer` ("Use when: …") and `brainstorming` ("MUST use this before any creative work…").

**Pattern:**

```yaml
# Before (v1.0 — explicit-only)
description: |
  Discovery — scans the repo and proposes structured understanding.

# After (v1.1 — ambient-aware)
description: |
  **Use PROACTIVELY** when the user wants to evaluate any project for the
  first time, when they ask "how should I evaluate this?", "what should we
  measure?", "set up evals for this", or when starting any conversation
  about scoring/quality/regressions on a repo without an existing eval/
  directory. Scans the project (bundle, configs, README, agents, tests,
  recent commits) and proposes 5-8 quality dimensions, failure modes, and
  recommended judge strategy. Output is the basis for rubric authorship.
```

Each of the six agents receives a similar lift — strong trigger phrases, "Use PROACTIVELY when…" / "MUST be used when…" framing, examples of the user-utterance shapes that should fire the agent. The descriptions are part of the discovery contract (see Contract 7 below).

### Reporter changes

`agents/reporter.md` gains three responsibilities additive to the four-view spec at IMPL L1606–1610:

1. **Fifth view: Variant Matrix.** Rendered when the round has more than one variant (i.e., came from `run-experiment.yaml`). Rows = scenarios, columns = variants. Each cell = score badge + verdict pill + thumbnail of SUT output (if visual). Hover any cell → tooltip showing the SUT prompt that fed that variant. Click any cell → drill into Case Inspector with judge justification + evidence + judge prompt.
2. **Multi-judge toggle (additive to Case Inspector).** When more than one judge ran, the Case Inspector exposes a Same-Family / Adversarial / Cross-Vendor toggle (pattern lifted from `infographic-builder/eval/triple_comparison_viewer.py`). The current judge's verdict is highlighted; switching the toggle re-renders justifications without a page reload.
3. **Pre-flight against the Anti-Pattern Catalog.** Before emitting `dashboard.html`, the reporter applies the 24-rule catalog from `design/DESIGN.md §9` to its own intended output. Detected violations emit findings to a `dashboard-preflight.json` sidecar; if any blocking violation is present, the dashboard generation halts and surfaces the findings instead.

## Data Flow

### Flow 4: Run Experiment

```
1. User invokes /evaluate experiments/<manifest>.yaml
   └─→ Skill detects experiment manifest, dispatches to recipes/run-experiment.yaml
2. run-experiment.yaml loads manifest, expands variant matrix
3. foreach cell in matrix:
   └─→ Build context overrides: orchestrator_model, generator_model, judge_model
   └─→ Call recipes/api/evaluate.yaml with overrides
   └─→ Receive (round_number, scenarios, dimension_scores, prompts, ...)
   └─→ Append row to scorecard.csv with experiment_id + variant_id columns
4. After all cells complete, reporter regenerates dashboard.html
   └─→ Detects multi-variant round, renders Variant Matrix view as default tab
5. Return aggregate report: per-variant overall scores, dimension comparisons, divergence flags
```

### Flow 5: Dashboard Self-Evaluation

```
1. After dashboard.html is regenerated, the bundle runs:
   └─→ recipes/api/evaluate.yaml with rubric_path=design/AESTHETIC_RUBRIC.md
   └─→ system_under_test=evaluator's own dashboard.html (file path)
   └─→ judge=cross-vendor (different from any model in the experiment)
2. Score must be ≥ 4.0 on the 12 weighted criteria
3. If < 4.0, the dashboard build is flagged in CI; fix-or-document required before release
```

## Data Model

### Experiment manifest (`eval/experiments/*.yaml`)

```yaml
# eval/experiments/2026-05-claude-vs-gpt.yaml
id: 2026-05-claude-vs-gpt
hypothesis: "GPT-5.5 + gpt-image-2 produces higher visual_quality than Claude + nano-banana when judged by Gemini"

baseline:
  orchestrator_model: claude-opus-4-7
  generator_model: nano-banana
  judge_model: gpt-5

variants:
  - id: opus-nano-gemini
    judge_model: gemini-2.5-pro
  - id: gpt55-gptimg2-claude
    orchestrator_model: gpt-5.5
    generator_model: gpt-image-2
    judge_model: claude-opus-4-7
  - id: opus-gptimg2-gemini
    generator_model: gpt-image-2
    judge_model: gemini-2.5-pro

adversarial: true       # enforce judge_family != generator_family for every cell
repeats: 1              # cells per variant (raise for variance sampling)
scenarios:              # optional — default is all
  - scenario-01-internet-history
  - scenario-02-data-platform

budget:
  max_cells: 10         # halts if matrix would exceed
  max_judge_calls: 50
```

### `eval/config.yaml` extension

Adds a top-level `default_models:` block (additive — backward-compatible with v1.0 configs):

```yaml
default_models:
  orchestrator_model: claude-opus-4-7
  generator_model: nano-banana
  judge_model: gpt-5

# Existing fields unchanged: judge:, system_under_test:, reporting:
```

When a config has both `default_models` and a v1.0 `judge.model`, `judge.model` takes precedence (preserving v1.0 semantics).

### Per-scenario result extension (extends IMPL L1278–1324)

```yaml
round:
  experiment_id: 2026-05-claude-vs-gpt        # NEW (null for non-experiment rounds)
  variant_id: gpt55-gptimg2-claude            # NEW (null for non-experiment rounds)
  config:
    orchestrator_model: gpt-5.5               # NEW
    generator_model: gpt-image-2              # NEW
    judge_model: claude-opus-4-7              # already present in v1.0 as judge_model
    judge_strategy: single                    # already present
  results:
    - scenario_id: scenario-01-internet-history
      sut_prompt: |                           # NEW — captured prompt that fed the SUT
        ...
      judge_prompts:                          # NEW — one per dimension
        content_accuracy: |
          ...
        narrative_coherence: |
          ...
      # existing fields unchanged: verdict, overall_score, dimensions[], output_path
```

### Scorecard CSV columns (extends IMPL L1330–1339)

New columns appended to the existing header (additive — readers tolerant of missing columns continue to work):

```
round,scenario_id,scenario_name,verdict,overall_score,d1,d2,...,dN,
  experiment_id,variant_id,orchestrator_model,generator_model,judge_model
```

## Recipes

### `recipes/run-experiment.yaml` (new)

**Inputs:** `experiment_path` (required, path to manifest), `repo_path` (required), `dry_run` (optional, prints planned matrix without executing).

**Stages:** Single-stage `experiment-execution` with three steps:

1. `load-and-validate` — reads manifest, expands matrix, applies budget caps, applies adversarial-pairing constraint. Outputs the expanded cell list.
2. `evaluate-cells` — `foreach` cell, calls `recipes/api/evaluate.yaml` with `model_overrides` derived from cell's `{orchestrator_model, generator_model, judge_model}`. Captures per-cell facade output.
3. `aggregate-and-report` — passes all cell results to `evaluator:reporter` for Variant Matrix dashboard regeneration. Returns experiment summary (best variant per dimension, divergence flags, cost actuals).

No approval gates — experiment manifests are explicit user authorship, so they're already approved at write time.

### `recipes/api/evaluate.yaml` v1.1.0 (additive contract bump)

v1.0 inputs: `repo_path`, `rubric_path`, `scenarios_path`, `strategy`. All preserved.

**Added optional inputs (any combination):**

- `orchestrator_model: <string>` — overrides the SUT orchestrator model for this run
- `generator_model: <string>` — overrides any image/artifact generator model for this run
- `judge_model: <string>` — overrides the judge model (or, for jury, becomes the *first* jury model)
- `model_overrides: <dict>` — opaque pass-through dict for any future axes; merged into context
- `experiment_id` and `variant_id: <string>` — pass-through identifiers stamped onto the result row and CSV. Null when called outside `run-experiment.yaml`.

**Output contract additions:** `result.experiment_id`, `result.variant_id`, `result.config.orchestrator_model`, `result.config.generator_model`. Existing fields (`overall_score`, `verdict`, `dimension_scores`, `delta_vs_previous`, `artifacts.*`) unchanged.

**Versioning rule:** the v1.0 contract is preserved verbatim. Callers pinned to v1.0 keep working. Callers that want experiment context use the new fields. Future facade contract changes that break v1.0 callers require a v2.0 bump and a parallel-deployed facade for migration.

### Strategy fan-out (fulfilling DESIGN L325–329)

**`recipes/strategies/multi-jury.yaml`:** rewritten from a single `delegate_to: evaluator:judge` (IMPL Task 17) into a recipe with two stages:

1. `parallel-jury-scoring` — `foreach` `jury_model in jury_models`, dispatch one `evaluator:judge` call per model, capture per-judge JSON output. Independent dispatches; the recipe waits for all to complete.
2. `aggregate-jury-verdict` — single `evaluator:judge` invocation in aggregator role, given all per-judge outputs, applies the configured aggregation method (`majority_vote` | `mean_with_variance_flag` | `weighted` per `eval/config.yaml`). Flags any dimension with cross-judge variance > 1.0 as `high_variance: true`.

**`recipes/strategies/adversarial-critics.yaml`:** rewritten similarly. Two stages:

1. `parallel-critic-roles` — `foreach` critic role in `[fact-checker, consistency-auditor, quality-assessor]`, dispatch `evaluator:judge` per role with role-specific prompt. Independent dispatches.
2. `synthesize-findings` — aggregator pass that merges severity-rated findings from each critic into rubric scores. The synthesis prompt enforces "explanation before score" per finding.

### `run-sut` dispatcher (fulfilling DESIGN L331–351)

IMPL Task 15's `run-sut` step gains a `delegate_to`. Implementation order:

1. **`type: recipe` (first)** — dispatcher delegates to a thin sub-recipe `recipes/internal/run-sut-recipe.yaml` that calls the user-specified recipe via `recipes()` tool with the scenario as context. Output captured to `rounds/round-NN/outputs/scenario-NN/`.
2. **`type: agent` (second)** — dispatcher invokes `delegate(agent=<sut_agent_name>, instruction=<scenario_prompt>)` with model overrides applied. Output captured the same way.
3. **`type: command` (third)** — dispatcher invokes a shell command via `bash` with strict timeout (per scenario `timeout_seconds`, default 300). Output captured from stdout. **Subject to security review** before merge — arbitrary command execution is the riskiest SUT type.

All three types **capture the full prompt** that was given to the SUT into the result row's `sut_prompt` field, regardless of dispatcher type.

## Skills

### `skills/evaluate/SKILL.md` (new — user-invocable)

**Frontmatter:** `name: evaluate`, `description: Evaluate any repo with the Amplifier Evaluator framework — auto-detects whether to define new evals, run existing ones, or execute an experiment manifest`, `user_invocable: true`, no `disable_model_invocation` (keep the skill auto-discoverable in the skills visibility list when the bundle is composed in).

**Body sections:**
1. **Detection rules** — the matrix from §Components above
2. **Slash command syntax** — supported user gestures
3. **What runs where** — explicit dispatch table to underlying recipes
4. **Composition discipline** — how the skill behaves when included by another bundle (never auto-fires)
5. **Examples** — three worked invocations: cold start (no `eval/`), routine round, experiment run

**Why a skill, not a recipe or agent:** recipes are prescriptive flows; the user-invocable skill is the right place for "look around, then dispatch the right flow." Agents are LLM-decided invocations; the user wants a deterministic gesture (`/evaluate`). See foundation-expert decision #1.

## Error Handling

Extends DESIGN §Error Handling (L377–396) with three new failure modes:

### Experiment cell failures

A single cell failure (e.g., judge timeout, SUT crash, budget overflow) does **not** halt the experiment. The cell is marked `verdict: ERROR` with `error_class: <class>`, the matrix continues. The reporter renders ERROR cells with a distinct visual treatment (status-error purple from DESIGN.md §1) and excludes them from aggregate scoring.

### Prompt capture failures

If `sut_prompt` or `judge_prompt` cannot be captured (older SUT type, dispatcher edge case), the field is set to the empty string. The dashboard hover affordance shows "—" instead of the prompt; the cell is otherwise valid.

### Anti-pattern catalog blocking violations

The reporter pre-flight emits findings at three severities: `info` (cosmetic), `warn` (should fix), `block` (halts dashboard generation). Block-severity findings include: `box-shadow` on >50% of containers, banned gradient backgrounds, generic CTA copy, decorative blob/wave SVG. The reporter writes `dashboard-preflight.json` and a stub `dashboard.html` with the findings inline; the user fixes the rubric/template/data and re-runs.

## Composition Contracts (additive to original)

### Contract 1 (extended): Stable Agent Names

The original five names (DESIGN L401–411) are unchanged and stable. **One name added.**

```
evaluator:repo-scanner          # v1.0 stable
evaluator:rubric-designer       # v1.0 stable
evaluator:scenario-generator    # v1.0 stable
evaluator:judge                 # v1.0 stable
evaluator:reporter              # v1.0 stable
evaluator:experiment-proposer   # v1.1 stable (new)
```

The future `amplifier-bundle-improvement-loop` may delegate to any of the six. Adding a 7th name in a future minor version is allowed; renaming or removing any of these six is a major-version break.

### Contract 2 (preserved): Facade Recipe

`recipes/api/evaluate.yaml` v1.0 input/output preserved. v1.1 additions are optional inputs and additive output fields. v1.0 callers continue to work unchanged.

### Contract 6 (new): Stable Skill Surface

Two skills, two surfaces:

**`skills/evaluate/SKILL.md` (user-invocable)** — slash-command surface is stable:
- `/evaluate` always means "evaluate the current target repo"
- `/evaluate <experiment-path>` always means "run this experiment manifest"
- `/evaluate --define` always means "force the define flow"
- `/evaluate --strategy <name>` always means "direct facade call with this strategy"

**`skills/eval-strategy/SKILL.md` (agent-loadable)** — `name: eval-strategy` is stable. The skill is loaded via `load_skill(skill_name="eval-strategy")` by the model when conversational triggers fire. The trigger phrases that should fire it (the `description:` field's WHEN clauses) are part of the contract — composing bundles can rely on the agent reaching for this skill on the documented prompts.

Body internals of both skills (detection rules, dispatch tables, methodology depth) may change without notice. Composing bundles depend on the surface (slash-command syntax for `/evaluate`, skill name + trigger phrases for `eval-strategy`), not the body internals.

### Contract 7 (new): Ambient Discovery Surface

The Evaluator is discoverable through *conversational triggers*, not just explicit invocation. The discovery surface is composed of three pieces, each of which is part of the stable contract:

1. **`context/evaluator-awareness.md` trigger map.** The always-on awareness file maps user-utterance shapes to evaluator capabilities (e.g., `"how should I evaluate this?" → load_skill('eval-strategy') + delegate to evaluator:repo-scanner`). The set of documented trigger phrases is stable across v1.x; the routing-target on the right-hand side is also stable (an agent name change is a breaking contract change).

2. **Agent `meta.description` WHEN clauses.** Every `evaluator:*` agent's frontmatter description includes "Use PROACTIVELY when…" / "MUST be used when…" language with concrete user-utterance examples. The LLM dispatcher reads these descriptions in the agents list; strong WHEN language is what triggers automatic invocation. The set of documented trigger phrases per agent is stable; minor wording adjustments are not.

3. **`eval-strategy` skill description.** The skill's `description:` is the third leg — when the model is in "thinking through evals" mode, this skill loads to provide methodology. The description's WHEN clauses are part of the contract.

Together, these three pieces define the *ambient* path: the user never has to know `/evaluate` exists. They ask a question, the model recognizes the shape, the right capability fires.

This contract is what makes the Evaluator behave like `crusty-old-engineer`, `brainstorming`, or the `design-intelligence:*` agent constellation — capabilities the model reaches for proactively because their descriptions teach the dispatcher when to reach.

### Composition discipline for downstream bundles

New top-level doc `docs/COMPOSITION.md` enumerates:
- Stable agent names (six) with their meta.description WHEN clauses
- Stable facade recipe (`recipes/api/evaluate.yaml` v1.x)
- Stable user-invocable skill (`skills/evaluate/SKILL.md` v1.x slash-command surface)
- Stable agent-loadable skill (`skills/eval-strategy/SKILL.md` v1.x trigger phrases)
- Stable awareness-file trigger map (`context/evaluator-awareness.md` v1.x)
- Stable schemas (`docs/RUBRIC_FORMAT.md`, `docs/EXPERIMENT_FORMAT.md`, the Round Results YAML and Scorecard CSV shapes in `docs/OUTPUT_SCHEMAS.md`)
- Versioning policy: minor for additive changes, major for breaking changes; v1.0 callers must continue to work through v1.x.

`evaluator-awareness.md` is re-authored as a ~22-line trigger-phrase + delegation map — short enough to compose into a parent bundle's session without context pollution, but rich enough to teach the dispatcher when to reach for evaluator capabilities (foundation-expert #6b updated: thinness AND teaching, not thinness alone).

## Testing Strategy

Extends DESIGN §Testing Strategy (L442–466) with three new test classes:

### Aesthetic Rubric self-evaluation

The bundle's CI runs `recipes/api/evaluate.yaml` against the bundle's own latest `dashboard.html`, with `rubric_path=design/AESTHETIC_RUBRIC.md` and a cross-vendor judge model. The dashboard must score ≥ 4.0 overall AND ≥ 3.0 on every individual dimension (no hard-gate failures). Score < 4.0 fails CI. This catches design regressions automatically.

### Fixture-driven integration test

`tests/fixtures/sample-project/` contains a tiny synthetic SUT (a `recipe` that emits deterministic output), a `rubric.yaml` (5 dimensions, 100% weights), 3 scenarios, and a single-cell experiment manifest. The integration test drives `recipes/api/evaluate.yaml` end-to-end against this fixture and asserts: round results YAML conforms to schema, scorecard CSV has expected columns, dashboard HTML is valid HTML5, prompt capture is non-empty for every (scenario × judge) pair.

The current 11 tests are static structural checks (file-existence, frontmatter shape). This is the first test that **runs the framework end-to-end**. It is the gate for any future Wave 1 implementation work.

### Experiment matrix reproducibility

Same manifest must produce structurally identical matrices across runs (same cell IDs, same expansion order, same budget application). The test loads `tests/fixtures/sample-project/eval/experiments/test-matrix.yaml` twice via `run-experiment.yaml` step 1 (`load-and-validate`) and asserts the cell list is byte-identical.

## Open Questions

### Closed by this addendum

- **OQ #4** (DESIGN L476): jury cost / sample mode → superseded by experiment manifests with optional scenario subsets.
- **OQ #6** (DESIGN L479): DESIGN.md creation as a separate task → already answered in v1.0 (created in-bundle); this addendum extends `design/DESIGN.md` rather than displacing it.

### Carried forward unchanged

- **OQ #1** (DESIGN L470): Chart.js vs lighter alternatives. Still open. The Variant Matrix view does not require chart libraries (it's an HTML table); decision can stay deferred.
- **OQ #2** (DESIGN L472): SUT timeout for image-gen workflows. Now **partially actionable** — the `run-sut` `type: command` dispatcher needs a per-scenario `timeout_seconds`. Default 300s; per-scenario override in scenario YAML.
- **OQ #3** (DESIGN L474): scenario versioning across rounds. Still open. The experiment manifest declares which scenarios it consumes, but if scenarios mutate between manifest authorship and execution, longitudinal comparison is still tricky.
- **OQ #5** (DESIGN L478): dashboard auto-refresh on new rounds. Still open.

### New questions raised by this addendum

1. **Experiment-proposer prioritization heuristic.** Information gain is a slogan; the actual heuristic needs to be specified. Resolved direction: pure info-gain ranking (variance, plateau, coverage gaps, adversarial gaps, user focus), cost reported but not weighted. Open: weight calibration after real-world use.
2. **Resume-from-cell after partial failure.** Resolved: idempotent by default — re-running a manifest skips successful cells. `--force-rerun` flag re-executes everything.
3. **`type: command` SUT security model.** Resolved: opt-in `system_under_test.allow_command: true` flag in `eval/config.yaml`. Without it, the runner refuses. One-line decision per project; matches how Amplifier modes treat dangerous tools.
4. **AESTHETIC_RUBRIC.md location.** Resolved: `design/AESTHETIC_RUBRIC.md` (alongside `DESIGN.md`). It is design intent, not data schema.
5. **Model-value resolution chain for terse manifests.** Resolved: variant cell → manifest `baseline:` → `eval/config.yaml` `default_models:` → hard error. Never silently default. Run log records resolution source per cell so old manifests stay readable.
6. **Trigger-language calibration for ambient discovery.** The agent `meta.description` WHEN clauses and the awareness file's trigger map need real-world calibration. Too-aggressive triggers cause the model to surface evaluator capabilities for irrelevant questions; too-cautious triggers cause the user to have to type `/evaluate` even when the conversation clearly wanted ambient discovery. Open: how to measure trigger precision/recall once the bundle is in real use? Possible approach — log every ambient invocation with the user-utterance shape and a "useful?" flag the user can mark; tune the descriptions when miss rate or false-positive rate exceeds a threshold.

---

*End of addendum. Companion implementation plan (forthcoming): `docs/plans/2026-05-05-evaluator-bundle-experiments-and-self-eval-implementation.md` — Tasks 22 through ~40, picking up where the v1.0 implementation plan ended at Task 21.*