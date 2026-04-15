# Amplifier Evaluator Bundle — Implementation Plan

> **Execution:** Use the subagent-driven-development workflow to implement this plan.

**Goal:** Build `amplifier-bundle-evaluator` — a reusable evaluation framework bundle for the Amplifier ecosystem that enables any team to systematically define, run, and track evaluations for their project.

**Architecture:** Hybrid approach (agent constellation + recipe pipelines). Five specialist agents (repo-scanner, rubric-designer, scenario-generator, judge, reporter) operate as independent, composable units. Three recipe pipelines (define-evals, run-evals, api/evaluate facade) orchestrate them into guided workflows with approval gates. Skills distribute loadable eval methodology knowledge. The thin bundle pattern (following design-intelligence) keeps the root session lightweight — heavy context loads only when agents spawn.

**Tech Stack:** Amplifier bundle framework (markdown agents, YAML behaviors/recipes), markdown skills, markdown context files, YAML schema definitions.

**Design doc:** `docs/plans/2026-04-14-evaluator-bundle-design.md`

---

## File Structure (All Files To Create)

```
amplifier-bundle-evaluator/
├── bundle.md
├── behaviors/
│   └── evaluator.yaml
├── agents/
│   ├── repo-scanner.md
│   ├── rubric-designer.md
│   ├── scenario-generator.md
│   ├── judge.md
│   └── reporter.md
├── recipes/
│   ├── define-evals.yaml
│   ├── run-evals.yaml
│   ├── api/
│   │   └── evaluate.yaml
│   └── strategies/
│       ├── single-judge.yaml
│       ├── multi-jury.yaml
│       └── adversarial-critics.yaml
├── skills/
│   ├── eval-methodology/
│   │   └── SKILL.md
│   └── writing-rubrics/
│       └── SKILL.md
├── context/
│   ├── evaluator-awareness.md
│   └── methodology.md
├── design/
│   └── DESIGN.md
└── docs/
    ├── RUBRIC_FORMAT.md
    └── OUTPUT_SCHEMAS.md
```

---

### Task 1: Create `bundle.md`

**Files:**
- Create: `bundle.md`

**Step 1: Create the bundle entry point**

Create the file `bundle.md` in the repo root with the following exact content:

````markdown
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
````

**Step 2: Verify file exists**

Run: `cat bundle.md | head -5`

Expected: The YAML frontmatter opening with `---` and `bundle:` / `name: evaluator`.

**Step 3: Commit**

```bash
git add bundle.md && git commit -m "feat: add bundle.md entry point"
```

---

### Task 2: Create `behaviors/evaluator.yaml`

**Files:**
- Create: `behaviors/evaluator.yaml`

**Step 1: Create the behavior file**

Create the directory `behaviors/` and file `behaviors/evaluator.yaml` with the following exact content:

```yaml
bundle:
  name: evaluator-behavior
  version: 1.0.0
  description: |
    Evaluation framework with specialized agents for defining, running, and tracking
    project evaluations.

    Provides 5 agents:
    - repo-scanner: Scans project repos to understand nature and quality dimensions
    - rubric-designer: Proposes evaluation rubrics from scan + methodology
    - scenario-generator: Builds coverage matrix of test scenarios
    - judge: Configurable evaluation engine (single, jury, adversarial)
    - reporter: Generates dashboard HTML and updates scorecard

    Core principles:
    - Automated repo scan proposes evaluations; user refines
    - Justification-before-score for all judge strategies
    - Adversarial model selection (never grade your own homework)
    - Longitudinal tracking via scorecard.csv and dashboard.html

    Compose onto your bundle for evaluation capabilities.

tools:
  - module: tool-skills
    source: git+https://github.com/microsoft/amplifier-module-tool-skills@main
    config:
      skills:
        - "git+https://github.com/anthropics/amplifier-bundle-evaluator@main#subdirectory=skills"

agents:
  include:
    - evaluator:repo-scanner
    - evaluator:rubric-designer
    - evaluator:scenario-generator
    - evaluator:judge
    - evaluator:reporter

context:
  include:
    - evaluator:context/evaluator-awareness.md
```

**Step 2: Verify valid YAML**

Run: `python3 -c "import yaml; yaml.safe_load(open('behaviors/evaluator.yaml')); print('Valid YAML')"`

Expected: `Valid YAML`

**Step 3: Commit**

```bash
git add behaviors/evaluator.yaml && git commit -m "feat: add evaluator behavior declaring agents and skills"
```

---

### Task 3: Create `context/evaluator-awareness.md`

**Files:**
- Create: `context/evaluator-awareness.md`

**Step 1: Create the awareness context**

Create the directory `context/` and file `context/evaluator-awareness.md` with the following exact content:

````markdown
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
````

**Step 2: Verify file exists**

Run: `wc -l context/evaluator-awareness.md`

Expected: Approximately 35 lines.

**Step 3: Commit**

```bash
git add context/evaluator-awareness.md && git commit -m "feat: add evaluator awareness context for root sessions"
```

---

### Task 4: Create `context/methodology.md`

**Files:**
- Create: `context/methodology.md`

This is the most important file in the bundle. It is the heavy methodology document that all agents `@`-reference. It must be comprehensive — encode ALL research findings from Eugene Yan, Hamel Husain, Anthropic, Microsoft, Braintrust, and state-of-the-art eval literature.

**Step 1: Create the methodology document**

Create the file `context/methodology.md` with the following exact content:

````markdown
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

### Scoring Scales

**Integer 1-5 scales preferred.** Clear, explicit definitions for what each score level means per dimension. LLMs are more reliable with categorical integer scales than continuous scales or 1-10 ranges. (Source: state-of-the-art consensus)

**Binary for objective dimensions.** If something is either correct or incorrect (fact accuracy, format compliance), use pass/fail. Don't force a 5-point scale on binary properties. (Source: Eugene Yan, Hamel Husain — both strongly advocate binary labels where applicable)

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
````

**Step 2: Verify file exists and is comprehensive**

