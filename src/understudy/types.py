"""Core types for Understudy evaluation framework.

This module defines the data models for evaluation rubrics with strict validation.
"""

from __future__ import annotations

from typing import List

from pydantic import BaseModel, field_validator, model_validator


class RubricDimension(BaseModel):
    """A single dimension in an evaluation rubric.
    
    Each dimension has a weight that contributes to the overall score.
    All dimension weights in a rubric must sum to 1.0 (within tolerance 1e-6).
    """
    
    name: str
    weight: float
    description: str = ""
    
    @field_validator("weight")
    @classmethod
    def weight_must_be_positive(cls, v: float) -> float:
        """Validate that weight is positive."""
        if v <= 0:
            raise ValueError(f"Dimension weight must be positive, got {v}")
        return v


class Rubric(BaseModel):
    """An evaluation rubric with weighted dimensions.
    
    Rubrics define how to evaluate outputs across multiple dimensions.
    Dimension weights must sum to 1.0 (within tolerance 1e-6).
    
    Examples:
        Valid rubric with weights summing to 1.0:
        >>> rubric = Rubric(
        ...     name="Test Rubric",
        ...     dimensions=[
        ...         RubricDimension(name="Quality", weight=0.5),
        ...         RubricDimension(name="Speed", weight=0.5)
        ...     ]
        ... )
        
        Invalid rubric with weights not summing to 1.0:
        >>> rubric = Rubric(
        ...     name="Bad Rubric", 
        ...     dimensions=[
        ...         RubricDimension(name="Quality", weight=0.5),
        ...         RubricDimension(name="Speed", weight=0.6)
        ...     ]
        ... )
        Traceback (most recent call last):
        ...
        ValueError: Dimension weights must sum to 1.0, got 1.1
    """
    
    name: str
    dimensions: List[RubricDimension]
    description: str = ""
    
    @model_validator(mode="after")
    def validate_weights_sum_to_one(self) -> "Rubric":
        """Validate that all dimension weights sum to 1.0 within tolerance.
        
        Raises:
            ValueError: If weights do not sum to 1.0 (within tolerance 1e-6)
        """
        total_weight = sum(dim.weight for dim in self.dimensions)
        tolerance = 1e-6
        
        if abs(total_weight - 1.0) > tolerance:
            raise ValueError(
                f"Dimension weights must sum to 1.0, got {total_weight:.10f}"
            )
        
        return self
