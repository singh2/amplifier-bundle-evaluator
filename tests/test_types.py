"""Tests for src/understudy/types.py - Rubric and RubricDimension validation."""

import pytest

from understudy.types import Rubric, RubricDimension


class TestRubricDimensionValidation:
    """Tests for RubricDimension field validation."""
    
    def test_valid_dimension(self):
        """A dimension with positive weight is valid."""
        dim = RubricDimension(name="Quality", weight=0.5, description="Quality score")
        assert dim.name == "Quality"
        assert dim.weight == 0.5
        assert dim.description == "Quality score"
    
    def test_zero_weight_invalid(self):
        """A dimension with zero weight raises ValueError."""
        with pytest.raises(ValueError, match="Dimension weight must be positive"):
            RubricDimension(name="Quality", weight=0.0)
    
    def test_negative_weight_invalid(self):
        """A dimension with negative weight raises ValueError."""
        with pytest.raises(ValueError, match="Dimension weight must be positive"):
            RubricDimension(name="Quality", weight=-0.1)


class TestRubricWeightValidation:
    """Tests for Rubric weight sum validation."""
    
    def test_valid_rubric_two_dimensions_equal_weights(self):
        """A Rubric with two dimensions weighing 0.5 each instantiates successfully."""
        rubric = Rubric(
            name="Test Rubric",
            dimensions=[
                RubricDimension(name="Quality", weight=0.5),
                RubricDimension(name="Speed", weight=0.5)
            ]
        )
        assert rubric.name == "Test Rubric"
        assert len(rubric.dimensions) == 2
        assert sum(d.weight for d in rubric.dimensions) == 1.0
    
    def test_valid_rubric_three_dimensions_thirds(self):
        """A Rubric with weights summing to 1.0 (within tolerance) instantiates successfully."""
        rubric = Rubric(
            name="Test Rubric",
            dimensions=[
                RubricDimension(name="Quality", weight=0.333333),
                RubricDimension(name="Speed", weight=0.333333),
                RubricDimension(name="Style", weight=0.333334)
            ]
        )
        assert rubric.name == "Test Rubric"
        assert len(rubric.dimensions) == 3
        # Verify sum is within tolerance of 1.0
        total = sum(d.weight for d in rubric.dimensions)
        assert abs(total - 1.0) <= 1e-6
    
    def test_valid_rubric_edge_case_tolerance(self):
        """A Rubric with weights summing to 1.0 + 1e-7 (within tolerance) is valid."""
        # This is just inside the tolerance threshold
        rubric = Rubric(
            name="Test Rubric",
            dimensions=[
                RubricDimension(name="Quality", weight=0.5),
                RubricDimension(name="Speed", weight=0.50000009)  # Sum: 1.00000009, within 1e-6
            ]
        )
        assert len(rubric.dimensions) == 2
    
    def test_invalid_rubric_weights_sum_too_high(self):
        """A Rubric with weights summing above 1.0 raises ValueError with actual sum."""
        with pytest.raises(ValueError) as exc_info:
            Rubric(
                name="Bad Rubric",
                dimensions=[
                    RubricDimension(name="Quality", weight=0.5),
                    RubricDimension(name="Speed", weight=0.6)
                ]
            )
        
        error_msg = str(exc_info.value)
        assert "Dimension weights must sum to 1.0" in error_msg
        assert "1.1" in error_msg  # Actual sum should be in the error
    
    def test_invalid_rubric_weights_sum_too_low(self):
        """A Rubric with weights summing below 1.0 raises ValueError with actual sum."""
        with pytest.raises(ValueError) as exc_info:
            Rubric(
                name="Bad Rubric",
                dimensions=[
                    RubricDimension(name="Quality", weight=0.3),
                    RubricDimension(name="Speed", weight=0.3)
                ]
            )
        
        error_msg = str(exc_info.value)
        assert "Dimension weights must sum to 1.0" in error_msg
        assert "0.6" in error_msg  # Actual sum should be in the error
    
    def test_zero_dimensions_invalid(self):
        """A Rubric with zero dimensions raises ValueError treating 0.0 as not equal to 1.0."""
        with pytest.raises(ValueError) as exc_info:
            Rubric(
                name="Empty Rubric",
                dimensions=[]
            )
        
        error_msg = str(exc_info.value)
        assert "Dimension weights must sum to 1.0" in error_msg
        assert "0.0" in error_msg or "0.00" in error_msg  # Sum of zero dimensions should be in error
    
    def test_single_dimension_valid(self):
        """A Rubric with a single dimension weighing 1.0 is valid."""
        rubric = Rubric(
            name="Single Dimension Rubric",
            dimensions=[
                RubricDimension(name="Overall", weight=1.0)
            ]
        )
        assert len(rubric.dimensions) == 1
        assert rubric.dimensions[0].weight == 1.0
    
    def test_many_dimensions_valid(self):
        """A Rubric with many dimensions summing to 1.0 is valid."""
        dimensions = [
            RubricDimension(name=f"Dimension {i}", weight=0.1)
            for i in range(10)
        ]
        rubric = Rubric(name="Ten Dimensions", dimensions=dimensions)
        assert len(rubric.dimensions) == 10
        assert abs(sum(d.weight for d in rubric.dimensions) - 1.0) <= 1e-6
    
    def test_error_message_includes_actual_sum(self):
        """Verify error message includes the actual sum for debugging."""
        with pytest.raises(ValueError) as exc_info:
            Rubric(
                name="Bad Rubric",
                dimensions=[
                    RubricDimension(name="A", weight=0.25),
                    RubricDimension(name="B", weight=0.25),
                    RubricDimension(name="C", weight=0.30),  # Total: 0.80
                ]
            )
        
        error_msg = str(exc_info.value)
        assert "must sum to 1.0" in error_msg
        assert "0.8" in error_msg or "0.80" in error_msg
    
    def test_error_message_constraint_violation_identified(self):
        """Verify error message identifies the constraint violation."""
        with pytest.raises(ValueError) as exc_info:
            Rubric(
                name="Bad Rubric",
                dimensions=[
                    RubricDimension(name="A", weight=0.7),
                    RubricDimension(name="B", weight=0.4)
                ]
            )
        
        error_msg = str(exc_info.value)
        # Should clearly state the constraint
        assert "weights must sum to 1.0" in error_msg.lower() or "sum to 1.0" in error_msg


class TestRubricIntegration:
    """Integration tests for typical rubric usage."""
    
    def test_create_simple_rubric(self):
        """Create a typical two-dimension rubric."""
        rubric = Rubric(
            name="Code Review Rubric",
            description="Rubric for evaluating code quality",
            dimensions=[
                RubricDimension(
                    name="Code Quality",
                    weight=0.7,
                    description="Overall code quality and maintainability"
                ),
                RubricDimension(
                    name="Documentation",
                    weight=0.3,
                    description="Quality and completeness of documentation"
                )
            ]
        )
        
        assert rubric.name == "Code Review Rubric"
        assert len(rubric.dimensions) == 2
        assert rubric.dimensions[0].name == "Code Quality"
        assert rubric.dimensions[1].name == "Documentation"
    
    def test_rubric_rejects_misconfigured_weights(self):
        """Ensure misconfigured rubrics cannot be created."""
        # This prevents bugs where someone accidentally sets weights that don't sum to 1.0
        with pytest.raises(ValueError):
            Rubric(
                name="Misconfigured",
                dimensions=[
                    RubricDimension(name="A", weight=0.33),
                    RubricDimension(name="B", weight=0.33),
                    RubricDimension(name="C", weight=0.33)  # Sums to 0.99, outside tolerance
                ]
            )
