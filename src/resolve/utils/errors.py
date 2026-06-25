"""Custom exceptions for the Resolve manifest loading system."""


class ManifestValidationError(Exception):
    """Raised when a manifest file fails validation.

    This exception provides human-readable error messages that include:
    - The path to the manifest file that failed validation
    - Clear descriptions of what's wrong (missing fields, type errors, constraint violations)
    - Field paths in dot notation for nested fields
    - Multiple errors collected in a single exception

    Attributes:
        file_path: Path to the manifest file that failed validation
        errors: List of error messages describing validation failures
    """

    def __init__(self, file_path: str, errors: list[str]):
        """Initialize the ManifestValidationError.

        Args:
            file_path: Path to the manifest file that failed validation
            errors: List of human-readable error messages
        """
        self.file_path = file_path
        self.errors = errors
        
        # Format the error message with file path and all errors
        error_list = "\n".join(f"  - {error}" for error in errors)
        message = f"Validation failed for manifest file: {file_path}\n{error_list}"
        super().__init__(message)
