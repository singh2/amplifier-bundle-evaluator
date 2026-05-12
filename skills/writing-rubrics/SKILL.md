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

## Step 2: Choose Scoring Approach & Write Definitions

### The Two-Question Test

Before picking binary or 1-5 for a dimension, run this test:

1. **Can you write `pass_criteria:` and `fail_criteria:` that crisply distinguish pass from fail?**
   - YES → use binary
2. **Are there meaningful gradations beyond pass/fail — distinct enough that you can write level descriptors for 1, 3, and 5 that nobody would confuse?**
   - YES → use 1-5 scale
   - NO → return to binary

**Anti-pattern this catches:** putting a dimension on a 1-5 scale when nobody can actually distinguish a 3 from a 4. That's a binary dimension wearing scaled clothing — and it produces correlated, low-discriminative scores that look like signal but are noise. (Source: Eugene Yan, Hamel Husain — both strongly advocate binary labels where applicable.)

### Binary Template

For objective/factual dimensions and any dimension that passed the first question above:

```
Dimension: Format Compliance
  PASS (1.0): Output is valid HTML, all required sections present, renders without errors
  FAIL (0.0): Invalid HTML, missing required sections, or rendering errors
```

`pass_criteria:` is the specific conditions that must ALL be true. `fail_criteria:` is any single condition that triggers failure.

### 1-5 Scaled Template

For dimensions that passed BOTH questions above — genuinely gradient subjective qualities:

```
5 - EXCEPTIONAL: [What makes this the best possible? Specific observable qualities.]
4 - STRONG: [Good with minor issues. What minor issues are acceptable at this level?]
3 - ADEQUATE: [Meets basic requirements. What's missing compared to 4?]
2 - WEAK: [Below acceptable quality. What specific problems are present?]
1 - POOR: [Fundamentally broken. What makes this completely unacceptable?]
```

When using scales: **integer, not continuous, not 1-10.** LLMs are more reliable with categorical integer 1-5 scales than continuous scales or wider ranges.

### Writing Good Definitions (for both binary and scaled)

- **Observable, not subjective**: "Uses consistent heading hierarchy" not "looks professional"
- **Comparative** (scaled only): Each level should clearly differ from adjacent levels
- **Include examples**: "e.g., heading sizes decrease monotonically (H1 > H2 > H3)"
- **Specify disqualifiers**: "Score cannot exceed 3 if [critical flaw] is present"
- **"Good" and "poor" are banned**: say what you actually mean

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
