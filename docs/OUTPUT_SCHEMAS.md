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

---

## Round Results Format (`eval/rounds/round-NN/results.yaml`)

```yaml
round:
  number: 1
  timestamp: "2026-04-14T15:30:00Z"
  config:
    judge_strategy: "single"
    judge_model: "gpt-4o"
    rubric_version: "1.0"

  results:
    - scenario_id: "scenario-01"
      scenario_name: "Executive quarterly report presentation"
      output_path: "rounds/round-01/outputs/scenario-01/"
      verdict: "PASS"
      overall_score: 4.2
      dimensions:
        - key: "visual-composition"
          name: "Visual Composition"
          score: 4
          justification: "The slides demonstrate strong visual hierarchy with..."
          evidence_positive:
            - "Consistent heading sizes across all slides"
            - "Effective use of whitespace in data slides"
          evidence_negative:
            - "Slide 7 has slightly cramped footer area"
          confidence: "high"
        - key: "content-fidelity"
          score: 5
          justification: "All quarterly data points accurately represented..."
          # ... (same structure per dimension)

  summary:
    total_scenarios: 11
    passed: 8
    marginal: 2
    failed: 1
    errors: 0                           # SUT_ERROR or JUDGE_ERROR count
    overall_average: 4.1
    dimension_averages:
      visual-composition: 4.0
      content-fidelity: 4.3
      # ... per dimension
    delta_vs_previous:                   # null for round 1
      overall: +0.3
      dimensions:
        visual-composition: +0.2
        content-fidelity: +0.5
```

---

## Scorecard CSV Format (`eval/scorecard.csv`)

One row per scenario per round. Columns:

```
round,scenario_id,overall_score,verdict,dim_visual-composition,dim_content-fidelity,dim_text-readability,...,timestamp
1,scenario-01,4.2,PASS,4,5,4,...,2026-04-14T15:30:00Z
1,scenario-02,3.1,MARGINAL,3,3,4,...,2026-04-14T15:31:00Z
2,scenario-01,4.5,PASS,5,5,4,...,2026-04-15T10:00:00Z
```

Dimension columns are prefixed with `dim_` followed by the dimension key from the rubric.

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

## Facade Recipe Output Contract (`recipes/api/evaluate.yaml`)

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

This is the composition contract for the future improvement-loop bundle.
