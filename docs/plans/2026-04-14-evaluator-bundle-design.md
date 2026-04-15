# Amplifier Evaluator Bundle Design

## Goal

Create a reusable evaluation framework bundle (`amplifier-bundle-evaluator`) for the Amplifier ecosystem that allows any team building Amplifier projects to systematically define, run, and track evaluations. The system intelligently scans a project repo, proposes evaluation rubrics and test scenarios, runs configurable LLM-as-judge evaluations, and presents results in a well-designed dashboard with longitudinal tracking.

A separate future bundle (`amplifier-bundle-improvement-loop`) will handle automated continuous improvement cycles. This design includes composition contracts to enable that future bundle.

## Background

### The Problem

Multiple Amplifier projects (infographic-builder, presentation-builder, canvas-specialists, diagram-beautifier, shadow-operator) have independently built their own evaluation harnesses. Each reinvents: rubric definition, scoring, reporting, scenario management. There is no shared evaluator bundle or skill in the ecosystem today. An empty `/Development/evaluator/` directory exists, planned but not yet populated.

### Existing Eval Harnesses (Gene Transfer Sources)

| Project | Approach | Rubric Format | Scoring |
|---------|----------|---------------|---------|
| **Infographic Builder** | Python package (rubric.py, cli.py, viewer.py, report.py) | Python dicts, 5-6 dimensions | GPT-4o vision API, HTML dashboard viewer, scenario expansion across 23 aesthetics |
| **Presentation Builder** | Recipe + markdown rubric | 12-dimension weighted rubric with explanation-before-score | Visual pipeline (screenshots → VLM → judge), self-improving loop with 3 convergence guards (decline revert, plateau detection, bloat guard), 17 rounds across 11 scenarios |
| **Canvas Specialists** | Adversarial critic pattern | Embedded in recipe steps | Three specialized critics (fact-checker, inference challenger, consistency auditor) |
| **Shadow Operator** | Markdown rubrics | Markdown tables, 50-100 point | Smoke test pass/fail |

### Inspirations

- **Karpathy's AutoResearch**: 3-file architecture (human-owned `program.md`, agent-owned `train.py`, immutable `prepare.py` as neutral judge). "Ratchet loop" — only accepts improvements, reverts failures. Known weakness: can't take a step backward for a larger gain. Inspired the future improvement loop design.
- **Eval Platform Research**: Braintrust, W&B Weave, LangSmith, Langfuse, Arize Phoenix, Evidently AI — analyzed for dashboard UX patterns.
- **awesome-design-md**: Collection of 66 DESIGN.md files in Google Stitch format. Sentry's DESIGN.md identified as the best structural reference for data-dense dashboard design.

### State-of-the-Art Eval Best Practices

- **Justification-before-score** (G-Eval): Chain-of-thought evaluation steps before scoring improved correlation with human judgments from 0.51 to 0.66 (Spearman ρ).
- **Integer categorical scales** (1-5 preferred): Clear explanation of what each score level means per dimension.
- **Orthogonal dimensions**: Each dimension measures a different, non-overlapping aspect of quality.
- **Adversarial model selection**: The judge model should always be different from the model that produced the output, ideally from a different model family.
- **Bias mitigation**: Position bias (~40% inconsistency — evaluate both orderings), verbosity bias (~15% inflation — reward conciseness), self-enhancement bias (5-7% boost — use cross-family models).
- **Calibration targets**: Spearman ρ > 0.7 for ranking, Cohen's κ > 0.7 for absolute scoring, >75% human agreement.
- **Golden dataset composition**: 60% representative, 25% edge cases, 15% adversarial/known failures.
- **Temperature = 0** for evaluation consistency.
- **Structured JSON output** for reliable parsing.

## Approach

### Alternatives Considered

Three approaches were evaluated:

**Approach A: Design-Intelligence Pattern** — Philosophy-driven agent constellation. Rich, modular, each agent independently composable. More complex to build and potentially heavier in the root session.

**Approach B: Recipe-First** — Lightweight bundle, heavy recipes. Fewer agents, more recipe orchestration. Simpler but less composable — agents become tightly coupled to recipe steps.

**Approach C: Hybrid (Agent Constellation + Recipe Pipelines)** — Agents exist as independent, composable units. Recipes orchestrate them into guided pipelines with approval gates. Both tracks use the same agents underneath.

