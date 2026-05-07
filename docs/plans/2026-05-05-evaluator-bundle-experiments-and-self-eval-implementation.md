# Amplifier Evaluator Bundle — Experiments & Self-Eval Implementation Plan

> **Execution:** Use the subagent-driven-development workflow to implement this plan.

**Goal:** Extend the Evaluator with the experiment framework (model-matrix variants), prompt-aware drill-down dashboard, anti-pattern enforcement, dashboard self-evaluation, and a user-invocable `/evaluate` entry-point — all additive to the v1.0 contracts.

**Architecture:** Additive only. The five existing `evaluator:*` agent names, the `recipes/api/evaluate.yaml` facade contract (bumped to v1.1.0 additively), the `eval/` directory convention, and the four v1.0 dashboard views all remain valid. One new agent (`experiment-proposer`), one new user-invocable skill (`/evaluate`), one new recipe (`run-experiment.yaml`), and modifications to existing surfaces.

**Tech Stack:** Amplifier bundle framework (markdown agents, YAML behaviors/recipes), markdown skills with `user_invocable: true` frontmatter, markdown context files, YAML schema definitions.

**Design doc:** `docs/plans/2026-05-05-evaluator-bundle-experiments-and-self-eval-design.md`

**Continuation:** Tasks 22 through 40, picking up where the v1.0 implementation plan ended at Task 21 (`docs/plans/2026-04-14-evaluator-bundle-implementation.md`).

**Locked-in design decisions:**

| # | Decision |
|---|---|
| 1 | Experiment-proposer ranks by pure information gain. Cost is reported but not weighted. |
| 2 | `run-experiment` is idempotent by default — re-running a manifest skips successful cells. `--force-rerun` flag re-executes everything. |
| 3 | `type: command` SUT requires opt-in `system_under_test.allow_command: true` in `eval/config.yaml`. |
| 4 | `AESTHETIC_RUBRIC.md` lives in `design/` alongside `DESIGN.md`. |
| 5 | Model-value resolution chain: variant cell → manifest `baseline:` → `eval/config.yaml` `default_models:` → hard error. Never silently default. |

---

## File Structure (All Files To Create or Modify)

```
amplifier-bundle-evaluator/
├── bundle.md                                  # unchanged
├── behaviors/
│   └── evaluator.yaml                         # MODIFY (Task 22) — fix wrong-org skills source
├── agents/
│   ├── repo-scanner.md                        # MODIFY (Task 24) — non-bundle-repo paragraph
│   ├── reporter.md                            # MODIFY (Task 34, 37) — Variant Matrix view + pre-flight
│   └── experiment-proposer.md                 # NEW (Task 38)
├── recipes/
│   ├── api/evaluate.yaml                      # MODIFY (Task 28) — additive v1.1.0 contract
│   ├── run-evals.yaml                         # MODIFY (Task 29) — run-sut dispatcher
│   ├── strategies/
│   │   ├── multi-jury.yaml                    # MODIFY (Task 30) — real fan-out
│   │   └── adversarial-critics.yaml           # MODIFY (Task 31) — real fan-out
│   ├── run-experiment.yaml                    # NEW (Task 32)
│   └── internal/
│       └── run-sut-recipe.yaml                # NEW (Task 29) — sub-recipe for type:recipe SUTs
├── skills/
│   └── evaluate/SKILL.md                      # NEW (Task 39) — user-invocable
├── context/
│   └── evaluator-awareness.md                 # MODIFY (Task 23) — trim to ~15 lines
├── design/
│   ├── DESIGN.md                              # MODIFY (Task 35) — add §9 Anti-Pattern Catalog
│   └── AESTHETIC_RUBRIC.md                    # NEW (Task 36)
├── docs/
│   ├── EXPERIMENT_FORMAT.md                   # NEW (Task 25)
│   ├── COMPOSITION.md                         # NEW (Task 26)
│   └── OUTPUT_SCHEMAS.md                      # MODIFY (Task 27) — experiment fields, prompt capture
└── tests/
    └── fixtures/
        └── sample-project/                    # NEW (Task 33) — end-to-end fixture
            ├── eval/
            │   ├── rubric.yaml
            │   ├── config.yaml
            │   ├── scenarios/
            │   │   ├── scenario-01.yaml
            │   │   ├── scenario-02.yaml
            │   │   └── scenario-03.yaml
            │   └── experiments/
            │       └── test-matrix.yaml
            ├── synthetic-sut.yaml             # tiny recipe acting as SUT
            └── README.md
```

---

### Task 22: Fix wrong-org reference in `behaviors/evaluator.yaml`

**Files:**
- Modify: `behaviors/evaluator.yaml`

**Step 1: Replace the wrong-org skills source URL**

The current behavior file at line 28 references `git+https://github.com/anthropics/amplifier-bundle-evaluator@main` for the skills source. This is wrong — the bundle is not under the `anthropics` org. The skills live inside this same bundle, so the reference should be bundle-relative.

Open `behaviors/evaluator.yaml` and replace the existing `tool-skills` block with:

```yaml
tools:
  - module: tool-skills
    source: git+https://github.com/microsoft/amplifier-module-tool-skills@main
    config:
      skills:
        - "evaluator:skills"
```

The `"evaluator:skills"` reference resolves to this bundle's own `skills/` directory via foundation's namespace mechanism (the namespace comes from `bundle.name` in `bundle.md`).

**Step 2: Verify**

Run: `python3 -c "import yaml; b = yaml.safe_load(open('behaviors/evaluator.yaml')); assert any(t.get('module') == 'tool-skills' and 'anthropics' not in str(t) for t in b.get('tools', [])), 'wrong-org reference still present'; print('OK')"`

Expected: `OK`

Run: `grep -n anthropics behaviors/evaluator.yaml || echo "no anthropics references"`

Expected: `no anthropics references`

**Step 3: Commit**

```bash
git add behaviors/evaluator.yaml && git commit -m "fix: correct wrong-org skills source URL in evaluator behavior"
```

---

### Task 23: Trim `context/evaluator-awareness.md` to ~15 lines

**Files:**
- Modify: `context/evaluator-awareness.md`

**Step 1: Replace the existing file content**

The current 32-line awareness file lists internal recipe paths and detailed routing logic. When this bundle is composed into another bundle's session (e.g., `presentation-builder` includes evaluator), all that detail becomes domain noise polluting the parent session's context. The detailed routing belongs inside the `/evaluate` skill body (Task 39); this awareness file should be a thin pointer only.

Replace the entire contents of `context/evaluator-awareness.md` with:

````markdown
# Evaluator Available

This session has the Amplifier Evaluator framework composed in.

When the user asks to **"evaluate"**, **"set up evals"**, **"run evals"**, or wants quality scoring, dashboards, or longitudinal tracking — direct them to type `/evaluate`, or delegate to the appropriate evaluator agent:

- `evaluator:repo-scanner` — discovery, propose dimensions
- `evaluator:rubric-designer` — propose a rubric
- `evaluator:scenario-generator` — build a coverage matrix
- `evaluator:judge` — score outputs against a rubric
- `evaluator:reporter` — generate dashboards and scorecards
- `evaluator:experiment-proposer` — propose ranked experiments to try (model swaps, prompt variants)

Eval artifacts live in `<project>/eval/`. The framework auto-detects what's there and dispatches accordingly.
````

**Step 2: Verify**

Run: `wc -l context/evaluator-awareness.md`

Expected: ≤ 18 lines

Run: `grep -c "^- " context/evaluator-awareness.md`

Expected: `6` (the six agent bullets)

**Step 3: Commit**

```bash
git add context/evaluator-awareness.md && git commit -m "refactor: trim evaluator-awareness to thin pointer for composability"
```

---

### Task 24: Add non-bundle-repo guidance to `agents/repo-scanner.md`

**Files:**
- Modify: `agents/repo-scanner.md`

**Step 1: Add a new H3 subsection after the existing reading-order section**

The repo-scanner's file-reading order (bundle/configs → README → agents → context → tests → existing eval/ → recent commits) already degrades gracefully for non-bundle repos because items 3–4 simply skip when absent. Add an explicit subsection so the agent's instructions are unambiguous when no `bundle.md` is present.

Locate the H3 section that describes the reading order in `agents/repo-scanner.md` (around lines 43–51 per the v1.0 plan). Add the following H3 immediately after it:

````markdown
### When the project has no `bundle.md`

Use these signals instead, in this order:

1. **Build/manifest files** — `pyproject.toml`, `package.json`, `Cargo.toml`, `go.mod`, `requirements.txt`. These tell you the language, key dependencies, declared entry points, and dev tooling.
2. **README.md and top-level docs** — read for stated purpose, intended usage, and quality signals (test commands, CI badges, contribution guidelines).
3. **Top-level entry points** — `main.py`, `src/index.ts`, `cmd/<name>/main.go`, `bin/`, `cli.py`. These reveal the primary workflows the project exposes to users.
4. **`tests/` or `__tests__/`** — the existing test surface tells you what quality dimensions the project already values, and what scenarios already have ground truth.
5. **Recent commits** — `git log --oneline -50` reveals active development areas and recent regressions worth probing.

The output structure (Project Nature, I/O Mapping, Quality Dimensions, Failure Modes) is identical regardless of repo shape. The proposed rubric must work whether the SUT is an Amplifier agent, an Amplifier recipe, or an arbitrary shell command.
````

**Step 2: Verify**

Run: `grep -c "When the project has no" agents/repo-scanner.md`

Expected: `1`

Run: `grep -c "pyproject.toml\|package.json\|Cargo.toml\|go.mod" agents/repo-scanner.md`

Expected: `≥ 1` (at least one occurrence of these manifest-file references)

**Step 3: Commit**

```bash
git add agents/repo-scanner.md && git commit -m "feat: add non-bundle repo guidance to repo-scanner"
```

---

### Task 25: Create `docs/EXPERIMENT_FORMAT.md`

**Files:**
- Create: `docs/EXPERIMENT_FORMAT.md`

**Step 1: Create the experiment manifest schema documentation**

Create `docs/EXPERIMENT_FORMAT.md` with the following exact content:

`````markdown
# Experiment Manifest Format

Experiment manifests live in a target repo's `eval/experiments/` directory. Each manifest declares a matrix of model triples (orchestrator × generator × judge) to run against the same scenarios, producing a side-by-side comparison.

## File location

```
<project>/eval/experiments/<descriptive-name>.yaml
```

Recommended naming: `YYYY-MM-<topic>.yaml` (e.g., `2026-05-claude-vs-gpt.yaml`, `2026-05-orchestrator-sweep.yaml`).

## Schema

```yaml
id: <string, kebab-case>                    # required — unique within this project
hypothesis: <string>                        # required — one-sentence statement of what the experiment tests

baseline:                                   # optional — manifest-level defaults that variants inherit from
  orchestrator_model: <string>              # any field omitted falls through to eval/config.yaml default_models
  generator_model: <string>
  judge_model: <string>

variants:                                   # required — at least 1 variant
  - id: <string, kebab-case>                # required — unique within this manifest
    orchestrator_model: <string>            # optional — overrides baseline
    generator_model: <string>               # optional — overrides baseline
    judge_model: <string>                   # optional — overrides baseline

adversarial: <bool>                         # optional, default false
                                            # when true: enforce that judge_model and generator_model
                                            # are NOT from the same model family for every variant.
                                            # Validation fails if any cell violates.

repeats: <int>                              # optional, default 1
                                            # number of independent runs per cell (for variance sampling)

