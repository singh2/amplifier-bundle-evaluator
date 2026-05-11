"""Sample-project deterministic invariants runner.

Implements Tier 1 binary checks for the rubric at eval/rubric.yaml.
This is the script invoked by run-evals.yaml's `run-invariants` step
when `eval/checks/invariants.py` is present.

Usage:
    python invariants.py --artifacts-root <path-to-outputs-dir>

Emits a JSON report to stdout matching the schema documented in
docs/OUTPUT_SCHEMAS.md:

    {
      "results": [
        {"dimension": "<key>",
         "verdict": "PASS" | "FAIL" | "SKIP",
         "evidence": "<concrete file:line or measurement>",
         "details": [...]},
        ...
      ],
      "overall": "PASS" | "FAIL"
    }

Exit code: 0 if overall PASS, 1 otherwise. SKIP verdicts do NOT affect
the overall verdict — a check that cannot run is not a failure.

Imports degrade gracefully: if a third-party dependency (Pillow,
ffprobe, python-pptx, etc.) is missing, the relevant check returns
verdict="SKIP" rather than raising ImportError. This keeps the runner
useful in a minimal Python environment and is exercised by the
graceful-degradation regression test.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any, Callable


def check_output_present(artifacts_root: Path) -> dict[str, Any]:
    """Every scenario must produce at least one non-empty output file.

    Rubric dimension: invariants.output-present
    """
    files = [p for p in artifacts_root.rglob("*") if p.is_file()]
    if not files:
        return {
            "dimension": "output-present",
            "verdict": "FAIL",
            "evidence": f"no files found under {artifacts_root}",
            "details": [],
        }
    empty = [str(p) for p in files if p.stat().st_size == 0]
    if empty:
        return {
            "dimension": "output-present",
            "verdict": "FAIL",
            "evidence": f"{len(empty)} of {len(files)} file(s) are empty",
            "details": empty[:10],
        }
    return {
        "dimension": "output-present",
        "verdict": "PASS",
        "evidence": f"{len(files)} non-empty file(s) under {artifacts_root}",
        "details": [],
    }


def check_no_placeholder_text(artifacts_root: Path) -> dict[str, Any]:
    """Outputs must not contain placeholder strings.

    Catches the common failure mode where the SUT emitted boilerplate
    rather than actually addressing the scenario.

    Rubric dimension: invariants.no-placeholder-text
    """
    needles = (b"lorem ipsum", b"todo", b"fixme", b"<placeholder>")
    offenders: list[str] = []
    for p in artifacts_root.rglob("*"):
        if not p.is_file():
            continue
        try:
            data = p.read_bytes()
        except OSError as e:
            offenders.append(f"{p}: read error: {e}")
            continue
        lowered = data.lower()
        for needle in needles:
            if needle in lowered:
                offenders.append(f"{p}: contains {needle.decode()!r}")
                break
    if offenders:
        return {
            "dimension": "no-placeholder-text",
            "verdict": "FAIL",
            "evidence": f"{len(offenders)} file(s) contained placeholder text",
            "details": offenders[:10],
        }
    return {
        "dimension": "no-placeholder-text",
        "verdict": "PASS",
        "evidence": "no placeholder strings found",
        "details": [],
    }


def check_image_dimensions(artifacts_root: Path) -> dict[str, Any]:
    """Optional Tier 1: image outputs must be 1536x864.

    Demonstrates graceful degradation: if Pillow is not installed the
    check returns SKIP rather than ImportError. The fixture's synthetic
    SUT does not produce images so this typically returns PASS (vacuously
    satisfied) or SKIP (no PIL).

    Rubric dimension: invariants.image-dimensions
    """
    try:
        from PIL import Image  # type: ignore
    except ImportError:
        return {
            "dimension": "image-dimensions",
            "verdict": "SKIP",
            "evidence": "Pillow not installed; install with `pip install Pillow` to enable",
            "details": [],
        }

    pngs = list(artifacts_root.rglob("*.png"))
    if not pngs:
        return {
            "dimension": "image-dimensions",
            "verdict": "PASS",
            "evidence": "no images present (vacuously satisfied)",
            "details": [],
        }
    bad: list[str] = []
    for png in pngs:
        try:
            with Image.open(png) as im:
                if im.size != (1536, 864):
                    bad.append(f"{png}: {im.size}")
        except Exception as e:  # noqa: BLE001 - we want to record the error class
            bad.append(f"{png}: open error: {type(e).__name__}: {e}")
    if bad:
        return {
            "dimension": "image-dimensions",
            "verdict": "FAIL",
            "evidence": f"{len(bad)} of {len(pngs)} image(s) failed dimension check",
            "details": bad[:10],
        }
    return {
        "dimension": "image-dimensions",
        "verdict": "PASS",
        "evidence": f"all {len(pngs)} image(s) at 1536x864",
        "details": [],
    }


CHECKS: tuple[Callable[[Path], dict[str, Any]], ...] = (
    check_output_present,
    check_no_placeholder_text,
    check_image_dimensions,
)


def run_all(artifacts_root: Path) -> dict[str, Any]:
    """Run every check; aggregate to overall PASS/FAIL.

    Overall is FAIL if any check returns FAIL. SKIPs do not affect
    overall — a check that cannot run is not a failure.
    """
    results: list[dict[str, Any]] = []
    for check in CHECKS:
        try:
            result = check(artifacts_root)
        except Exception as e:  # noqa: BLE001 - any uncaught exception in a check is a FAIL
            results.append(
                {
                    "dimension": check.__name__.removeprefix("check_").replace(
                        "_", "-"
                    ),
                    "verdict": "FAIL",
                    "evidence": f"unhandled exception in check: {type(e).__name__}: {e}",
                    "details": [],
                }
            )
        else:
            results.append(result)
    overall = "FAIL" if any(r["verdict"] == "FAIL" for r in results) else "PASS"
    return {"results": results, "overall": overall}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--artifacts-root",
        default=".",
        help="Path to the artifacts directory to check (default: current dir)",
    )
    args = parser.parse_args()

    root = Path(args.artifacts_root).resolve()
    if not root.exists():
        print(
            json.dumps(
                {
                    "results": [],
                    "overall": "FAIL",
                    "error": f"artifacts-root not found: {root}",
                },
                indent=2,
            )
        )
        return 1

    report = run_all(root)
    print(json.dumps(report, indent=2))
    return 0 if report["overall"] == "PASS" else 1


if __name__ == "__main__":
    sys.exit(main())
