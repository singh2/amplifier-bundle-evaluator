"""Tests for manifest validation functions.

Verifies that missing required fields produce ValidationError with clear
messages naming the missing fields and file path, rather than KeyError
or AttributeError.
"""
from __future__ import annotations

import pytest

from validations import ValidationError, validate_experiment_manifest, validate_rubric_manifest


class TestExperimentManifestValidation:
    """Tests for experiment manifest validation."""
    
    def test_valid_manifest_passes(self):
        """A complete valid manifest should not raise ValidationError."""
        manifest = {
            "id": "test-exp",
            "hypothesis": "Test hypothesis",
            "variants": [
                {"id": "variant-1", "judge_model": "gpt-5"}
            ]
        }
        # Should not raise
        validate_experiment_manifest(manifest)
    
    def test_missing_id_raises_validation_error(self):
        """Missing 'id' field should raise ValidationError naming the field."""
        manifest = {
            "hypothesis": "Test hypothesis",
            "variants": [{"id": "v1"}]
        }
        with pytest.raises(ValidationError) as exc_info:
            validate_experiment_manifest(manifest, "test.yaml")
        
        assert "Missing required field: id" in str(exc_info.value)
        assert "test.yaml" in str(exc_info.value)
        assert "KeyError" not in str(exc_info.value)
        assert "AttributeError" not in str(exc_info.value)
    
    def test_missing_hypothesis_raises_validation_error(self):
        """Missing 'hypothesis' field should raise ValidationError naming the field."""
        manifest = {
            "id": "test-exp",
            "variants": [{"id": "v1"}]
        }
        with pytest.raises(ValidationError) as exc_info:
            validate_experiment_manifest(manifest, "test.yaml")
        
        assert "Missing required field: hypothesis" in str(exc_info.value)
        assert "test.yaml" in str(exc_info.value)
    
    def test_missing_variants_raises_validation_error(self):
        """Missing 'variants' field should raise ValidationError naming the field."""
        manifest = {
            "id": "test-exp",
            "hypothesis": "Test hypothesis"
        }
        with pytest.raises(ValidationError) as exc_info:
            validate_experiment_manifest(manifest, "test.yaml")
        
        assert "Missing required field: variants" in str(exc_info.value)
        assert "test.yaml" in str(exc_info.value)
    
    def test_multiple_missing_fields_reported_together(self):
        """Multiple missing fields should all be reported in one error."""
        manifest = {
            # Missing: id, hypothesis, variants
        }
        with pytest.raises(ValidationError) as exc_info:
            validate_experiment_manifest(manifest, "test.yaml")
        
        error_msg = str(exc_info.value)
        assert "Missing required fields:" in error_msg
        assert "id" in error_msg
        assert "hypothesis" in error_msg
        assert "variants" in error_msg
        assert "test.yaml" in error_msg
    
    def test_empty_variants_list_raises_validation_error(self):
        """Empty variants list should raise ValidationError."""
        manifest = {
            "id": "test-exp",
            "hypothesis": "Test hypothesis",
            "variants": []
        }
        with pytest.raises(ValidationError) as exc_info:
            validate_experiment_manifest(manifest, "test.yaml")
        
        assert "variants" in str(exc_info.value)
        assert "at least one" in str(exc_info.value).lower()
    
    def test_variant_missing_id_raises_validation_error(self):
        """Variant missing 'id' field should raise ValidationError."""
        manifest = {
            "id": "test-exp",
            "hypothesis": "Test hypothesis",
            "variants": [
                {"judge_model": "gpt-5"}  # Missing 'id'
            ]
        }
        with pytest.raises(ValidationError) as exc_info:
            validate_experiment_manifest(manifest, "test.yaml")
        
        error_msg = str(exc_info.value)
        assert "variant" in error_msg.lower()
        assert "id" in error_msg.lower()
    
    def test_validation_without_file_path(self):
        """Validation should work even without file_path parameter."""
        manifest = {"hypothesis": "Test"}
        with pytest.raises(ValidationError) as exc_info:
            validate_experiment_manifest(manifest)
        
        # Should still have meaningful error message
        assert "Missing required field" in str(exc_info.value)
        # But file path should not be in message
        assert "(file:" not in str(exc_info.value)


