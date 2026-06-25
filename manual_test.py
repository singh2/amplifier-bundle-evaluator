#!/usr/bin/env python3
"""Manual test script to verify manifest validation error handling.

This script tests the key journeys without requiring pytest.
Run after installing dependencies: pip install -r src/resolve/requirements.txt
"""

import tempfile
from pathlib import Path
import yaml
import sys

# Add src to path so we can import our modules
sys.path.insert(0, str(Path(__file__).parent))

from src.resolve.core.manifest import load_experiment_manifest, load_rubric_manifest
from src.resolve.utils.errors import ManifestValidationError


def test_j1_missing_required_field():
    """Test Journey 1: Missing required field."""
    print("\n[J1] Testing missing required field...")
    
    invalid_experiment = {
        # 'id': 'missing',  # Missing required field
        'hypothesis': 'Test hypothesis',
        'baseline': {'generator_model': 'test-model'},
        'variants': [{'id': 'variant1'}],
        'adversarial': False,
        'repeats': 1,
        'budget': {'max_cells': 10, 'max_judge_calls': 30}
    }
    
    with tempfile.NamedTemporaryFile(mode='w', suffix='.yaml', delete=False) as f:
        yaml.dump(invalid_experiment, f)
        file_path = f.name
    
    try:
        load_experiment_manifest(file_path)
        print("  ❌ FAILED: Expected ManifestValidationError but no exception raised")
        return False
    except ManifestValidationError as e:
        error_msg = str(e)
        
        # Check all requirements
        has_field_name = 'id' in error_msg.lower()
        has_file_path = file_path in error_msg
        is_manifest_error = type(e).__name__ == 'ManifestValidationError'
        has_missing_msg = 'missing' in error_msg.lower() or 'required' in error_msg.lower()
        
        print(f"  Exception type: {type(e).__name__} {'✓' if is_manifest_error else '✗'}")
        print(f"  Contains field name 'id': {'✓' if has_field_name else '✗'}")
        print(f"  Contains file path: {'✓' if has_file_path else '✗'}")
        print(f"  Has missing/required message: {'✓' if has_missing_msg else '✗'}")
        
        if all([is_manifest_error, has_field_name, has_file_path, has_missing_msg]):
            print("  ✓ PASSED")
            return True
        else:
            print(f"  ❌ FAILED\n  Error message: {error_msg}")
            return False
    finally:
        Path(file_path).unlink()


def test_j2_multiple_errors():
    """Test Journey 2: Multiple errors in single exception."""
    print("\n[J2] Testing multiple validation errors...")
    
    invalid_experiment = {
        # 'id': 'missing',  # Missing required field
        'hypothesis': 'Test hypothesis',
        'baseline': {'generator_model': 'test-model'},
        'variants': [{'id': 'variant1'}],
        'adversarial': False,
        'repeats': 'not-an-integer',  # Wrong type
        'budget': {'max_cells': 10, 'max_judge_calls': 30}
    }
    
    with tempfile.NamedTemporaryFile(mode='w', suffix='.yaml', delete=False) as f:
        yaml.dump(invalid_experiment, f)
        file_path = f.name
    
    try:
        load_experiment_manifest(file_path)
        print("  ❌ FAILED: Expected ManifestValidationError but no exception raised")
        return False
    except ManifestValidationError as e:
        error_msg = str(e)
        
        # Check that both errors are mentioned
        has_missing_id = 'id' in error_msg.lower()
        has_type_error = 'repeats' in error_msg.lower() and ('integer' in error_msg.lower() or 'int' in error_msg.lower())
        
        print(f"  Contains missing 'id' error: {'✓' if has_missing_id else '✗'}")
        print(f"  Contains 'repeats' type error: {'✓' if has_type_error else '✗'}")
        
        if has_missing_id and has_type_error:
            print("  ✓ PASSED")
            return True
        else:
            print(f"  ❌ FAILED\n  Error message: {error_msg}")
            return False
    finally:
        Path(file_path).unlink()


def test_j3_nested_field_dot_notation():
    """Test Journey 3: Nested field with dot notation."""
    print("\n[J3] Testing nested field error with dot notation...")
    
    invalid_experiment = {
        'id': 'test-exp',
        'hypothesis': 'Test hypothesis',
        'baseline': {'generator_model': 'test-model'},
        'variants': [{'id': 'variant1'}],
        'adversarial': False,
        'repeats': 1,
        'budget': {
            'max_cells': 'not-an-integer',  # Wrong type in nested field
            'max_judge_calls': 30
        }
    }
    
    with tempfile.NamedTemporaryFile(mode='w', suffix='.yaml', delete=False) as f:
        yaml.dump(invalid_experiment, f)
        file_path = f.name
    
    try:
        load_experiment_manifest(file_path)
        print("  ❌ FAILED: Expected ManifestValidationError but no exception raised")
        return False
    except ManifestValidationError as e:
        error_msg = str(e)
        
        # Check requirements
        has_nested_field = 'budget' in error_msg.lower() and 'max_cells' in error_msg.lower()
        has_file_path = file_path in error_msg
        has_type_explanation = 'integer' in error_msg.lower() or 'int' in error_msg.lower()
        no_pydantic = 'ValidationError' not in error_msg and 'pydantic' not in error_msg.lower()
        
        print(f"  Contains nested field reference: {'✓' if has_nested_field else '✗'}")
        print(f"  Contains file path: {'✓' if has_file_path else '✗'}")
        print(f"  Has human-readable type explanation: {'✓' if has_type_explanation else '✗'}")
        print(f"  No Pydantic internals exposed: {'✓' if no_pydantic else '✗'}")
        
        if all([has_nested_field, has_file_path, has_type_explanation, no_pydantic]):
            print("  ✓ PASSED")
            return True
        else:
            print(f"  ❌ FAILED\n  Error message: {error_msg}")
            return False
    finally:
        Path(file_path).unlink()


