"""Tests for the deterministic invariants runner pattern.

The fixture's invariants.py is the canonical example of the runner
pattern that define-evals.yaml asks the rubric-designer agent to
produce. These tests pin down the contract:

  1. Every check function returns a dict with `dimension`, `verdict`,
     `evidence`, `details` keys.
  2. `verdict` is exactly one of "PASS", "FAIL", "SKIP".
  3. Optional dependencies degrade gracefully — a missing import yields
     SKIP, not ImportError.
  4. SKIP verdicts do NOT poison the overall verdict (a check that
     cannot run is not a failure).
  5. The runner emits its JSON report to stdout with the documented
     schema and exits 0/1 appropriately.

The graceful-degradation property is the single most important guarantee
the runner makes — without it, a generic project with a minimal Python
environment gets ImportError instead of useful evals.
"""

from __future__ import annotations

import importlib.util
import json
import subprocess
import sys
from pathlib import Path
from unittest import mock

import pytest

FIXTURE_ROOT = Path(__file__).parent / "fixtures" / "sample-project"
RUNNER_PATH = FIXTURE_ROOT / "eval" / "checks" / "invariants.py"


@pytest.fixture
def runner_module():
    """Import the fixture invariants.py as a module for unit tests.

    Reloaded for each test so import-state mutations from one test
    don't leak into the next.
    """
    spec = importlib.util.spec_from_file_location("fixture_invariants", RUNNER_PATH)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


# ── Structural contract ────────────────────────────────────────────────


def test_runner_file_exists():
    assert RUNNER_PATH.is_file(), f"fixture invariants runner missing at {RUNNER_PATH}"


def test_each_check_returns_required_keys(runner_module, tmp_path):
    """Every check function returns the documented schema."""
    required_keys = {"dimension", "verdict", "evidence", "details"}
    for check in runner_module.CHECKS:
        result = check(tmp_path)
        assert required_keys.issubset(result.keys()), (
            f"{check.__name__} missing required keys; got {sorted(result.keys())}"
        )
        assert result["verdict"] in {"PASS", "FAIL", "SKIP"}, (
            f"{check.__name__} returned invalid verdict: {result['verdict']!r}"
        )
        assert isinstance(result["details"], list), (
            f"{check.__name__} details must be a list, got {type(result['details']).__name__}"
        )


# ── output-present check ───────────────────────────────────────────────


def test_output_present_fails_on_empty_dir(runner_module, tmp_path):
    """Empty artifacts dir must FAIL — this is the veto-trigger case."""
    result = runner_module.check_output_present(tmp_path)
    assert result["verdict"] == "FAIL"
    assert result["dimension"] == "output-present"


def test_output_present_fails_on_only_empty_files(runner_module, tmp_path):
    (tmp_path / "empty.txt").write_text("")
    result = runner_module.check_output_present(tmp_path)
    assert result["verdict"] == "FAIL"


def test_output_present_passes_with_nonempty_file(runner_module, tmp_path):
    (tmp_path / "real.txt").write_text("real content")
    result = runner_module.check_output_present(tmp_path)
    assert result["verdict"] == "PASS"


# ── no-placeholder-text check ──────────────────────────────────────────


def test_no_placeholder_text_passes_on_clean_output(runner_module, tmp_path):
    (tmp_path / "clean.md").write_text("This is a real, complete answer.")
    result = runner_module.check_no_placeholder_text(tmp_path)
    assert result["verdict"] == "PASS"


def test_no_placeholder_text_fails_on_lorem_ipsum(runner_module, tmp_path):
    (tmp_path / "lazy.md").write_text("Lorem ipsum dolor sit amet.")
    result = runner_module.check_no_placeholder_text(tmp_path)
    assert result["verdict"] == "FAIL"


def test_no_placeholder_text_is_case_insensitive(runner_module, tmp_path):
    (tmp_path / "lazy.md").write_text("LOREM IPSUM is still placeholder text")
    result = runner_module.check_no_placeholder_text(tmp_path)
    assert result["verdict"] == "FAIL"


# ── Graceful degradation (the headline contract) ───────────────────────


def test_image_dimensions_skips_when_pillow_unavailable(runner_module, tmp_path):
    """Missing Pillow must yield SKIP, not ImportError.

    This is the single most important runner guarantee — a generic
    project with a minimal Python environment must not crash; it must
    cleanly skip checks for which it lacks dependencies.
    """
    # Patch sys.modules to simulate Pillow being uninstalled. This
    # works whether PIL is actually installed or not — we override the
    # import lookup at the module level for the duration of the test.
    with mock.patch.dict(sys.modules, {"PIL": None, "PIL.Image": None}):
        result = runner_module.check_image_dimensions(tmp_path)
    assert result["verdict"] == "SKIP", (
        f"check_image_dimensions must SKIP when PIL is unavailable, "
        f"got {result['verdict']!r}. Evidence: {result.get('evidence')}"
    )
    # The skip evidence must explain how to fix it
    assert "Pillow" in result["evidence"] or "PIL" in result["evidence"]


