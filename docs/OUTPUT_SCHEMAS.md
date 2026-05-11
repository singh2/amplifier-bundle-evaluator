# Output Schemas

This document defines the data contracts for all evaluator agents and the file formats used in `eval/` directories.

---

## Scenario File Format (`eval/scenarios/scenario-NN.yaml`)

```yaml
scenario:
  id: "scenario-01"
  name: "Executive quarterly report presentation"
  description: "Generate a 10-slide executive summary from quarterly financial data"

  input:
    prompt: "Create a 10-slide quarterly earnings presentation for the board of directors"
    data_path: ""                        # Optional: path to input data file
    parameters:                          # Optional: additional parameters for the SUT
      slide_count: 10
      audience: "executive"

  metadata:
    category: "representative"           # "representative", "edge_case", or "adversarial"
    difficulty: "medium"                 # "easy", "medium", "hard"
    purpose: "Test standard executive presentation generation"
    axes:                                # Coverage matrix position
      input_type: "structured_data"
      audience: "executive"
      complexity: "medium"
    tags: ["financial", "executive", "data-driven"]

  expected_signals:                      # Optional: hints for the judge
    should_contain: ["quarterly data", "trend analysis", "key metrics"]
    should_avoid: ["technical jargon", "implementation details"]
    min_slides: 9
    max_slides: 11
```

---

## Config File Format (`eval/config.yaml`)

```yaml
eval:
  version: "1.0"

  judge:
    strategy: "single"                   # "single", "jury", or "adversarial"
    temperature: 0
    retries: 3

    # Single judge config
    single:
      model: "gpt-4o"                   # Must differ from SUT model family

    # Multi-model jury config
    jury:
      models:
        - "gpt-4o"
        - "claude-sonnet-4-20250514"
        - "gemini-2.0-flash"
      aggregation: "majority_vote"       # "majority_vote" or "trimmed_mean"

    # Adversarial critics config
    adversarial:
      critics:
        - role: "fact-checker"
          focus: "Verify all factual claims and data accuracy"
        - role: "consistency-auditor"
          focus: "Check internal consistency across all outputs"
        - role: "quality-assessor"
          focus: "Evaluate craft quality and attention to detail"

  system_under_test:
    # Option A: Agent-based
    type: "agent"
    agent: "nano-ppt:presentation-builder"
    prompt_template: "Generate a presentation: {{scenario.input.prompt}}"

    # Option B: Recipe-based
    # type: "recipe"
    # recipe: "nano-ppt:recipes/generate.yaml"
    # context_template:
    #   input: "{{scenario.input.prompt}}"

    # Option C: Command-based
    # type: "command"
    # command: "nano-ppt generate --input {{scenario.input.prompt}} --output {{output_path}}"

    timeout: 300                         # Seconds per scenario

  reporting:
    dashboard: true                      # Generate dashboard.html
    scorecard: true                      # Maintain scorecard.csv
    round_reports: true                  # Generate per-round report.md
```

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

---

## Round Results YAML (v1.1)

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

---

## Scorecard CSV Format (`eval/scorecard.csv`)

One row per scenario per round. Columns:

```
round,scenario_id,scenario_name,verdict,overall_score,d1,d2,...,dN,experiment_id,variant_id,orchestrator_model,generator_model,judge_model
```

Dimension columns are prefixed with `dim_` followed by the dimension key from the rubric.

The five rightmost columns (`experiment_id`, `variant_id`, `orchestrator_model`, `generator_model`, `judge_model`) are v1.1 additions. v1.0 readers tolerant of missing columns continue to work. For non-experiment rounds, `experiment_id` and `variant_id` are empty strings.

---

## Judge Output Contract (Per-Dimension)

Each judge call for a single dimension returns:

```json
{
  "dimension_key": "visual-composition",
  "dimension_name": "Visual Composition",
  "justification": "Detailed reasoning about this dimension...",
  "evidence_positive": ["specific positive observation 1", "..."],
  "evidence_negative": ["specific negative observation 1", "..."],
  "score": 4,
  "confidence": "high"
}
```

`confidence` is one of: `"high"`, `"medium"`, `"low"`. Low confidence flags scores for human review.

---

## Facade Output JSON (v1.1)

The facade returns a structured evaluation result:

```json
{
  "round_number": 3,
  "timestamp": "2026-04-14T15:30:00Z",
  "overall_score": 4.1,
  "verdict": "PASS",
  "dimension_scores": {
    "visual-composition": 4.0,
    "content-fidelity": 4.3
  },
  "scenario_results": [
    {
      "scenario_id": "scenario-01",
      "overall_score": 4.2,
      "verdict": "PASS",
      "dimensions": { "...": "..." }
    }
  ],
  "delta_vs_previous": {
    "overall": 0.3,
    "dimensions": { "visual-composition": 0.2 }
  },
  "artifacts": {
    "results_path": "eval/rounds/round-03/results.yaml",
    "dashboard_path": "eval/dashboard.html",
    "scorecard_path": "eval/scorecard.csv"
  }
}
```

v1.1 additive output fields:

```yaml
# (existing v1.0 fields preserved verbatim)
result:
  round_number: <int>
  timestamp: <ISO 8601>
  overall_score: <float>
  verdict: <string>
  dimension_scores: { ... }
  scenario_results: [ ... ]
  delta_vs_previous:
    overall: <float>
    dimensions: { <key>: <float>, ... }
  artifacts:
    results_path: <path>
    dashboard_path: <path>
    scorecard_path: <path>           # v1.1 — also exposed
  # v1.1 additions
  experiment_id: <string | null>
  variant_id: <string | null>
  config:
    orchestrator_model: <string>
    generator_model: <string>
    judge_model: <string>
    judge_strategy: <string>
```

This is the composition contract for the future improvement-loop bundle.

### Implementation

The facade is a thin wrapper over `recipes/run-evals.yaml`. There is exactly **one** canonical evaluation pipeline; the facade adds the v1.1 surface (model-override priority chain, experiment metadata stamping, structured output assembly) and delegates the foreach scenario loop to `run-evals.yaml` via `type: recipe`. A regression here — i.e. the facade simulating the pipeline with a single-agent prompt — is guarded by `tests/test_facade_contract.py::test_facade_calls_run_evals_via_type_recipe`.

When the project's `eval/` tree is missing, the facade fails fast with `error_class: "EVAL_NOT_DEFINED"` and a `error_message` instructing the caller to run `evaluator:recipes/define-evals.yaml`. This is also enforced at the inner pipeline level by `recipes/run-evals.yaml`'s `load-config` step.