def test_j4_both_loaders():
    """Test Journey 4: Both loaders catch and re-raise properly."""
    print("\n[J4] Testing both loaders catch Pydantic ValidationError...")
    
    # Test experiment loader
    invalid_experiment = {
        # Missing 'id' field
        'hypothesis': 'Test',
        'baseline': {'generator_model': 'test'},
        'variants': [],
        'adversarial': False,
        'repeats': 1,
        'budget': {'max_cells': 10, 'max_judge_calls': 30}
    }
    
    # Test rubric loader
    invalid_rubric = {
        # Missing 'name' field
        'version': '1.0.0',
        'invariants': [],
        'dimensions': [],
        'verdict': {
            'pass': 4.0,
            'marginal': 3.0,
            'fail_if_any_below': 2.0,
            'veto_rule': 'Test'
        }
    }
    
    # Test experiment loader
    with tempfile.NamedTemporaryFile(mode='w', suffix='.yaml', delete=False) as f:
        yaml.dump(invalid_experiment, f)
        exp_file_path = f.name
    
    # Test rubric loader
    with tempfile.NamedTemporaryFile(mode='w', suffix='.yaml', delete=False) as f:
        yaml.dump(invalid_rubric, f)
        rubric_file_path = f.name
    
    exp_passed = False
    rubric_passed = False
    
    try:
        # Test experiment manifest loader
        try:
            load_experiment_manifest(exp_file_path)
            print("  ❌ Experiment loader: Expected exception but none raised")
        except ManifestValidationError as e:
            error_msg = str(e)
            is_correct_type = type(e).__name__ == 'ManifestValidationError'
            has_file_path = exp_file_path in error_msg
            no_pydantic = 'ValidationError' not in error_msg and 'pydantic' not in error_msg.lower()
            
            print(f"  Experiment loader - Correct exception type: {'✓' if is_correct_type else '✗'}")
            print(f"  Experiment loader - Contains file path: {'✓' if has_file_path else '✗'}")
            print(f"  Experiment loader - No Pydantic internals: {'✓' if no_pydantic else '✗'}")
            
            exp_passed = all([is_correct_type, has_file_path, no_pydantic])
        
        # Test rubric manifest loader
        try:
            load_rubric_manifest(rubric_file_path)
            print("  ❌ Rubric loader: Expected exception but none raised")
        except ManifestValidationError as e:
            error_msg = str(e)
            is_correct_type = type(e).__name__ == 'ManifestValidationError'
            has_file_path = rubric_file_path in error_msg
            no_pydantic = 'ValidationError' not in error_msg and 'pydantic' not in error_msg.lower()
            
            print(f"  Rubric loader - Correct exception type: {'✓' if is_correct_type else '✗'}")
            print(f"  Rubric loader - Contains file path: {'✓' if has_file_path else '✗'}")
            print(f"  Rubric loader - No Pydantic internals: {'✓' if no_pydantic else '✗'}")
            
            rubric_passed = all([is_correct_type, has_file_path, no_pydantic])
        
        if exp_passed and rubric_passed:
            print("  ✓ PASSED")
            return True
        else:
            print("  ❌ FAILED")
            return False
            
    finally:
        Path(exp_file_path).unlink()
        Path(rubric_file_path).unlink()


def main():
    """Run all manual tests."""
    print("=" * 70)
    print("Manual Test Suite for Manifest Validation Error Handling")
    print("=" * 70)
    
    results = []
    
    results.append(("J1: Missing required field", test_j1_missing_required_field()))
    results.append(("J2: Multiple errors", test_j2_multiple_errors()))
    results.append(("J3: Nested field dot notation", test_j3_nested_field_dot_notation()))
    results.append(("J4: Both loaders", test_j4_both_loaders()))
    
    print("\n" + "=" * 70)
    print("Summary:")
    print("=" * 70)
    
    passed = sum(1 for _, result in results if result)
    total = len(results)
    
    for name, result in results:
        status = "✓ PASSED" if result else "❌ FAILED"
        print(f"  {name}: {status}")
    
    print(f"\nTotal: {passed}/{total} tests passed")
    
    if passed == total:
        print("\n🎉 All tests passed!")
        return 0
    else:
        print(f"\n⚠️  {total - passed} test(s) failed")
        return 1


if __name__ == '__main__':
    sys.exit(main())
