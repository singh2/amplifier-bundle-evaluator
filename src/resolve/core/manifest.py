"""Manifest loading and validation for Resolve experiment and rubric files."""

from pathlib import Path
from typing import Union

import yaml
from pydantic import ValidationError

from ..utils.errors import ManifestValidationError
from .models import ExperimentManifest, RubricManifest


def _format_field_path(loc: tuple) -> str:
    """Convert Pydantic error location tuple to dot notation.

    Args:
        loc: Pydantic error location tuple (e.g., ('dimensions', 0, 'weight'))

    Returns:
        Dot notation string (e.g., 'dimensions.0.weight')
    """
    return ".".join(str(part) for part in loc)


def _format_validation_error(err: dict) -> str:
    """Convert a single Pydantic error dict to human-readable message.

    Args:
        err: Pydantic error dictionary with 'loc', 'msg', and 'type' keys

    Returns:
        Human-readable error message without Pydantic internals
    """
    field_path = _format_field_path(err["loc"])
    msg = err["msg"]
    
    # Transform common Pydantic messages to be more human-readable
    if "field required" in msg.lower():
        return f"Missing required field: '{field_path}'"
    elif "unexpected value" in msg.lower():
        return f"Invalid value for field '{field_path}': {msg}"
    elif "validation error" in msg.lower():
        # Remove "validation error for" prefix to avoid exposing Pydantic internals
        msg = msg.replace("validation error for ", "").replace("Validation error for ", "")
        return f"Field '{field_path}': {msg}"
    elif err["type"] == "missing":
        return f"Missing required field: '{field_path}'"
    elif err["type"] in ("int_parsing", "int_type"):
        return f"Field '{field_path}' must be an integer, got: {msg}"
    elif err["type"] in ("float_parsing", "float_type"):
        return f"Field '{field_path}' must be a number, got: {msg}"
    elif err["type"] in ("string_type", "str_type"):
        return f"Field '{field_path}' must be a string, got: {msg}"
    elif err["type"] in ("bool_parsing", "bool_type"):
        return f"Field '{field_path}' must be a boolean, got: {msg}"
    elif err["type"] == "list_type":
        return f"Field '{field_path}' must be a list, got: {msg}"
    elif err["type"] == "dict_type":
        return f"Field '{field_path}' must be a dictionary, got: {msg}"
    else:
        # Fallback: use the message but ensure field path is included
        return f"Field '{field_path}': {msg}"


def _transform_pydantic_error(
    validation_error: ValidationError, file_path: Union[str, Path]
) -> ManifestValidationError:
    """Transform Pydantic ValidationError into ManifestValidationError.

    Args:
        validation_error: Pydantic ValidationError to transform
        file_path: Path to the manifest file that failed validation

    Returns:
        ManifestValidationError with human-readable error messages
    """
    errors = []
    for err in validation_error.errors():
        human_msg = _format_validation_error(err)
        errors.append(human_msg)
    
    return ManifestValidationError(str(file_path), errors)


def load_experiment_manifest(file_path: Union[str, Path]) -> ExperimentManifest:
    """Load and validate an experiment manifest YAML file.

    Args:
        file_path: Path to the experiment manifest YAML file

    Returns:
        Validated ExperimentManifest instance

    Raises:
        ManifestValidationError: If the manifest fails validation, with
            human-readable error messages including field paths and file path
        FileNotFoundError: If the file does not exist
        yaml.YAMLError: If the file is not valid YAML
    """
    file_path = Path(file_path)
    
    # Load YAML
    with open(file_path, "r") as f:
        data = yaml.safe_load(f)
    
    # Validate with Pydantic, catching ValidationError and transforming it
    try:
        return ExperimentManifest(**data)
    except ValidationError as e:
        raise _transform_pydantic_error(e, file_path) from None


def load_rubric_manifest(file_path: Union[str, Path]) -> RubricManifest:
    """Load and validate a rubric manifest YAML file.

    Args:
        file_path: Path to the rubric manifest YAML file

    Returns:
        Validated RubricManifest instance

    Raises:
        ManifestValidationError: If the manifest fails validation, with
            human-readable error messages including field paths and file path
        FileNotFoundError: If the file does not exist
        yaml.YAMLError: If the file is not valid YAML
    """
    file_path = Path(file_path)
    
    # Load YAML
    with open(file_path, "r") as f:
        data = yaml.safe_load(f)
    
    # Validate with Pydantic, catching ValidationError and transforming it
    try:
        return RubricManifest(**data)
    except ValidationError as e:
        raise _transform_pydantic_error(e, file_path) from None


class ManifestLoader:
    """Loader for Resolve manifest files.

    This class provides methods to load and validate manifest files
    with improved error reporting.
    """

    @staticmethod
    def load_experiment(file_path: Union[str, Path]) -> ExperimentManifest:
        """Load an experiment manifest. Alias for load_experiment_manifest."""
        return load_experiment_manifest(file_path)

    @staticmethod
    def load_rubric(file_path: Union[str, Path]) -> RubricManifest:
        """Load a rubric manifest. Alias for load_rubric_manifest."""
        return load_rubric_manifest(file_path)
