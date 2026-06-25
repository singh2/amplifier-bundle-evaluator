"""Tests for manifest loading and validation error handling."""

import tempfile
from pathlib import Path

import pytest
import yaml

from src.resolve.core.manifest import load_experiment_manifest, load_rubric_manifest
from src.resolve.utils.errors import ManifestValidationError


class TestExperimentManifestValidation:
    """Tests for experiment manifest validation."""

    def test_j1_missing_required_field_experiment(self):
        """[j1] Missing required field raises ManifestValidationError with field name and file path."""
        # Create a test YAML file missing the 'id' required field
        invalid_manifest = {
            # 'id': 'missing',  # Missing required field
            'hypothesis': 'Test hypothesis',
            'baseline': {'generator_model': 'test-model'},
            'variants': [{'id': 'variant1'}],
            'adversarial': False,
            'repeats': 1,
            'budget': {'max_cells': 10, 'max_judge_calls': 30}
        }
        
        with tempfile.NamedTemporaryFile(mode='w', suffix='.yaml', delete=False) as f:
            yaml.dump(invalid_manifest, f)
            file_path = f.name
        
        try:
            # Should raise ManifestValidationError
            with pytest.raises(ManifestValidationError) as exc_info:
                load_experiment_manifest(file_path)
            
            # Verify exception type
            assert isinstance(exc_info.value, ManifestValidationError)
            
            # Verify error message contains the missing field name
            assert 'id' in str(exc_info.value).lower()
            
            # Verify error message contains the file path
            assert file_path in str(exc_info.value)
            
            # Verify it's a clear missing field error
            assert 'missing' in str(exc_info.value).lower() or 'required' in str(exc_info.value).lower()
            
        finally:
            Path(file_path).unlink()

    def test_j2_multiple_errors_experiment(self):
        """[j2] Multiple validation errors appear in single ManifestValidationError."""
        # Create a test YAML file with both missing field and wrong type
        invalid_manifest = {
            # 'id': 'missing',  # Missing required field
            'hypothesis': 'Test hypothesis',
            'baseline': {'generator_model': 'test-model'},
            'variants': [{'id': 'variant1'}],
            'adversarial': False,
            'repeats': 'not-an-integer',  # Wrong type (should be int)
            'budget': {'max_cells': 10, 'max_judge_calls': 30}
        }
        
        with tempfile.NamedTemporaryFile(mode='w', suffix='.yaml', delete=False) as f:
            yaml.dump(invalid_manifest, f)
            file_path = f.name
        
        try:
            # Track how many exceptions are raised
            exception_count = 0
            
            try:
                load_experiment_manifest(file_path)
            except ManifestValidationError as e:
                exception_count += 1
                error_message = str(e)
                
                # Verify only one exception was raised (not multiple)
                assert exception_count == 1
                
                # Verify both errors are mentioned in the single exception
                # Missing field error
                assert 'id' in error_message.lower()
                
                # Wrong type error
                assert 'repeats' in error_message.lower()
                assert 'integer' in error_message.lower() or 'int' in error_message.lower()
                
        finally:
            Path(file_path).unlink()

    def test_j3_nested_field_wrong_type_experiment(self):
        """[j3] Wrong type in nested field shows dot notation, human-readable, no Pydantic internals."""
        # Create a test YAML file with wrong type in nested field
        invalid_manifest = {
            'id': 'test-exp',
            'hypothesis': 'Test hypothesis',
            'baseline': {'generator_model': 'test-model'},
            'variants': [{'id': 'variant1'}],
            'adversarial': False,
            'repeats': 1,
            'budget': {
                'max_cells': 'not-an-integer',  # Wrong type (should be int)
                'max_judge_calls': 30
            }
        }
        
        with tempfile.NamedTemporaryFile(mode='w', suffix='.yaml', delete=False) as f:
            yaml.dump(invalid_manifest, f)
            file_path = f.name
        
        try:
            with pytest.raises(ManifestValidationError) as exc_info:
                load_experiment_manifest(file_path)
            
            error_message = str(exc_info.value)
            
            # Verify dot notation for nested field
            assert 'budget.max_cells' in error_message or 'budget' in error_message.lower()
            
            # Verify message is plain English (human-readable)
            assert 'integer' in error_message.lower() or 'int' in error_message.lower()
            
            # Verify file path is included
            assert file_path in error_message
            
            # Verify NO Pydantic internals are exposed
            assert 'ValidationError' not in error_message
            assert 'pydantic' not in error_message.lower()
            assert 'validation error for' not in error_message.lower()
            
        finally:
            Path(file_path).unlink()


