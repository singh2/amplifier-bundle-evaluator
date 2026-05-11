"""Project-level pytest configuration.

Registers custom markers so unknown-marker warnings don't pollute the
test output. Add new markers here as the suite grows.
"""

from __future__ import annotations


def pytest_configure(config) -> None:
    """Register custom markers."""
    config.addinivalue_line(
        "markers",
        "integration: end-to-end tests that exercise the recipes runtime "
        "and may require provider keys (gated on AMPLIFIER_E2E)",
    )
