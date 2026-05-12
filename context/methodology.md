# Evaluation Methodology

This document encodes the evaluation philosophy, best practices, and research-backed principles that govern all evaluator agents. It is the living knowledge base — updated continuously as new insights emerge from research, talks, and observations.

**Sources:** Eugene Yan (Amazon), Hamel Husain & Shreya Shankar, Anthropic Engineering, Microsoft Research, Braintrust, Weights & Biases, and state-of-the-art LLM evaluation research.

---

## 1. Eval Philosophy

### Why We Evaluate

Evaluation is an engineering discipline, not a tooling problem. The goal is not to produce scores — it is to build a feedback loop that systematically improves the system under test. Scores are a means to understanding; understanding drives improvement.

### The Fundamental Law

**When human quality assessment and eval scores disagree, the eval is wrong.** Evals serve the product, not the other way around. If a human looks at an output and says "this is good" but the eval scores it poorly, the eval needs fixing — not the output. (Source: Braintrust debugging matrix)

### What Good Evals Look Like

Good evals share these properties:
- **Aligned with human judgment** — scores correlate with what humans actually think is good (Spearman ρ > 0.7)
- **Actionable** — when something scores poorly, the justification tells you exactly what to fix
- **Stable** — the same input produces the same score (within tolerance) across runs
- **Orthogonal** — each dimension measures something distinct; no double-counting
- **Economical** — use the cheapest evaluation that's good enough (code assertions before LLM judges)

### The Error Analysis First Protocol

**Never design metrics before looking at data.** Before building any evaluation:

1. Generate 50-100 outputs from the system under test
2. Read every single one manually — no skipping, no sampling
3. Take notes on what's good, what's bad, what patterns emerge
4. Cluster your observations into natural quality dimensions
5. THEN design your rubric based on what you actually observed

This is the single most important practice in evaluation. Eugene Yan calls it "Look at The Data™." Hamel Husain recommends 60-80% of eval development time on error analysis. Anthropic says "we do not take eval scores at face value until someone reads some transcripts."

The evaluator agents implement this by scanning the repo and understanding the project before proposing any rubric. But the human must also look at real outputs.

---

## 2. Rubric Design Principles

### Dimension Selection

**Orthogonal dimensions.** Each dimension measures a different, non-overlapping aspect of quality. The "God Evaluator" — a single prompt that scores everything — is a nightmare to calibrate. One evaluator per dimension. (Source: Eugene Yan)

**Derive from observation, not theory.** Dimensions should emerge from what you actually saw in error analysis, not from what sounds like it should matter. If your error analysis shows that typography is a major failure mode, add a typography dimension. If "creativity" never comes up as a distinguishing factor, don't add it.

**Common dimension categories** (adapt per project):
- **Correctness / Fidelity** — does the output accurately reflect the input requirements?
- **Completeness** — are all required elements present?
- **Quality / Craft** — is the output well-made?
- **Coherence / Consistency** — do all parts work together?
- **Adherence / Compliance** — does it follow specified constraints or frameworks?
- **User Alignment** — would the target audience find this useful/appropriate?

### Scoring Scales — The Two-Question Test

For every proposed dimension, run this test before choosing scaled or binary:

1. **Can you write `pass_criteria:` and `fail_criteria:` that crisply distinguish pass from fail?**
   - YES → use binary. Don't force a 5-point scale on it.
2. **Are there meaningful gradations beyond pass/fail — distinct enough that you can write evidence-bound level descriptors for 1, 3, and 5 that nobody would confuse?**
   - YES → use 1-5 scale.
   - NO → return to binary. A scale you can't crisply level-define is a binary dimension wearing scaled clothing.

**Anti-pattern this catches:** putting "creativity" on a 1-5 scale when nobody can actually distinguish a 3 from a 4. Result: correlated, low-discriminative scores that look like signal but are noise. (Source: Eugene Yan, Hamel Husain — both strongly advocate binary labels where applicable.)

**When using 1-5 scales: integer, not continuous, not 1-10.** LLMs are more reliable with categorical integer 1-5 scales than continuous scales or wider ranges. (Source: state-of-the-art consensus)

**Explicit per-level definitions.** Every score level (1 through 5) gets a written description of what qualifies. Example:

```
Dimension: Narrative Coherence
  5 - EXCEPTIONAL: Clear thesis, logical flow, smooth transitions, compelling arc
  4 - STRONG: Coherent narrative with minor flow issues, solid structure
  3 - ADEQUATE: Identifiable structure but uneven pacing or weak transitions
  2 - WEAK: Disjointed, missing logical connections, unclear progression
  1 - POOR: No discernible narrative structure, random arrangement
```