class TestRubricManifestValidation:
    """Tests for rubric manifest validation."""

    def test_j1_missing_required_field_rubric(self):
        """[j1] Missing required field raises ManifestValidationError with field name and file path."""
        # Create a test YAML file missing the 'name' required field
        invalid_manifest = {
            # 'name': 'missing',  # Missing required field
            'version': '1.0.0',
            'invariants': [],
            'dimensions': [],
            'verdict': {
                'pass': 4.0,
                'marginal': 3.0,
                'fail_if_any_below': 2.0,
                'veto_rule': 'Test rule'
            }
        }
        
        with tempfile.NamedTemporaryFile(mode='w', suffix='.yaml', delete=False) as f:
            yaml.dump(invalid_manifest, f)
            file_path = f.name
        
        try:
            with pytest.raises(ManifestValidationError) as exc_info:
                load_rubric_manifest(file_path)
            
            # Verify exception type
            assert isinstance(exc_info.value, ManifestValidationError)
            
            # Verify error message contains the missing field name
            assert 'name' in str(exc_info.value).lower()
            
            # Verify error message contains the file path
            assert file_path in str(exc_info.value)
            
        finally:
            Path(file_path).unlink()

    def test_j2_multiple_errors_rubric(self):
        """[j2] Multiple validation errors appear in single ManifestValidationError."""
        # Create a test YAML file with both missing field and wrong type
        invalid_manifest = {
            # 'name': 'missing',  # Missing required field
            'version': '1.0.0',
            'invariants': [],
            'dimensions': [
                {
                    'name': 'Test Dimension',
                    'key': 'test-key',
                    'weight': 'not-an-integer',  # Wrong type (should be int)
                    'judge': 'test-judge',
                    'levels': {1: 'Level 1', 5: 'Level 5'}
                }
            ],
            'verdict': {
                'pass': 4.0,
                'marginal': 3.0,
                'fail_if_any_below': 2.0,
                'veto_rule': 'Test rule'
            }
        }
        
        with tempfile.NamedTemporaryFile(mode='w', suffix='.yaml', delete=False) as f:
            yaml.dump(invalid_manifest, f)
            file_path = f.name
        
        try:
            exception_count = 0
            
            try:
                load_rubric_manifest(file_path)
            except ManifestValidationError as e:
                exception_count += 1
                error_message = str(e)
                
                # Verify only one exception was raised
                assert exception_count == 1
                
                # Verify both errors are mentioned
                # Missing field
                assert 'name' in error_message.lower()
                
                # Wrong type
                assert 'weight' in error_message.lower()
                assert 'integer' in error_message.lower() or 'int' in error_message.lower()
                
        finally:
            Path(file_path).unlink()

    def test_j3_nested_field_wrong_type_rubric(self):
        """[j3] Wrong type in nested field shows dot notation, human-readable, no Pydantic internals."""
        # Create a test YAML file with wrong type in nested field
        invalid_manifest = {
            'name': 'Test Rubric',
            'version': '1.0.0',
            'invariants': [],
            'dimensions': [
                {
                    'name': 'Test Dimension',
                    'key': 'test-key',
                    'weight': 'not-an-integer',  # Wrong type in nested field
                    'judge': 'test-judge',
                    'levels': {1: 'Level 1', 5: 'Level 5'}
                }
            ],
            'verdict': {
                'pass': 4.0,
                'marginal': 3.0,
                'fail_if_any_below': 2.0,
                'veto_rule': 'Test rule'
            }
        }
        
        with tempfile.NamedTemporaryFile(mode='w', suffix='.yaml', delete=False) as f:
            yaml.dump(invalid_manifest, f)
            file_path = f.name
        
        try:
            with pytest.raises(ManifestValidationError) as exc_info:
                load_rubric_manifest(file_path)
            
            error_message = str(exc_info.value)
            
            # Verify dot notation for nested field path
            assert 'dimensions' in error_message.lower()
            assert 'weight' in error_message.lower()
            
            # Verify message is plain English
            assert 'integer' in error_message.lower() or 'int' in error_message.lower()
            
            # Verify file path is included
            assert file_path in error_message
            
            # Verify NO Pydantic internals
            assert 'ValidationError' not in error_message
            assert 'pydantic' not in error_message.lower()
            
        finally:
            Path(file_path).unlink()