### Chosen: Approach C (Hybrid)

This gives the composability of A with the guided experience of B. The Superpowers bundle validates this pattern — its docs say "Modes give you the steering wheel; recipes give you cruise control." Both tracks use the same agents.

**Foundation Expert confirmed:** Recipe-first with approval gates is the recommended pattern for staged workflows with human checkpoints. Agents remain available for ad-hoc use.

**Recipe Author confirmed:** Staged recipes with approval gates, foreach loops for scenario iteration, conditional dispatch for judge strategies, and facade recipes for cross-bundle composition.

The key architectural insight from Recipe Author: use a **facade recipe** pattern. A stable, documented `recipes/api/evaluate.yaml` entry point with a clear input/output contract. The improvement-loop bundle calls this facade, never the internal recipes. Internally, the facade dispatches to phase sub-recipes, and the judge strategy uses conditional dispatch to separate strategy recipes.

## Architecture

### Bundle Structure

```
amplifier-bundle-evaluator/
├── bundle.md                          # Thin entry: includes foundation + evaluator behavior
├── behaviors/
│   └── evaluator.yaml                 # THE capability: agents + tools + skills config
├── agents/
│   ├── repo-scanner.md                # Discovery: scans repos, produces structured understanding
│   ├── rubric-designer.md             # Reasoning: proposes evaluation rubrics from scan + methodology
│   ├── scenario-generator.md          # Test cases: builds coverage matrix of scenarios
│   ├── judge.md                       # Evaluation: configurable scoring engine
│   └── reporter.md                    # Visualization: generates dashboard HTML
├── recipes/
│   ├── define-evals.yaml              # Full setup pipeline with approval gates
│   ├── run-evals.yaml                 # Run evaluations against existing rubric + scenarios
│   ├── api/
│   │   └── evaluate.yaml              # Stable facade for external callers (composition contract)
│   └── strategies/
│       ├── single-judge.yaml          # Single model scores with justification-before-score
│       ├── multi-jury.yaml            # 3-5 models score independently, majority vote
│       └── adversarial-critics.yaml   # Specialized critic agents attack from different angles
├── skills/
│   ├── eval-methodology/
│   │   └── SKILL.md                   # Living knowledge base: eval philosophy + best practices
│   └── writing-rubrics/
│       └── SKILL.md                   # Tactical skill: how to write dimensions and scoring criteria
├── context/
│   ├── evaluator-awareness.md         # Thin pointer (~30 lines) for root sessions
│   └── methodology.md                 # Heavy eval methodology, @-referenced by agents
├── design/
│   └── DESIGN.md                      # Design system for dashboard (adapted from Sentry)
└── docs/
    ├── RUBRIC_FORMAT.md               # Rubric schema documentation
    └── OUTPUT_SCHEMAS.md              # Agent output contracts
```

### Thin Bundle Pattern

Following design-intelligence:

- `bundle.md` is a thin entry point — includes foundation + the evaluator behavior
- `behaviors/evaluator.yaml` declares agents, tools (tool-skills), and context
- Heavy knowledge loads only when agents spawn (context sink pattern)
- Skills distributed via `tool-skills` config in the behavior YAML with git URIs pointing to the `skills/` subdirectory

### Project-Level Eval Artifacts

When a user runs the define-evals pipeline, these artifacts are generated in their project:

```
their-project/
└── eval/
    ├── rubric.yaml              # Dimensions, weights, 1-5 scoring criteria per level
    ├── config.yaml              # Judge strategy, model preferences, verdict thresholds
    ├── scenarios/
    │   ├── scenario-01.yaml     # Individual test cases with inputs and metadata
    │   ├── scenario-02.yaml
    │   └── ...
    ├── rounds/
    │   ├── round-01/            # Per-round results
    │   │   ├── results.yaml     # Per-scenario scores with full justifications
    │   │   └── report.md        # Round summary
    │   └── round-02/
    ├── scorecard.csv            # Cross-round tracking: round, scenario, overall + per-dimension scores
    └── dashboard.html           # Self-contained HTML viewer (regenerated each run)
```

## Components

### Agent 1: `evaluator:repo-scanner`

**Role:** Discovery agent. Reads a project's repo (docs, code, agents, context, README, examples) and produces a structured understanding of what the system does, its inputs/outputs, quality dimensions that likely matter, and probable failure modes. Also performs "gene transfer" — reads reference projects to learn what eval patterns worked for similar systems.

