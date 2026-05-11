# Evaluator Framework

This project includes the Amplifier Evaluator framework for systematic quality evaluation.

## Trigger Phrases — How the User Invokes the Framework

The framework is **state-aware**. Whenever the user expresses an intent to "evaluate" the project, you MUST first check whether `eval/rubric.yaml` exists at the project root. The check decides which recipe runs.

Use this decision tree on every evaluator-related request:

```
Did the user ask to evaluate / score / set up evals / run evals?
│
├─ YES, and eval/rubric.yaml does NOT exist (cold start)
│   → run evaluator:recipes/define-evals.yaml
│   → produces eval/rubric.yaml, eval/config.yaml, eval/scenarios/*,
│            eval/checks/invariants.py, eval/dashboard.html
│
├─ YES, and eval/rubric.yaml DOES exist (warm)
│   → run evaluator:recipes/run-evals.yaml
│   → produces eval/rounds/round-NN/, scorecard.csv row, dashboard.html refresh
│
└─ NO (the user wants something else)
    → handle normally; do NOT invent an evaluation
```

**Never delegate to `foundation:explorer` or `foundation:zen-architect` for any of the trigger phrasings below.** Those agents do generic codebase exploration and architectural review; the evaluator framework's own specialist agents have project-tailored prompts that produce eval/ artifacts. Routing to a generic explorer is a known regression and is the wrong tool for this job.

### Phrasings that fire the decision tree

All of these are equivalent invocations and must be routed by state:

| Phrasing | Maps to |
|---|---|
| "evaluate this repo" / "evaluate this codebase" / "evaluate this bundle" | define-evals if cold, run-evals if warm |
| "evaluate this project" | define-evals if cold, run-evals if warm |
| "set up evals" / "set up evaluation for this project" / "help me define evals" | define-evals (always — these explicitly ask for setup) |
| "run my evals" / "run the evals" / "score this" | run-evals (assumes warm; if cold, run define-evals first and tell the user) |
| "let's evaluate" / "kick off evaluation" / "start an evaluation" | define-evals if cold, run-evals if warm |

### Other intent verbs

| Phrasing | Action |
|---|---|
| "show eval results" / "how are my scores trending" / "open the dashboard" | Delegate to `evaluator:reporter` to regenerate `eval/dashboard.html` from existing rounds |
| "improve my rubric" / "edit dimensions" | Delegate to `evaluator:rubric-designer` directly with the user's specific change |
| "add a scenario" / "add an edge case" | Delegate to `evaluator:scenario-generator` directly with the user's prompt + the new scenario type |
| "compare two models" / "compare model triples" / "experiment with X vs Y" | Run `evaluator:recipes/run-experiment.yaml` (requires an experiment manifest under `eval/experiments/`) |
| "what should I try next" / "propose experiments" | Delegate to `evaluator:experiment-proposer` in propose mode |

## Eval Artifacts Layout

When evaluations are defined, artifacts live in the project's `eval/` directory:

```
eval/
├── rubric.yaml          # Dimensions, weights, scoring criteria, verdict thresholds
├── config.yaml          # Judge strategy, model preferences, project invariants
├── scenarios/           # Test case files (representative + edge + adversarial)
│   ├── 01-*.yaml
│   └── ...
├── checks/
│   └── invariants.py    # Deterministic runner for binary rubric dimensions
├── experiments/         # (optional) model-matrix manifests
├── rounds/              # Per-round results with full justifications
├── results/             # Per-run output dirs (timestamped)
├── scorecard.csv        # Cross-round longitudinal tracking
└── dashboard.html       # Self-contained HTML viewer
```

`define-evals` populates the *first* five (rubric, config, scenarios, checks/invariants.py, dashboard.html). `run-evals` produces the rest.

## How to Detect State (for routing)

Before running anything, run a single shell check:

```
test -f <project_path>/eval/rubric.yaml && echo "warm" || echo "cold"
```

- **cold** → `define-evals.yaml`
- **warm** → `run-evals.yaml`

If the user explicitly says "set up evals" or "define evals," honor that even if the project is warm (they want to redo setup).

## Key Principle

The evaluator scans your project and proposes evaluations intelligently — it does not require the user to define everything from scratch. The user refines and approves what the system proposes. Trigger phrases route to specialist agents (`evaluator:repo-scanner`, `:rubric-designer`, `:scenario-generator`, `:judge`, `:reporter`), never to generic exploration agents.