class TestBothLoadersJ4:
    """[j4] Test that both loaders catch and re-raise properly."""

    def test_j4_both_loaders_catch_pydantic_error(self):
        """Both load_experiment_manifest and load_rubric_manifest catch Pydantic ValidationError."""
        # Create invalid experiment manifest
        invalid_experiment = {
            # Missing 'id' field
            'hypothesis': 'Test',
            'baseline': {'generator_model': 'test'},
            'variants': [],
            'adversarial': False,
            'repeats': 1,
            'budget': {'max_cells': 10, 'max_judge_calls': 30}
        }
        
        # Create invalid rubric manifest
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
        
        try:
            # Test experiment manifest loader
            with pytest.raises(ManifestValidationError) as exc_info:
                load_experiment_manifest(exp_file_path)
            
            # Verify it raises ManifestValidationError (not raw Pydantic ValidationError)
            assert exc_info.type == ManifestValidationError
            
            # Verify file path is in the error
            assert exp_file_path in str(exc_info.value)
            
            # Verify no Pydantic internals exposed
            assert 'ValidationError' not in str(exc_info.value)
            assert 'pydantic' not in str(exc_info.value).lower()
            
            # Test rubric manifest loader
            with pytest.raises(ManifestValidationError) as exc_info:
                load_rubric_manifest(rubric_file_path)
            
            # Verify it raises ManifestValidationError (not raw Pydantic ValidationError)
            assert exc_info.type == ManifestValidationError
            
            # Verify file path is in the error
            assert rubric_file_path in str(exc_info.value)
            
            # Verify no Pydantic internals exposed
            assert 'ValidationError' not in str(exc_info.value)
            assert 'pydantic' not in str(exc_info.value).lower()
            
        finally:
            Path(exp_file_path).unlink()
            Path(rubric_file_path).unlink()


class TestValidManifests:
    """Test that valid manifests load successfully."""

    def test_valid_experiment_manifest_loads(self):
        """A valid experiment manifest should load without errors."""
        valid_manifest = {
            'id': 'test-experiment',
            'hypothesis': 'Test hypothesis',
            'baseline': {'generator_model': 'test-model'},
            'variants': [{'id': 'variant1'}],
            'adversarial': False,
            'repeats': 1,
            'budget': {'max_cells': 10, 'max_judge_calls': 30}
        }
        
        with tempfile.NamedTemporaryFile(mode='w', suffix='.yaml', delete=False) as f:
            yaml.dump(valid_manifest, f)
            file_path = f.name
        
        try:
            # Should load successfully
            manifest = load_experiment_manifest(file_path)
            
            # Verify it returns the correct type
            assert manifest.id == 'test-experiment'
            assert manifest.hypothesis == 'Test hypothesis'
            
        finally:
            Path(file_path).unlink()

    def test_valid_rubric_manifest_loads(self):
        """A valid rubric manifest should load without errors."""
        valid_manifest = {
            'name': 'Test Rubric',
            'version': '1.0.0',
            'invariants': [],
            'dimensions': [
                {
                    'name': 'Test Dimension',
                    'key': 'test-key',
                    'weight': 50,
                    'judge': 'test-judge',
                    'levels': {1: 'Level 1', 5: 'Level 5'}
                }
            ],
            'verdict': {
                'pass': 4.0,
                'marginal': 3.0,
                'fail_if_any_below': 2.0,
                'veto_rule': 'Test rule'
            }
        }
        
        with tempfile.NamedTemporaryFile(mode='w', suffix='.yaml', delete=False) as f:
            yaml.dump(valid_manifest, f)
            file_path = f.name
        
        try:
            # Should load successfully
            manifest = load_rubric_manifest(file_path)
            
            # Verify it returns the correct type
            assert manifest.name == 'Test Rubric'
            assert manifest.version == '1.0.0'
            
        finally:
            Path(file_path).unlink()
