"""Error formatting utilities for user-friendly validation messages."""

from __future__ import annotations

from pathlib import Path

from pydantic import ValidationError

from evaluator_validation.exceptions import ManifestValidationError


def format_validation_error(
    error: ValidationError,
    file_path: str | Path,
    manifest_type: str,
) -> str:
    """Format a Pydantic ValidationError into a user-friendly message.
    
    Args:
        error: The Pydantic ValidationError to format
        file_path: Path to the manifest file that failed validation
        manifest_type: Type of manifest (e.g., "experiment", "rubric")
        
    Returns:
        Formatted error message suitable for display to users
        
    Raises:
        ManifestValidationError: Always raises with the formatted message
    """
    errors = error.errors()
    if not errors:
        raise ManifestValidationError(f"{file_path}: Unknown validation error")
    
    # Format each error
    formatted_errors = []
    for err in errors:
        field_path = ".".join(str(loc) for loc in err["loc"])
        error_type = err["type"]
        
        # Handle missing required fields
        if error_type == "missing":
            message = (
                f'{file_path}: Missing required field "{field_path}". '
                f'Add this field to your {manifest_type} manifest.'
            )
        # Handle type errors and other validation errors
        else:
            detail = err.get("msg", "Invalid value")
            guidance = _get_guidance_for_error(error_type, field_path)
            message = (
                f'{file_path}: Invalid value for field "{field_path}": {detail}. '
                f'{guidance}'
            )
        
        formatted_errors.append(message)
    
    # Join all errors with newlines
    full_message = "\n".join(formatted_errors)
    return full_message


def _get_guidance_for_error(error_type: str, field_path: str) -> str:
    """Get actionable guidance based on the error type.
    
    Args:
        error_type: The Pydantic error type
        field_path: The field path (dot notation)
        
    Returns:
        Actionable guidance message
    """
    # Common guidance patterns
    if "int_parsing" in error_type or "int_type" in error_type:
        return "Value must be an integer number."
    elif "string_type" in error_type:
        return "Value must be a text string."
    elif "bool_type" in error_type or "bool_parsing" in error_type:
        return "Value must be true or false."
    elif "list_type" in error_type:
        return "Value must be a list."
    elif "dict_type" in error_type:
        return "Value must be a dictionary/object."
    elif "greater_than" in error_type or "less_than" in error_type:
        return "Value is outside the allowed range."
    elif "min_length" in error_type:
        return "At least one item is required."
    else:
        return "Check the manifest format documentation for expected values."


def raise_validation_error(
    error: ValidationError,
    file_path: str | Path,
    manifest_type: str,
) -> None:
    """Format and raise a validation error.
    
    Args:
        error: The Pydantic ValidationError to format
        file_path: Path to the manifest file that failed validation
        manifest_type: Type of manifest (e.g., "experiment", "rubric")
        
    Raises:
        ManifestValidationError: Always raises with formatted message
    """
    message = format_validation_error(error, file_path, manifest_type)
    raise ManifestValidationError(message)
