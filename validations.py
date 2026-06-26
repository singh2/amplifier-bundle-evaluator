"""Manifest validation for experiment and rubric YAML files.

Provides early field-presence validation that catches missing required fields
at the parsing boundary rather than allowing KeyError/AttributeError to bubble
up from downstream code.
"""
from __future__ import annotations

from pathlib import Path
from typing import Any


class ValidationError(Exception):
    """Raised when a manifest fails validation.
    
    Includes the file path and descriptive error message identifying
    which required field(s) are missing.
    """
    
    def __init__(self, message: str, file_path: str | Path | None = None):
        self.file_path = str(file_path) if file_path else None
        if self.file_path:
            super().__init__(f"{message} (file: {self.file_path})")
        else:
            super().__init__(message)


def validate_experiment_manifest(manifest: dict[str, Any], file_path: str | Path | None = None) -> None:
    """Validate an experiment manifest against docs/EXPERIMENT_FORMAT.md schema.
    
    Args:
        manifest: Parsed experiment manifest dictionary
        file_path: Path to the manifest file (for error messages)
        
    Raises:
        ValidationError: If any required fields are missing
    """
    missing_fields = []
    
    # Check top-level required fields
    if "id" not in manifest:
        missing_fields.append("id")
    if "hypothesis" not in manifest:
        missing_fields.append("hypothesis")
    if "variants" not in manifest:
        missing_fields.append("variants")
    
    if missing_fields:
        if len(missing_fields) == 1:
            raise ValidationError(
                f"Missing required field: {missing_fields[0]}",
                file_path
            )
        else:
            raise ValidationError(
                f"Missing required fields: {', '.join(missing_fields)}",
                file_path
            )
    
    # Check that variants is a list with at least one element
    if not isinstance(manifest["variants"], list):
        raise ValidationError(
            "Field 'variants' must be a list",
            file_path
        )
    
    if len(manifest["variants"]) == 0:
        raise ValidationError(
            "Field 'variants' must contain at least one variant",
            file_path
        )
    
    # Check each variant has an 'id' field
    variant_errors = []
    for idx, variant in enumerate(manifest["variants"]):
        if not isinstance(variant, dict):
            variant_errors.append(f"variant[{idx}] is not a dictionary")
        elif "id" not in variant:
            variant_errors.append(f"variant[{idx}] missing required field 'id'")
    
    if variant_errors:
        raise ValidationError(
            f"Variant validation errors: {'; '.join(variant_errors)}",
            file_path
        )


def validate_rubric_manifest(manifest: dict[str, Any], file_path: str | Path | None = None) -> None:
    """Validate a rubric manifest against docs/RUBRIC_FORMAT.md schema.
    
    Args:
        manifest: Parsed rubric manifest dictionary
        file_path: Path to the manifest file (for error messages)
        
    Raises:
        ValidationError: If any required fields are missing
    """
    missing_fields = []
    
    # Check for top-level 'rubric' key
    if "rubric" not in manifest:
        raise ValidationError(
            "Missing required top-level field: rubric",
            file_path
        )
    
    rubric = manifest["rubric"]
    
    # Check required fields in rubric section
    required_rubric_fields = ["version", "project", "created", "description", "dimensions", "verdict"]
    for field in required_rubric_fields:
        if field not in rubric:
            missing_fields.append(f"rubric.{field}")
    
    if missing_fields:
        if len(missing_fields) == 1:
            raise ValidationError(
                f"Missing required field: {missing_fields[0]}",
                file_path
            )
        else:
            raise ValidationError(
                f"Missing required fields: {', '.join(missing_fields)}",
                file_path
            )
    
    # Check that dimensions is a list with at least one element
    if "dimensions" in rubric:
        if not isinstance(rubric["dimensions"], list):
            raise ValidationError(
                "Field 'rubric.dimensions' must be a list",
                file_path
            )
        
        if len(rubric["dimensions"]) == 0:
            raise ValidationError(
                "Field 'rubric.dimensions' must contain at least one dimension",
                file_path
            )
        
        # Check each dimension has required fields
        dimension_errors = []
        for idx, dim in enumerate(rubric["dimensions"]):
            if not isinstance(dim, dict):
                dimension_errors.append(f"dimension[{idx}] is not a dictionary")
                continue
            
            required_dim_fields = ["name", "key", "weight", "type", "description"]
            missing_dim_fields = [f for f in required_dim_fields if f not in dim]
            
            if missing_dim_fields:
                dimension_errors.append(
                    f"dimension[{idx}] missing: {', '.join(missing_dim_fields)}"
                )
        
        if dimension_errors:
            raise ValidationError(
                f"Dimension validation errors: {'; '.join(dimension_errors)}",
                file_path
            )
