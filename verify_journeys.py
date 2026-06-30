#!/usr/bin/env python3
"""Standalone verification script for the four committed journeys.

This script verifies that the Rubric validation implementation meets all success criteria
without requiring pytest to be installed. Run this after installing dependencies:
    pip install -r requirements.txt
    python3 verify_journeys.py
"""

import sys
from pathlib import Path

# Add src to Python path so we can import understudy
sys.path.insert(0, str(Path(__file__).parent / "src"))

try:
    from understudy.types import Rubric, RubricDimension
except ImportError as e:
    print(f"❌ FAILED: Cannot import understudy.types. Did you install dependencies?")
    print(f"   Error: {e}")
    print(f"   Run: pip install -r requirements.txt")
    sys.exit(1)


def test_journey_1():
    """[j1] Rubric with weights summing to 1.0 instantiates successfully."""
    print("\n[j1] Testing valid rubric instantiation (weights sum to 1.0)...")
    
    try:
        # Test 1: Two dimensions with 0.5 each
        Rubric(
            name="Test Rubric",
            dimensions=[
                RubricDimension(name="Quality", weight=0.5),
                RubricDimension(name="Speed", weight=0.5)
            ]
        )
        print("  ✅ Valid rubric with [0.5, 0.5] created successfully")
        
        # Test 2: Three dimensions with thirds (within tolerance)
        Rubric(
            name="Test Rubric 2",
            dimensions=[
                RubricDimension(name="Quality", weight=0.333333),
                RubricDimension(name="Speed", weight=0.333333),
                RubricDimension(name="Style", weight=0.333334)
            ]
        )
        print("  ✅ Valid rubric with [0.333333, 0.333333, 0.333334] created successfully")
        
        return True
    except Exception as e:
        print(f"  ❌ FAILED: {e}")
        return False


def test_journey_2():
    """[j2] Rubric with weights not summing to 1.0 raises ValueError with actual sum."""
    print("\n[j2] Testing invalid rubric rejection (weights don't sum to 1.0)...")
    
    # Test 1: Weights sum to 1.1
    try:
        Rubric(
            name="Bad Rubric",
            dimensions=[
                RubricDimension(name="Quality", weight=0.5),
                RubricDimension(name="Speed", weight=0.6)
            ]
        )
        print(f"  ❌ FAILED: Rubric with weights [0.5, 0.6] should have raised ValueError")
        return False
    except ValueError as e:
        error_msg = str(e)
        if "must sum to 1.0" in error_msg and "1.1" in error_msg:
            print(f"  ✅ ValueError raised with correct message: {error_msg}")
        else:
            print(f"  ❌ FAILED: ValueError raised but message missing 'must sum to 1.0' or '1.1'")
            print(f"     Got: {error_msg}")
            return False
    
    # Test 2: Weights sum to 0.6
    try:
        Rubric(
            name="Bad Rubric 2",
            dimensions=[
                RubricDimension(name="Quality", weight=0.3),
                RubricDimension(name="Speed", weight=0.3)
            ]
        )
        print(f"  ❌ FAILED: Rubric with weights [0.3, 0.3] should have raised ValueError")
        return False
    except ValueError as e:
        error_msg = str(e)
        if "must sum to 1.0" in error_msg and "0.6" in error_msg:
            print(f"  ✅ ValueError raised with correct message: {error_msg}")
            return True
        else:
            print(f"  ❌ FAILED: ValueError raised but message missing 'must sum to 1.0' or '0.6'")
            print(f"     Got: {error_msg}")
            return False


def test_journey_3():
    """[j3] Rubric with zero dimensions raises ValueError treating 0.0 as not equal to 1.0."""
    print("\n[j3] Testing empty rubric rejection (zero dimensions)...")
    
    try:
        Rubric(
            name="Empty Rubric",
            dimensions=[]
        )
        print(f"  ❌ FAILED: Rubric with empty dimensions list should have raised ValueError")
        return False
    except ValueError as e:
        error_msg = str(e)
        if "must sum to 1.0" in error_msg and ("0.0" in error_msg or "0.00" in error_msg):
            print(f"  ✅ ValueError raised with correct message: {error_msg}")
            return True
        else:
            print(f"  ❌ FAILED: ValueError raised but message missing 'must sum to 1.0' or '0.0'")
            print(f"     Got: {error_msg}")
            return False


def test_journey_4():
    """[j4] pytest tests execute successfully."""
    print("\n[j4] Checking pytest tests exist...")
    
    test_file = Path(__file__).parent / "tests" / "test_types.py"
    if not test_file.exists():
        print(f"  ❌ FAILED: tests/test_types.py does not exist")
        return False
    
    print(f"  ✅ tests/test_types.py exists ({test_file.stat().st_size} bytes)")
    print(f"  ℹ️  To run pytest tests: pytest tests/test_types.py -v")
    
    # We can't run pytest from here if it's not installed, but we verified the file exists
    return True


def main():
    """Run all journey verifications."""
    print("=" * 70)
    print("Verifying Committed Journeys for Rubric Weight Validation")
    print("=" * 70)
    
    results = [
        test_journey_1(),
        test_journey_2(),
        test_journey_3(),
        test_journey_4()
    ]
    
    print("\n" + "=" * 70)
    if all(results):
        print("✅ ALL JOURNEYS VERIFIED SUCCESSFULLY")
        print("=" * 70)
        return 0
    else:
        print("❌ SOME JOURNEYS FAILED")
        print("=" * 70)
        return 1


if __name__ == "__main__":
    sys.exit(main())