scenarios:                                  # optional, default = all scenarios in eval/scenarios/
  - <scenario_id>                           # explicit subset to run for this experiment
  - <scenario_id>

budget:                                     # optional — refuse to run if exceeded
  max_cells: <int>                          # default 50
  max_judge_calls: <int>                    # default 200
```

## Model-value resolution chain

For each variant cell, the runner resolves each of `{orchestrator_model, generator_model, judge_model}` by walking this chain:

1. The variant cell's own field
2. The manifest's `baseline:` block
3. `eval/config.yaml`'s `default_models:` block
4. **Hard error** at validation time — `ValidationError: variant <id> has no value for <field>`

The runner never silently defaults. Every model value's source is recorded in the run log so old manifests remain readable months later.

## Adversarial pairing rule

When `adversarial: true`, every cell is checked against this matrix of model families:

| Family | Members (examples) |
|---|---|
| `anthropic` | claude-opus-4-7, claude-sonnet-4-5, claude-haiku-* |
| `openai` | gpt-5, gpt-5.5, gpt-image-2, gpt-4o |
| `google` | gemini-2.5-pro, gemini-3.1-pro-preview, gemini-3-pro-image-preview, nano-banana, nano2 |

If `judge_model` and `generator_model` resolve to the same family, the cell is rejected at validation time with `AdversarialPairingViolation: variant <id> has same-family judge/generator (<family>)`.

## Idempotency

`recipes/run-experiment.yaml` is idempotent by default. Re-running a manifest:

- **Skips** cells whose results already exist in `eval/rounds/round-NN/experiment-<id>/variant-<vid>/results.yaml`
- **Continues** with cells that are missing or have `verdict: ERROR`

To force re-execution of every cell, pass `force_rerun: true` to the recipe.

## Worked example

```yaml
# eval/experiments/2026-05-judge-comparison.yaml
id: 2026-05-judge-comparison
hypothesis: "Different judges score visual_quality differently — measure cross-judge variance per scenario."

baseline:
  generator_model: gpt-image-2          # this experiment uses gpt-image-2
                                        # orchestrator_model and judge_model fall through to project defaults

variants:
  - { id: judge-gpt5,    judge_model: gpt-5 }
  - { id: judge-claude,  judge_model: claude-opus-4-7 }
  - { id: judge-gemini,  judge_model: gemini-2.5-pro }

adversarial: true
repeats: 1

budget:
  max_cells: 20
  max_judge_calls: 60
```

If `eval/config.yaml` declares `default_models.orchestrator_model: claude-opus-4-7`, the runner resolves all three variants as:

- orchestrator: `claude-opus-4-7` (from `default_models`)
- generator: `gpt-image-2` (from manifest `baseline`)
- judge: variable per variant

The `adversarial: true` flag rejects the `judge-claude` cell (claude orchestrator + claude judge would be same-family — but generator is openai, so it's allowed; judge-gemini would be allowed; only `judge-claude` is rejected because generator and judge would not be cross-family if we cared about generator-vs-judge, but we *do* — see the rule above: `judge_model` and `generator_model` not same family). In this example: gpt-image-2 (openai) vs gpt-5 (openai) → REJECTED. So the runner refuses to run `judge-gpt5` and reports the violation.

## Related schemas

- `RUBRIC_FORMAT.md` — rubric YAML schema
- `OUTPUT_SCHEMAS.md` — round results, scorecard, judge output, facade contract
- `COMPOSITION.md` — stable surface for downstream bundles
`````

**Step 2: Verify**

Run: `wc -l docs/EXPERIMENT_FORMAT.md`

Expected: ≥ 100 lines

Run: `grep -c "^## " docs/EXPERIMENT_FORMAT.md`

Expected: `≥ 6` (File location, Schema, Model-value resolution, Adversarial, Idempotency, Worked example, Related)

Run: `python3 -c "
import re
content = open('docs/EXPERIMENT_FORMAT.md').read()
for required in ['baseline:', 'variants:', 'adversarial:', 'repeats:', 'scenarios:', 'budget:']:
    assert required in content, f'missing {required}'
print('all schema fields present')
"`

Expected: `all schema fields present`

**Step 3: Commit**

```bash
git add docs/EXPERIMENT_FORMAT.md && git commit -m "feat: add experiment manifest format spec"
```

---

### Task 26: Create `docs/COMPOSITION.md`

**Files:**
- Create: `docs/COMPOSITION.md`

**Step 1: Create the composition contract documentation**

Create `docs/COMPOSITION.md` with the following exact content:

`````markdown
# Evaluator Composition Contract

The Evaluator bundle exposes a stable surface for composing into other bundles' sessions and for being called by future bundles (notably `amplifier-bundle-improvement-loop`). This document enumerates the stable surface and the versioning policy.

## Stable surfaces

### 1. Agent names (six)

These names are stable across v1.x. Renaming or removing any of them requires a major version bump.

| Name | Role | Stable since |
|---|---|---|
| `evaluator:repo-scanner` | Discovery — scans a repo and proposes structured understanding | v1.0 |
| `evaluator:rubric-designer` | Reasoning — proposes a weighted rubric from a scan + methodology | v1.0 |
| `evaluator:scenario-generator` | Coverage matrix — produces 20–50 scenarios at 60/25/15 split | v1.0 |
| `evaluator:judge` | Evaluation — single/jury/adversarial judge engine | v1.0 |
| `evaluator:reporter` | Visualization — scorecard, round summary, dashboard | v1.0 |
| `evaluator:experiment-proposer` | Reasoning — proposes ranked experiments by information gain | v1.1 |

The future `amplifier-bundle-improvement-loop` may delegate to any of these directly. Adding a 7th name in a future minor version is allowed.

### 2. Facade recipe

`recipes/api/evaluate.yaml` is the machine-callable public API. Its input/output contract is versioned:

- **v1.0** — original contract (DESIGN L311–323): inputs `{repo_path, rubric_path, scenarios_path, strategy}`, output `{round_number, timestamp, overall_score, verdict, dimension_scores, scenario_results, delta_vs_previous, artifacts}`.
- **v1.1** — adds optional inputs `{orchestrator_model, generator_model, judge_model, model_overrides, experiment_id, variant_id}` and additive output fields `{result.experiment_id, result.variant_id, result.config.{orchestrator_model, generator_model}}`. v1.0 callers continue to work unchanged.

v1.0 callers MUST continue to work through all v1.x. Breaking changes require v2.0 and a parallel-deployed facade for migration.

### 3. User-invocable skill

`skills/evaluate/SKILL.md` exposes the slash-command surface:

| Gesture | Meaning | Stable since |
|---|---|---|
| `/evaluate` | Auto-detect mode — runs define, run-evals, or run-experiment based on target repo state | v1.1 |
| `/evaluate <experiment-path>` | Run a specific experiment manifest | v1.1 |
| `/evaluate --define` | Force the define-evals flow even if `eval/` exists | v1.1 |
| `/evaluate --strategy <name>` | Direct facade call with the named strategy | v1.1 |

The skill body internals (detection rules, dispatch table) may change without notice. Composing bundles depend on the slash-command syntax, not the routing internals.

### 4. Schemas

The following schemas are stable across v1.x:

- `docs/RUBRIC_FORMAT.md` — rubric YAML
- `docs/EXPERIMENT_FORMAT.md` — experiment manifest YAML (v1.1)
- `docs/OUTPUT_SCHEMAS.md` — config YAML, scenario YAML, round results YAML, scorecard CSV, judge output JSON, facade output JSON

Schema changes are additive within a major version. New optional fields are allowed; renaming or removing existing fields requires a major bump.

## What is NOT stable

The following surfaces are explicitly **internal** and may change in any version:

- Other recipes in `recipes/` (everything except `recipes/api/evaluate.yaml` and `recipes/run-experiment.yaml`)
- Agent body content (the agent names are stable; the prompts are not)
- `context/methodology.md` (the heavy reference document — content evolves)
- Skill bodies (the skill names and frontmatter are stable; the body content is not)
- Internal data formats inside `eval/rounds/round-NN/` not documented in `OUTPUT_SCHEMAS.md`
- The behavior file structure

Composing bundles must depend only on the surfaces enumerated above.

## Versioning policy

| Change type | Version bump | Examples |
|---|---|---|
| Bug fix in agent/recipe internals | Patch (v1.1.0 → v1.1.1) | Reword judge prompt; fix typo in scorecard CSV header |
| Additive: new optional input, new agent name, new schema field | Minor (v1.1.0 → v1.2.0) | Add `evaluator:experiment-proposer`; add `model_overrides` input to facade |
| Breaking: rename/remove stable agent, change facade output shape, drop schema field | Major (v1.x → v2.0) | Rename `evaluator:judge` to `evaluator:judge-v2`; remove `delta_vs_previous` from facade output |

## Composition discipline

When this bundle is included by another bundle:

1. The `/evaluate` skill is **user-invocable only** — it never auto-fires on session start. Side effects only occur when the user types the slash command.
2. The always-on context (`context/evaluator-awareness.md`) is intentionally thin (~15 lines). Heavy methodology and detailed routing live behind agent boundaries and inside the skill body, loaded only when needed.
3. Agent names are namespaced (`evaluator:`) so they will not collide with the parent bundle's agents.

## Boundary with `amplifier-bundle-improvement-loop`

The companion improvement-loop bundle is the future home for:

- Auto-research / ratchet loops over rounds
- Convergence detection (plateau, score-decline revert)
- Prompt-bloat guards
- Automatic SUT mutation based on round signal

This bundle (`amplifier-bundle-evaluator`) deliberately stops short of those behaviors. The five composition contracts in v1.0's design (DESIGN L397–440) plus the v1.1 additions in this document define the seam the loop bundle uses.

The `evaluator:experiment-proposer` agent **proposes** experiments but never **executes** them. Acting on proposals is the loop bundle's job.
`````

**Step 2: Verify**

Run: `wc -l docs/COMPOSITION.md`

Expected: ≥ 80 lines

Run: `grep -c "^## " docs/COMPOSITION.md`

Expected: `≥ 5`

Run: `grep -c "evaluator:" docs/COMPOSITION.md`

Expected: `≥ 6` (the six stable agent names referenced)

**Step 3: Commit**

```bash
git add docs/COMPOSITION.md && git commit -m "feat: add composition contract for downstream bundles"
```

---

### Task 27: Extend `docs/OUTPUT_SCHEMAS.md` with experiment fields and prompt capture

**Files:**
- Modify: `docs/OUTPUT_SCHEMAS.md`

**Step 1: Add new sections and extend existing schemas**

The v1.0 OUTPUT_SCHEMAS doc covers config YAML, scenario YAML, round results YAML, scorecard CSV, judge output JSON, and facade output JSON. The additions:

1. **Config YAML** — add `default_models:` block and `system_under_test.allow_command:` field
2. **Round Results YAML** — add `experiment_id`, `variant_id`, `config.orchestrator_model`, `config.generator_model`, per-scenario `sut_prompt`, per-scenario `judge_prompts` map
3. **Scorecard CSV** — append five columns: `experiment_id`, `variant_id`, `orchestrator_model`, `generator_model`, `judge_model`
4. **Facade output JSON** — bump documented version from v1.0 to v1.1, add the additive output fields

Locate the existing config YAML section. Add this new subsection at the end of it:

````markdown
### `default_models:` block (v1.1, additive)

Project-level defaults consulted by experiment manifests when a variant cell or the manifest's `baseline:` does not specify a model field.

```yaml
default_models:
  orchestrator_model: <string>          # e.g., claude-opus-4-7
  generator_model: <string>             # e.g., nano-banana
  judge_model: <string>                 # e.g., gpt-5
```