**Input:** Repo path + optional user guidance + optional reference project paths.

**Output:** Structured scan results including project description, input/output types, proposed quality dimensions, identified failure modes, and reference project learnings.

### Agent 2: `evaluator:rubric-designer`

**Role:** Reasoning agent. Takes the repo scan + eval methodology (loaded from skills/context) + user guidance, and proposes a complete rubric. This is the agent that reasons deeply about "what is the best way to test this project" based on its specific nature.

**Input:** Scan results + eval methodology context + optional user guidance.

**Output:** Complete rubric including dimensions with weights, 1-5 scoring criteria with explicit definitions per level, overall verdict thresholds (PASS/MARGINAL/FAIL), and recommended judge strategy.

**Key behaviors:**

- Applies orthogonal dimension principle — no overlapping dimensions
- Generates explicit per-level scoring definitions (what makes a 5 vs 3 vs 1)
- Weights dimensions based on project nature (visual projects weight visual quality higher)
- Suggests appropriate judge strategy based on project stakes and nature

### Agent 3: `evaluator:scenario-generator`

**Role:** Test case builder. Takes the approved rubric + project understanding and generates a coverage matrix of test scenarios.

**Input:** Approved rubric + scan results + optional user scenario guidance.

**Output:** Set of scenario YAML files covering a coverage matrix. Each scenario has: input prompt/data, expected quality signals, metadata (category, difficulty tier, purpose).

**Key behaviors:**

- Builds coverage matrix across relevant axes (input types × audience × complexity × edge cases)
- Follows 60/25/15 split: representative scenarios, edge cases, adversarial/guardrail scenarios
- Generates guardrail scenarios (hallucination resistance, data overload, conflicting requirements)
- Tags scenarios with metadata for filtering in dashboard

### Agent 4: `evaluator:judge`

**Role:** Configurable evaluation engine. Runs a single evaluation against the rubric. Configurable for three strategies via `eval/config.yaml`.

**Input:** Scenario + system output + rubric + judge strategy config.

**Output:** Structured evaluation result including per-dimension scores with full justifications, overall score, verdict (PASS/MARGINAL/FAIL), and metadata (model used, timestamp, strategy).

**Three strategies:**

**Single Judge.** One model scores with justification-before-score. The model must be different from the model that produced the output (ideally a different model family). Produces chain-of-thought analysis per dimension before assigning a numeric score. Temperature = 0 for consistency. Structured JSON output.

**Multi-Model Jury.** 3-5 models from different families (Claude, GPT, Gemini) each score independently using the same rubric and justification-before-score process. Results aggregated by majority vote. Disagreements flagged with all models' justifications preserved. Reduces biases 30-40%.

**Adversarial Critics.** Purpose-built critic agents that actively try to find weaknesses. A fact-checker looking for hallucinations, a consistency auditor looking for contradictions, a quality assessor looking for shortcuts. These aren't just scoring — they're attacking. Scores derived from critic findings.

**Non-negotiable principle across all strategies:** The judge model is always different from the model that produced the output. This is encoded in the eval methodology and enforced by the judge agent.

### Agent 5: `evaluator:reporter`

**Role:** Visualization agent. Collects round results, updates scorecard.csv, and generates the dashboard HTML.

**Input:** Round results + historical scorecard data + DESIGN.md.

**Output:** Updated scorecard.csv, round directory with results, regenerated dashboard.html.