Run: `wc -l context/methodology.md`

Expected: Approximately 280-300 lines.

Run: `grep "^## " context/methodology.md | wc -l`

Expected: 12 (twelve top-level sections).

**Step 3: Commit**

```bash
git add context/methodology.md && git commit -m "feat: add comprehensive eval methodology context document"
```

---

### Task 5: Create `skills/eval-methodology/SKILL.md`

**Files:**
- Create: `skills/eval-methodology/SKILL.md`

**Step 1: Create the eval methodology skill**

Create the directory `skills/eval-methodology/` and file `skills/eval-methodology/SKILL.md` with the following exact content:

````markdown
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
````

**Step 2: Verify skill frontmatter**

Run: `head -4 skills/eval-methodology/SKILL.md`

Expected:
```
---
name: eval-methodology
description: "Living knowledge base of evaluation philosophy and best practices...
---
```

**Step 3: Commit**

```bash
git add skills/eval-methodology/SKILL.md && git commit -m "feat: add eval-methodology skill with comprehensive best practices"
```

---

### Task 6: Create `skills/writing-rubrics/SKILL.md`

**Files:**
- Create: `skills/writing-rubrics/SKILL.md`

**Step 1: Create the writing-rubrics skill**

Create the directory `skills/writing-rubrics/` and file `skills/writing-rubrics/SKILL.md` with the following exact content:

````markdown
---
name: writing-rubrics
description: "Tactical skill for writing evaluation rubrics — dimension selection, score-level definitions, weighting strategies, and real examples from production projects"
---

# Writing Evaluation Rubrics

A practical guide for creating project-specific evaluation rubrics. This skill covers the mechanics of rubric construction — use alongside the `eval-methodology` skill for the underlying philosophy.

## Step 1: Identify What Matters

### Dimension Selection Heuristics

1. **Start with error analysis**: What failure modes did you observe? Each distinct failure mode may indicate a dimension.
2. **Stakeholder interview**: Ask "what makes a good [output] vs a bad one?" — the answer reveals implicit dimensions.
3. **Input to Output mapping**: What aspects of the input must be preserved in the output? Each maps to a fidelity dimension.
4. **Format requirements**: Are there structural/format constraints? Each becomes a compliance dimension.
5. **Target audience needs**: What does the consumer of this output care about? Each care becomes a quality dimension.

### Common Pitfalls

- **Overlapping dimensions**: "Quality" and "Craftsmanship" likely measure the same thing. Merge them.
- **Too many dimensions**: 5-8 is ideal. 12+ means some are redundant or too granular. The presentation-builder's 12 dimensions work because it's a complex visual+content system — simpler systems need fewer.
- **Vague dimensions**: "Overall Quality" tells you nothing when it scores low. Be specific: "Typography Rendering" tells you exactly what to fix.
- **Missing guardrail dimensions**: Every rubric should include at least one dimension that catches safety/correctness failures, even if the project is primarily about aesthetics.

## Step 2: Write Score-Level Definitions

### The 5-Level Pattern

For each dimension, write what separates each score level:

```
5 - EXCEPTIONAL: [What makes this the best possible? Specific observable qualities.]
4 - STRONG: [Good with minor issues. What minor issues are acceptable at this level?]
3 - ADEQUATE: [Meets basic requirements. What's missing compared to 4?]
2 - WEAK: [Below acceptable quality. What specific problems are present?]
1 - POOR: [Fundamentally broken. What makes this completely unacceptable?]
```

### Writing Good Definitions

- **Observable, not subjective**: "Uses consistent heading hierarchy" not "looks professional"
- **Comparative**: Each level should clearly differ from adjacent levels
- **Include examples**: "e.g., heading sizes decrease monotonically (H1 > H2 > H3)"
- **Specify disqualifiers**: "Score cannot exceed 3 if [critical flaw] is present"

### Binary Dimensions

For objective/factual dimensions, use pass/fail:

```
Dimension: Format Compliance
  PASS (1.0): Output is valid HTML, all required sections present, renders without errors
  FAIL (0.0): Invalid HTML, missing required sections, or rendering errors
```

## Step 3: Assign Weights

### Weighting Strategy

1. **Rank dimensions by importance**: Which matters most if you could only fix one?
2. **Assign initial weights**: Distribute 100 points across dimensions by importance
3. **Sanity check with extremes**: If dimension X scores 1 and all others score 5, is the overall score reasonable?
4. **Adjust until extreme cases produce correct verdicts**

### Weight Distribution Patterns

- **Content-heavy projects**: Fidelity/Correctness 25-30%, Completeness 15-20%, other dimensions 5-15%
- **Visual projects**: Aesthetic Quality 20-25%, Fidelity 15-20%, Visual Rhythm 10-15%
- **Agent/tool projects**: Task Completion 30-35%, Safety/Reliability 20-25%, Efficiency 10-15%

## Real Examples

### Example 1: Presentation Builder (12 Dimensions)

A complex visual+content system with HTML slide generation:

| Dimension | Weight | Type |
|-----------|--------|------|
| D1: Narrative Coherence | 15% | Subjective 1-5 |
| D2: Framework Adherence | 10% | Subjective 1-5 |
| D3: Content Fidelity | 15% | Subjective 1-5 |
| D4: Density Discipline | 8% | Subjective 1-5 |
| D5: Visual Rhythm & Animation | 8% | Subjective 1-5 |
| D6: Audience Calibration | 12% | Subjective 1-5 |
| D7: Completeness | 8% | Subjective 1-5 |
| D8: Speaker Notes | 7% | Subjective 1-5 |
| D9: Structural Mechanics | 5% | Subjective 1-5 |
| D10: HTML Quality | 5% | Binary pass/fail |
| D11: Insight Density | 10% | Subjective 1-5 |
| D12: Information Design | 10% | Subjective 1-5 |

**Why 12**: This is a maximally complex output (visual, textual, structural, interactive). Most projects need 5-8.