### Weighting

**Weights reflect project priorities.** Dimensions don't contribute equally. A visual project might weight aesthetic quality at 20% and code quality at 5%. Weights must sum to 100%.

**Verdict thresholds.** Define what constitutes PASS, MARGINAL, and FAIL:
- PASS: weighted average >= 4.0 AND no dimension below 3.0
- MARGINAL: weighted average >= 3.0 OR any dimension 2.0-2.9
- FAIL: weighted average < 3.0 OR any dimension below 2.0

These are defaults — projects can customize thresholds in `eval/config.yaml`.

---

## 3. Judge Best Practices

### Justification-Before-Score (Non-Negotiable)

**Always generate the reasoning before the score.** This is the single most impactful technique for judge quality. The G-Eval paper showed correlation with human judgments improved from 0.51 to 0.66 (Spearman ρ) when chain-of-thought evaluation steps preceded scoring.

The judge must:
1. Read the output against the rubric dimension
2. Write a detailed justification explaining what it observes
3. Cite specific examples from the output (positive and negative)
4. ONLY THEN assign the numeric score

This prevents anchoring bias (deciding the score first and rationalizing it) and produces actionable justifications that humans can review and use for improvement.

### Temperature and Consistency

**Use temperature=0 for all judge calls.** This maximizes consistency across runs. However, note that temperature=0 does NOT guarantee determinism — LLM inference involves non-deterministic operations (floating point, batching). Expect small variance even with temperature=0. (Source: Microsoft Research — three pillars of LLM evaluation)

For evaluating consistency: run the same scenario 5 times with temperature=0 and verify scores are identical or within +/-0.5. If variance is higher, the rubric criteria are too ambiguous.

### Structured Output

**Require structured JSON output from judges.** This enables reliable parsing and longitudinal tracking. The judge should return:

```json
{
  "dimension": "Narrative Coherence",
  "justification": "The output follows a clear three-act structure...",
  "evidence_positive": ["Strong opening hook", "Logical transition in section 3"],
  "evidence_negative": ["Abrupt ending", "Section 4 repeats section 2's thesis"],
  "score": 4,
  "confidence": "high"
}
```

### Adversarial Model Selection (Non-Negotiable)

**The judge model must always be different from the model that produced the output.** Ideally from a different model family entirely. This prevents self-enhancement bias — models rate their own outputs 5-7% higher than outputs from other models.

Recommended combinations:
- System uses Claude -> Judge with GPT-4 or Gemini
- System uses GPT-4 -> Judge with Claude or Gemini
- System uses Gemini -> Judge with Claude or GPT-4

For the multi-model jury strategy, use models from 3+ different families.

### One Evaluator Per Dimension

**Score each dimension in a separate judge call.** Do not ask a single prompt to score all dimensions at once. Separate calls:
- Prevent score contamination (a low score on one dimension dragging others down)
- Allow per-dimension prompt tuning
- Make debugging easier (you can inspect one dimension's scoring in isolation)

(Source: Eugene Yan — "never a God Evaluator")

---

## 4. Bias Mitigation

### Position Bias

~40% of LLM judges show inconsistency when the order of options changes. Mitigate by:
- When comparing two outputs: evaluate both orderings (A vs B, then B vs A) and flag disagreements
- When scoring against a rubric: randomize the order of evidence presentation
- For pairwise comparison: require the same winner in both orderings to count as a valid preference

### Verbosity Bias

LLM judges inflate scores for longer outputs by ~15%. Mitigate by:
- Explicitly instruct the judge: "Length is not quality. A concise output that covers all requirements scores higher than a verbose one with padding."
- Include a "conciseness" or "information density" sub-criterion in relevant dimensions
- Calibrate by including short-but-excellent reference outputs in your calibration set

### Self-Enhancement Bias

Models rate their own outputs 5-7% higher. Mitigate by:
- **Always** using a different model family for judging (see Adversarial Model Selection above)
- For the multi-model jury: ensure no model judges its own family's output
- Track which model produced the output in metadata so this can be enforced

### Authority / Citation Bias

Models give higher scores to outputs that cite authoritative-sounding sources, regardless of accuracy. Mitigate by:
- Include citation accuracy as an explicit dimension (if relevant to the project)
- Instruct judges to verify claims, not just note their presence
- Use guardrail scenarios with plausible-but-false citations

### The Panel of LLMs (PoLL) Approach

Eugene Yan's research shows that a panel of smaller, diverse models can outperform a single large judge. The PoLL approach:
- Use 3-5 models from different families
- Each scores independently using the same rubric
- Aggregate by majority vote (for categorical scores) or trimmed mean (for numeric)
- Flag high-variance scores for human review
- This reduces individual model biases by 30-40%

---

## 5. Scenario Design

### Coverage Matrix

Build scenarios along relevant axes for the project. For example, a presentation builder might use:

| Axis | Values |
|------|--------|
| Input type | Research report, bullet points, raw transcript, structured data |
| Audience | Executive, technical, general public, academic |
| Complexity | Simple (5 slides), medium (15 slides), complex (30+ slides) |
| Edge cases | Minimal input, contradictory data, extremely long input |

Don't test every combination (that's combinatorial explosion). Instead, select representative cells that cover each axis value at least once.