def test_image_dimensions_does_not_raise_on_unreadable_file(runner_module, tmp_path):
    """A check encountering a bad file must catch the error, not propagate."""
    # Create a file with a .png extension that is NOT a valid image
    (tmp_path / "fake.png").write_text("not actually a png")
    # If PIL is installed this will produce a FAIL with the open error;
    # if not installed it will SKIP. Either way: must not raise.
    try:
        result = runner_module.check_image_dimensions(tmp_path)
    except Exception as e:  # noqa: BLE001 - the whole point is to catch any leak
        pytest.fail(f"check_image_dimensions leaked exception: {type(e).__name__}: {e}")
    assert result["verdict"] in {"PASS", "FAIL", "SKIP"}


# ── run_all aggregation ────────────────────────────────────────────────


def test_run_all_overall_pass_with_all_pass(runner_module, tmp_path):
    (tmp_path / "real.txt").write_text("real content, no placeholders")
    report = runner_module.run_all(tmp_path)
    assert report["overall"] == "PASS"
    # SKIP for image-dimensions is fine; it must not flip overall to FAIL
    verdicts = {r["verdict"] for r in report["results"]}
    assert "FAIL" not in verdicts


def test_run_all_overall_fail_when_any_fail(runner_module, tmp_path):
    """Empty dir → output-present FAIL → overall FAIL. The veto rule."""
    report = runner_module.run_all(tmp_path)
    assert report["overall"] == "FAIL"


def test_skip_does_not_poison_overall(runner_module, tmp_path):
    """A SKIP verdict must NOT count as a failure.

    Regression guard: if a check that legitimately can't run on this
    environment silently downgraded the overall verdict, the runner's
    veto signal would be false-positive on every minimal-env project.
    """
    (tmp_path / "real.txt").write_text("real content")
    with mock.patch.dict(sys.modules, {"PIL": None, "PIL.Image": None}):
        report = runner_module.run_all(tmp_path)
    skip_verdicts = [r for r in report["results"] if r["verdict"] == "SKIP"]
    assert skip_verdicts, "expected at least one SKIP when PIL is unavailable"
    assert report["overall"] == "PASS", (
        "SKIP verdicts must not flip overall to FAIL. "
        f"Got overall={report['overall']!r}; results={report['results']}"
    )


def test_runner_handles_check_exception_gracefully(
    runner_module, tmp_path, monkeypatch
):
    """An uncaught exception inside a check must become a FAIL, not crash run_all."""

    def boom(_root: Path) -> dict:
        raise RuntimeError("simulated check failure")

    monkeypatch.setattr(runner_module, "CHECKS", (boom,))
    report = runner_module.run_all(tmp_path)
    assert report["overall"] == "FAIL"
    assert any("simulated check failure" in r["evidence"] for r in report["results"])


# ── End-to-end shell invocation (the contract for run-evals) ───────────


def test_runner_emits_valid_json_on_stdout(tmp_path):
    """The runner must emit JSON to stdout matching the documented schema."""
    (tmp_path / "real.txt").write_text("real content")
    result = subprocess.run(
        [sys.executable, str(RUNNER_PATH), "--artifacts-root", str(tmp_path)],
        capture_output=True,
        text=True,
        timeout=30,
    )
    # Exit code 0 because everything passes (or SKIPs)
    assert result.returncode == 0, (
        f"runner exited {result.returncode}; stderr: {result.stderr}"
    )
    # stdout must parse as JSON
    report = json.loads(result.stdout)
    assert "results" in report
    assert "overall" in report
    assert report["overall"] in {"PASS", "FAIL"}
    for entry in report["results"]:
        assert {"dimension", "verdict", "evidence"}.issubset(entry.keys())


def test_runner_exits_nonzero_on_fail(tmp_path):
    """Empty artifacts dir → exit code 1."""
    result = subprocess.run(
        [sys.executable, str(RUNNER_PATH), "--artifacts-root", str(tmp_path)],
        capture_output=True,
        text=True,
        timeout=30,
    )
    assert result.returncode == 1
    report = json.loads(result.stdout)
    assert report["overall"] == "FAIL"


def test_runner_handles_missing_artifacts_root(tmp_path):
    """A missing artifacts-root must exit nonzero with a clear error in JSON."""
    missing = tmp_path / "does-not-exist"
    result = subprocess.run(
        [sys.executable, str(RUNNER_PATH), "--artifacts-root", str(missing)],
        capture_output=True,
        text=True,
        timeout=30,
    )
    assert result.returncode == 1
    report = json.loads(result.stdout)
    assert "error" in report
    assert "not found" in report["error"].lower()