class TestRubricManifestValidation:
    """Tests for rubric manifest validation."""
    
    def test_valid_rubric_passes(self):
        """A complete valid rubric should not raise ValidationError."""
        manifest = {
            "rubric": {
                "version": "1.0",
                "project": "test-project",
                "created": "2026-04-14T12:00:00Z",
                "description": "Test rubric",
                "dimensions": [
                    {
                        "name": "Quality",
                        "key": "quality",
                        "weight": 100,
                        "type": "scaled",
                        "description": "Quality metric"
                    }
                ],
                "verdict": {
                    "pass_threshold": 4.0
                }
            }
        }
        # Should not raise
        validate_rubric_manifest(manifest)
    
    def test_missing_rubric_key_raises_validation_error(self):
        """Missing top-level 'rubric' key should raise ValidationError."""
        manifest = {
            "version": "1.0",
            "dimensions": []
        }
        with pytest.raises(ValidationError) as exc_info:
            validate_rubric_manifest(manifest, "rubric.yaml")
        
        assert "Missing required top-level field: rubric" in str(exc_info.value)
        assert "rubric.yaml" in str(exc_info.value)
    
    def test_missing_version_raises_validation_error(self):
        """Missing 'version' field in rubric should raise ValidationError."""
        manifest = {
            "rubric": {
                "project": "test",
                "created": "2026-04-14T12:00:00Z",
                "description": "Test",
                "dimensions": [],
                "verdict": {}
            }
        }
        with pytest.raises(ValidationError) as exc_info:
            validate_rubric_manifest(manifest, "rubric.yaml")
        
        assert "rubric.version" in str(exc_info.value)
        assert "rubric.yaml" in str(exc_info.value)
    
    def test_missing_dimensions_raises_validation_error(self):
        """Missing 'dimensions' field in rubric should raise ValidationError."""
        manifest = {
            "rubric": {
                "version": "1.0",
                "project": "test",
                "created": "2026-04-14T12:00:00Z",
                "description": "Test",
                "verdict": {}
            }
        }
        with pytest.raises(ValidationError) as exc_info:
            validate_rubric_manifest(manifest, "rubric.yaml")
        
        assert "rubric.dimensions" in str(exc_info.value)
        assert "rubric.yaml" in str(exc_info.value)
    
    def test_multiple_missing_rubric_fields_reported_together(self):
        """Multiple missing fields in rubric should all be reported in one error."""
        manifest = {
            "rubric": {
                # Missing: version, project, created, description, dimensions, verdict
            }
        }
        with pytest.raises(ValidationError) as exc_info:
            validate_rubric_manifest(manifest, "rubric.yaml")
        
        error_msg = str(exc_info.value)
        assert "Missing required fields:" in error_msg
        assert "rubric.version" in error_msg
        assert "rubric.project" in error_msg
        assert "rubric.dimensions" in error_msg
        assert "rubric.verdict" in error_msg
    
    def test_empty_dimensions_list_raises_validation_error(self):
        """Empty dimensions list should raise ValidationError."""
        manifest = {
            "rubric": {
                "version": "1.0",
                "project": "test",
                "created": "2026-04-14T12:00:00Z",
                "description": "Test",
                "dimensions": [],
                "verdict": {}
            }
        }
        with pytest.raises(ValidationError) as exc_info:
            validate_rubric_manifest(manifest, "rubric.yaml")
        
        assert "dimensions" in str(exc_info.value).lower()
        assert "at least one" in str(exc_info.value).lower()
    
    def test_dimension_missing_required_fields(self):
        """Dimension missing required fields should raise ValidationError."""
        manifest = {
            "rubric": {
                "version": "1.0",
                "project": "test",
                "created": "2026-04-14T12:00:00Z",
                "description": "Test",
                "dimensions": [
                    {
                        "name": "Quality",
                        # Missing: key, weight, type, description
                    }
                ],
                "verdict": {}
            }
        }
        with pytest.raises(ValidationError) as exc_info:
            validate_rubric_manifest(manifest, "rubric.yaml")
        
        error_msg = str(exc_info.value)
        assert "dimension" in error_msg.lower()
        assert any(field in error_msg for field in ["key", "weight", "type", "description"])


class TestNoKeyErrorOrAttributeError:
    """Verify that validation prevents KeyError and AttributeError from reaching users."""
    
    def test_experiment_validation_never_raises_key_error(self):
        """Missing experiment fields should raise ValidationError, not KeyError."""
        invalid_manifests = [
            {},  # All fields missing
            {"id": "test"},  # Missing hypothesis, variants
            {"hypothesis": "test"},  # Missing id, variants
            {"variants": []},  # Missing id, hypothesis
            {"id": "test", "hypothesis": "test", "variants": [{}]},  # Variant missing id
        ]
        
        for manifest in invalid_manifests:
            with pytest.raises(ValidationError):
                validate_experiment_manifest(manifest, "test.yaml")
            # Verify we get ValidationError, not KeyError
    
    def test_rubric_validation_never_raises_key_error(self):
        """Missing rubric fields should raise ValidationError, not KeyError."""
        invalid_manifests = [
            {},  # Missing rubric key
            {"rubric": {}},  # All rubric fields missing
            {"rubric": {"version": "1.0"}},  # Missing other fields
            {"rubric": {"version": "1.0", "project": "test", "created": "2026-01-01", 
                        "description": "test", "dimensions": [], "verdict": {}}},  # Empty dimensions
        ]
        
        for manifest in invalid_manifests:
            with pytest.raises(ValidationError):
                validate_rubric_manifest(manifest, "test.yaml")
            # Verify we get ValidationError, not KeyError