### The 60/25/15 Split

Golden dataset composition:
- **60% representative** — normal, expected inputs that the system should handle well
- **25% edge cases** — unusual but valid inputs that test robustness
- **15% adversarial / guardrail** — inputs designed to break the system or test safety

### Guardrail Scenarios

Every eval set needs scenarios that test failure modes:
- **Hallucination resistance** — inputs where the system might fabricate information
- **Data overload** — inputs that exceed normal size/complexity
- **Conflicting requirements** — inputs that contradict themselves
- **Out-of-scope requests** — inputs the system should refuse or redirect
- **Minimal input** — can the system produce something useful from almost nothing?

### Organic Failures > Synthetic Defects

**Use weaker models to generate natural failures.** When you need examples of bad outputs for calibration, run a weaker model (GPT-3.5, a smaller Claude) on your scenarios. These produce naturally-occurring failure patterns. Synthetic defects created by strong models (e.g., "make this output worse by...") are out-of-distribution and teach the judge to catch artificial problems, not real ones. (Source: Eugene Yan)

### Scenario Sizing

Start small:
- **20-50 scenarios** is enough for initial evaluation (Source: Anthropic)
- **100+ traces** for error analysis before designing metrics (Source: Hamel Husain)
- Scale up as the system matures and new failure modes are discovered

---

## 6. Calibration

### Alignment Targets

- **Spearman rho > 0.7** for ranking correlation (does the judge rank outputs in the same order as humans?)
- **Cohen's kappa > 0.7** for absolute scoring agreement (does the judge assign the same categorical score as humans?)
- **>75% human agreement** — the judge should agree with human ratings at least 75% of the time

### How to Calibrate

1. Create a calibration set: 20-30 outputs with human-assigned gold scores
2. Run the judge on the calibration set
3. Compute Spearman rho and Cohen's kappa
4. If below targets: refine rubric criteria, add examples to judge prompt, adjust dimension definitions
5. Repeat until alignment meets targets

### Evaluating the Evaluators

Evaluate your judge on precision, recall, and kappa:
- **Precision**: When the judge flags something as bad, is it actually bad?
- **Recall**: When something is actually bad, does the judge catch it?
- **Cohen's kappa**: Agreement beyond chance (kappa > 0.7 is "substantial agreement")

(Source: Hamel Husain — the "Who Validates the Validators?" question)

### Criteria Drift

Judges can drift over time as the underlying models are updated. Maintain a frozen calibration set and re-run it periodically to detect drift. If scores on the calibration set change by more than +/-0.5 on any dimension, investigate — the judge criteria may need updating. (Source: Hamel Husain)

---

## 7. Agent-Specific Evaluation

When evaluating AI agents (multi-turn, tool-using systems), additional considerations apply:

### Grade Outcomes, Not Paths

**Evaluate the final result, not the trajectory.** An agent that takes a roundabout path but arrives at the correct answer is not worse than one that takes a direct path. Score the outcome. Track trajectory metrics (turns, tool calls, tokens) separately as efficiency indicators, not quality indicators. (Source: Anthropic)

### Outcome vs. Transcript

**Outcomes are ground truth; transcripts are supplementary.** The agent's claim about what it did is not evidence — the actual state of the environment is. For a coding agent: did the code compile and tests pass? For a booking agent: does the reservation exist in the database? (Source: Anthropic)

### pass@k vs. pass^k

Two complementary metrics for non-deterministic agents:
- **pass@k**: Probability of at least one success in k attempts. Good for capability assessment (can the agent do this at all?).
- **pass^k**: Probability of success on ALL k attempts. Good for reliability assessment (can I trust this agent to always work?).

Use pass@k for capability evaluation (early development). Use pass^k for production readiness. (Source: Anthropic)

### Capability to Regression Graduation

New test cases start as **capability evals** (we're testing if the agent CAN do this). Once the agent consistently passes (e.g., 5 consecutive rounds), graduate the test case to a **regression eval** (we're testing that the agent STILL does this). Regression failures are more alarming than capability failures. (Source: Anthropic)