### Example 2: Infographic Builder (5 Dimensions)

A visual generation system with simpler output:

| Dimension | Weight | Type |
|-----------|--------|------|
| Visual Composition | 25% | Subjective 1-5 |
| Content Accuracy | 25% | Subjective 1-5 |
| Typography & Readability | 20% | Subjective 1-5 |
| Color & Aesthetic | 15% | Subjective 1-5 |
| Layout & Spacing | 15% | Subjective 1-5 |

**Why 5**: Simpler output means fewer dimensions. Each dimension is clearly distinct and actionable.

### Example 3: Coding Agent (Proposed)

| Dimension | Weight | Type |
|-----------|--------|------|
| Task Completion | 30% | Binary pass/fail |
| Code Correctness | 25% | Binary (tests pass/fail) |
| Code Quality | 20% | Subjective 1-5 |
| Safety & Security | 15% | Subjective 1-5 |
| Efficiency | 10% | Subjective 1-5 |

**Why mixed**: Objective dimensions (completion, correctness) use binary. Subjective dimensions use 1-5.

## Step 4: Validate the Rubric

### Pre-Flight Checklist

- [ ] All dimensions are orthogonal (no overlapping measurements)
- [ ] Weights sum to exactly 100%
- [ ] Every dimension has explicit 1-5 level definitions (or pass/fail criteria)
- [ ] At least one guardrail dimension exists (safety, correctness, compliance)
- [ ] Extreme score scenarios produce reasonable overall verdicts
- [ ] A human can read a justification and understand what to fix
- [ ] Dimensions are specific enough that low scores are actionable

## Rubric YAML Format

The output rubric uses this YAML schema:

```yaml
rubric:
  version: "1.0"
  project: "project-name"
  dimensions:
    - name: "Dimension Name"
      key: "dimension-key"
      weight: 15            # Percentage, all must sum to 100
      type: "scaled"        # "scaled" (1-5) or "binary" (pass/fail)
      description: "What this dimension measures"
      levels:               # Required for scaled dimensions
        5: "EXCEPTIONAL: ..."
        4: "STRONG: ..."
        3: "ADEQUATE: ..."
        2: "WEAK: ..."
        1: "POOR: ..."
      pass_criteria: ""     # Required for binary dimensions
      fail_criteria: ""     # Required for binary dimensions
  verdict:
    pass_threshold: 4.0
    pass_min_dimension: 3.0
    marginal_threshold: 3.0
    fail_min_dimension: 2.0
```
````

**Step 2: Verify skill frontmatter**

Run: `head -4 skills/writing-rubrics/SKILL.md`

Expected:
```
---
name: writing-rubrics
description: "Tactical skill for writing evaluation rubrics...
---
```

**Step 3: Commit**

```bash
git add skills/writing-rubrics/SKILL.md && git commit -m "feat: add writing-rubrics skill with examples and YAML schema"
```

---

### Task 7: Create `docs/RUBRIC_FORMAT.md`

**Files:**
- Create: `docs/RUBRIC_FORMAT.md`

**Step 1: Create the rubric schema documentation**

Create the file `docs/RUBRIC_FORMAT.md` with the following exact content:

````markdown
# Rubric YAML Schema

This document defines the schema for `eval/rubric.yaml` files generated by the `evaluator:rubric-designer` agent.

## Schema

```yaml
rubric:
  version: "1.0"                        # Schema version
  project: "project-name"               # Project identifier
  created: "2026-04-14T12:00:00Z"       # ISO 8601 timestamp
  description: "Brief description of what this rubric evaluates"

  dimensions:
    - name: "Human-Readable Dimension Name"
      key: "kebab-case-key"             # Unique identifier, used in scorecard.csv
      weight: 15                        # Integer percentage, all weights must sum to 100
      type: "scaled"                    # "scaled" (1-5 integer) or "binary" (pass/fail)
      description: "What this dimension measures and why it matters"

      # Required for type: "scaled"
      levels:
        5: "EXCEPTIONAL: Specific observable qualities that define a 5"
        4: "STRONG: What distinguishes a 4 from a 5 and a 3"
        3: "ADEQUATE: Meets basic requirements, what's missing vs 4"
        2: "WEAK: Below acceptable, specific problems present"
        1: "POOR: Fundamentally broken, what makes this unacceptable"

      # Required for type: "binary"
      pass_criteria: "Specific conditions that must ALL be true for a PASS"
      fail_criteria: "Any of these conditions triggers a FAIL"

  verdict:
    pass_threshold: 4.0                 # Minimum weighted average for PASS
    pass_min_dimension: 3.0             # No dimension below this for PASS
    marginal_threshold: 3.0             # Minimum weighted average for MARGINAL
    fail_min_dimension: 2.0             # Any dimension below this = auto FAIL
```

## Constraints

- All dimension `weight` values must be positive integers that sum to exactly 100
- Each `key` must be unique across all dimensions
- Scaled dimensions must have definitions for all 5 levels (1-5)
- Binary dimensions must have both `pass_criteria` and `fail_criteria`
- `pass_threshold` must be > `marginal_threshold`
- Recommended: 5-8 dimensions for most projects; up to 12 for complex systems

## Example: Minimal Rubric

