"""Custom exceptions for manifest validation."""

from __future__ import annotations


class ManifestValidationError(Exception):
    """User-friendly manifest validation error.
    
    Raised when a manifest fails validation, with a clear error message
    indicating the file, field, and actionable guidance.
    """

    def __init__(self, message: str) -> None:
        """Initialize with user-friendly error message."""
        super().__init__(message)
        self.message = message
