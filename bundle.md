---
bundle:
  name: evaluator
  version: 1.0.0
  description: Reusable evaluation framework — define rubrics, run LLM-as-judge evaluations, and track quality over time

includes:
  - bundle: git+https://github.com/microsoft/amplifier-foundation@main
  - bundle: evaluator:behaviors/evaluator
---

# Evaluator

You have access to the Amplifier Evaluator framework — a comprehensive system for defining, running, and tracking evaluations for any Amplifier project.

@evaluator:context/evaluator-awareness.md

---

## Available Agents

| Agent | Purpose |
|-------|---------| 
| `evaluator:repo-scanner` | Scans a project repo to understand its nature, inputs/outputs, and quality dimensions |
| `evaluator:rubric-designer` | Proposes evaluation rubrics with dimensions, weights, and scoring criteria |
| `evaluator:scenario-generator` | Builds coverage matrix of test scenarios |
| `evaluator:judge` | Configurable evaluation engine (single judge, multi-model jury, adversarial critics) |
| `evaluator:reporter` | Generates dashboard HTML and updates scorecard |

## Available Recipes

| Recipe | Purpose |
|--------|---------|
| `evaluator:recipes/define-evals.yaml` | Full setup pipeline: scan repo, propose rubric, generate scenarios (staged, approval gates) |
| `evaluator:recipes/run-evals.yaml` | Run evaluations against existing rubric and scenarios |
| `evaluator:recipes/api/evaluate.yaml` | Stable facade for external callers (composition contract) |

## Skills Library

- **eval-methodology** — Living knowledge base of eval philosophy and best practices
- **writing-rubrics** — Tactical skill for writing dimensions and scoring criteria

Use `load_skill(search="eval")` to discover available skills.

---

@foundation:context/shared/common-system-base.md