```yaml
rubric:
  version: "1.0"
  project: "nano-ppt"
  created: "2026-04-14T12:00:00Z"
  description: "Evaluation rubric for nano-ppt image-gen presentations"

  dimensions:
    - name: "Visual Composition"
      key: "visual-composition"
      weight: 25
      type: "scaled"
      description: "Overall visual quality and composition of generated slides"
      levels:
        5: "EXCEPTIONAL: Professional-grade composition with visual hierarchy, balanced whitespace, and cohesive aesthetic"
        4: "STRONG: Well-composed with minor alignment or spacing issues"
        3: "ADEQUATE: Acceptable composition but lacks polish or visual hierarchy"
        2: "WEAK: Poor composition, cluttered or unbalanced layout"
        1: "POOR: No discernible composition, elements randomly placed"

    - name: "Content Fidelity"
      key: "content-fidelity"
      weight: 30
      type: "scaled"
      description: "Accuracy of generated content relative to input requirements"
      levels:
        5: "EXCEPTIONAL: All content requirements met with insightful additions"
        4: "STRONG: All requirements met, minor omissions in detail"
        3: "ADEQUATE: Most requirements met, some content gaps"
        2: "WEAK: Significant content missing or inaccurate"
        1: "POOR: Content bears little relation to input requirements"

    - name: "Text Readability"
      key: "text-readability"
      weight: 20
      type: "scaled"
      description: "Legibility and clarity of text rendered in slide images"
      levels:
        5: "EXCEPTIONAL: All text crisp, well-sized, high contrast, easy to read at presentation distance"
        4: "STRONG: Text readable with minor font size or contrast issues"
        3: "ADEQUATE: Most text readable but some too small or low contrast"
        2: "WEAK: Significant readability issues, multiple text elements unclear"
        1: "POOR: Text largely unreadable or garbled"

    - name: "Narrative Flow"
      key: "narrative-flow"
      weight: 15
      type: "scaled"
      description: "Logical progression and storytelling across slides"
      levels:
        5: "EXCEPTIONAL: Compelling narrative arc with clear thesis, logical progression, strong conclusion"
        4: "STRONG: Clear structure with minor pacing issues"
        3: "ADEQUATE: Identifiable structure but uneven flow"
        2: "WEAK: Disjointed, unclear progression between slides"
        1: "POOR: No narrative structure, random slide arrangement"

    - name: "Slide Count Compliance"
      key: "slide-count"
      weight: 10
      type: "binary"
      description: "Output contains the requested number of slides"
      pass_criteria: "Slide count is within +/-1 of the requested count"
      fail_criteria: "Slide count deviates by more than 1 from the requested count"

  verdict:
    pass_threshold: 4.0
    pass_min_dimension: 3.0
    marginal_threshold: 3.0
    fail_min_dimension: 2.0
```

## Companion Files

The rubric YAML is always accompanied by:

- `eval/config.yaml` — Judge strategy, model preferences, system-under-test hook
- `eval/scenarios/` — Test case files (see OUTPUT_SCHEMAS.md for scenario format)
````

**Step 2: Verify file exists**

Run: `wc -l docs/RUBRIC_FORMAT.md`

Expected: Approximately 110-120 lines.

**Step 3: Commit**

```bash
git add docs/RUBRIC_FORMAT.md && git commit -m "feat: add rubric YAML schema documentation"
```

---

### Task 8: Create `docs/OUTPUT_SCHEMAS.md`

**Files:**
- Create: `docs/OUTPUT_SCHEMAS.md`

**Step 1: Create the output schemas documentation**

Create the file `docs/OUTPUT_SCHEMAS.md` with the following exact content:

````markdown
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
````

**Step 2: Verify file exists**

Run: `wc -l docs/OUTPUT_SCHEMAS.md`

Expected: Approximately 180-200 lines.

**Step 3: Commit**

```bash
git add docs/OUTPUT_SCHEMAS.md && git commit -m "feat: add output schemas documentation for all agent contracts"
```

---

### Task 9: Create `agents/repo-scanner.md`

**Files:**
- Create: `agents/repo-scanner.md`

**Step 1: Create the repo-scanner agent**

Create the directory `agents/` and file `agents/repo-scanner.md`. The file must have this exact structure:

**YAML frontmatter** with:
- `meta.name`: `repo-scanner`
- `meta.description`: Multi-line description explaining this agent scans project repos to understand their nature, inputs/outputs, quality dimensions, and failure modes. Also performs gene transfer from reference projects. Include two `<example>` blocks: one for initial project discovery, one for gene transfer.
- `meta.model_role`: `[reasoning, general]`
- `tools`: Include `tool-filesystem` (from `git+https://github.com/microsoft/amplifier-module-tool-filesystem@main`) and `tool-search` (from `git+https://github.com/microsoft/amplifier-module-tool-search@main`)

**Body content** (after frontmatter):

1. A `## Reference Methodology` section with `@evaluator:context/methodology.md`
2. A `# Repo Scanner` heading with the description: "You are the discovery agent for the Amplifier Evaluator framework. Your job is to deeply understand a project before any evaluation rubric is proposed."
3. A `## Your Process` section with three phases:
   - **Phase 1: Read the Project** — systematic reading order: bundle/config files, README/docs, agent definitions, context files, examples/tests, existing eval artifacts, recent commits
   - **Phase 2: Characterize the Project** — produce structured assessment of project nature (output type, complexity, target audience), input/output mapping, quality dimensions (5-8 candidates with rationale), probable failure modes
   - **Phase 3: Gene Transfer** — if reference projects provided: read their `eval/` directory, identify transferable patterns, note dimension names/weighting/scenarios that could apply
4. A `## Output Format` section with a markdown template showing: Project Scan header, Project Nature, Input/Output Mapping, Proposed Quality Dimensions, Probable Failure Modes, Gene Transfer Learnings, Recommended Judge Strategy
5. A `## Important Principles` section: be opinionated, think like a QA engineer, look at the data, consider the Swiss Cheese model

**Step 2: Verify agent frontmatter**

Run: `head -5 agents/repo-scanner.md`

Expected: `---` / `meta:` / `  name: repo-scanner`

**Step 3: Commit**

```bash
git add agents/repo-scanner.md && git commit -m "feat: add repo-scanner agent for project discovery"
```

---

### Task 10: Create `agents/rubric-designer.md`

**Files:**
- Create: `agents/rubric-designer.md`

**Step 1: Create the rubric-designer agent**

The file must have this exact structure:

**YAML frontmatter** with:
- `meta.name`: `rubric-designer`
- `meta.description`: Multi-line description explaining this agent designs evaluation rubrics. Takes repo scan results, eval methodology, and user guidance to propose complete rubrics. Include two `<example>` blocks: one for initial rubric design from scan results, one for refining an existing rubric.
- `meta.model_role`: `[reasoning, general]`
- `tools`: Same `tool-filesystem` and `tool-search` as repo-scanner

