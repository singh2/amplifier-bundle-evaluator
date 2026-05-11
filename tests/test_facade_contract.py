"""Structural tests for the v1.1 facade contract.

These tests pin down two architectural invariants that recur as failure
modes whenever the facade is touched:

1. The facade's evaluation step MUST be a `type: recipe` call to
   `run-evals.yaml`. There is exactly ONE canonical evaluation pipeline.
   A regression here means the facade and the direct recipe have
   diverged — the composition contract becomes fiction (see the
   May 2026 audit for the symptom).

2. `run-evals.yaml`'s load-config step MUST document the
   EVAL_NOT_DEFINED precondition so a teammate who forgot to run
   define-evals first gets an actionable error, not LLM hallucination
   wandering through a missing eval/ tree.

Both are static YAML/text checks — no runtime, no provider keys, runs
in CI on every commit.
"""

from __future__ import annotations

from pathlib import Path

import yaml

REPO_ROOT = Path(__file__).parent.parent
FACADE_PATH = REPO_ROOT / "recipes" / "api" / "evaluate.yaml"
RUN_EVALS_PATH = REPO_ROOT / "recipes" / "run-evals.yaml"


def _load_recipe(path: Path) -> dict:
    return yaml.safe_load(path.read_text())


def _all_steps(recipe: dict) -> list[dict]:
    """Flatten every step across every stage, including nested foreach steps."""
    steps: list[dict] = []
    for stage in recipe.get("stages", []):
        for step in stage.get("steps", []):
            steps.append(step)
            # foreach steps may have nested step lists
            for nested in step.get("steps", []):
                steps.append(nested)
    return steps


# ── Test #2: facade calls run-evals via type:recipe ────────────────────


def test_facade_recipe_loads():
    """Sanity: the facade YAML parses."""
    assert FACADE_PATH.is_file(), f"facade missing at {FACADE_PATH}"
    recipe = _load_recipe(FACADE_PATH)
    assert recipe["name"] == "evaluate"
    assert recipe["version"].startswith("1.1"), "facade version must be 1.1.x"


def test_facade_calls_run_evals_via_type_recipe():
    """The facade's middle step MUST invoke run-evals.yaml as `type: recipe`.

    Regression guard for the May 2026 audit finding: the facade had been
    rewritten as a single-agent simulation of the evaluation pipeline,
    diverging from `run-evals.yaml`'s correct foreach implementation.
    The composition contract documented in the facade header was fiction
    until this was fixed.
    """
    recipe = _load_recipe(FACADE_PATH)
    steps = _all_steps(recipe)

    recipe_calls = [s for s in steps if s.get("type") == "recipe"]
    assert recipe_calls, (
        "facade has no `type: recipe` step. The facade MUST invoke "
        "run-evals.yaml via `type: recipe` — not delegate the foreach "
        "pipeline to a single agent prompt. See "
        "context/evaluator-awareness.md and the May 2026 audit."
    )

    targets = [s.get("recipe", "") for s in recipe_calls]
    matches = [t for t in targets if "run-evals.yaml" in t]
    assert matches, (
        f"facade has type:recipe step(s) but none point at run-evals.yaml. "
        f"Targets seen: {targets}"
    )


def test_facade_passes_v11_fields_to_run_evals():
    """The facade's type:recipe step MUST forward v1.1 fields via step_context.

    Without this, model overrides and experiment metadata silently drop
    on the floor when the facade is composed by another bundle.
    """
    recipe = _load_recipe(FACADE_PATH)
    steps = _all_steps(recipe)

    recipe_call = next(
        (
            s
            for s in steps
            if s.get("type") == "recipe" and "run-evals.yaml" in s.get("recipe", "")
        ),
        None,
    )
    assert recipe_call is not None, "no run-evals.yaml type:recipe step found"

    step_context = recipe_call.get("step_context") or {}
    required = {
        "project_path",
        "orchestrator_model",
        "generator_model",
        "judge_model",
        "experiment_id",
        "variant_id",
    }
    missing = required - set(step_context.keys())
    assert not missing, (
        f"facade run-evaluation step is missing v1.1 fields in step_context: "
        f"{sorted(missing)}. step_context seen: {sorted(step_context.keys())}"
    )


# ── Test #5: clear error when eval/ is missing ─────────────────────────


def test_run_evals_documents_eval_not_defined_precondition():
    """run-evals.yaml's load-config step MUST mention EVAL_NOT_DEFINED.

    A teammate who runs run-evals before defining evals is the most
    common first-run mistake. Without this precondition the load-config
    agent will fumble through a missing eval/ tree and the user gets
    LLM hallucination instead of an actionable error.
    """
    recipe = _load_recipe(RUN_EVALS_PATH)
    steps = _all_steps(recipe)

    load_config = next((s for s in steps if s.get("id") == "load-config"), None)
    assert load_config is not None, "run-evals.yaml has no load-config step"

    prompt = load_config.get("prompt", "")
    assert "EVAL_NOT_DEFINED" in prompt, (
        "load-config prompt does not mention the EVAL_NOT_DEFINED error class. "
        "A teammate who forgot to run define-evals.yaml first must get a "
        "clear, actionable error — not LLM hallucination wandering through "
        "a missing eval/ tree."
    )
    assert "define-evals" in prompt, (
        "load-config prompt does not reference define-evals.yaml as the "
        "remediation. The error message must point the user at the right next step."
    )


def test_facade_documents_eval_not_defined_precondition():
    """The facade's resolve-config step MUST also fail fast on missing eval/."""
    recipe = _load_recipe(FACADE_PATH)
    steps = _all_steps(recipe)

    resolve_config = next((s for s in steps if s.get("id") == "resolve-config"), None)
    assert resolve_config is not None, "facade has no resolve-config step"

    prompt = resolve_config.get("prompt", "")
    assert "EVAL_NOT_DEFINED" in prompt, (
        "facade resolve-config prompt does not mention EVAL_NOT_DEFINED. "
        "The facade is the documented public API — it MUST fail fast with "
        "a clear error class when callers point it at a project that has "
        "no eval/ tree."
    )


# ── define-evals verification step (Land #5) ───────────────────────────


def test_define_evals_has_artifact_verification_step():
    """define-evals.yaml stage 3 MUST verify on-disk artifacts before continuing.

    Regression guard for the May 2026 audit finding: stage 3 trusted a
    single-agent invocation to write rubric.yaml + config.yaml +
    scenarios/*.yaml and reported success based on the agent's chat
    output. Long structured outputs sometimes drop a file silently;
    teammates got a green checkmark and a broken run-evals later.
    """
    recipe = _load_recipe(REPO_ROOT / "recipes" / "define-evals.yaml")
    steps = _all_steps(recipe)

    verify_step = next(
        (s for s in steps if s.get("id") == "verify-core-artifacts"), None
    )
    assert verify_step is not None, (
        "define-evals.yaml stage 3 must include a verify-core-artifacts "
        "step that does a deterministic on-disk check of the files that "
        "the write-artifacts step claims to have written."
    )
    prompt = verify_step.get("prompt", "")
    assert "ARTIFACTS_INCOMPLETE" in prompt, (
        "verify-core-artifacts must use the ARTIFACTS_INCOMPLETE error class "
        "when files are missing, with a remediation field pointing the "
        "user at the right next step."
    )
