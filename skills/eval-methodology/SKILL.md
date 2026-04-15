---
name: eval-methodology
description: "Living knowledge base of evaluation philosophy and best practices — covers rubric design, judge strategies, bias mitigation, scenario design, calibration, and agent-specific evaluation patterns"
---

# Evaluation Methodology

A comprehensive guide to building high-quality evaluations for AI systems, synthesized from the best practitioners and research in the field.

## Core Philosophy

1. **Evals are an engineering discipline, not a tooling problem.** The goal is not scores — it is a feedback loop for systematic improvement.
2. **Error analysis before eval design.** Look at 50-100 real outputs before defining any metrics. 60-80% of eval development time should be error analysis.
3. **When human judgment and eval scores disagree, the eval is wrong.** Evals serve the product.
4. **Use the cheapest evaluation that works.** Code assertions -> reference checks -> NLI/classifiers -> LLM-as-judge. Escalate only when justified.
5. **The Swiss Cheese model.** No single eval layer catches everything. Layer multiple approaches so the holes don't align.

## Rubric Design

### Dimensions
- **Orthogonal**: Each dimension measures a distinct, non-overlapping quality aspect
- **Derived from observation**: Emerge from error analysis, not theory
- **One evaluator per dimension**: Never a "God Evaluator" that scores everything in one prompt
- **Weighted by project priority**: Weights sum to 100%; reflect what matters for this specific project

### Scoring
- **Integer 1-5 scale**: With explicit written definitions for each level per dimension
- **Binary for objective dimensions**: Pass/fail for things that are correct or incorrect
- **Verdict thresholds**: PASS (>=4.0, no dimension below 3.0), MARGINAL (>=3.0), FAIL (<3.0 or any dimension below 2.0)

## Judge Strategies

### Single Judge
One model scores with justification-before-score. Must be a different model family from the system under test. Cheapest option. Good for: low-stakes or early-stage evaluation.

### Multi-Model Jury (PoLL)
3-5 models from different families score independently. Aggregate by majority vote. Reduces biases 30-40%. Good for: high-stakes evaluation, production readiness assessment.

### Adversarial Critics
Purpose-built critic agents that actively try to find weaknesses. A fact-checker, a consistency auditor, a quality assessor. Scores derived from critic findings. Good for: safety-critical systems, robustness evaluation.

## Judging Best Practices

1. **Justification-before-score** (always): Generate reasoning, cite evidence, THEN assign score. Improves correlation with human judgment from 0.51 to 0.66 (Spearman rho).
2. **Temperature = 0**: Maximizes consistency. Note: does NOT guarantee determinism.
3. **Structured JSON output**: Reliable parsing, longitudinal tracking.
4. **Adversarial model selection**: Never let a model judge its own family's output.
5. **One evaluator per dimension**: Separate judge calls per dimension prevent score contamination.

## Bias Mitigation

| Bias | Impact | Mitigation |
|------|--------|------------|
| Position bias | ~40% inconsistency | Evaluate both orderings; require same winner |
| Verbosity bias | ~15% inflation | Explicitly instruct "length != quality"; include conciseness criterion |
| Self-enhancement | 5-7% boost | Cross-family models; track producing model in metadata |
| Authority/citation | Variable | Verify claims, don't just note presence; guardrail scenarios with false citations |

## Scenario Design

### Coverage Matrix
Build along project-relevant axes (input type x audience x complexity x edge cases). Select representative cells that cover each axis value at least once.

### Golden Dataset Composition (60/25/15)
- **60% representative**: Normal, expected inputs
- **25% edge cases**: Unusual but valid
- **15% adversarial/guardrail**: Designed to break the system

### Guardrail Scenarios
Every eval set needs: hallucination resistance, data overload, conflicting requirements, out-of-scope requests, minimal input.

### Organic Failures > Synthetic Defects
Use weaker models to generate natural failures. Synthetic defects from strong models are out-of-distribution.

### Start Small
20-50 scenarios for initial evaluation. Scale up as failure modes are discovered.

## Calibration

- **Spearman rho > 0.7** for ranking correlation with humans
- **Cohen's kappa > 0.7** for absolute scoring agreement
- **>75% human agreement rate**
- **Criteria drift**: Re-run frozen calibration set periodically to detect model update drift

## Agent-Specific Evaluation

- **Grade outcomes, not paths**: The final result matters, not the trajectory
- **Outcomes are ground truth**: Check actual environment state, not agent claims
- **pass@k vs pass^k**: Capability (can it?) vs reliability (will it always?)
- **Capability to regression graduation**: Once consistently passing, a test becomes a regression guard
- **One-sided evals create one-sided optimization**: Cover both functional and experiential quality
- **Trial isolation**: Clean environment per trial; no state leakage
- **Transition failure matrices**: Track success rates between agent states to find fragile transitions

## Cost Hierarchy

```
1. Code assertions (free, instant) — format, schema, length
2. Reference checks (cheap, fast) — BLEU, ROUGE, exact match
3. NLI / Classifier (moderate) — factual consistency
4. LLM-as-judge (expensive, slow) — rubric-based quality
```

## Key Sources

- **Eugene Yan** — Product evals, scoring decision trees, PoLL, organic failures
- **Hamel Husain & Shreya Shankar** — Error analysis first, binary labels, criteria drift, evaluating evaluators
- **Anthropic Engineering** — Agent evals, outcome vs transcript, pass@k/pass^k, Swiss Cheese model
- **Microsoft Research** — Temperature != determinism, three pillars (human alignment, self-consistency, inter-model agreement)
- **G-Eval** — Justification-before-score technique
- **Braintrust** — Debugging matrix (human vs eval disagreement), eval pipeline UX
