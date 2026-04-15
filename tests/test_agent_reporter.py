"""Tests for agents/reporter.md — visualization and dashboard agent."""

import os

FILE_PATH = os.path.join(os.path.dirname(__file__), "..", "agents", "reporter.md")


def _read():
    with open(FILE_PATH) as f:
        return f.read()


def _read_lines():
    with open(FILE_PATH) as f:
        return f.readlines()


class TestReporterExists:
    def test_file_exists(self):
        assert os.path.isfile(FILE_PATH), "agents/reporter.md must exist"


class TestReporterFrontmatter:
    """YAML frontmatter with meta.name, description, model_role, tools."""

    def test_starts_with_frontmatter(self):
        lines = _read_lines()
        assert lines[0].strip() == "---", "First line must be '---'"

    def test_meta_name(self):
        content = _read()
        assert "name: reporter" in content

    def test_meta_description(self):
        content = _read()
        assert "description:" in content

    def test_model_role_creative(self):
        content = _read()
        assert "creative" in content
        assert "general" in content

    def test_has_example_blocks(self):
        content = _read()
        assert content.count("<example>") >= 2, "Must have at least 2 example blocks"
        assert content.count("</example>") >= 2

    def test_tool_filesystem(self):
        content = _read()
        assert "tool-filesystem" in content
        assert "amplifier-module-tool-filesystem" in content

    def test_tool_search(self):
        content = _read()
        assert "tool-search" in content
        assert "amplifier-module-tool-search" in content

    def test_frontmatter_closes(self):
        lines = _read_lines()
        markers = [i for i, line in enumerate(lines) if line.strip() == "---"]
        assert len(markers) >= 2, "Frontmatter must have opening and closing ---"


class TestReporterBody:
    """Body content must have required sections."""

    def test_reference_methodology(self):
        content = _read()
        assert "## Reference Methodology" in content
        assert "@evaluator:context/methodology.md" in content

    def test_dashboard_design_system(self):
        content = _read()
        assert "## Dashboard Design System" in content
        assert "@evaluator:design/DESIGN.md" in content

    def test_main_heading(self):
        content = _read()
        assert "# Reporter" in content

    def test_description(self):
        content = _read()
        assert "visualization agent" in content

    def test_your_responsibilities_section(self):
        content = _read()
        assert "## Your Responsibilities" in content

    def test_scorecard_csv(self):
        content = _read()
        assert "Scorecard CSV" in content
        assert "scorecard.csv" in content

    def test_round_summary(self):
        content = _read()
        assert "Round Summary" in content
        assert "report.md" in content

    def test_dashboard_html(self):
        content = _read()
        assert "Dashboard HTML" in content
        assert "Chart.js" in content

    def test_view1_trend(self):
        content = _read()
        assert "Trend" in content

    def test_view2_round_comparison(self):
        content = _read()
        assert "Round Comparison" in content

    def test_view3_round_detail(self):
        content = _read()
        assert "Round Detail" in content

    def test_view4_case_inspector(self):
        content = _read()
        assert "Case Inspector" in content

    def test_design_quality_standards(self):
        content = _read()
        assert "## Design Quality Standards" in content
        assert "DESIGN.md" in content

    def test_data_sources_section(self):
        content = _read()
        assert "## Data Sources" in content

    def test_output_files_section(self):
        content = _read()
        assert "## Output Files" in content