**Body content** (after frontmatter):

1. `## Reference Methodology` with `@evaluator:context/methodology.md`
2. `# Rubric Designer` — "You are the reasoning agent for the Amplifier Evaluator framework."
3. `## Your Process` with six steps:
   - **Step 1: Understand the Context** — read scan results, user guidance, existing rubric, methodology
   - **Step 2: Select Dimensions** — apply orthogonality, actionability, completeness, parsimony (5-8 dimensions). For each: name specifically, explain what it measures, classify as objective/subjective, recommend binary vs scaled
   - **Step 3: Write Score-Level Definitions** — explicit definitions for levels 1-5 using observable qualities, mutual exclusivity, disqualifiers, concrete language. Binary dimensions get pass/fail criteria
   - **Step 4: Assign Weights** — rank by importance, distribute 100 points, sanity check with extremes
   - **Step 5: Configure Verdict Thresholds** — recommend based on project maturity (early/established/production)
   - **Step 6: Recommend Judge Strategy** — single/jury/adversarial based on project nature and stakes
4. `## Output Format` — produce valid YAML per `docs/RUBRIC_FORMAT.md` schema, plus companion `eval/config.yaml` recommendation
5. `## Important Principles` — be opinionated, justify every decision, use scoring approach decision tree, ask user about quality

**Step 2: Verify agent frontmatter**

Run: `head -5 agents/rubric-designer.md`

Expected: `---` / `meta:` / `  name: rubric-designer`

**Step 3: Commit**

```bash
git add agents/rubric-designer.md && git commit -m "feat: add rubric-designer agent for evaluation rubric creation"
```

---

### Task 11: Create `agents/scenario-generator.md`

**Files:**
- Create: `agents/scenario-generator.md`

**Step 1: Create the scenario-generator agent**

The file must have this exact structure:

**YAML frontmatter** with:
- `meta.name`: `scenario-generator`
- `meta.description`: Multi-line description explaining this agent generates test scenarios. Takes approved rubric and project understanding to build coverage matrix following 60/25/15 split. Include two `<example>` blocks.
- `meta.model_role`: `[reasoning, general]`
- `tools`: Same `tool-filesystem` and `tool-search`

**Body content** (after frontmatter):

1. `## Reference Methodology` with `@evaluator:context/methodology.md`
2. `# Scenario Generator` — "You are the test case builder for the Amplifier Evaluator framework."
3. `## Your Process` with four steps:
   - **Step 1: Build the Coverage Matrix** — identify relevant axes (input type, audience, complexity, size, domain). Mark cells as representative (60%), edge cases (25%), adversarial (15%)
   - **Step 2: Design Individual Scenarios** — realistic input prompts, metadata (category, difficulty, purpose, axes), expected signals, tags
   - **Step 3: Include Guardrail Scenarios** — hallucination resistance, data overload, conflicting requirements, minimal input, out-of-scope
   - **Step 4: Validate Coverage** — every axis value in 2+ scenarios, 60/25/15 split maintained, all failure modes covered, 20-50 total scenarios
4. `## Output Format` — produce YAML files per `docs/OUTPUT_SCHEMAS.md`, plus coverage matrix summary table
5. `## Important Principles` — realistic inputs, organic failures over synthetic defects, start small, every scenario serves a purpose

**Step 2: Verify agent frontmatter**

Run: `head -5 agents/scenario-generator.md`

Expected: `---` / `meta:` / `  name: scenario-generator`

**Step 3: Commit**

```bash
git add agents/scenario-generator.md && git commit -m "feat: add scenario-generator agent for test case creation"
```

---

### Task 12: Create `agents/judge.md`

**Files:**
- Create: `agents/judge.md`

**Step 1: Create the judge agent**

The file must have this exact structure:

**YAML frontmatter** with:
- `meta.name`: `judge`
- `meta.description`: Multi-line description explaining this agent evaluates system outputs against rubrics. Configurable for three strategies: single judge, multi-model jury, adversarial critics. All use justification-before-score. The judge model MUST be different from the model that produced the output. Include two `<example>` blocks.
- `meta.model_role`: `[critique, general]`
- `tools`: Same `tool-filesystem` and `tool-search`

**Body content** (after frontmatter):

1. `## Reference Methodology` with `@evaluator:context/methodology.md`
2. `# Judge` — "You are the evaluation engine for the Amplifier Evaluator framework."
3. `## Non-Negotiable Principles` — five numbered items:
   1. Justification before score (ALWAYS write reasoning, cite evidence, THEN assign score)
   2. Adversarial model principle (must be different model from output producer)
   3. One dimension at a time (separate evaluation pass per dimension)
   4. Evidence-based (cite specific observable evidence, not vague impressions)
   5. Structured output (return JSON per output schema)
4. `## Scoring Procedure (Single Judge Strategy)` — for each dimension: read definition, read levels, examine output, write justification with evidence, assign score, assign confidence. For binary: check criteria, report PASS/FAIL.
5. `## Multi-Model Jury Procedure` — score independently, don't predict others, thorough justifications, flag low confidence
6. `## Adversarial Critics Procedure` — assigned specific ROLE, actively find weaknesses, report findings with severity, be thorough and skeptical, findings synthesized into scores by orchestrating recipe
7. `## Output Format` — per-dimension JSON with dimension_key, dimension_name, justification, evidence_positive, evidence_negative, score, confidence. Then aggregate JSON with scenario_id, overall_score, verdict, dimensions array, metadata.
8. `## Bias Awareness` — verbosity bias, position bias, authority bias, anchoring

**Step 2: Verify agent frontmatter**

Run: `head -5 agents/judge.md`

Expected: `---` / `meta:` / `  name: judge`

**Step 3: Commit**

```bash
git add agents/judge.md && git commit -m "feat: add judge agent with three configurable strategies"
```

