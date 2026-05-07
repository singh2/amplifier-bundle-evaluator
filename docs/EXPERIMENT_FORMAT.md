# Experiment Manifest Format

Experiment manifests live in a target repo's `eval/experiments/` directory. Each manifest declares a matrix of model triples (orchestrator × generator × judge) to run against the same scenarios, producing a side-by-side comparison.

## File location

```
<project>/eval/experiments/<descriptive-name>.yaml
```

Recommended naming: `YYYY-MM-<topic>.yaml` (e.g., `2026-05-claude-vs-gpt.yaml`, `2026-05-orchestrator-sweep.yaml`).

## Schema

```yaml
id: <string, kebab-case>                    # required — unique within this project
hypothesis: <string>                        # required — one-sentence statement of what the experiment tests

baseline:                                   # optional — manifest-level defaults that variants inherit from
  orchestrator_model: <string>              # any field omitted falls through to eval/config.yaml default_models
  generator_model: <string>
  judge_model: <string>

variants:                                   # required — at least 1 variant
  - id: <string, kebab-case>                # required — unique within this manifest
    orchestrator_model: <string>            # optional — overrides baseline
    generator_model: <string>               # optional — overrides baseline
    judge_model: <string>                   # optional — overrides baseline

adversarial: <bool>                         # optional, default false
                                            # when true: enforce that judge_model and generator_model
                                            # are NOT from the same model family for every variant.
                                            # Validation fails if any cell violates.

repeats: <int>                              # optional, default 1
                                            # number of independent runs per cell (for variance sampling)

scenarios:                                  # optional, default = all scenarios in eval/scenarios/
  - <scenario_id>                           # explicit subset to run for this experiment
  - <scenario_id>

budget:                                     # optional — refuse to run if exceeded
  max_cells: <int>                          # default 50
  max_judge_calls: <int>                    # default 200
```

## Model-value resolution chain

For each variant cell, the runner resolves each of `{orchestrator_model, generator_model, judge_model}` by walking this chain:

1. The variant cell's own field
2. The manifest's `baseline:` block
3. `eval/config.yaml`'s `default_models:` block
4. **Hard error** at validation time — `ValidationError: variant <id> has no value for <field>`

The runner never silently defaults. Every model value's source is recorded in the run log so old manifests remain readable months later.

## Adversarial pairing rule

When `adversarial: true`, every cell is checked against this matrix of model families:

| Family | Members (examples) |
|---|---|
| `anthropic` | claude-opus-4-7, claude-sonnet-4-5, claude-haiku-* |
| `openai` | gpt-5, gpt-5.5, gpt-image-2, gpt-4o |
| `google` | gemini-2.5-pro, gemini-3.1-pro-preview, gemini-3-pro-image-preview, nano-banana, nano2 |

If `judge_model` and `generator_model` resolve to the same family, the cell is rejected at validation time with `AdversarialPairingViolation: variant <id> has same-family judge/generator (<family>)`.

## Idempotency

`recipes/run-experiment.yaml` is idempotent by default. Re-running a manifest:

- **Skips** cells whose results already exist in `eval/rounds/round-NN/experiment-<id>/variant-<vid>/results.yaml`
- **Continues** with cells that are missing or have `verdict: ERROR`

To force re-execution of every cell, pass `force_rerun: true` to the recipe.

## Worked example

```yaml
# eval/experiments/2026-05-judge-comparison.yaml
id: 2026-05-judge-comparison
hypothesis: "Different judges score visual_quality differently — measure cross-judge variance per scenario."

baseline:
  generator_model: gpt-image-2          # this experiment uses gpt-image-2
                                        # orchestrator_model and judge_model fall through to project defaults

variants:
  - { id: judge-gpt5,    judge_model: gpt-5 }
  - { id: judge-claude,  judge_model: claude-opus-4-7 }
  - { id: judge-gemini,  judge_model: gemini-2.5-pro }

adversarial: true
repeats: 1

budget:
  max_cells: 20
  max_judge_calls: 60
```

If `eval/config.yaml` declares `default_models.orchestrator_model: claude-opus-4-7`, the runner resolves all three variants as:

- orchestrator: `claude-opus-4-7` (from `default_models`)
- generator: `gpt-image-2` (from manifest `baseline`)
- judge: variable per variant

The `adversarial: true` flag rejects the `judge-claude` cell (claude orchestrator + claude judge would be same-family — but generator is openai, so it's allowed; judge-gemini would be allowed; only `judge-claude` is rejected because generator and judge would not be cross-family if we cared about generator-vs-judge, but we *do* — see the rule above: `judge_model` and `generator_model` not same family). In this example: gpt-image-2 (openai) vs gpt-5 (openai) → REJECTED. So the runner refuses to run `judge-gpt5` and reports the violation.

## Related schemas

- `RUBRIC_FORMAT.md` — rubric YAML schema
- `OUTPUT_SCHEMAS.md` — round results, scorecard, judge output, facade contract
- `COMPOSITION.md` — stable surface for downstream bundles