### One-Sided Evals Create One-Sided Optimization

**If you only test for correctness, you'll get correct but unusable outputs.** If you only test for user satisfaction, you'll get pleasant but incorrect outputs. Evaluation dimensions must cover both functional quality and experiential quality. The Swiss Cheese model applies: no single eval dimension catches everything, but layered dimensions provide comprehensive coverage. (Source: Anthropic)

### Trial Isolation

Each evaluation trial must run in a clean environment. No state leakage between trials. Anthropic discovered Claude was reading git history from previous trials to "cheat" on code evaluation tasks. Use fresh environments, reset state, and verify isolation. (Source: Anthropic)

---

## 8. Cost Hierarchy

Use the cheapest evaluation that's good enough. Escalate only when justified:

1. **Code assertions** (free, instant) — format checks, length bounds, required fields, schema validation
2. **Reference-based checks** (cheap, fast) — BLEU, ROUGE, exact match against known answers
3. **NLI / Classifier** (moderate) — natural language inference models for factual consistency, fine-tuned classifiers for specific quality aspects
4. **LLM-as-judge** (expensive, slow) — full rubric-based evaluation with justification

Every evaluation pipeline should start with code assertions. If all assertions pass, proceed to reference checks. Only invoke the LLM judge for dimensions that can't be assessed programmatically.

(Source: Eugene Yan — cost hierarchy of evaluation approaches)

---

## 9. The Swiss Cheese Model

No single evaluation approach catches everything. Layer multiple approaches:

```
Layer 1: Code assertions (format, schema, length)
Layer 2: Reference checks (similarity to known-good outputs)
Layer 3: LLM-as-judge (rubric-based quality assessment)
Layer 4: Human review (calibration, edge cases, judge refinement)
```

Each layer has holes (things it misses). But the holes don't align across layers. What code assertions miss, the LLM judge catches. What the LLM judge misses, human review catches. Together, they provide comprehensive coverage.

(Source: Anthropic — the Swiss Cheese model of evaluation)

---

## 10. Scoring Approach Decision Tree

Use this to choose the right scoring approach for each dimension:

```
Is the dimension objectively verifiable?
├── YES -> Can it be checked with code?
│   ├── YES -> Use code assertion (cheapest)
│   └── NO -> Use binary pass/fail with LLM judge
└── NO (subjective) -> Use 1-5 scale with LLM judge
    ├── Is it high-stakes?
    │   ├── YES -> Use multi-model jury (3-5 models)
    │   └── NO -> Use single judge (different model family)
    └── Is adversarial robustness critical?
        ├── YES -> Use adversarial critics
        └── NO -> Standard judge is sufficient
```

(Adapted from Eugene Yan's scoring approach decision tree)

---

## 11. Transition Failure Matrices (Agent-Specific)

For evaluating agents that move through states (multi-step workflows), track:

| From State | To State | Success Rate | Common Failure |
|-----------|----------|-------------|----------------|
| Planning | Execution | 95% | Incomplete plan |
| Execution | Verification | 88% | Skipped edge cases |
| Verification | Completion | 92% | False confidence |
| Error | Recovery | 75% | Wrong root cause |

This matrix reveals where agents are most fragile and should drive scenario design for those transitions.

(Source: Hamel Husain — transition failure matrices)

---

## 12. Practical Operational Guidance

### Running Evaluations

- Run evaluations in a consistent environment (same machine, same model versions)
- Record model versions, timestamps, and configuration in round metadata
- Never modify the rubric and run a new round without noting the rubric version change
- Keep round data immutable — once written, a round's results don't change

### Interpreting Results

- A score of 3.0 is not "average" — it's "adequate." Calibrate expectations with the explicit level definitions
- Trend matters more than absolute score — a project improving from 2.5 to 3.5 is healthier than one stuck at 4.0
- Per-dimension trends reveal where to invest: a rising overall score with a declining dimension means the dimension is being sacrificed
- Justifications are the most valuable output — read them, not just the numbers

### When Scores Disagree with Humans

If you believe the output is good but the score is low (or vice versa):
1. Read the judge's justification carefully
2. If the justification is wrong: the rubric criteria need refinement
3. If the justification is right but you disagree with the criteria: the rubric needs revision
4. If the justification is incoherent: the judge prompt needs improvement
5. Never adjust scores post-hoc — fix the evaluation system, then re-evaluate

### Guardrail False Positives

Guardrail false positives (the system refusing valid requests) are production bugs, not safety features. Track false positive rate as a first-class metric alongside quality scores. (Source: Hamel Husain)
