# Amplifier Evaluator

**Reusable evaluation framework for AI projects** — define rubrics, run LLM-as-judge evaluations, compare model triples in matrix experiments, and track quality over time. Works with Amplifier bundles, plain code projects, or any system that produces outputs you want to score.

> **Status:** v1.1 (foundation + experiments + dashboard quality complete · ambient discovery and polish layers deferred). See [Roadmap](#roadmap) for what's done and what's next.

---

## Why this exists

Multiple Amplifier projects (infographic-builder, presentation-builder, nanoppt, diagram-beautifier) had each independently rebuilt their own evaluation harness. Same pieces every time: rubric definition, scenarios, judging logic, scorecards, dashboards. None of those tools survived past their original project, and none of them shared discipline.

On top of that, every time a new model dropped (GPT-5, GPT-5.5, Claude 4-7, Gemini 3.1, gpt-image-2, …) the question *"is the new one actually better, in which dimensions, on which scenarios?"* required hand-rolling a comparison harness from scratch.

This bundle solves both problems:

1. **A single evaluation framework** with proper LLM-as-judge methodology — justification-before-score, adversarial model selection (judge family ≠ generator family), 60/25/15 scenario coverage, calibration targets, bias mitigation.
2. **A first-class experiment framework** for model-matrix comparisons — vary `{orchestrator × generator × judge}` as independent dimensions, run a manifest of variant cells against the same scenarios, see them side-by-side in a Variant Matrix dashboard.

---

## How it works (5-minute mental model)

```
┌──────────────────────────────────────────────────────────────────┐
│  Your project (any repo)                                         │
│                                                                  │
│  eval/                                                           │
│   ├── rubric.yaml          ← weighted dimensions + verdict       │
│   ├── config.yaml          ← judge model, SUT type, defaults     │
│   ├── scenarios/*.yaml     ← coverage matrix (60/25/15)          │
│   ├── experiments/*.yaml   ← optional: model-triple matrices     │
│   ├── rounds/round-NN/     ← per-round artifacts                 │
│   ├── scorecard.csv        ← longitudinal trend data             │
│   └── dashboard.html       ← self-contained, file://-openable    │
└──────────────────────────────────────────────────────────────────┘
         ▲                                              │
         │ writes artifacts                             │ user opens
         │                                              ▼
┌──────────────────────────────────────────────────────────────────┐
│  Evaluator bundle (this repo)                                    │
│                                                                  │
│  Recipes:                                                        │
│   ├── define-evals.yaml    ← scan repo → propose rubric →        │
│   │                          generate scenarios (3 approval gates)│
│   ├── run-evals.yaml       ← foreach scenario: run SUT → judge   │
│   ├── run-experiment.yaml  ← foreach variant cell: call facade   │
│   └── api/evaluate.yaml    ← stable v1.1.0 facade contract       │
│                                                                  │
│  Agents:                                                         │
│   ├── repo-scanner         ← discovers project shape             │
│   ├── rubric-designer      ← writes rubric YAML                  │
│   ├── scenario-generator   ← builds coverage matrix              │
│   ├── judge                ← scores against rubric               │
│   ├── reporter             ← dashboard + scorecard               │
│   └── experiment-proposer  ← validates manifests, ranks ideas    │
└──────────────────────────────────────────────────────────────────┘
```

**Three levels of artifacts** in the target repo's `eval/` directory:

- **Inputs** (you author or the framework proposes): `rubric.yaml`, `config.yaml`, `scenarios/`, `experiments/`
- **Outputs** (the framework writes): `rounds/round-NN/`, `scorecard.csv`, `dashboard.html`
- **No state** lives inside this bundle — everything is in your project's `eval/` directory and committable to its git history.

**Three levels of orchestration:**

- **`recipes/api/evaluate.yaml`** — the stable v1.x machine-callable facade. Other bundles (and the future improvement-loop bundle) call this. Never break this contract.
- **`recipes/run-experiment.yaml`** — fans out a manifest's variant matrix, calls the facade per cell.
- **`recipes/run-evals.yaml`** + **`recipes/define-evals.yaml`** — single-round routine evaluation and first-time setup with approval gates.

**Three judging strategies** (configurable in `eval/config.yaml`):

- `single-judge` — one model scores all dimensions (lowest cost; default)
- `multi-jury` — N models score independently, aggregator combines (majority vote, mean+variance flag, weighted)
- `adversarial-critics` — three critic roles (fact-checker, consistency-auditor, quality-assessor) feed a synthesizer

---

## Setup

### Prerequisites

- **Amplifier CLI** installed (`pip install amplifier-core` or `uv tool install amplifier`)
- **At least two model providers** with API keys (the framework requires *cross-vendor* judging — judge family must differ from generator family; see [Methodology](#methodology))
### Install the bundle

**Option A — Add as a remote bundle (production use):**

```bash
amplifier bundle add git+https://github.com/singh2/amplifier-bundle-evaluator.git
```

**Option B — Add as a local bundle (development on the bundle itself):**

```bash
git clone https://github.com/singh2/amplifier-bundle-evaluator.git ~/Development/amplifier-bundle-evaluator
amplifier bundle add ~/Development/amplifier-bundle-evaluator
```

### Configure provider keys

The framework expects keys for at least two providers (one for SUT generation, a different family for the judge). Standard Amplifier env vars:

```bash
export ANTHROPIC_API_KEY=...
export OPENAI_API_KEY=...
export GOOGLE_API_KEY=...        # for Gemini
```

You only need the families relevant to your `eval/config.yaml`'s `default_models` and judge model.

### Verify the install

```bash
amplifier run
```

In the session, you can ask things like:
- *"Set up evals for this project"* → delegates to `evaluator:repo-scanner`
- *"Run my evals"* → calls `recipes/run-evals.yaml`
- *"Compare GPT-5.5 against Claude on my visual_quality dimension"* → guidance toward an experiment manifest

> **Note (Phase 2 deferred):** The user-invocable `/evaluate` slash command is planned but not yet shipped. For now, invoke recipes and agents directly via natural language or the `recipes` tool. The agents respond to natural-language requests; see [Usage scenarios](#usage-scenarios) below.

---

## Usage scenarios

Four concrete workflows, in order from "I have nothing" to "I'm comparing seven models."

### Scenario 1 — Set up evals on a project for the first time

You have a project (Amplifier bundle or otherwise) and no `eval/` directory. You want a rubric, scenarios, and a dashboard.

Inside an Amplifier session in your project's directory:

> **You:** *"Set up evals for this project."*

The agent will run `recipes/define-evals.yaml` — a 3-stage staged recipe with approval gates:

1. **Discovery.** `evaluator:repo-scanner` reads your project (bundle.md, configs, README, agents, tests, recent commits) and reports back: *"This looks like a presentation-builder bundle. Here are 6 quality dimensions I'd evaluate it on, here are the failure modes I'd probe, here's the judge strategy I'd recommend."* You approve, redirect, or revise.
2. **Scenarios.** `evaluator:scenario-generator` builds a coverage matrix (60% representative / 25% edge / 15% adversarial) and writes draft `eval/scenarios/*.yaml`. You review.
3. **Artifacts.** `evaluator:rubric-designer` writes `eval/rubric.yaml`, `eval/config.yaml`, dashboard shell. You confirm.

End state: your project has a populated `eval/` directory, ready to run.

### Scenario 2 — Run a routine round

You have evals set up and made a change to your bundle. You want to score it against the existing rubric.

> **You:** *"Run my evals."*

The agent runs `recipes/run-evals.yaml`. For each scenario in `eval/scenarios/`:

1. The dispatcher invokes your SUT (per `system_under_test.type` in `eval/config.yaml`)
2. Captures the SUT output AND the prompt that fed it
3. Hands both to `evaluator:judge` for rubric scoring with justification-before-score
4. Writes `eval/rounds/round-NN/results.yaml` and appends a row to `eval/scorecard.csv`
5. Regenerates `eval/dashboard.html`

You open `eval/dashboard.html` in your browser and see four views:
- **Trend** — overall score over time
- **Round Comparison** — round-A vs round-B delta tables
- **Round Detail** — one round's scenarios in a sortable table
- **Case Inspector** — one scenario's per-dimension scores with judge justifications, evidence, and prompts

### Scenario 3 — Compare model triples (the experiment scenario)

A new model dropped. You want to know if you should switch.

**Step 1 — author an experiment manifest** (a few minutes of YAML):

```yaml
# eval/experiments/2026-05-claude-vs-gpt.yaml
id: 2026-05-claude-vs-gpt
hypothesis: "Does GPT-5.5 + gpt-image-2 beat Claude + nano-banana on visual_quality?"

baseline:
  judge_model: gpt-5

variants:
  - id: claude-nano-baseline
    orchestrator_model: claude-opus-4-7
    generator_model: nano-banana
  - id: gpt55-gptimg2
    orchestrator_model: gpt-5.5
    generator_model: gpt-image-2
  - id: claude-gptimg2
    orchestrator_model: claude-opus-4-7
    generator_model: gpt-image-2

adversarial: true   # enforces judge_family ≠ generator_family per cell
repeats: 1
budget:
  max_cells: 6
  max_judge_calls: 30
```

The terse form: any field omitted in a variant cell falls through to `baseline:` (manifest-level), then to `default_models:` in `eval/config.yaml` (project-level), then hard-errors. The runner never silently picks a model behind your back. See [docs/EXPERIMENT_FORMAT.md](docs/EXPERIMENT_FORMAT.md) for the full schema.

**Step 2 — run the experiment:**

```bash
amplifier tool invoke recipes operation=execute \
  recipe_path=evaluator:recipes/run-experiment.yaml \
  context='{"experiment_path": "eval/experiments/2026-05-claude-vs-gpt.yaml", "repo_path": "."}'
```

(or ask the agent in a session to run it for you)

The runner:
1. Validates the manifest, expands the matrix, applies the adversarial-pairing rule and budget caps
2. Calls `recipes/api/evaluate.yaml` per cell with the cell's model triple as overrides
3. Captures the SUT prompt and judge prompts for every (scenario × variant) pair
4. Idempotently skips successful cells if you re-run the same manifest (use `--force-rerun` to override)
5. Regenerates `dashboard.html` with the **Variant Matrix** view as the default tab

You open the dashboard. Rows = scenarios, columns = your three variants, cells = score badge + verdict pill + thumbnail. **Hover any cell to see the SUT prompt that produced it.** Click any cell to drill into Case Inspector with the judge's justifications. You can answer "did GPT-5.5 actually help, in which dimensions, on which scenario types?" with data — not vibes.

### Scenario 4 — Find out what to try next

You've run several rounds and things have plateaued. You want ideas.

> **You:** *"Propose experiments to try next."*

The agent invokes `evaluator:experiment-proposer` (in propose mode) against your scorecard. It returns 3–7 ranked candidates by **information gain** (cost reported but not weighted):

- *Rank 1: swap-generator-gpt-image-2* — "visual_quality plateau is bound by the generator, not the prompt." Clean ablation: 3 cells × 8 scenarios.
- *Rank 2: cross-vendor-jury-gemini* — "narrative_coherence variance suggests judge disagreement." Adds Gemini as a third juror.
- *Rank 3: prompt-cot-variant* — "explicit chain-of-thought in SUT prompt could break the plateau without changing models."

Each candidate ships with a paste-ready manifest YAML body, hypothesis, expected signal, and cost estimate. You pick one, save it to `eval/experiments/`, run Scenario 3.

The proposer **only proposes**. It doesn't run anything; it doesn't auto-mutate prompts; it doesn't claim convergence. Ratchet loops and SUT mutation are explicitly the job of a separate future `amplifier-bundle-improvement-loop` (deferred by design).

---

## Methodology

The framework's evaluation methodology is sourced from Eugene Yan, Hamel Husain, Anthropic, and Braintrust research. Five non-negotiable principles enforced by the `judge` agent:

1. **Justification before score.** The judge writes its analysis BEFORE committing to a numeric score per dimension. Improves correlation with human judgments from 0.51 to 0.66 (Spearman ρ).
2. **Adversarial model selection.** Judge model must be from a different family than the model that produced the output. Same-family judging shows ~5–7% self-enhancement bias.
3. **One dimension at a time.** Score each dimension independently; don't average until aggregation.
4. **Evidence-based.** Every score must cite specific evidence (positive and negative) from the output.
5. **Structured JSON output.** Reliable parsing, no ambiguity in downstream tooling.

**Bias mitigation table** (from `context/methodology.md`):

| Bias | Magnitude | Mitigation |
|---|---|---|
| Position bias | ~40% inconsistency | Evaluate both orderings in pairwise comparisons |
| Verbosity bias | ~15% inflation | Reward conciseness explicitly in rubric |
| Self-enhancement | 5–7% boost | Use cross-family judges (always) |
| Authority bias | varies | Anonymize provenance when possible |

**Calibration targets:** Spearman ρ > 0.7 for ranking, Cohen's κ > 0.7 for absolute scoring, > 75% human agreement.

**Scenario composition:** 60% representative, 25% edge cases, 15% adversarial / known failures.

Full methodology lives in [`context/methodology.md`](context/methodology.md) (12 sections, ~400 lines). Loaded only when an evaluator agent spawns — never pollutes the parent session's context.

---

## Roadmap

The bundle landed in three phases of an additive v1.1 plan; two phases are deferred.

| Phase | Status | What it covers |
|---|---|---|
| **0 — Foundation** | ✅ Done | Run-sut dispatcher, schema additions, fixture + integration test, bug fix |
| **1 — Model matrix** | ✅ Done | Experiment manifest format, facade v1.1.0 (additive), `run-experiment.yaml`, `experiment-proposer` agent |
| **2 — Ambient discovery** | ⏳ Deferred | `/evaluate` user-invocable slash command, `eval-strategy` agent-loadable skill, agent `meta.description` hardening, awareness file as teaching trigger-map. The work that makes the framework feel like `crusty-old-engineer` or `design-intelligence` — proactively pulled in by the model when the user mentions evals in any conversation. |
| **3 — Dashboard quality** | ✅ Done | Variant Matrix view + hover-prompt + multi-judge toggle (Same-Family / Adversarial / Cross-Vendor), §9 Anti-Pattern Catalog (24 banned patterns), 12-criterion `AESTHETIC_RUBRIC.md`, reporter pre-flight + self-eval loop |
| **4 — Polish** | ⏳ Deferred | Real fan-out for `multi-jury.yaml` and `adversarial-critics.yaml` (currently single delegations with embedded fan-out instructions to the judge), `type: agent` and `type: command` SUT dispatchers (currently stubbed with `NOT_IMPLEMENTED`), non-bundle-repo guidance in `repo-scanner`, `COMPOSITION.md` for downstream bundles |

**Continuous Improvement Loop** — The `continuous-improvement.yaml` recipe automates the eval-analyze-refine cycle with convergence detection. It iteratively runs evaluations, analyzes calibration metrics, proposes high-information-gain experiments, presents changes at approval gates, and repeats until score delta < 0.05 and no high-info proposals remain. Budget enforcement via max_iterations (default 5), wall-clock timeout, and optional API cost ceiling.

Usage:
```bash
amplifier tool invoke -B evaluator recipes operation=execute \
  recipe_path=@evaluator:recipes/continuous-improvement.yaml \
  context='{"project_path": ".", "max_iterations": 5}'
```

Prerequisites: eval/rubric.yaml and at least one round of results (run `define-evals.yaml` and `run-evals.yaml` first).

See [`docs/plans/2026-05-05-evaluator-bundle-experiments-and-self-eval-design.md`](docs/plans/2026-05-05-evaluator-bundle-experiments-and-self-eval-design.md) for the full v1.1 design rationale and the explicit boundary discipline.

---

## Honest caveats

Things you should know before you build on this:

- **The `/evaluate` slash command does not exist yet.** Phase 2 ships it. For now, invoke via natural language inside an Amplifier session or via direct `recipes` tool calls.
- **`type: agent` and `type: command` SUT dispatchers are stubs.** They return `NOT_IMPLEMENTED` cleanly. `type: recipe` (the most common case for Amplifier-shaped projects) is fully wired. Phase 4 wires the other two.
- **`multi-jury` and `adversarial-critics` strategies don't actually fan out yet.** They're currently single delegations to the `judge` agent with embedded prompt instructions to act as a jury / critic ensemble. Real `foreach` over jury_models or critic-roles is Phase 4 work. For now, results from these strategies should be treated as approximations — use `single-judge` with cross-vendor adversarial for the strongest signal until Phase 4 lands.
- **The integration test (`tests/test_integration_facade.py`) requires `AMPLIFIER_E2E=1`** and provider API keys to actually run end-to-end. Without that env var, only 4 fixture-shape tests run.
- **Pytest emits `PytestUnknownMarkWarning: Unknown pytest.mark.integration` warnings.** Cosmetic. To silence, add to `pyproject.toml`:
  ```toml
  [tool.pytest.ini_options]
  markers = ["integration: requires AMPLIFIER_E2E=1 and provider API keys"]
  ```
- **The dashboard's Variant Matrix view is specified, not yet rendered.** The reporter agent has the full spec for the new view, hover-prompt affordance, and multi-judge toggle. The first time you run an experiment, the agent will produce the rendered HTML. No static example exists in the repo.

---

## Repository structure

```
amplifier-bundle-evaluator/
├── README.md                         (this file)
├── bundle.md                         entry point — name, version, includes
├── behaviors/
│   └── evaluator.yaml                wires agents, tool-skills, context
├── agents/                           the six specialist agents
│   ├── repo-scanner.md
│   ├── rubric-designer.md
│   ├── scenario-generator.md
│   ├── judge.md
│   ├── reporter.md
│   └── experiment-proposer.md        (v1.1)
├── recipes/
│   ├── api/evaluate.yaml             v1.1.0 stable facade
│   ├── define-evals.yaml             3-stage setup with approval gates
│   ├── run-evals.yaml                routine round (foreach scenarios)
│   ├── run-experiment.yaml           v1.1 — matrix runner
│   ├── strategies/
│   │   ├── single-judge.yaml
│   │   ├── multi-jury.yaml           (Phase 4: real fan-out pending)
│   │   └── adversarial-critics.yaml  (Phase 4: real fan-out pending)
│   └── internal/
│       └── run-sut-recipe.yaml       v1.1 — type:recipe SUT dispatcher
├── skills/
│   ├── eval-methodology/SKILL.md     compact living KB
│   └── writing-rubrics/SKILL.md      tactical rubric authorship
├── context/
│   ├── evaluator-awareness.md        always-on (thin)
│   └── methodology.md                heavy reference (loaded by agents)
├── design/
│   ├── DESIGN.md                     Sentry-inspired dashboard design system
│   │                                 + §9 Anti-Pattern Catalog (v1.1)
│   └── AESTHETIC_RUBRIC.md           v1.1 — 12-criterion self-eval rubric
├── docs/
│   ├── RUBRIC_FORMAT.md              rubric.yaml schema
│   ├── OUTPUT_SCHEMAS.md             round results, scorecard, judge JSON
│   ├── EXPERIMENT_FORMAT.md          v1.1 — manifest schema
│   └── plans/                        design + implementation plan history
│       ├── 2026-04-14-evaluator-bundle-design.md
│       ├── 2026-04-14-evaluator-bundle-implementation.md
│       ├── 2026-05-05-evaluator-bundle-experiments-and-self-eval-design.md
│       └── 2026-05-05-evaluator-bundle-experiments-and-self-eval-implementation.md
└── tests/
    ├── test_integration_facade.py    v1.1 — end-to-end fixture-driven test
    ├── test_*.py                     11 structural conformance tests
    └── fixtures/
        └── sample-project/           v1.1 — minimal end-to-end fixture
```

---

## Composition contract

This bundle is includable into other bundles' sessions. Stable surfaces (will not break across v1.x):

- **Six agent names** — `evaluator:repo-scanner`, `:rubric-designer`, `:scenario-generator`, `:judge`, `:reporter`, `:experiment-proposer`
- **Facade recipe** — `recipes/api/evaluate.yaml` v1.x input/output contract
- **Schemas** — `RUBRIC_FORMAT.md`, `EXPERIMENT_FORMAT.md`, the round results YAML and scorecard CSV shapes
- **Eval directory convention** — `<project>/eval/` is where artifacts live

Internal surfaces (other recipes, agent prompt internals, methodology content) may change without notice.

The future `amplifier-bundle-improvement-loop` will call this facade as a stable seam. See [`docs/plans/2026-04-14-evaluator-bundle-design.md`](docs/plans/2026-04-14-evaluator-bundle-design.md) §Composition Contracts for the full v1.0 contract; the v1.1 addendum extends it additively.

---

## Getting help

- **Methodology questions** — load `skills/eval-methodology` or read `context/methodology.md`
- **Rubric authoring** — load `skills/writing-rubrics`
- **Experiment manifest schema** — `docs/EXPERIMENT_FORMAT.md`
- **Design / dashboard questions** — `design/DESIGN.md` (anti-pattern catalog in §9) and `design/AESTHETIC_RUBRIC.md`
- **Architecture and composition** — `docs/plans/2026-04-14-evaluator-bundle-design.md` and the v1.1 addendum at `docs/plans/2026-05-05-…-design.md`

---

## License

Private repo. License TBD. Until a LICENSE file lands, treat as "all rights reserved."