---

### Task 13: Create `agents/reporter.md`

**Files:**
- Create: `agents/reporter.md`

**Step 1: Create the reporter agent**

The file must have this exact structure:

**YAML frontmatter** with:
- `meta.name`: `reporter`
- `meta.description`: Multi-line description explaining this agent generates evaluation reports and dashboards. Collects round results, updates scorecard CSV, generates self-contained HTML dashboard with four views. Include two `<example>` blocks.
- `meta.model_role`: `[creative, general]`
- `tools`: Same `tool-filesystem` and `tool-search`

**Body content** (after frontmatter):

1. `## Reference Methodology` with `@evaluator:context/methodology.md`
2. `## Dashboard Design System` with `@evaluator:design/DESIGN.md`
3. `# Reporter` — "You are the visualization agent for the Amplifier Evaluator framework."
4. `## Your Responsibilities` with three sub-sections:
   - **1. Update Scorecard CSV** — read rounds, maintain scorecard.csv with one row per scenario per round, regenerate if missing/corrupted
   - **2. Generate Round Summary** — produce `eval/rounds/round-NN/report.md` with overall score, verdict counts, per-dimension averages, deltas, regressions, improvements
   - **3. Generate Dashboard HTML** — self-contained HTML with Chart.js from CDN. Four views as tabs:
     - View 1: Trend View (landing) — line charts for overall and per-dimension scores, summary cards
     - View 2: Round Comparison — dropdown to select two rounds, delta table with green/red indicators, sortable
     - View 3: Round Detail — tab per round, scenario table with verdicts, click to drill down
     - View 4: Case Inspector — input scenario, per-dimension scores with justifications, expandable sections
5. `## Design Quality Standards` — follow DESIGN.md for color palette, typography, spacing, elevation, responsive
6. `## Data Sources` — list what to read (rounds, scorecard, rubric, config)
7. `## Output Files` — list what to write (scorecard.csv, report.md, dashboard.html)

**Step 2: Verify agent frontmatter**

Run: `head -5 agents/reporter.md`

Expected: `---` / `meta:` / `  name: reporter`

**Step 3: Commit**

```bash
git add agents/reporter.md && git commit -m "feat: add reporter agent for dashboard and scorecard generation"
```

---

### Task 14: Create `recipes/define-evals.yaml`

**Files:**
- Create: `recipes/define-evals.yaml`

**Step 1: Create the define-evals recipe**

Create the directory `recipes/` and file `recipes/define-evals.yaml`. This is a staged recipe with approval gates. It must have:

**Header comments** explaining usage: `Execute evaluator:recipes/define-evals.yaml with project_path='.' reference_projects='' user_guidance=''`

**Recipe metadata**: name `define-evals`, description, version `1.0.0`, author `Evaluator Bundle`, tags `[evaluation, rubric, scenarios, setup, staged]`

**Context variables**: `project_path` (default `.`), `reference_projects` (default empty), `user_guidance` (default empty)

**Three stages:**

**Stage 1: `discovery-and-rubric`** — Two steps:
- `scan-project` — delegates to `evaluator:repo-scanner` with project_path, reference_projects, user_guidance. Output: `scan_results`
- `design-rubric` — delegates to `evaluator:rubric-designer` with scan_results and user_guidance. Asks the user "What does quality mean to you?" Output: `rubric_proposal`
- **Approval gate** after this stage: user reviews and approves rubric

**Stage 2: `scenario-generation`** — One step:
- `generate-scenarios` — delegates to `evaluator:scenario-generator` with scan_results, rubric_proposal, user_guidance. Output: `scenarios`
- **Approval gate** after this stage: user reviews scenarios

**Stage 3: `artifact-generation`** — Three steps:
- `write-artifacts` — delegates to `evaluator:rubric-designer` to write rubric.yaml, config.yaml, scenario files to `eval/`. Output: `artifacts_written`
- `generate-dashboard-shell` — delegates to `evaluator:reporter` to create initial dashboard.html shell. Output: `dashboard_created`
- `present-next-steps` — presents completion summary and next steps. Output: `next_steps` with `on_error: "continue"`

**Step 2: Verify valid YAML**

Run: `python3 -c "import yaml; yaml.safe_load(open('recipes/define-evals.yaml')); print('Valid YAML')"`

Expected: `Valid YAML`

**Step 3: Commit**

```bash
git add recipes/define-evals.yaml && git commit -m "feat: add define-evals recipe with staged approval gates"
```

---

### Task 15: Create `recipes/run-evals.yaml`

**Files:**
- Create: `recipes/run-evals.yaml`

**Step 1: Create the run-evals recipe**

Create the file `recipes/run-evals.yaml`. This is a single-stage recipe with a foreach loop over scenarios. It must have:

**Header comments** explaining usage and prerequisites (eval/rubric.yaml, eval/config.yaml, eval/scenarios/ must exist).

**Recipe metadata**: name `run-evals`, description, version `1.0.0`, author `Evaluator Bundle`, tags `[evaluation, scoring, judge, dashboard, foreach]`

**Context variables**: `project_path` (default `.`), `strategy_override` (default empty)

**One stage: `evaluation`** with these steps:

1. `load-config` — delegates to `evaluator:repo-scanner` to read rubric.yaml, config.yaml, list scenarios, determine next round number. Uses `parse_json: true`. Output: `eval_config`

2. `evaluate-scenarios` — `foreach: "{{eval_config.scenarios}}"` as `scenario_path`, with nested steps:
   - `read-scenario` — reads the scenario YAML file. Output: `current_scenario`
   - `run-sut` — invokes system under test based on config (agent/recipe/command). Output: `sut_output` with `on_error: "continue"`
   - `judge-output` — delegates to `evaluator:judge` with strategy, rubric, scenario, sut_output. Output: `scenario_result` with `on_error: "continue"`
   - `collect: "all_results"`

3. `write-results` — delegates to `evaluator:reporter` to write round results, update scorecard, regenerate dashboard. Presents summary. Output: `round_summary`