**Dashboard design:** Self-contained HTML with embedded CSS and JS (Chart.js for trend lines). No server dependencies. Design governed by a DESIGN.md in the bundle (adapted from Sentry's data-dense dashboard aesthetic via design-intelligence agents).

**Four views:**

1. **Trend View (landing page):** Line charts showing overall score and per-dimension scores across rounds. Answers "am I getting better?" at a glance. Inspired by W&B's dynamic leaderboards.

2. **Round Comparison:** Pick two rounds, see a table with green/red deltas per scenario per dimension. Sortable by regression severity. Stolen from Braintrust's "order by regressions" pattern. Answers "what broke in my last change?"

3. **Round Detail:** Tabs per round. Each tab shows all scenarios with their scores. Click a scenario to drill into the case inspector. Answers "what happened in round N?"

4. **Case Inspector:** The drill-down. Shows the input scenario, the generated output, and every dimension's score with the judge's full justification text side by side. This is where the user reads the judge's reasoning and decides whether the judge criteria need refinement. Inspired by Langfuse's evaluator debug traces. Includes a "flag this score" action for capturing disagreements.

**Design quality requirement:** The dashboard must be genuinely well-designed, not a functional afterthought. A DESIGN.md (in Google Stitch format, adapted from Sentry's aesthetic) governs color palette, typography, spacing, elevation, and component styles. Design-intelligence agents (art-director, component-designer) will be used during the creation of the DESIGN.md and dashboard template.

Design inspiration sources:

- Sentry DESIGN.md from awesome-design-md (data-dense dashboard, developer tool aesthetic)
- Linear design principles (minimal precision, reduced cognitive load)
- Braintrust's "order by regressions" and persistent baseline patterns
- Langfuse's evaluator debug traces and score analytics

## Data Flow

### Flow 1: Define Evals (New Project)

1. User adds evaluator bundle to their project.
2. Says "help me define evals for this project" or runs the `define-evals.yaml` recipe.
3. **Repo Scan:** `repo-scanner` reads docs, code, agents, context files. Discovers project nature (visual output? code output? text output?). Optionally reads reference projects for gene transfer.
4. **Rubric Proposal:** `rubric-designer` proposes dimensions, weights, scoring criteria based on scan + methodology. Asks user: "What does quality mean to you for this project?"
5. **User Refines:** User adjusts weights, adds/removes dimensions, provides domain-specific priorities.
6. **Approval Gate:** User approves rubric.
7. **Scenario Generation:** `scenario-generator` builds coverage matrix of test cases. Approval gate: user reviews.
8. **Artifacts Generated:** rubric.yaml, config.yaml, scenario files written to `eval/`.

### Flow 2: Run Evals (Ongoing)

1. User says "run my evals" in an Amplifier session.
2. System reads `eval/rubric.yaml` + `eval/scenarios/` + `eval/config.yaml`.
3. Foreach scenario: generates output via system-under-test hook → scores via `judge`.
4. Writes round results (scores + full justifications), appends `scorecard.csv`.
5. Regenerates `dashboard.html` via `reporter`.
6. Presents summary: "Round 14 complete. Overall: 4.1 (up from 3.8). D2 Typography regressed. Dashboard updated."

### Flow 3: Re-evaluate with Updates

1. User modifies scenarios or tweaks rubric.
2. Runs evals with updated artifacts (skipping the full define-evals pipeline).

## Data Model

### Round Data (`eval/rounds/round-NN/results.yaml`)

Holistic capture enabling longitudinal comparison:

- Per-scenario results, each containing:
  - Scenario ID and input data
  - Generated output (or path to output artifact)
  - Per-dimension scores (1-5) with full judge justifications
  - Overall score and verdict (PASS/MARGINAL/FAIL)
  - Metadata: timestamp, judge strategy, model versions, round number
- Round summary: aggregate scores, dimension averages, scenario pass/fail counts

### Cross-Round Tracking (`eval/scorecard.csv`)

One row per scenario per round: round number, scenario ID, overall score, each dimension score. This is the longitudinal substrate for charting trends.

### Dashboard (`eval/dashboard.html`)

Self-contained HTML. Four views:

1. **Trend View** — line charts: overall and per-dimension scores across rounds
2. **Round Comparison** — green/red deltas between two rounds, sortable by regression severity
3. **Round Detail** — tabs per round, all scenarios with scores, click to drill down
4. **Case Inspector** — input scenario + generated output + per-dimension scores with judge justifications

Design governed by DESIGN.md (Sentry-inspired data-dense dashboard aesthetic). Created with design-intelligence agent guidance.

## Recipes

### `recipes/define-evals.yaml` — Full Setup Pipeline

Staged recipe with approval gates.

**Stage 1: Discovery**
- Step: `repo-scanner` reads the project
- Step: `rubric-designer` proposes rubric
- Approval gate: user reviews and refines rubric

**Stage 2: Scenario Generation**
- Step: `scenario-generator` builds coverage matrix
- Approval gate: user reviews scenarios

**Stage 3: Artifact Generation**
- Step: Write `rubric.yaml`, `config.yaml`, scenario files to project's `eval/` directory
- Step: Generate initial `dashboard.html` shell

### `recipes/run-evals.yaml` — Run Evaluations

Flat recipe with foreach iteration.

1. Read `eval/rubric.yaml`, `eval/config.yaml`, `eval/scenarios/`
2. Determine next round number from existing `rounds/`
3. Foreach scenario:
   - Invoke the system under test to generate output (project-specific hook)
   - Invoke `judge` agent with configured strategy (conditional dispatch to strategy sub-recipe)
   - Collect results
4. Write round directory (`results.yaml` with all scores + justifications, `report.md`)
5. Append to `scorecard.csv`
6. Regenerate `dashboard.html` via `reporter` agent
7. Present summary: overall score, dimension deltas vs previous round, regressions flagged

### `recipes/api/evaluate.yaml` — Stable Facade (Composition Contract)

Documented input/output contract for external callers.

**Input context:**
- `repo_path` (required): Path to the project being evaluated
- `rubric_path` (optional): Override rubric location (default: `eval/rubric.yaml`)
- `scenarios_path` (optional): Override scenarios location (default: `eval/scenarios/`)
- `strategy` (optional): Override judge strategy (default: from `eval/config.yaml`)

**Output:** Structured evaluation results — overall score, per-dimension scores with justifications, per-scenario results, verdict, round number.

This facade is the stable entry point that the future improvement-loop bundle will call via `type: "recipe"` composition.

### Strategy Sub-Recipes

- `recipes/strategies/single-judge.yaml` — Dispatches to the `judge` agent with single-model configuration.
- `recipes/strategies/multi-jury.yaml` — Dispatches to the `judge` agent N times with different model configurations, aggregates by majority vote.
- `recipes/strategies/adversarial-critics.yaml` — Dispatches specialized critic agents in parallel, synthesizes findings into scores.

### System Under Test Hook

The evaluator needs to know how to invoke the project's system to generate outputs for each scenario. This is project-specific — for nano-ppt it means running the presentation builder, for infographic-builder it means running the infographic generator.

The hook is defined in `eval/config.yaml`:

```yaml
system_under_test:
  # Option A: Agent-based (the system is an Amplifier agent)
  agent: "nano-ppt:presentation-builder"
  prompt_template: "Generate a presentation: {{scenario.input}}"

  # Option B: Recipe-based (the system is a recipe)
  # recipe: "nano-ppt:recipes/generate.yaml"
  # context_template: { input: "{{scenario.input}}" }

  # Option C: Command-based (the system is a CLI tool)
  # command: "nano-ppt generate --input {{scenario.input_file}} --output {{output_path}}"
```

This allows the evaluator to work with any type of system — agent-based, recipe-based, or command-line.

## Skills

### `skills/eval-methodology/SKILL.md`

The living knowledge base. Continuously updated as new best practices are learned from talks, papers, and observations. Covers:

- **Eval philosophy:** Why we evaluate, what good evals look like, the difference between measuring quality and chasing metrics
- **Rubric design principles:** Orthogonal dimensions, integer 1-5 scales, explicit per-level definitions, weighted scoring, verdict thresholds
- **Judge best practices:** Justification-before-score, temperature=0, structured JSON, adversarial model selection (never grade your own homework)
- **Bias mitigation:** Position bias (both orderings), verbosity bias (reward conciseness), self-enhancement bias (cross-family models), authority/citation bias
- **Scenario design:** Coverage matrices, 60/25/15 split (representative/edge case/adversarial), guardrail scenarios
- **Calibration:** Spearman ρ > 0.7, Cohen's κ > 0.7, >75% human agreement

This file is version-controlled in the bundle repo. Updates propagate to all projects using the bundle on next session. Agents `@`-reference it so they always read the current version.

### `skills/writing-rubrics/SKILL.md`

Tactical skill for rubric creation. More focused than the methodology skill. Covers:

- Dimension selection heuristics (how to identify what matters for a specific project)
- Writing clear score-level definitions (what differentiates a 5 from a 3 from a 1)
- Common pitfalls (overlapping dimensions, vague criteria, missing guardrail dimensions)
- Examples from real projects (presentation-builder's 12 dimensions, infographic-builder's 5 dimensions)

## Error Handling

### Judge Failures

- If the judge produces malformed output (fails JSON parse), retry up to 3 times with temperature=0
- If a model in the jury is unreachable, continue with remaining models and note the reduced jury size in results
- If all judge attempts fail for a scenario, mark that scenario as JUDGE_ERROR in results and continue with remaining scenarios

### System-Under-Test Failures

- Timeouts are configurable per-project in `eval/config.yaml`
- If the system under test fails to produce output, mark that scenario as SUT_ERROR with the error details
- Partial round results are still saved — a round with some SUT_ERROR scenarios is still useful data

### Data Integrity

- Round results are written atomically — partial writes don't corrupt existing data
- `scorecard.csv` is append-only during a round; regenerated from round data if corrupted
- Dashboard generation failure does not block result persistence

## Composition Contracts (for Future Improvement Loop Bundle)

Five contracts ensure the evaluator bundle composes cleanly with a future `amplifier-bundle-improvement-loop`:

### Contract 1: Stable Agent Names

The five agent names are the API surface:

- `evaluator:repo-scanner`
- `evaluator:rubric-designer`
- `evaluator:scenario-generator`
- `evaluator:judge`
- `evaluator:reporter`

The improvement-loop bundle can delegate to any of these directly.

### Contract 2: Facade Recipe

`recipes/api/evaluate.yaml` is the stable entry point. The improvement-loop bundle invokes it as a sub-recipe:

```yaml
- id: "run-evaluation"
  type: "recipe"
  recipe: "evaluator:recipes/api/evaluate.yaml"
  context:
    repo_path: "{{repo_path}}"
```

### Contract 3: Output Schema

The evaluate facade returns a documented JSON structure: overall score, per-dimension scores with justifications, per-scenario results, verdict, round number. This is versioned.

### Contract 4: Behavior Composition

The improvement-loop bundle can include just the evaluator behavior:

```yaml
includes:
  - bundle: git+https://github.com/.../amplifier-bundle-evaluator@main#subdirectory=behaviors/evaluator.yaml
```

### Contract 5: File-Based State

The `eval/` directory structure is the shared state. The improvement loop reads `scorecard.csv` for convergence detection, reads round justifications for weakness diagnosis, modifies the system under test, then triggers another evaluation via the facade recipe.

## Testing Strategy

### Unit-Level Validation

- **Rubric schema validation:** Verify generated `rubric.yaml` conforms to documented schema (all dimensions have weights summing to 100%, all levels 1-5 defined, no overlapping dimensions)
- **Scenario schema validation:** Verify generated scenarios have required fields (input, metadata, category tags)
- **Scorecard integrity:** Verify CSV output matches round result data — no missing rows, no score mismatches

### Integration Testing

- **End-to-end pipeline:** Run `define-evals.yaml` against a known test project (e.g., a simple echo agent) and verify all artifacts are generated correctly
- **Run-evals round-trip:** Run `run-evals.yaml` against the test project, verify round data is written, scorecard is updated, dashboard is regenerated
- **Multi-round longitudinal:** Run 3+ rounds and verify scorecard tracks all rounds correctly, dashboard shows trend lines

### Judge Strategy Testing

- **Single judge consistency:** Run the same scenario 5 times with temperature=0, verify scores are identical
- **Multi-jury agreement:** Run jury strategy and verify aggregation logic handles ties and disagreements correctly
- **Adversarial critics coverage:** Verify each critic agent produces findings and scores are derived correctly

### Dashboard Testing

- **HTML validity:** Generated dashboard is valid HTML, opens in a browser without errors
- **Data accuracy:** Dashboard charts/tables match scorecard.csv data exactly
- **Four views functional:** All four views (trend, comparison, detail, inspector) render and navigate correctly

## Open Questions

1. **Dashboard technology:** Chart.js is assumed for trend visualizations. Are there lighter alternatives that work well in self-contained HTML? Should we consider embedding Vega-Lite for more expressive charts?

2. **System-under-test timeout:** Some systems (especially image-gen like nano-ppt) may take minutes per scenario. How should the recipe handle timeouts and partial failures?

3. **Scenario versioning:** If a user modifies scenarios between rounds, longitudinal comparison becomes tricky. Should we track scenario versions in the scorecard?

4. **Multi-model jury cost:** Running 3-5 models per scenario per dimension is expensive. Should the jury strategy support a "sample" mode where only a subset of scenarios get the full jury treatment?

5. **Dashboard refresh:** Should the dashboard auto-detect new rounds (via file watching), or is manual regeneration sufficient?

6. **DESIGN.md creation process:** Should we create the dashboard DESIGN.md as part of this project's implementation, or treat it as a separate design task using design-intelligence agents?
