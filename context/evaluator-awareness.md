# Evaluator Framework

This project includes the Amplifier Evaluator framework for systematic quality evaluation.

## When to Use Evaluator Agents

- **"Help me define evals"** or **"set up evaluation for this project"** — Delegate to `evaluator:repo-scanner` to scan the project, then `evaluator:rubric-designer` to propose a rubric, then `evaluator:scenario-generator` for test cases. Or run the `evaluator:recipes/define-evals.yaml` recipe for the full guided pipeline.

- **"Run my evals"** or **"evaluate this project"** — Run the `evaluator:recipes/run-evals.yaml` recipe. Requires `eval/rubric.yaml` and `eval/scenarios/` to exist (created by define-evals).

- **"Show eval results"** or **"how are my scores trending"** — Delegate to `evaluator:reporter` to regenerate the dashboard from existing round data.

- **"Improve my rubric"** or **"add a scenario"** — Delegate to `evaluator:rubric-designer` or `evaluator:scenario-generator` directly for targeted refinement.

## Eval Artifacts Location

When evaluations are defined, artifacts live in the project's `eval/` directory:

```
eval/
├── rubric.yaml          # Dimensions, weights, scoring criteria
├── config.yaml          # Judge strategy, model preferences
├── scenarios/           # Test case files
├── rounds/              # Per-round results with full justifications
├── scorecard.csv        # Cross-round longitudinal tracking
└── dashboard.html       # Self-contained HTML viewer
```

## Key Principle

The evaluator scans your project and proposes evaluations intelligently — it does not require the user to define everything from scratch. The user refines and approves what the system proposes.