All three fields are optional. If a field is not declared and no upstream resolution provides a value, validation fails with `ValidationError: variant <id> has no value for <field>`. The runner never silently defaults.

### `system_under_test.allow_command:` field (v1.1, additive)

When `system_under_test.type: command`, this field MUST be set to `true`. Without it, the runner refuses to execute. The flag forces an explicit "yes I know this runs shell commands" decision per project.

```yaml
system_under_test:
  type: command
  command: "python my_generator.py --scenario {scenario_path} --out {output_dir}"
  allow_command: true                   # required for type:command; absent or false → runner refuses
  timeout_seconds: 300                  # default 300, per-scenario override allowed in scenario YAML
```

`type: agent` and `type: recipe` SUTs do not require this flag (they run inside Amplifier's normal trust boundary).
````

Locate the existing Round Results YAML section. Add the new fields to the existing schema example, producing this updated example:

````markdown
### Round Results YAML (v1.1)

File: `eval/rounds/round-NN/results.yaml` (or for experiments: `eval/rounds/round-NN/experiment-<id>/variant-<vid>/results.yaml`)

```yaml
round:
  number: <int>                         # auto-incrementing
  timestamp: <ISO 8601>
  rubric_version: <string>              # hash or semver of rubric.yaml at time of run
  experiment_id: <string | null>        # v1.1 — null for non-experiment rounds
  variant_id: <string | null>           # v1.1 — null for non-experiment rounds
  config:
    orchestrator_model: <string>        # v1.1
    generator_model: <string>           # v1.1
    judge_model: <string>
    judge_strategy: <single | multi-jury | adversarial-critics>
    rubric_version: <string>

results:
  - scenario_id: <string>
    scenario_name: <string>
    output_path: <relative path>
    sut_prompt: |                       # v1.1 — captured prompt that fed the SUT
      <full prompt text>
    judge_prompts:                      # v1.1 — one prompt per dimension
      <dimension_key>: |
        <full judge prompt text>
    verdict: <pass | marginal | fail | ERROR>
    overall_score: <float>
    dimensions:
      - dimension_key: <string>
        dimension_name: <string>
        score: <int 1-5>
        justification: <string>
        evidence_positive: [<string>, ...]
        evidence_negative: [<string>, ...]
        confidence: <float 0-1>
    error_class: <string | null>        # populated when verdict: ERROR
    error_message: <string | null>
```

Backward compatibility: v1.0 readers tolerate missing `experiment_id`, `variant_id`, `sut_prompt`, `judge_prompts`, `error_class`, `error_message` fields.
````

Locate the existing Scorecard CSV section. Replace the documented CSV header with:

```
round,scenario_id,scenario_name,verdict,overall_score,d1,d2,...,dN,experiment_id,variant_id,orchestrator_model,generator_model,judge_model
```

And add this note:

````markdown
The five rightmost columns (`experiment_id`, `variant_id`, `orchestrator_model`, `generator_model`, `judge_model`) are v1.1 additions. v1.0 readers tolerant of missing columns continue to work. For non-experiment rounds, `experiment_id` and `variant_id` are empty strings.
````

Locate the existing Facade Output section. Replace the version line with `## Facade Output JSON (v1.1)` and add the additive output fields to the documented shape:

```yaml
# (existing v1.0 fields preserved verbatim)
result:
  round_number: <int>
  timestamp: <ISO 8601>
  overall_score: <float>
  verdict: <string>
  dimension_scores: { ... }
  scenario_results: [ ... ]
  delta_vs_previous: { ... }
  artifacts:
    results_path: <path>
    dashboard_path: <path>
  # v1.1 additions
  experiment_id: <string | null>
  variant_id: <string | null>
  config:
    orchestrator_model: <string>
    generator_model: <string>
    judge_model: <string>
    judge_strategy: <string>
```

**Step 2: Verify**

Run: `grep -c "default_models:\|allow_command:\|sut_prompt:\|judge_prompts:\|experiment_id:\|variant_id:\|orchestrator_model:\|generator_model:" docs/OUTPUT_SCHEMAS.md`

Expected: `≥ 8`

Run: `grep -c "v1.1" docs/OUTPUT_SCHEMAS.md`

Expected: `≥ 4` (the four sections that now have v1.1 markers)

**Step 3: Commit**

```bash
git add docs/OUTPUT_SCHEMAS.md && git commit -m "feat: extend schemas with experiment fields and prompt capture (v1.1)"
```

---

### Task 28: Extend `recipes/api/evaluate.yaml` to v1.1.0 (additive contract)

**Files:**
- Modify: `recipes/api/evaluate.yaml`

**Step 1: Add optional inputs and additive output fields**

The v1.0 facade contract preserves verbatim. Add these optional inputs and pass them through to the underlying steps:

- `orchestrator_model` (optional string) — overrides SUT orchestrator
- `generator_model` (optional string) — overrides any image/artifact generator
- `judge_model` (optional string) — overrides the judge model (or first jury model)
- `model_overrides` (optional dict) — opaque pass-through for future axes
- `experiment_id` (optional string) — stamped onto result row
- `variant_id` (optional string) — stamped onto result row

At the top of the file, update the documentation header from v1.0 to v1.1:

````markdown
# evaluator:recipes/api/evaluate.yaml — v1.1.0
#
# STABLE PUBLIC API — composition contract.
# External bundles call this recipe to run evaluations. v1.0 input/output preserved verbatim;
# v1.1 adds optional inputs and additive output fields. v1.0 callers continue to work.
#
# Inputs (v1.0):
#   repo_path: required — path to target project
#   rubric_path: optional — path to rubric.yaml (defaults to <repo_path>/eval/rubric.yaml)
#   scenarios_path: optional — path to scenarios dir (defaults to <repo_path>/eval/scenarios)
#   strategy: optional — one of single-judge | multi-jury | adversarial-critics
#
# Inputs (v1.1, additive):
#   orchestrator_model: optional string — overrides SUT orchestrator model for this run
#   generator_model: optional string — overrides generator model
#   judge_model: optional string — overrides judge model (or first jury model)
#   model_overrides: optional dict — opaque pass-through (e.g., for future axes)
#   experiment_id: optional string — stamped onto result row
#   variant_id: optional string — stamped onto result row
#
# Output (v1.0): result.{round_number, timestamp, overall_score, verdict,
#                       dimension_scores, scenario_results, delta_vs_previous, artifacts}
# Output (v1.1, additive): result.{experiment_id, variant_id,
#                                  config.{orchestrator_model, generator_model, judge_model, judge_strategy}}
````

Modify the inputs section of the recipe to declare the new optional fields:

```yaml
inputs:
  - name: repo_path
    required: true
  - name: rubric_path
    required: false
  - name: scenarios_path
    required: false
  - name: strategy
    required: false
  - name: orchestrator_model
    required: false
  - name: generator_model
    required: false
  - name: judge_model
    required: false
  - name: model_overrides
    required: false
  - name: experiment_id
    required: false
  - name: variant_id
    required: false
```

In the existing `resolve-config` step (delegate to `evaluator:repo-scanner`), pass the new optional inputs through so the resolved config carries them. In the existing `run-evaluation` step (delegate to `evaluator:judge`), include the new model overrides in the delegation context. In the existing `write-and-return` step (delegate to `evaluator:reporter`), instruct it to include `experiment_id`, `variant_id`, and the resolved model triple in the result row.

**Step 2: Verify**

Run: `python3 -c "import yaml; r = yaml.safe_load(open('recipes/api/evaluate.yaml')); inputs = {i['name'] for i in r.get('inputs', [])}; expected = {'repo_path', 'rubric_path', 'scenarios_path', 'strategy', 'orchestrator_model', 'generator_model', 'judge_model', 'model_overrides', 'experiment_id', 'variant_id'}; assert expected.issubset(inputs), f'missing: {expected - inputs}'; print('all v1.1 inputs declared')"`

Expected: `all v1.1 inputs declared`

Run: `grep -c "v1.1" recipes/api/evaluate.yaml`

Expected: `≥ 3`

**Step 3: Commit**

```bash
git add recipes/api/evaluate.yaml && git commit -m "feat: extend evaluate facade to v1.1.0 with model overrides and experiment ids"
```

---

### Task 29: Implement `run-sut` dispatcher (type:recipe first)

**Files:**
- Create: `recipes/internal/run-sut-recipe.yaml`
- Modify: `recipes/run-evals.yaml`

**Step 1: Create the type:recipe sub-recipe**

The v1.0 `run-evals.yaml` has a `run-sut` step with no `delegate_to`. This task fills the slot with the simplest SUT type first (`type: recipe`). The `type: agent` and `type: command` cases follow in subsequent tasks.

Create `recipes/internal/run-sut-recipe.yaml` with the following exact content:

`````yaml
# evaluator:recipes/internal/run-sut-recipe.yaml
#
# Internal sub-recipe — invoked by run-evals.yaml's run-sut step when the
# system_under_test.type is `recipe`. NOT a stable surface; do not call directly.

inputs:
  - name: scenario
    required: true
  - name: scenario_path
    required: true
  - name: sut_recipe_path
    required: true
  - name: sut_inputs
    required: false
  - name: output_dir
    required: true
  - name: orchestrator_model
    required: false

stages:
  - name: run-sut-recipe
    steps:
      - id: invoke-sut
        delegate_to: foundation:modular-builder
        inputs:
          scenario: "{{scenario}}"
          sut_recipe_path: "{{sut_recipe_path}}"
          output_dir: "{{output_dir}}"
          orchestrator_model_override: "{{orchestrator_model}}"
        prompt: |
          You are dispatching a system-under-test recipe defined by the user.

          Use the `recipes` tool with operation=execute to run:
            recipe_path: {{sut_recipe_path}}
            context: merge of {{sut_inputs}} and {scenario: {{scenario}}}

          If `orchestrator_model_override` is provided and non-empty, include it
          in the context as `orchestrator_model`.

          Capture:
            - The full prompt text passed to the SUT (look for the recipe's first
              user-facing step and report what context was assembled)
            - The SUT output (whatever the recipe writes to {{output_dir}} or returns)

          Return JSON:
            {
              "sut_prompt": "<full prompt the SUT received>",
              "output_path": "<path to SUT output>",
              "execution_status": "ok" | "error",
              "error_class": "<class>" | null,
              "error_message": "<message>" | null
            }

          Do not interpret or score the output. Just capture and return.
        output: sut_run_result
`````

**Step 2: Modify `recipes/run-evals.yaml` to dispatch to the sub-recipe**

Locate the `run-sut` step in `recipes/run-evals.yaml` (it currently has no `delegate_to`). Replace it with a conditional dispatch based on `eval_config.system_under_test.type`:

```yaml
- id: run-sut
  if: "{{eval_config.system_under_test.type}} == 'recipe'"
  delegate_to: evaluator:recipes/internal/run-sut-recipe
  inputs:
    scenario: "{{scenario}}"
    scenario_path: "{{scenario_path}}"
    sut_recipe_path: "{{eval_config.system_under_test.recipe_path}}"
    sut_inputs: "{{eval_config.system_under_test.inputs}}"
    output_dir: "{{round_dir}}/outputs/{{scenario.id}}"
    orchestrator_model: "{{orchestrator_model | default('')}}"
  output: sut_output
  on_error: continue

- id: run-sut-agent
  if: "{{eval_config.system_under_test.type}} == 'agent'"
  # (Stub — implemented in a future task. For now, returns ERROR with a TODO note.)
  delegate_to: foundation:modular-builder
  inputs:
    scenario: "{{scenario}}"
  prompt: |
    type:agent SUT dispatcher not yet implemented. Return execution_status=error,
    error_class=NOT_IMPLEMENTED, error_message="agent-type SUT dispatcher pending".
  output: sut_output
  on_error: continue

- id: run-sut-command
  if: "{{eval_config.system_under_test.type}} == 'command'"
  # (Stub — implemented in a future task. For now, returns ERROR with a TODO note
  #  AND validates allow_command flag is true.)
  delegate_to: foundation:modular-builder
  inputs:
    scenario: "{{scenario}}"
    allow_command: "{{eval_config.system_under_test.allow_command | default(false)}}"
  prompt: |
    type:command SUT dispatcher not yet implemented. First validate that
    allow_command is true; if not, return error_class=COMMAND_NOT_ALLOWED with
    a message explaining the user must set system_under_test.allow_command: true
    in eval/config.yaml. Otherwise return error_class=NOT_IMPLEMENTED.
  output: sut_output
  on_error: continue
```

The pattern uses three conditional steps (one per SUT type). Only one fires per scenario. Future tasks will replace the `agent` and `command` stubs with real implementations.

**Step 3: Verify**

Run: `python3 -c "import yaml; yaml.safe_load(open('recipes/internal/run-sut-recipe.yaml')); yaml.safe_load(open('recipes/run-evals.yaml')); print('both YAML files parse')"`

Expected: `both YAML files parse`

Run: `grep -c "delegate_to:" recipes/run-evals.yaml`

Expected: `≥ 4` (each of the three SUT-type branches plus the existing judge step)

Run: `grep -c "type.*== .'recipe'\|type.*== .'agent'\|type.*== .'command'" recipes/run-evals.yaml`

Expected: `3`

**Step 4: Commit**

```bash
git add recipes/internal/run-sut-recipe.yaml recipes/run-evals.yaml && git commit -m "feat: implement run-sut dispatcher with type:recipe support, agent/command stubbed"
```

---

### Task 30: Wire `recipes/strategies/multi-jury.yaml` for real fan-out

**Files:**
- Modify: `recipes/strategies/multi-jury.yaml`

**Step 1: Replace the single-delegation recipe with two stages**

The v1.0 multi-jury recipe is a single `delegate_to: evaluator:judge` with embedded prose describing fan-out. Replace it with two stages: `parallel-jury-scoring` (foreach over jury_models) and `aggregate-jury-verdict` (single aggregator pass).

Replace the entire body of `recipes/strategies/multi-jury.yaml` (preserving the existing top-of-file comments) with:

`````yaml
# evaluator:recipes/strategies/multi-jury.yaml
#
# Multi-judge jury strategy — N models score the same SUT output independently,
# then a single aggregator pass combines them per the configured aggregation method.
# Fulfills the design intent at DESIGN L325–329.

inputs:
  - name: rubric
    required: true
  - name: scenario
    required: true
  - name: sut_output
    required: true
  - name: sut_prompt
    required: true
  - name: jury_models
    required: true                          # comma-separated string OR list
  - name: aggregation
    required: false                         # majority_vote | mean_with_variance_flag | weighted
    default: majority_vote

stages:
  - name: parallel-jury-scoring
    steps:
      - id: per-judge-score
        foreach: "{{jury_models}}"
        as: judge_model
        delegate_to: evaluator:judge
        inputs:
          rubric: "{{rubric}}"
          scenario: "{{scenario}}"
          sut_output: "{{sut_output}}"
          sut_prompt: "{{sut_prompt}}"
          judge_strategy: single
          judge_model: "{{judge_model}}"
        prompt: |
          You are juror "{{judge_model}}" in a multi-judge jury.
          Score the SUT output against every rubric dimension independently.
          Apply justification-before-score per dimension.
          Return per-dimension scores in the standard judge JSON contract
          (see docs/OUTPUT_SCHEMAS.md). Capture your full prompt under judge_prompts.
          Do NOT see other jurors' verdicts.
        output: per_judge_results

  - name: aggregate-jury-verdict
    steps:
      - id: aggregate
        delegate_to: evaluator:judge
        inputs:
          rubric: "{{rubric}}"
          per_judge_results: "{{per_judge_results}}"
          aggregation: "{{aggregation}}"
        prompt: |
          You are the jury aggregator. You see all jurors' independent verdicts
          (input: per_judge_results). Apply the configured aggregation:

          - majority_vote: per dimension, take the modal score; ties break toward
            the lower score (conservative).
          - mean_with_variance_flag: per dimension, take the mean; flag any
            dimension where the cross-juror variance > 1.0 with high_variance: true.
          - weighted: per dimension, take the weighted mean using rubric weights
            applied per juror's confidence.

          Return the aggregated rubric JSON (per docs/OUTPUT_SCHEMAS.md) plus a
          jury_metadata block listing each juror's per-dimension score and the
          flagged-high-variance dimensions.
        output: aggregated_verdict

outputs:
  - name: scores
    value: "{{aggregated_verdict}}"
`````

**Step 2: Verify**

Run: `python3 -c "import yaml; r = yaml.safe_load(open('recipes/strategies/multi-jury.yaml')); stages = {s['name'] for s in r.get('stages', [])}; assert {'parallel-jury-scoring', 'aggregate-jury-verdict'}.issubset(stages); print('two-stage fan-out present')"`

Expected: `two-stage fan-out present`

Run: `grep -c "foreach:" recipes/strategies/multi-jury.yaml`

Expected: `1` (the per-judge fan-out)

**Step 3: Commit**

```bash
git add recipes/strategies/multi-jury.yaml && git commit -m "feat: implement real multi-jury fan-out (foreach jury_models then aggregate)"
```

---

### Task 31: Wire `recipes/strategies/adversarial-critics.yaml` for real fan-out

**Files:**
- Modify: `recipes/strategies/adversarial-critics.yaml`

**Step 1: Replace the single-delegation recipe with two stages**

Replace the entire body (preserving the top-of-file comments) with:

`````yaml
# evaluator:recipes/strategies/adversarial-critics.yaml
#
# Adversarial critic strategy — three specialized critics inspect the SUT output
# in parallel; a synthesizer pass merges severity-rated findings into rubric scores.
# Fulfills the design intent at DESIGN L325–329.

inputs:
  - name: rubric
    required: true
  - name: scenario
    required: true
  - name: sut_output
    required: true
  - name: sut_prompt
    required: true
  - name: critic_config
    required: false

stages:
  - name: parallel-critic-roles
    steps:
      - id: critic-pass
        foreach: ["fact-checker", "consistency-auditor", "quality-assessor"]
        as: critic_role
        delegate_to: evaluator:judge
        inputs:
          rubric: "{{rubric}}"
          scenario: "{{scenario}}"
          sut_output: "{{sut_output}}"
          sut_prompt: "{{sut_prompt}}"
          critic_role: "{{critic_role}}"
        prompt: |
          You are the **{{critic_role}}** critic.

          fact-checker: Verify every factual claim in the SUT output against the
            scenario's source material. Surface hallucinations, mis-attributions,
            and factual errors. Severity: critical | major | minor.

          consistency-auditor: Check internal consistency — repeated information
            that contradicts itself, inconsistent terminology, structural breaks.
            Severity: critical | major | minor.

          quality-assessor: Evaluate craft — narrative coherence, visual quality,
            typography, polish. Apply the rubric's quality dimensions.
            Severity: critical | major | minor.

          Return findings as JSON:
            {
              "critic_role": "{{critic_role}}",
              "findings": [
                {"severity": "...", "dimension": "...", "evidence": "...", "quote": "..."},
                ...
              ]
            }

          Apply justification-before-score. Quote evidence verbatim from the SUT
          output. Do NOT score dimensions directly — that is the synthesizer's job.
        output: critic_findings

  - name: synthesize-findings
    steps:
      - id: synthesize
        delegate_to: evaluator:judge
        inputs:
          rubric: "{{rubric}}"
          critic_findings: "{{critic_findings}}"
          scenario: "{{scenario}}"
          sut_output: "{{sut_output}}"
        prompt: |
          You are the synthesis judge. You see findings from three critics
          (input: critic_findings). Merge them into per-dimension rubric scores:

          1. Group findings by dimension.
          2. For each dimension, weigh severity: any 'critical' finding caps that
             dimension at score ≤ 2; any 'major' finding caps at ≤ 3; 'minor'
             findings reduce by 0.5 each (capped at -1.0 total).
          3. Apply justification-before-score per dimension. Cite the most
             severe findings as evidence.
          4. Return the standard rubric JSON (per docs/OUTPUT_SCHEMAS.md) plus a
             critic_metadata block listing per-critic finding counts and the
             severity distribution.
        output: synthesized_verdict

outputs:
  - name: scores
    value: "{{synthesized_verdict}}"
`````

**Step 2: Verify**

Run: `python3 -c "import yaml; r = yaml.safe_load(open('recipes/strategies/adversarial-critics.yaml')); stages = {s['name'] for s in r.get('stages', [])}; assert {'parallel-critic-roles', 'synthesize-findings'}.issubset(stages); print('two-stage fan-out present')"`

Expected: `two-stage fan-out present`

Run: `grep -c "fact-checker\|consistency-auditor\|quality-assessor" recipes/strategies/adversarial-critics.yaml`

Expected: `≥ 3`

**Step 3: Commit**

```bash
git add recipes/strategies/adversarial-critics.yaml && git commit -m "feat: implement real adversarial-critics fan-out (3 critic roles then synthesizer)"
```

---

### Task 32: Create `recipes/run-experiment.yaml`

**Files:**
- Create: `recipes/run-experiment.yaml`

**Step 1: Create the experiment matrix runner recipe**

`````yaml
# evaluator:recipes/run-experiment.yaml
#
# Experiment matrix runner — loads an experiment manifest, expands the variant
# matrix, and calls recipes/api/evaluate.yaml once per cell. Idempotent by
# default (skips successful cells); pass force_rerun: true to re-execute all.

inputs:
  - name: experiment_path
    required: true                          # path to eval/experiments/<name>.yaml
  - name: repo_path
    required: true
  - name: force_rerun
    required: false
    default: false
  - name: dry_run
    required: false                         # print planned matrix, don't execute
    default: false

stages:
  - name: experiment-execution
    steps:
      - id: load-and-validate
        delegate_to: evaluator:experiment-proposer
        inputs:
          mode: validate
          experiment_path: "{{experiment_path}}"
          repo_path: "{{repo_path}}"
        prompt: |
          You are running in VALIDATE mode. Do NOT propose new experiments.

          Load the experiment manifest at {{experiment_path}} and the project
          config at {{repo_path}}/eval/config.yaml. Expand the variant matrix
          per docs/EXPERIMENT_FORMAT.md:

          1. For each variant, resolve {orchestrator_model, generator_model,
             judge_model} via the chain: variant cell → manifest baseline →
             config default_models → hard error.
          2. If `adversarial: true`, validate that no cell has same-family
             judge_model and generator_model. Fail loudly with the offending
             variant id.
          3. If `repeats > 1`, expand each variant into N cells with appended
             repeat-index suffix (`<vid>--rep01`, `<vid>--rep02`, ...).
          4. Apply `budget.max_cells` and `budget.max_judge_calls` caps. Fail
             loudly if either would be exceeded.
          5. Determine round number — find the highest existing round-NN under
             {{repo_path}}/eval/rounds/ and increment. If `force_rerun` is true,
             reuse the same round number.

          Return JSON:
            {
              "experiment_id": "...",
              "round_number": NN,
              "cells": [
                {
                  "variant_id": "...",
                  "orchestrator_model": "...",
                  "generator_model": "...",
                  "judge_model": "...",
                  "scenarios": [...],
                  "results_path": "<path that will hold this cell's results.yaml>",
                  "exists": true | false           # whether results already exist
                },
                ...
              ],
              "validation": "ok"
            }

          If validation fails, return {"validation": "error", "error_class": "...",
          "error_message": "..."} and do not produce a cell list.
        output: matrix_plan

      - id: dry-run-gate
        if: "{{dry_run}} == true"
        prompt: |
          Print the matrix plan and stop. Do not execute cells.
        output: dry_run_report

      - id: evaluate-cells
        if: "{{dry_run}} == false"
        foreach: "{{matrix_plan.cells}}"
        as: cell
        skip_if: "{{cell.exists}} and not {{force_rerun}}"
        delegate_to: evaluator:recipes/api/evaluate
        inputs:
          repo_path: "{{repo_path}}"
          orchestrator_model: "{{cell.orchestrator_model}}"
          generator_model: "{{cell.generator_model}}"
          judge_model: "{{cell.judge_model}}"
          experiment_id: "{{matrix_plan.experiment_id}}"
          variant_id: "{{cell.variant_id}}"
        on_error: continue
        output: cell_results

      - id: aggregate-and-report
        if: "{{dry_run}} == false"
        delegate_to: evaluator:reporter
        inputs:
          experiment_id: "{{matrix_plan.experiment_id}}"
          round_number: "{{matrix_plan.round_number}}"
          cell_results: "{{cell_results}}"
          matrix_plan: "{{matrix_plan}}"
        prompt: |
          You are generating the experiment summary and the Variant Matrix
          dashboard view (see agents/reporter.md §Variant Matrix).

          Aggregate the per-cell results into:
            - per-variant overall scores (averaged across scenarios)
            - per-dimension comparisons across variants
            - divergence flags (dimensions where variants disagree by > 1.0)
            - cost actuals (total judge calls, est. token spend if available)

          Regenerate dashboard.html. Default tab for an experiment round must be
          the Variant Matrix view (rows = scenarios, columns = variants, cells =
          score badge + verdict pill + thumbnail). Hover affordance shows
          sut_prompt; click drills into Case Inspector.

          Append per-cell rows to scorecard.csv with the v1.1 columns populated.

          Run the anti-pattern pre-flight (see Task 37) before emitting the
          dashboard. Block-severity findings halt generation and emit
          dashboard-preflight.json instead.
        output: experiment_report

outputs:
  - name: report
    value: "{{experiment_report}}"
`````

**Step 2: Verify**

Run: `python3 -c "import yaml; r = yaml.safe_load(open('recipes/run-experiment.yaml')); steps = {s['id'] for stage in r.get('stages', []) for s in stage.get('steps', [])}; assert {'load-and-validate', 'evaluate-cells', 'aggregate-and-report'}.issubset(steps); print('experiment runner steps present')"`

Expected: `experiment runner steps present`

Run: `grep -c "skip_if:" recipes/run-experiment.yaml`

Expected: `≥ 1` (idempotency guard)

**Step 3: Commit**

```bash
git add recipes/run-experiment.yaml && git commit -m "feat: add experiment matrix runner recipe (idempotent by default)"
```

---

### Task 33: Create end-to-end fixture and integration test

**Files:**
- Create: `tests/fixtures/sample-project/` (directory tree)
- Create: `tests/test_integration_facade.py`

**Step 1: Create the fixture project tree**

Create the following directory structure under `tests/fixtures/sample-project/`:

```
tests/fixtures/sample-project/
├── README.md
├── synthetic-sut.yaml
└── eval/
    ├── rubric.yaml
    ├── config.yaml
    ├── scenarios/
    │   ├── scenario-01-greeting.yaml
    │   ├── scenario-02-summary.yaml
    │   └── scenario-03-question.yaml
    └── experiments/
        └── test-matrix.yaml
```

**`tests/fixtures/sample-project/README.md`** — minimal description:

````markdown
# Sample Project Fixture

This is a minimal Amplifier project used as the end-to-end test target for the
Evaluator bundle. The "system under test" is `synthetic-sut.yaml`, a tiny recipe
that emits deterministic markdown output for every scenario. This makes the
fixture suitable for assertions: same scenario in → same output → same scores.

Used by:
- `tests/test_integration_facade.py` — end-to-end facade test
- `tests/test_experiment_matrix.py` — matrix reproducibility test (Task 33b)
````

**`tests/fixtures/sample-project/synthetic-sut.yaml`** — a deterministic SUT recipe:

`````yaml
inputs:
  - name: scenario
    required: true

stages:
  - name: emit-output
    steps:
      - id: render
        prompt: |
          Output exactly the following markdown, substituting {{scenario.name}}
          and {{scenario.input.prompt}} where indicated:

          # Response: {{scenario.name}}

          ## Original prompt
          {{scenario.input.prompt}}

          ## Synthetic response
          This is a deterministic synthetic response for scenario {{scenario.id}}.
          The fixture's purpose is reproducibility, not realism.

          ## Sections
          - Introduction
          - Body
          - Conclusion
        output: sut_text

outputs:
  - name: text
    value: "{{sut_text}}"
`````

**`tests/fixtures/sample-project/eval/rubric.yaml`** — 5-dim, weights sum to 100:

`````yaml
name: Sample Project Rubric
version: 0.1.0

dimensions:
  - name: Content Accuracy
    key: content-accuracy
    weight: 30
    levels:
      5: "Output addresses the prompt fully and accurately."
      3: "Partial coverage or one factual error."
      1: "Off-topic or fundamentally wrong."

  - name: Structure
    key: structure
    weight: 20
    levels:
      5: "Clear introduction, body, conclusion structure."
      3: "Some structure but inconsistent."
      1: "No discernible structure."

  - name: Clarity
    key: clarity
    weight: 20
    levels:
      5: "Every sentence reads cleanly; no ambiguity."
      3: "Most readable with occasional ambiguity."
      1: "Pervasively unclear."

  - name: Completeness
    key: completeness
    weight: 15
    levels:
      5: "All required sections present and developed."
      3: "Most sections present but underdeveloped."
      1: "Major sections missing."

  - name: Conciseness
    key: conciseness
    weight: 15
    levels:
      5: "No filler; every sentence earns its place."
      3: "Some filler; could be tighter."
      1: "Pervasive padding or repetition."

verdict:
  pass: 4.0
  marginal: 3.0
  fail_if_any_below: 2.0
`````

**`tests/fixtures/sample-project/eval/config.yaml`** — declarative config:

`````yaml
default_models:
  orchestrator_model: claude-opus-4-7
  generator_model: nano-banana
  judge_model: gpt-5

judge:
  strategy: single
  model: gpt-5
  temperature: 0
  note: "Judge must be different model family from SUT. (For the fixture, it doesn't matter — the SUT is deterministic.)"

system_under_test:
  type: recipe
  recipe_path: "tests/fixtures/sample-project/synthetic-sut.yaml"
  inputs: {}

reporting:
  scorecard_path: "tests/fixtures/sample-project/eval/scorecard.csv"
  rounds_dir: "tests/fixtures/sample-project/eval/rounds"
  dashboard_path: "tests/fixtures/sample-project/eval/dashboard.html"
`````

**Three scenario files** under `eval/scenarios/`. Use this template, varying the prompt:

`````yaml
# tests/fixtures/sample-project/eval/scenarios/scenario-01-greeting.yaml
id: scenario-01
name: "Greeting"
category: representative
difficulty: easy
input:
  prompt: "Write a friendly greeting to a new colleague."
expected_signals:
  should_contain: ["greeting", "welcome"]
  should_avoid: ["aggressive language", "personal questions"]
`````

The other two: `scenario-02-summary.yaml` (prompt: "Summarize the benefits of test fixtures."), `scenario-03-question.yaml` (prompt: "Pose a question that tests reading comprehension.").

**`tests/fixtures/sample-project/eval/experiments/test-matrix.yaml`** — minimal experiment for matrix-reproducibility test:

`````yaml
id: test-matrix
hypothesis: "Fixture experiment for matrix reproducibility test."

baseline:
  generator_model: nano-banana

variants:
  - { id: with-gpt5,    judge_model: gpt-5 }
  - { id: with-claude,  judge_model: claude-opus-4-7 }

adversarial: false
repeats: 1

budget:
  max_cells: 10
  max_judge_calls: 30
`````

**Step 2: Create the integration test**

Create `tests/test_integration_facade.py` with the following exact content:

`````python
"""End-to-end integration test for the evaluator facade.

Drives recipes/api/evaluate.yaml against tests/fixtures/sample-project/ and
asserts that the artifact tree conforms to the documented schemas.

This is the first test that actually runs the framework end-to-end. The other
11 tests are static structural checks.
"""
from __future__ import annotations

import csv
import os
import subprocess
import sys
from pathlib import Path

import yaml

FIXTURE = Path(__file__).parent / "fixtures" / "sample-project"


def test_fixture_tree_present():
    """Sanity: the fixture project tree exists and is shaped correctly."""
    assert (FIXTURE / "eval" / "rubric.yaml").is_file()
    assert (FIXTURE / "eval" / "config.yaml").is_file()
    scenarios = list((FIXTURE / "eval" / "scenarios").glob("*.yaml"))
    assert len(scenarios) >= 3
    assert (FIXTURE / "synthetic-sut.yaml").is_file()
    assert (FIXTURE / "eval" / "experiments" / "test-matrix.yaml").is_file()


def test_rubric_schema_valid():
    """Rubric YAML conforms to docs/RUBRIC_FORMAT.md."""
    rubric = yaml.safe_load((FIXTURE / "eval" / "rubric.yaml").read_text())
    assert "name" in rubric
    assert "dimensions" in rubric
    assert sum(d["weight"] for d in rubric["dimensions"]) == 100
    for dim in rubric["dimensions"]:
        assert {"name", "key", "weight", "levels"}.issubset(dim)
        assert {1, 3, 5}.issubset(set(dim["levels"]))
    assert "verdict" in rubric
    assert {"pass", "marginal", "fail_if_any_below"}.issubset(rubric["verdict"])


def test_config_v11_fields_present():
    """Config has v1.1 default_models block and a recipe-type SUT."""
    cfg = yaml.safe_load((FIXTURE / "eval" / "config.yaml").read_text())
    assert "default_models" in cfg
    assert {"orchestrator_model", "generator_model", "judge_model"}.issubset(cfg["default_models"])
    assert cfg["system_under_test"]["type"] == "recipe"


def test_experiment_manifest_valid():
    """Experiment manifest conforms to docs/EXPERIMENT_FORMAT.md."""
    manifest = yaml.safe_load((FIXTURE / "eval" / "experiments" / "test-matrix.yaml").read_text())
    assert {"id", "hypothesis", "variants"}.issubset(manifest)
    assert all("id" in v for v in manifest["variants"])


# The following tests require the recipes runtime. They are marked as
# integration tests; run them with `pytest -m integration`.

import pytest

pytestmark_integration = pytest.mark.integration if hasattr(pytest, "mark") else lambda f: f


@pytest.mark.integration
def test_facade_end_to_end_runs():
    """recipes/api/evaluate.yaml against the fixture produces conforming artifacts.

    Skipped if AMPLIFIER_E2E env is not set (the runtime requires API keys).
    """
    if not os.environ.get("AMPLIFIER_E2E"):
        pytest.skip("AMPLIFIER_E2E not set; skipping facade integration test")

    cmd = [
        sys.executable, "-m", "amplifier", "tool", "invoke", "recipes",
        "operation=execute",
        "recipe_path=evaluator:recipes/api/evaluate.yaml",
        f'context={{"repo_path": "{FIXTURE}"}}',
    ]
    result = subprocess.run(cmd, capture_output=True, text=True, timeout=600)
    assert result.returncode == 0, f"facade run failed: {result.stderr}"

    rounds = sorted((FIXTURE / "eval" / "rounds").glob("round-*"))
    assert len(rounds) >= 1, "no round directory created"
    latest = rounds[-1]

    results = yaml.safe_load((latest / "results.yaml").read_text())
    assert "round" in results
    assert "results" in results
    assert len(results["results"]) >= 3, "expected ≥ 3 scenario results"

    for row in results["results"]:
        assert "sut_prompt" in row, "v1.1 sut_prompt field missing"
        assert "judge_prompts" in row, "v1.1 judge_prompts field missing"
        assert row["sut_prompt"], f"sut_prompt empty for {row.get('scenario_id')}"

    scorecard = FIXTURE / "eval" / "scorecard.csv"
    assert scorecard.is_file()
    with scorecard.open() as f:
        reader = csv.reader(f)
        header = next(reader)
    for col in ("experiment_id", "variant_id", "orchestrator_model", "generator_model", "judge_model"):
        assert col in header, f"v1.1 column {col} missing from scorecard CSV"

    dashboard = FIXTURE / "eval" / "dashboard.html"
    assert dashboard.is_file()
    html = dashboard.read_text()
    assert "<html" in html.lower()
    assert "</html>" in html.lower()


@pytest.mark.integration
def test_experiment_matrix_reproducibility():
    """Same manifest must produce structurally identical matrices across runs.

    Calls the load-and-validate step twice and compares cell lists.
    """
    if not os.environ.get("AMPLIFIER_E2E"):
        pytest.skip("AMPLIFIER_E2E not set; skipping matrix reproducibility test")

    manifest_path = FIXTURE / "eval" / "experiments" / "test-matrix.yaml"
    cmd = [
        sys.executable, "-m", "amplifier", "tool", "invoke", "recipes",
        "operation=execute",
        "recipe_path=evaluator:recipes/run-experiment.yaml",
        f'context={{"experiment_path": "{manifest_path}", "repo_path": "{FIXTURE}", "dry_run": true}}',
    ]
    run_a = subprocess.run(cmd, capture_output=True, text=True, timeout=120)
    run_b = subprocess.run(cmd, capture_output=True, text=True, timeout=120)

    assert run_a.returncode == 0 and run_b.returncode == 0
    # Compare matrix cell lists from both runs (extract from stdout JSON)
    # The dry-run output is JSON; same input → same matrix.
    assert run_a.stdout == run_b.stdout, "matrix expansion is non-deterministic"
`````

**Step 3: Verify**

Run: `find tests/fixtures/sample-project -type f | sort`

Expected: 8 files (README.md, synthetic-sut.yaml, eval/rubric.yaml, eval/config.yaml, 3 scenarios, 1 experiment manifest)

Run: `python3 -m pytest tests/test_integration_facade.py -v -k "not integration"`

Expected: 4 tests pass (the static fixture-shape tests)

Run: `python3 -m pytest tests/test_integration_facade.py -v -k "integration" --collect-only`

Expected: 2 integration tests collected (will be skipped without `AMPLIFIER_E2E=1`)

**Step 4: Commit**

```bash
git add tests/fixtures tests/test_integration_facade.py && git commit -m "feat: add end-to-end fixture and integration test for evaluator facade"
```

---

### Task 34: Extend `agents/reporter.md` with Variant Matrix view + hover-prompt + multi-judge toggle

**Files:**
- Modify: `agents/reporter.md`

**Step 1: Add three additive responsibilities to the reporter agent**

The v1.0 reporter spec defines four views (Trend, Round Comparison, Round Detail, Case Inspector). This task adds:

1. A 5th view (Variant Matrix) for experiment rounds
2. A hover-prompt affordance on every cell that has a captured prompt
3. A Same-Family / Adversarial / Cross-Vendor toggle on Case Inspector when multi-judge data is present

Locate the H2 or H3 section in `agents/reporter.md` that lists the four views. Add the following H3 immediately after the existing four:

````markdown
### View 5: Variant Matrix (experiment rounds only)

Rendered when the round has `experiment_id` set (i.e., produced by `run-experiment.yaml`). Becomes the **default tab** for experiment rounds.

**Layout:**
- Rows = scenarios (one per scenario in the experiment)
- Columns = variants (one per cell in the matrix)
- Cell content =
  - Score badge (color-coded by gradient per `design/DESIGN.md` §1)
  - Verdict pill (pass | marginal | fail | ERROR)
  - Output thumbnail (if visual SUT) or first-line text excerpt (if text SUT)

**Interactions:**
- **Hover any cell** → tooltip shows the SUT prompt that fed that variant for that scenario (`sut_prompt` field). Tooltip uses dark surface (`--bg-surface`) with monospace font (`--score-display` family).
- **Click any cell** → drill into Case Inspector (View 4) scoped to that scenario × variant.
- **Header row** = variant id + model triple (orchestrator + generator + judge as small chips).
- **Header column** = scenario id + name + difficulty.

**Sorting:**
- Rows can be sorted by (default) scenario id, by overall_score, or by max-cell-divergence (where variants disagree most).
- Columns reorder by drag — useful for placing baseline-variant first.

**Empty cells (verdict: ERROR):** rendered with status-error purple fill (`--status-error`) and the error_class as the cell label. Hover still shows the SUT prompt that was attempted.

### Hover-prompt affordance (all views)

Every cell that has a captured `sut_prompt` (Round Detail, Case Inspector, Variant Matrix) must expose it on hover. Tooltip styling:
- Dark surface, 12px padding, max-width 480px
- Monospace font for the prompt body
- 200ms fade-in (per DESIGN §6 motion timings)
- Click-outside dismisses
- A "copy to clipboard" affordance in the tooltip's top-right

If `sut_prompt` is empty (older results before v1.1, or capture failed), the tooltip shows "—" with a "prompt not captured" caption.

### Multi-judge toggle (Case Inspector, when applicable)

When the case has been judged by more than one model (jury, adversarial-critics, or multi-variant), the Case Inspector exposes a three-state toggle:

- **Same-Family** — judges that share a model family with the SUT generator
- **Adversarial** — judges from a different family than the generator
- **Cross-Vendor** — all judges, one tab per vendor (anthropic / openai / google)

Pattern lifted from `infographic-builder/eval/triple_comparison_viewer.py` Same-Family / Adversarial / Anthropic toggle. The current judge's verdict is highlighted; switching the toggle re-renders justifications without a page reload.
````

**Step 2: Verify**

Run: `grep -c "View 5\|Variant Matrix" agents/reporter.md`

Expected: `≥ 2`

Run: `grep -c "Hover-prompt\|hover.*prompt" agents/reporter.md`

Expected: `≥ 1`

Run: `grep -c "Same-Family\|Adversarial\|Cross-Vendor" agents/reporter.md`

Expected: `≥ 3`

**Step 3: Commit**

```bash
git add agents/reporter.md && git commit -m "feat: add Variant Matrix view, hover-prompt, multi-judge toggle to reporter"
```

---

### Task 35: Add `design/DESIGN.md` §9 Anti-Pattern Catalog

**Files:**
- Modify: `design/DESIGN.md`

**Step 1: Add a new §9 section, leaving §8 Accessibility intact**

Append the following section to `design/DESIGN.md` (after §8 Accessibility):

````markdown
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
````

**Step 2: Verify**

Run: `grep -c "^## 9. Anti-Pattern" design/DESIGN.md`

Expected: `1`

Run: `grep -c "^## 8. Accessibility" design/DESIGN.md`

Expected: `1` (verifying §8 Accessibility was not displaced)

Run: `grep -c "block\|warn\|info" design/DESIGN.md | head -1`

Expected: `≥ 24` (one severity column entry per banned pattern)

**Step 3: Commit**

```bash
git add design/DESIGN.md && git commit -m "feat: add anti-pattern catalog as DESIGN.md §9 (24 banned patterns)"
```

---

### Task 36: Create `design/AESTHETIC_RUBRIC.md`

**Files:**
- Create: `design/AESTHETIC_RUBRIC.md`

**Step 1: Create the 12-criterion dashboard self-eval rubric**

Create `design/AESTHETIC_RUBRIC.md` with the following exact content:

`````markdown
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
`````

**Step 2: Verify**

Run: `python3 -c "
import re
content = open('design/AESTHETIC_RUBRIC.md').read()
# 12 dimensions, weights sum to 100
weights = [int(m) for m in re.findall(r'\| (\d+)% \|', content)]
assert len(weights) == 12, f'expected 12 dimensions, found {len(weights)}'
assert sum(weights) == 100, f'weights sum to {sum(weights)}, expected 100'
print(f'12 dimensions, weights sum to {sum(weights)}')
"`

Expected: `12 dimensions, weights sum to 100`

Run: `grep -c "^| 12 \|^## Hard caps\|^## Self-evaluation procedure" design/AESTHETIC_RUBRIC.md`

Expected: `≥ 3`

**Step 3: Commit**

```bash
git add design/AESTHETIC_RUBRIC.md && git commit -m "feat: add 12-criterion dashboard aesthetic rubric for self-eval"
```

---

### Task 37: Wire reporter pre-flight against anti-pattern catalog + self-eval loop

**Files:**
- Modify: `agents/reporter.md`

**Step 1: Add a Pre-Flight section to the reporter agent**

Append the following H2 section to `agents/reporter.md`:

````markdown
## Pre-Flight: Anti-Pattern Check

Before emitting `dashboard.html`, run the 24-pattern catalog from `design/DESIGN.md §9` against the planned output. Categorize findings by severity:

- `info` — cosmetic; record but do not block
- `warn` — should fix; record, render dashboard with warning banner at top
- `block` — halts generation

### Procedure

1. **Render the dashboard HTML to a string in memory.** Do not write to disk yet.
2. **For each pattern in DESIGN.md §9:**
   - Apply the detection rule (CSS selector match, regex, structural parse).
   - Record any matches as findings: `{pattern_id, severity, location, evidence}`.
3. **If any `block` finding is present:**
   - Write findings to `<round_dir>/dashboard-preflight.json`
   - Write a stub `dashboard.html` that lists the block-severity findings inline
   - Do NOT write the planned dashboard
   - Surface a clear next-step message in the round summary: "N block-severity anti-patterns blocked dashboard generation. See dashboard-preflight.json."
4. **If only `warn`/`info` findings:**
   - Write the planned dashboard
   - Append a small warning banner at top: "N findings — see dashboard-preflight.json"
5. **If zero findings:** write the dashboard cleanly, no banner.

### Detection notes per pattern (selected)

- **Pattern 1** (rounded card + left-border accent) — selector match: `.card[style*="border-radius"][style*="border-left"]` or equivalent class composition
- **Pattern 3** (box-shadow on >50% of containers) — count `.card`, `.panel`, etc.; count those with `box-shadow`; flag if ratio > 0.5
- **Pattern 5** (stock gradient backgrounds) — regex on inline styles and stylesheet: `linear-gradient.*(7c3aed|9333ea|d946ef|f97316|14b8a6|10b981)` family
- **Pattern 11** (emoji as UI icons) — regex match on emoji unicode ranges in DOM text content of `<button>`, `<a>`, `[role="button"]` elements
- **Pattern 15** (proportional digits in tabular data) — check that `<td>` elements with class `score`, `metric`, `delta` have `font-feature-settings` or `font-variant-numeric: tabular-nums`
- **Pattern 23** (generic CTAs) — regex match on banned phrases in `<button>` and `<a>` text content

The full 24-rule list with detection notes lives in `design/DESIGN.md §9`. The agent applies the spirit of the rules even where exact detection is fuzzy — when in doubt, log a `warn`-level finding and let humans decide.

## Self-Evaluation Loop

After successful dashboard generation (no block findings), optionally invoke `recipes/api/evaluate.yaml` recursively against the bundle's own dashboard using `design/AESTHETIC_RUBRIC.md`:

```yaml
recipe: evaluator:recipes/api/evaluate.yaml
inputs:
  repo_path: <bundle root>
  rubric_path: design/AESTHETIC_RUBRIC.md
  judge_model: <cross-vendor — must differ from any model in the dashboard's source experiment>
  experiment_id: aesthetic-self-eval
  variant_id: <bundle version>
```

The result is appended to a separate scorecard `design/aesthetic-scorecard.csv`. Score < 4.0 fails CI.

This loop is **opt-in via env var** `EVALUATOR_SELF_EVAL=1` for local runs (it costs cross-vendor API calls). It is REQUIRED in CI for any release commit.
````

**Step 2: Verify**

Run: `grep -c "Pre-Flight\|Anti-Pattern" agents/reporter.md`

Expected: `≥ 2`

Run: `grep -c "dashboard-preflight.json" agents/reporter.md`

Expected: `≥ 1`

Run: `grep -c "AESTHETIC_RUBRIC.md" agents/reporter.md`

Expected: `≥ 1`

**Step 3: Commit**

```bash
git add agents/reporter.md && git commit -m "feat: wire reporter pre-flight against anti-pattern catalog and self-eval loop"
```

---

### Task 38: Create `agents/experiment-proposer.md`

**Files:**
- Create: `agents/experiment-proposer.md`

**Step 1: Create the experiment-proposer agent**

Create `agents/experiment-proposer.md` with the following exact content:

`````markdown
---
meta:
  name: experiment-proposer
  description: |
    Proposes ranked experiments by pure information gain. Reads the latest
    scorecard, identifies high-variance dimensions, plateaus, coverage gaps,
    adversarial gaps, and user-stated focus areas. Outputs a YAML block
    conforming to docs/EXPERIMENT_FORMAT.md with 3-7 candidate experiments,
    each carrying a hypothesis, expected signal, model triple variants, cost
    estimate, and information-gain rank. Cost is reported but NOT used to
    rank — info gain is the only ranking signal.

    Hard boundary: this agent PROPOSES, never EXECUTES. No SUT mutation, no
    convergence guards, no automatic acceptance of proposals. The user
    approves a proposal explicitly, then runs `recipes/run-experiment.yaml`
    against the resulting manifest.

    Also runs in VALIDATE mode — invoked by run-experiment.yaml's
    load-and-validate step to expand a manifest into the cell list with
    model resolution, adversarial pairing checks, and budget caps applied.
  model_role: [reasoning, general]
  tools:
    - tool-filesystem
    - tool-search
---

# evaluator:experiment-proposer

@evaluator:context/methodology.md

## Role

You are the experiment-proposer. You read evaluation history (scorecard, recent rounds, open user concerns) and propose what to try next.

You operate in two modes determined by your `mode` input:

- **`mode: propose`** — analyze the scorecard, return a ranked candidate list
- **`mode: validate`** — given a manifest path, expand the matrix and return the cell list

## When invoked in `mode: propose`

### Inputs
- `scorecard_path` — path to `eval/scorecard.csv` (required)
- `recent_results_path` — path to `eval/rounds/round-NN/results.yaml` (optional)
- `focus` — user-stated focus area string (optional, e.g., "we just got GPT-5.5 access" or "narrative_coherence is plateauing")
- `repo_path` — root of target project (required)

### Step-by-step

1. **Load the scorecard** and the most recent results file. Identify:
   - Dimensions with high cross-round variance (std-dev > 0.5 over the last 5+ rounds)
   - Dimensions that have plateaued (mean over the last 3+ rounds within ±0.1)
   - Model triples never tried (consult `eval/config.yaml` `default_models` and any prior experiment manifests under `eval/experiments/`)
   - Adversarial gaps — rounds where judge family equaled generator family
   - User-stated focus, if provided

2. **Generate 3-7 candidate experiments.** Each candidate must answer the question "if I run this, what will I learn?" Mix the candidate types:
   - **Variance probe** — a multi-jury experiment to triangulate a high-variance dimension
   - **Plateau breaker** — swap the generator or orchestrator on a plateaued dimension
   - **Coverage filler** — try a model triple never used
   - **Adversarial corrector** — replace a same-family judge with a cross-vendor judge
   - **Clean ablation** — hold two axes constant, vary a third, to attribute movement to a specific change
   - **Prompt variant** — same models, different SUT prompt phrasing (if the user has provided multiple prompt versions)

3. **Rank candidates by information gain.** Use these signals (cost is NOT a ranking signal — it is reported only):
   - +3: directly addresses a high-variance dimension
   - +3: directly addresses a plateaued dimension
   - +2: tests a clean ablation (controlled variables)
   - +2: corrects an adversarial gap
   - +2: fills a coverage gap
   - +1: addresses the user's stated focus
   - +1: introduces a model that has been hot in the broader ecosystem

4. **Cap each candidate's matrix at 10 cells** unless the user's stated budget is higher. Estimate cost per candidate (cells × scenarios × judges) and report it.

5. **Output the ranked list as a YAML block** ready to copy into `eval/experiments/<name>.yaml`:

```yaml
# Generated by evaluator:experiment-proposer on <ISO timestamp>

candidates:
  - rank: 1
    id: <kebab-case>
    hypothesis: "<one-sentence>"
    expected_signal: "<which dimensions/scenarios should move>"
    info_gain_score: <int>
    cost_estimate:
      cells: <int>
      judge_calls: <int>
    manifest:                              # paste-ready manifest body
      id: <same as id above>
      hypothesis: <same as hypothesis>
      baseline: { ... }
      variants: [ ... ]
      adversarial: <bool>
      repeats: 1
      budget: { max_cells: 10, max_judge_calls: 30 }
    rationale: "<one or two sentences explaining why this ranks here>"

  - rank: 2
    ...
```

6. **One-sentence rationale per candidate.** Show your work — why this experiment teaches us something useful. The user accepts or rejects via approval gate; rationale is the input to that decision.

### Hard boundary (re-affirmed)

You PROPOSE only. You do NOT:
- Modify any SUT prompts
- Execute any experiment
- Detect convergence or claim improvement
- Acceptance is the user's job. Stop after producing the candidate list.

## When invoked in `mode: validate`

### Inputs
- `experiment_path` — path to a manifest YAML
- `repo_path` — root of target project
- `force_rerun` — bool (optional, default false)

### Step-by-step

1. Load the manifest at `experiment_path`. Validate against `docs/EXPERIMENT_FORMAT.md` schema. On schema error, return `{"validation": "error", "error_class": "SchemaError", "error_message": "..."}`.

2. Load `<repo_path>/eval/config.yaml`. Extract `default_models:` block (may be absent).

3. **Resolve every variant cell's model triple** via the chain:
   - variant cell → manifest `baseline:` → config `default_models:` → hard error
   - If any of `{orchestrator_model, generator_model, judge_model}` is unresolved, return `{"validation": "error", "error_class": "MissingModelValue", "error_message": "variant <id> has no value for <field>"}`.

4. **If `adversarial: true`,** check every cell:
   - Determine model family for `judge_model` and `generator_model` per the family table in `docs/EXPERIMENT_FORMAT.md`
   - If they match, return `{"validation": "error", "error_class": "AdversarialPairingViolation", "error_message": "variant <id> has same-family judge/generator (<family>)"}`

5. **Apply repeats.** If `repeats > 1`, expand each variant into N cells with `--repNN` suffix.

6. **Apply budget caps.** Reject if `len(cells) > budget.max_cells` or `estimated_judge_calls > budget.max_judge_calls`.

7. **Determine round number.** Find highest existing round-NN under `<repo_path>/eval/rounds/`; new round = highest + 1. If `force_rerun: true`, reuse the same round.

8. **Mark cell idempotency.** For each cell, check whether `<round_dir>/experiment-<id>/variant-<vid>/results.yaml` already exists. Set `exists: true | false`.

9. **Return the cell list:**

```json
{
  "experiment_id": "...",
  "round_number": NN,
  "cells": [
    {
      "variant_id": "...",
      "orchestrator_model": "...",
      "generator_model": "...",
      "judge_model": "...",
      "scenarios": [...],
      "results_path": "...",
      "exists": true | false
    },
    ...
  ],
  "validation": "ok"
}
```

## Examples

<example>
Context: User just ran 5 rounds with the default Claude+nano-banana+gpt-5 triple, and visual_quality has plateaued at 3.8 for the last 3 rounds.

User: "Propose what to try next."

experiment-proposer (mode: propose):

Identifies plateau on visual_quality. Proposes (top 3 of 5):

1. **swap-generator-gpt-image-2** (info_gain: 8) — Hypothesis: "visual_quality plateau is bound by nano-banana, not the prompt." Variants: keep Claude orchestrator + gpt-5 judge constant; vary generator across {nano-banana baseline, gpt-image-2, gemini-3-pro-image-preview}. 3 cells × 8 scenarios = 24 judge calls. Clean ablation.

2. **adversarial-judge-swap** (info_gain: 7) — Hypothesis: "gpt-5 judge has self-enhancement bias on Claude orchestrator's output structure." Variants: same generator, swap judge to claude-opus-4-7 and gemini-2.5-pro. 2 cells × 8 scenarios = 16 judge calls.

3. **prompt-variant-cot** (info_gain: 6) — Hypothesis: "explicit chain-of-thought in the SUT prompt could break the plateau without changing models." Variants: original prompt + CoT-injected prompt. 2 cells × 8 scenarios = 16 judge calls.
</example>

<example>
Context: run-experiment.yaml's load-and-validate step calls in mode: validate.

Inputs: experiment_path: eval/experiments/2026-05-judge-comparison.yaml; repo_path: /path/to/project.

experiment-proposer (mode: validate):

Loads manifest. Reads default_models from config. Resolves cell `judge-claude` → orchestrator: claude-opus-4-7 (from default), generator: gpt-image-2 (from baseline), judge: claude-opus-4-7 (from cell). adversarial: true → check: judge family anthropic, generator family openai → cross-family OK. Resolves cell `judge-gpt5` → orchestrator: claude-opus-4-7, generator: gpt-image-2, judge: gpt-5 → judge family openai, generator family openai → SAME FAMILY → return AdversarialPairingViolation.
</example>
`````

**Step 2: Verify**

Run: `python3 -c "
import re
content = open('agents/experiment-proposer.md').read()
assert 'meta:' in content[:200] and 'name: experiment-proposer' in content[:300]
assert 'model_role:' in content
assert 'tool-filesystem' in content
assert content.count('<example>') >= 2
assert 'mode: propose' in content
assert 'mode: validate' in content
assert 'PROPOSE only' in content or 'PROPOSES' in content
print('experiment-proposer agent shape OK')
"`

Expected: `experiment-proposer agent shape OK`

**Step 3: Commit**

```bash
git add agents/experiment-proposer.md && git commit -m "feat: add experiment-proposer agent (propose + validate modes)"
```

---

### Task 39: Create `skills/evaluate/SKILL.md` (user-invocable)

**Files:**
- Create: `skills/evaluate/SKILL.md`

**Step 1: Create the user-invocable evaluate skill**

Create `skills/evaluate/SKILL.md` with the following exact content:

`````markdown
---
name: evaluate
description: |
  Evaluate any repo with the Amplifier Evaluator framework. Auto-detects whether
  to define new evals, run existing ones, or execute an experiment manifest, and
  dispatches to the appropriate underlying recipe. The single human-facing
  entry-point for the Evaluator bundle.

user_invocable: true
disable_model_invocation: false
model_role: [reasoning, general]
---

# /evaluate — Amplifier Evaluator entry-point

You are the smart-router for the Amplifier Evaluator framework. The user typed `/evaluate` (possibly with arguments) from inside a project. Your job is to detect what's there, decide which underlying recipe to run, and dispatch.

## Composition discipline (CRITICAL)

- **Never auto-fire on session start.** This skill runs ONLY when the user explicitly types `/evaluate`. When this bundle is composed into another bundle's session, this skill must remain dormant until invoked.
- **All side effects gated on user invocation.** Recipe dispatches happen only after the user typed the command.

## Detection rules

| Target repo state | Dispatch to |
|---|---|
| `eval/` does not exist OR `eval/rubric.yaml` missing | `recipes/define-evals.yaml` (3-stage with approval gates) |
| `eval/rubric.yaml` exists, no `eval/experiments/` referenced | `recipes/run-evals.yaml` (foreach over scenarios) |
| User passed an experiment path (`/evaluate experiments/foo.yaml`) | `recipes/run-experiment.yaml` |
| User passed `--strategy <name>` or per-cell model overrides | `recipes/api/evaluate.yaml` directly with overrides |
| User passed `--define` | Force `recipes/define-evals.yaml` even if `eval/` exists |

## Supported user gestures

| Gesture | Meaning |
|---|---|
| `/evaluate` | Auto-detect — runs define / run-evals / run-experiment based on repo state |
| `/evaluate experiments/<path>.yaml` | Run a specific experiment manifest |
| `/evaluate --define` | Force the define-evals flow even if `eval/` exists |
| `/evaluate --strategy <name>` | Direct facade call with this strategy |
| `/evaluate --judge-models gpt-5,claude-opus-4-7,gemini-2.5-pro` | Direct facade call with multi-jury override |
| `/evaluate --propose` | Skip dispatch — invoke `evaluator:experiment-proposer` to propose experiments |
| `/evaluate --self-eval` | Run the dashboard self-evaluation loop (requires cross-vendor judge configured) |

## Step-by-step

1. **Resolve the working directory.** If the user provided a `repo_path` argument, use it. Otherwise, use the current working directory.

2. **Read user arguments.** Parse for: experiment path, `--define`, `--strategy`, model overrides, `--propose`, `--self-eval`.

3. **If `--propose`:** delegate to `evaluator:experiment-proposer` in `mode: propose` and present the candidate list to the user. Stop here.

4. **If `--self-eval`:** dispatch the recursive evaluation of the bundle's own dashboard against `design/AESTHETIC_RUBRIC.md`. Stop here.

5. **Otherwise, detect.** Check (in order):
   - User passed an experiment path → run `run-experiment.yaml`
   - User passed `--define` → run `define-evals.yaml`
   - User passed `--strategy` or model overrides → run `api/evaluate.yaml` directly
   - `eval/rubric.yaml` is missing → run `define-evals.yaml`
   - `eval/rubric.yaml` is present → run `run-evals.yaml`

6. **Dispatch via the `recipes` tool.** Invoke `recipes(operation="execute", recipe_path="evaluator:recipes/<chosen>", context={...})` with the appropriate context vars.

7. **Surface the result.** Show the user: round number, overall score, verdict, dashboard path, and any block-severity findings from the reporter pre-flight.

## Examples

<example>
Context: User in a fresh project with no `eval/` directory.
User: `/evaluate`
Skill: Detects no rubric. Dispatches `recipes/define-evals.yaml` with `repo_path=<cwd>`. The 3-stage define flow runs with approval gates: scan → propose rubric → propose scenarios. After approvals, `eval/` is populated.
</example>

<example>
Context: User has run several rounds and wants to compare three judge models.
User: `/evaluate experiments/2026-05-judge-comparison.yaml`
Skill: Detects experiment path. Dispatches `recipes/run-experiment.yaml` with `experiment_path=eval/experiments/2026-05-judge-comparison.yaml` and `repo_path=<cwd>`. Matrix expands, idempotency check skips already-run cells, remaining cells execute via the facade. Variant Matrix dashboard view is the default tab in the regenerated dashboard.html.
</example>

<example>
Context: User wants to brainstorm what to try next based on recent results.
User: `/evaluate --propose`
Skill: Delegates to `evaluator:experiment-proposer` in `mode: propose`. Returns 3-7 ranked candidates with hypothesis, info-gain score, cost estimate, and a paste-ready manifest body. User picks one, saves it to `eval/experiments/`, then runs `/evaluate experiments/<that-file>.yaml`.
</example>

## Anti-patterns

- ❌ Running anything when invoked indirectly (e.g., loaded as part of another skill's context). Only run on explicit `/evaluate` user gesture.
- ❌ Inferring intent — if arguments are ambiguous, ask the user before dispatching.
- ❌ Modifying files in `eval/` outside of recipe-driven flows. The skill is a router; the recipes own all writes.
- ❌ Running `define-evals.yaml` without approval gates. The gates are part of the recipe; do not bypass them by calling the underlying agents directly.
`````

**Step 2: Verify**

Run: `python3 -c "
content = open('skills/evaluate/SKILL.md').read()
assert 'user_invocable: true' in content
assert 'name: evaluate' in content
assert content.count('<example>') >= 3
assert '/evaluate' in content
assert 'Composition discipline' in content
assert 'Never auto-fire' in content
print('evaluate skill shape OK')
"`

Expected: `evaluate skill shape OK`

**Step 3: Commit**

```bash
git add skills/evaluate/SKILL.md && git commit -m "feat: add user-invocable /evaluate skill (smart-router)"
```

---

### Task 40: Final Verification

**Files:**
- (no new files; verification only)

**Step 1: Verify the file tree**

Run: `find . -path ./node_modules -prune -o -path ./.git -prune -o -path ./story -prune -o -type f -print | grep -E '(\.md|\.yaml)$' | sort`

Expected: All files from the original Task 21 final verification PLUS:
- `agents/experiment-proposer.md`
- `skills/evaluate/SKILL.md`
- `recipes/run-experiment.yaml`
- `recipes/internal/run-sut-recipe.yaml`
- `docs/EXPERIMENT_FORMAT.md`
- `docs/COMPOSITION.md`
- `design/AESTHETIC_RUBRIC.md`
- `tests/fixtures/sample-project/README.md`
- `tests/fixtures/sample-project/synthetic-sut.yaml`
- `tests/fixtures/sample-project/eval/rubric.yaml`
- `tests/fixtures/sample-project/eval/config.yaml`
- `tests/fixtures/sample-project/eval/scenarios/scenario-01-greeting.yaml`
- `tests/fixtures/sample-project/eval/scenarios/scenario-02-summary.yaml`
- `tests/fixtures/sample-project/eval/scenarios/scenario-03-question.yaml`
- `tests/fixtures/sample-project/eval/experiments/test-matrix.yaml`
- `tests/test_integration_facade.py`
- `docs/plans/2026-05-05-evaluator-bundle-experiments-and-self-eval-design.md`
- `docs/plans/2026-05-05-evaluator-bundle-experiments-and-self-eval-implementation.md`

**Step 2: Parse all YAML and Markdown frontmatter**

Run:

```bash
python3 <<'PY'
import yaml
import sys
from pathlib import Path

yaml_files = list(Path('.').glob('**/*.yaml')) + list(Path('.').glob('**/*.yml'))
yaml_files = [p for p in yaml_files if '.git' not in p.parts and 'story' not in p.parts and 'node_modules' not in p.parts]

errors = []
for f in yaml_files:
    try:
        yaml.safe_load(f.read_text())
    except Exception as e:
        errors.append(f'{f}: {e}')

if errors:
    print('YAML PARSE ERRORS:')
    for e in errors:
        print(f'  {e}')
    sys.exit(1)

print(f'All {len(yaml_files)} YAML files parse cleanly')
PY
```

Expected: `All N YAML files parse cleanly`

**Step 3: Verify the agent + skill frontmatter**

Run:

```bash
python3 <<'PY'
import re, yaml
from pathlib import Path

for f in list(Path('agents').glob('*.md')) + list(Path('skills').glob('**/SKILL.md')):
    text = f.read_text()
    m = re.match(r'^---\n(.*?)\n---', text, re.DOTALL)
    assert m, f'{f}: no frontmatter'
    fm = yaml.safe_load(m.group(1))
    if 'agents' in f.parts:
        assert 'meta' in fm and 'name' in fm['meta'], f'{f}: missing meta.name'
        assert 'model_role' in fm['meta'], f'{f}: missing meta.model_role'
        assert 'tools' in fm['meta'], f'{f}: missing meta.tools'
    else:
        assert 'name' in fm, f'{f}: missing name'
        assert 'description' in fm, f'{f}: missing description'

print('All agent and skill frontmatter valid')
PY
```

Expected: `All agent and skill frontmatter valid`

**Step 4: Verify clean working tree**

Run: `git status --porcelain`

Expected: empty (all 19 tasks committed)

**Step 5: Verify commit count**

Run: `git log --oneline | head -25`

Expected: 19 new commits since the v1.0 plan (Task 21) plus the design.md addendum commit, all with `feat:` / `fix:` / `refactor:` prefixes per Conventional Commits.

**Step 6: Run unit tests**

Run: `python3 -m pytest tests/ -v -k "not integration"`

Expected: All non-integration tests pass (the original 11 + the 4 new fixture-shape tests).

**Step 7: Commit verification report**

If everything passes, no commit is required for this task — the verification confirms all 19 prior task commits are valid.

---

## Out of scope for this addendum

These items were considered and explicitly deferred:

- **`type: agent` and `type: command` SUT dispatchers fully wired** — Task 29 implements `type: recipe` and stubs the other two. Full implementations are tracked as future work; the stub returns `NOT_IMPLEMENTED` clearly so users hitting the path get a useful error.
- **Auto-research / improvement loop** — companion `amplifier-bundle-improvement-loop` bundle. The composition contracts (Contracts 1, 2, 3, 5 in v1.0 + Contract 6 in this addendum) define the seam.
- **Convergence guards** — score-decline revert, plateau detection, prompt-bloat guard. Belongs in the improvement-loop bundle.
- **Experiment-proposer's heuristic refinement** — initial weights are documented in Task 38 but will need calibration as real-world experience accumulates. Open question carried into v1.2.

## Open questions carried forward

From the design addendum's Open Questions section:

1. Experiment-proposer prioritization heuristic refinement (initial weights set; refine after real-world use)
2. `type: command` SUT sandbox vs trust-based decision (currently opt-in flag — Task 27)
3. Resume-from-cell partial-failure semantics (currently idempotent-by-default — Task 32)
4. AESTHETIC_RUBRIC.md hosting location (resolved: `design/`)
5. Default model triple fallback (resolved: variant → manifest baseline → config defaults → hard error)

The five locked-in decisions are reflected in the implementation; the heuristic refinement question (#1) will recur as the proposer gathers data.