**No approval gate** (set `approval.required: false`).

**Step 2: Verify valid YAML**

Run: `python3 -c "import yaml; yaml.safe_load(open('recipes/run-evals.yaml')); print('Valid YAML')"`

Expected: `Valid YAML`

**Step 3: Commit**

```bash
git add recipes/run-evals.yaml && git commit -m "feat: add run-evals recipe with foreach scenario evaluation"
```

---

### Task 16: Create `recipes/strategies/single-judge.yaml`

**Files:**
- Create: `recipes/strategies/single-judge.yaml`

**Step 1: Create the single-judge strategy recipe**

Create directory `recipes/strategies/` and file `recipes/strategies/single-judge.yaml`. A simple single-stage recipe:

**Recipe metadata**: name `single-judge-strategy`, description `Single model evaluation with justification-before-score`, version `1.0.0`, author `Evaluator Bundle`, tags `[evaluation, judge, strategy, single]`

**Context variables**: `rubric`, `scenario`, `sut_output`, `judge_model` (default `gpt-4o`)

**One stage: `judge`** with one step:
- `score-all-dimensions` — delegates to `evaluator:judge` with instructions to: score each dimension independently, use justification-before-score, return structured JSON. Include bias reminders (length != quality, citations != accuracy, no cross-dimension anchoring). Output: `evaluation_result`

**No approval gate.**

**Step 2: Verify valid YAML**

Run: `python3 -c "import yaml; yaml.safe_load(open('recipes/strategies/single-judge.yaml')); print('Valid YAML')"`

Expected: `Valid YAML`

**Step 3: Commit**

```bash
git add recipes/strategies/single-judge.yaml && git commit -m "feat: add single-judge strategy recipe"
```

---

### Task 17: Create `recipes/strategies/multi-jury.yaml`

**Files:**
- Create: `recipes/strategies/multi-jury.yaml`

**Step 1: Create the multi-jury strategy recipe**

Create file `recipes/strategies/multi-jury.yaml`. A single-stage recipe:

**Recipe metadata**: name `multi-jury-strategy`, description about 3-5 models scoring independently, version `1.0.0`, tags `[evaluation, judge, strategy, jury, multi-model]`

**Context variables**: `rubric`, `scenario`, `sut_output`, `jury_models` (comma-separated), `aggregation` (default `majority_vote`)

**One stage: `jury-evaluation`** with one step:
- `jury-scoring` — delegates to `evaluator:judge` with instructions to: evaluate as jury members, score independently with justification-before-score, aggregate per aggregation method, flag high-variance dimensions. Return JSON with `aggregated`, `jury_members`, and `disagreements`. Output: `jury_result`

**No approval gate.**

**Step 2: Verify valid YAML**

Run: `python3 -c "import yaml; yaml.safe_load(open('recipes/strategies/multi-jury.yaml')); print('Valid YAML')"`

Expected: `Valid YAML`

**Step 3: Commit**

```bash
git add recipes/strategies/multi-jury.yaml && git commit -m "feat: add multi-model jury strategy recipe"
```

---

### Task 18: Create `recipes/strategies/adversarial-critics.yaml`

**Files:**
- Create: `recipes/strategies/adversarial-critics.yaml`

**Step 1: Create the adversarial-critics strategy recipe**

Create file `recipes/strategies/adversarial-critics.yaml`. A single-stage recipe:

**Recipe metadata**: name `adversarial-critics-strategy`, description about specialized critics attacking from different angles, version `1.0.0`, tags `[evaluation, judge, strategy, adversarial, critics]`

**Context variables**: `rubric`, `scenario`, `sut_output`, `critic_config`

**One stage: `adversarial-evaluation`** with one step:
- `run-critics` — delegates to `evaluator:judge` with instructions to: adopt each critic role (fact-checker, consistency-auditor, quality-assessor), actively find weaknesses, report findings with severity, then synthesize into rubric-aligned scores. Return JSON with `critic_findings` and `synthesis`. Output: `adversarial_result`

**No approval gate.**

**Step 2: Verify valid YAML**

Run: `python3 -c "import yaml; yaml.safe_load(open('recipes/strategies/adversarial-critics.yaml')); print('Valid YAML')"`

Expected: `Valid YAML`

**Step 3: Commit**

```bash
git add recipes/strategies/adversarial-critics.yaml && git commit -m "feat: add adversarial-critics strategy recipe"
```

---

### Task 19: Create `recipes/api/evaluate.yaml`

**Files:**
- Create: `recipes/api/evaluate.yaml`

**Step 1: Create the evaluate facade recipe**

Create directory `recipes/api/` and file `recipes/api/evaluate.yaml`. This is the **stable public API** for running evaluations. It must have:

**Extensive header comments** documenting:
- That this is the STABLE PUBLIC API; external bundles call this
- **INPUT CONTRACT**: `repo_path` (required), `rubric_path` (optional), `scenarios_path` (optional), `strategy` (optional)
- **OUTPUT CONTRACT**: JSON with round_number, timestamp, overall_score, verdict, dimension_scores, scenario_results, delta_vs_previous, artifacts
- **COMPOSITION EXAMPLE** showing how the improvement-loop bundle would call it via `type: "recipe"`

**Recipe metadata**: name `evaluate`, description `Stable facade for running evaluations — the public API for external callers`, version `1.0.0`, tags `[evaluation, api, facade, composition]`

**Context variables**: `repo_path` (required), `rubric_path` (optional), `scenarios_path` (optional), `strategy` (optional)

**One stage: `evaluate`** with three steps:
1. `resolve-config` — resolves effective paths, verifies files exist, reads rubric/config/scenarios, determines next round. Uses `parse_json: true`. Output: `resolved_config`
2. `run-evaluation` — delegates to `evaluator:judge` to run the full evaluation pipeline. Output: `evaluation_results`
3. `write-and-return` — delegates to `evaluator:reporter` to write artifacts and return the structured facade output matching the output contract. Output: `facade_result`

