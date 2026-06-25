"""Manifest loading functions with validation."""

from __future__ import annotations

from pathlib import Path

import yaml
from pydantic import ValidationError

from evaluator_validation.formatters import raise_validation_error
from evaluator_validation.models import Experiment, Rubric


def load_experiment_manifest(file_path: str | Path) -> Experiment:
    """Load and validate an experiment manifest.
    
    Args:
        file_path: Path to the experiment manifest YAML file
        
    Returns:
        Validated Experiment model
        
    Raises:
        ManifestValidationError: If validation fails with user-friendly message
        FileNotFoundError: If the file doesn't exist
        yaml.YAMLError: If the YAML is malformed
    """
    file_path = Path(file_path)
    
    # Load YAML
    with open(file_path, "r") as f:
        data = yaml.safe_load(f)
    
    # Validate with Pydantic
    try:
        return Experiment(**data)
    except ValidationError as e:
        raise_validation_error(e, file_path, "experiment")


def load_rubric_manifest(file_path: str | Path) -> Rubric:
    """Load and validate a rubric manifest.
    
    Args:
        file_path: Path to the rubric manifest YAML file
        
    Returns:
        Validated Rubric model
        
    Raises:
        ManifestValidationError: If validation fails with user-friendly message
        FileNotFoundError: If the file doesn't exist
        yaml.YAMLError: If the YAML is malformed
    """
    file_path = Path(file_path)
    
    # Load YAML
    with open(file_path, "r") as f:
        data = yaml.safe_load(f)
    
    # Validate with Pydantic
    try:
        return Rubric(**data)
    except ValidationError as e:
        raise_validation_error(e, file_path, "rubric")
