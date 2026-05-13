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
| "which is better, X or Y" / "head-to-head between X and Y" / "pairwise compare X and Y" / "X vs Y, when does each win" | Run `evaluator:recipes/run-head-to-head.yaml` (requires both variants already run on the same scenarios) |
| "what should I try next" / "propose experiments" | Delegate to `evaluator:experiment-proposer` in propose mode |
| "calibrate the rubric" / "the scores don't match my judgment" / "is the judge right" / "verify the eval" / "the eval is wrong" / "review the rubric against my own scoring" | Run `evaluator:recipes/calibrate-rubric.yaml` (requires a completed round) |

### The Calibration Loop (when judge and human disagree)

The methodology's fundamental law: *"When human quality assessment and eval scores disagree, the eval is wrong. Fix the rubric, not the scores."*

`recipes/calibrate-rubric.yaml` is the operational realization of this principle. Two modes:

| Mode | When | Cost |
|---|---|---|
| `blind` | First calibration of a new rubric; scores hidden, user scores from scratch. Cleanest test. | Heaviest (user reads + scores) |
| `disagreement` | Subsequent calibrations; judge scores visible, user marks agree/disagree per dimension. | Lighter |

The recipe computes Spearman ρ (rank correlation) and Cohen's κ (chance-corrected categorical agreement). Targets: **ρ > 0.7 AND κ > 0.7 per dimension** (from `context/methodology.md` and standard inter-rater reliability practice, Landis & Koch 1977).

Three possible verdicts:

| Verdict | Trigger | What happens |
|---|---|---|
| `CALIBRATED` | All dimensions clear ρ > 0.7 AND κ > 0.7 | Report written; recipe stops; user can trust the eval |
| `DRIFTING` | At least one dimension 0.6 < metric ≤ 0.7 | Report + proposed refinement; approval gate |
| `MISCALIBRATED` | Any dimension ≤ 0.6, OR any binary pass/fail flip | Report + proposed refinement; approval gate |

When the verdict is non-CALIBRATED, the `rubric-designer` agent is invoked in **refine mode** with the disagreement evidence and proposes minimal, evidence-bound rubric edits. The user approves or skips. Approval triggers a backup-and-write of `eval/rubric.yaml` (the old rubric is preserved as `rubric.yaml.bak.<verdict>.<timestamp>`).

**Anti-pattern to avoid:** when the user says "this score is wrong," don't manually override the score. The recipe surfaces the disagreement as evidence and fixes the rubric. The next run-evals round produces correct scores from the refined rubric. *Scores are never adjusted post-hoc.*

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