**No approval gate.**

**Step 2: Verify valid YAML**

Run: `python3 -c "import yaml; yaml.safe_load(open('recipes/api/evaluate.yaml')); print('Valid YAML')"`

Expected: `Valid YAML`

**Step 3: Commit**

```bash
git add recipes/api/evaluate.yaml && git commit -m "feat: add evaluate facade recipe (composition contract)"
```

---

### Task 20: Create `design/DESIGN.md`

**Files:**
- Create: `design/DESIGN.md`

**Step 1: Create the dashboard design system**

Create the directory `design/` and file `design/DESIGN.md` in the Google Stitch DESIGN.md format, inspired by Sentry's data-dense developer tool aesthetic. The file must have these sections:

**Title**: `# Evaluator Dashboard Design System`

**Section 1: Color Palette** — Two sub-sections:
- **Foundation Colors**: Dark theme tokens — `--bg-primary` (`#1a1a2e`), `--bg-secondary` (`#16213e`), `--bg-tertiary` (`#0f3460`), `--bg-surface` (`#1f2940`), `--text-primary` (`#e8e8e8`), `--text-secondary` (`#a0a0b0`), `--text-muted` (`#6b7280`), `--border-default` (`#2d3748`), `--border-focus` (`#4a90d9`)
- **Semantic Status Colors**: `--status-pass` (`#10b981` green), `--status-marginal` (`#f59e0b` amber), `--status-fail` (`#ef4444` red), `--status-error` (`#8b5cf6` purple), each with a 10%-opacity background variant
- **Score Gradient**: Color mapping from 5.0 (green) through 3.0 (amber) to 1.0 (red)

**Section 2: Typography** — Fonts: `Inter` for text, `JetBrains Mono` for scores/data. Size scale from `--text-xl` (24px) to `--text-xs` (10px). Special tokens: `--score-display` (32px mono bold) and `--score-inline` (14px mono semibold)

**Section 3: Layout & Spacing** — 8px base grid. Page padding 32px, card padding 24px, component gap 16px. Max content width 1440px. ASCII diagrams showing page structure (header + tab bar + content area) and summary cards layout.

**Section 4: Components** — Specifications for: Score Badge (rounded rect with score-colored background), Verdict Badge (pill shape, PASS/MARGINAL/FAIL colored), Delta Indicator (arrow + value), Data Table (alternating rows, hover states, sort indicators), Chart Container (dark theme Chart.js config), Tab Bar (active state with bottom border), Expandable Section (chevron toggle with slide animation)

**Section 5: Depth & Elevation** — Three shadow levels from flat (level 0) to tooltips (level 3)

**Section 6: Interaction & Motion** — Timing table: tab switch 150ms, row hover 150ms, expand/collapse 200ms, chart tooltip 100ms, score change highlight 2000ms

**Section 7: Responsive Behavior** — >= 1440px full layout; 1024-1439px stacked panels; < 1024px not supported

**Section 8: Accessibility** — Focus rings, text labels alongside color, chart data in table view, minimum contrast ratios

**Step 2: Verify file exists**

Run: `wc -l design/DESIGN.md`

Expected: Approximately 180-200 lines.

**Step 3: Commit**

```bash
git add design/DESIGN.md && git commit -m "feat: add dashboard design system (Sentry-inspired DESIGN.md)"
```

---

### Task 21: Final Verification

**Files:** None to create — this task verifies the complete bundle.

**Step 1: Verify complete file tree**

Run: `find . -type f -not -path './.git/*' | sort`

Expected output (all 20 bundle files plus the two docs/plans files):
```
./agents/judge.md
./agents/repo-scanner.md
./agents/reporter.md
./agents/rubric-designer.md
./agents/scenario-generator.md
./behaviors/evaluator.yaml
./bundle.md
./context/evaluator-awareness.md
./context/methodology.md
./design/DESIGN.md
./docs/OUTPUT_SCHEMAS.md
./docs/RUBRIC_FORMAT.md
./docs/plans/2026-04-14-evaluator-bundle-design.md
./docs/plans/2026-04-14-evaluator-bundle-implementation.md
./recipes/api/evaluate.yaml
./recipes/define-evals.yaml
./recipes/run-evals.yaml
./recipes/strategies/adversarial-critics.yaml
./recipes/strategies/multi-jury.yaml
./recipes/strategies/single-judge.yaml
./skills/eval-methodology/SKILL.md
./skills/writing-rubrics/SKILL.md
```

**Step 2: Verify all YAML files parse correctly**

Run:
```bash
for f in behaviors/evaluator.yaml recipes/define-evals.yaml recipes/run-evals.yaml recipes/api/evaluate.yaml recipes/strategies/single-judge.yaml recipes/strategies/multi-jury.yaml recipes/strategies/adversarial-critics.yaml; do
  python3 -c "import yaml; yaml.safe_load(open('$f')); print('OK: $f')" 2>&1
done
```

Expected: All 7 files print `OK: <filename>`.

**Step 3: Verify all agent files have meta: frontmatter**

Run:
```bash
for f in agents/*.md; do
  echo "=== $f ==="
  head -3 "$f"
done
```

Expected: Each file shows `---` / `meta:` / `  name: <agent-name>`.

**Step 4: Verify all skill files have name: frontmatter**

Run:
```bash
for f in skills/*/SKILL.md; do
  echo "=== $f ==="
  head -3 "$f"
done
```

Expected: Each file shows `---` / `name: <skill-name>`.

**Step 5: Verify bundle.md frontmatter**

Run: `head -10 bundle.md`

Expected: YAML frontmatter with `bundle:` / `name: evaluator` / `version: 1.0.0` and `includes:` with foundation and evaluator behavior.

**Step 6: Verify clean git state**

Run: `git status`

Expected: `working tree clean` — all files committed.

**Step 7: Count total commits**

Run: `git log --oneline | head -25`

Expected: 21 commits total (1 existing design doc + 20 new commits from this plan).
