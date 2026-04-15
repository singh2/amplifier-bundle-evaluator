"""Tests for docs/RUBRIC_FORMAT.md — rubric YAML schema documentation."""

import os

FILE_PATH = os.path.join(os.path.dirname(__file__), "..", "docs", "RUBRIC_FORMAT.md")


def _read():
    with open(FILE_PATH) as f:
        return f.read()


def _read_lines():
    with open(FILE_PATH) as f:
        return f.readlines()


class TestRubricFormatExists:
    def test_file_exists(self):
        assert os.path.isfile(FILE_PATH), "docs/RUBRIC_FORMAT.md must exist"


class TestRubricFormatContent:
    """Key sections and schema elements present."""

    def test_title(self):
        content = _read()
        assert "# Rubric YAML Schema" in content

    def test_schema_section(self):
        content = _read()
        assert "## Schema" in content

    def test_constraints_section(self):
        content = _read()
        assert "## Constraints" in content

    def test_example_section(self):
        content = _read()
        assert "## Example: Minimal Rubric" in content

    def test_companion_files_section(self):
        content = _read()
        assert "## Companion Files" in content

    def test_schema_has_rubric_key(self):
        content = _read()
        assert "rubric:" in content

    def test_schema_has_dimensions(self):
        content = _read()
        assert "dimensions:" in content

    def test_schema_has_verdict(self):
        content = _read()
        assert "verdict:" in content

    def test_schema_has_scaled_type(self):
        content = _read()
        assert '"scaled"' in content

    def test_schema_has_binary_type(self):
        content = _read()
        assert '"binary"' in content

    def test_example_has_project(self):
        content = _read()
        assert 'project: "nano-ppt"' in content

    def test_line_count_reasonable(self):
        lines = _read_lines()
        assert len(lines) >= 100, f"Expected >= 100 lines, got {len(lines)}"
        assert len(lines) <= 160, f"Expected <= 160 lines, got {len(lines)}"
