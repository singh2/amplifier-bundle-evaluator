"""Recipe loadability regression test.

Asserts that every YAML file under recipes/ parses cleanly through the
amplifier recipes runtime. This is the regression guard that should have
existed from day one — the bug that caused every recipe in this bundle to
fail loading (`Step.__init__() got an unexpected keyword argument 'name'`)
was never caught because nothing actually invoked the recipe parser.

Discovered after the v1.1 release: the integration test that was supposed to
catch this used `sys.executable -m amplifier`, which only works in environments
where amplifier-core is pip-installed in the active interpreter. The default
install path (`uv tool install amplifier`) creates an isolated venv accessible
only via the `amplifier` shell command — so the integration test always failed
at "No module named amplifier" before it could ever load a recipe.

This test is shell-based and relies on the `amplifier` CLI being on PATH.
It is marked integration so static-only test runs (which don't have amplifier
installed) skip cleanly.
"""

from __future__ import annotations

import os
import shutil
import subprocess
from pathlib import Path

import pytest

RECIPES_DIR = Path(__file__).parent.parent / "recipes"


def _amplifier_bin() -> str | None:
    """Return the amplifier CLI path, or None if not installed."""
    if env_bin := os.environ.get("AMPLIFIER_BIN"):
        return env_bin
    return shutil.which("amplifier")


def _all_recipe_files() -> list[Path]:
    """Find every .yaml under recipes/ — excludes API documentation snippets."""
    return sorted(p for p in RECIPES_DIR.rglob("*.yaml") if p.is_file())


@pytest.mark.parametrize(
    "recipe_path", _all_recipe_files(), ids=lambda p: str(p.relative_to(RECIPES_DIR))
)
def test_recipe_loads_cleanly(recipe_path: Path):
    """Every recipe must parse without error through the recipes runtime.

    A failure here means the YAML uses a schema the runtime rejects (wrong key
    names, missing required fields, type mismatches). Fixing requires editing
    the recipe to conform to the current Step / Stage / Recipe model in
    amplifier-bundle-recipes.
    """
    bin = _amplifier_bin()
    if bin is None:
        pytest.skip(
            "amplifier CLI not on PATH; install with `uv tool install amplifier`"
        )

    cmd = [
        bin,
        "tool",
        "invoke",
        "recipes",
        "operation=validate",
        f"recipe_path={recipe_path}",
    ]
    result = subprocess.run(cmd, capture_output=True, text=True, timeout=30)

    # Validate operation may exit nonzero with structured error output, OR
    # exit zero with the validation report in stdout. Both should report
    # absence of fatal load errors.
    output = (result.stdout + result.stderr).lower()

    # Fatal markers — any of these indicates the runtime rejected the
    # recipe at load or validate time.
    #
    # NOTE: "recipe validation failed" was added after the May 2026 audit
    # found that two recipes (run-experiment.yaml and run-sut-recipe.yaml)
    # were silently passing this test even though `operation=validate`
    # returned that exact summary string. Without it, the test was
    # cosmetic for the failure mode it was supposed to catch.
    fatal_markers = (
        "failed to load recipe",
        "failed to validate recipe",
        "recipe validation failed",
        "got an unexpected keyword argument",
    )
    found_fatal = [m for m in fatal_markers if m in output]
    assert not found_fatal, (
        f"Recipe {recipe_path.relative_to(RECIPES_DIR)} failed to load.\n"
        f"Fatal markers present: {found_fatal}\n"
        f"stdout: {result.stdout[:500]}\n"
        f"stderr: {result.stderr[:500]}"
    )
