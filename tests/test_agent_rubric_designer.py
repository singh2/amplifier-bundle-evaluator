"""Tests for agents/rubric-designer.md — evaluation rubric design agent."""

import os

FILE_PATH = os.path.join(
    os.path.dirname(__file__), "..", "agents", "rubric-designer.md"
)


def _read():
    with open(FILE_PATH) as f:
        return f.read()


def _read_lines():
    with open(FILE_PATH) as f:
        return f.readlines()


class TestRubricDesignerExists:
    def test_file_exists(self):
        assert os.path.isfile(FILE_PATH), "agents/rubric-designer.md must exist"


class TestRubricDesignerFrontmatter:
    """YAML frontmatter with meta.name, description, model_role, tools."""

    def test_starts_with_frontmatter(self):
        lines = _read_lines()
        assert lines[0].strip() == "---", "First line must be '---'"

    def test_meta_name(self):
        content = _read()
        assert "name: rubric-designer" in content

    def test_meta_description(self):
        content = _read()
        assert "description:" in content

    def test_model_role(self):
        content = _read()
        assert "reasoning" in content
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


class TestRubricDesignerBody:
    """Body content must have required sections."""

    def test_reference_methodology(self):
        content = _read()
        assert "## Reference Methodology" in content
        assert "@evaluator:context/methodology.md" in content

    def test_main_heading(self):
        content = _read()
        assert "# Rubric Designer" in content

    def test_description(self):
        content = _read()
        assert "reasoning agent" in content

    def test_your_process_section(self):
        content = _read()
        assert "## Your Process" in content

    def test_step1_understand_context(self):
        content = _read()
        assert "Understand the Context" in content

    def test_step2_select_dimensions(self):
        content = _read()
        assert "Select Dimensions" in content

    def test_step3_score_level_definitions(self):
        content = _read()
        assert "Score-Level Definitions" in content

    def test_step4_assign_weights(self):
        content = _read()
        assert "Assign Weights" in content

    def test_step5_verdict_thresholds(self):
        content = _read()
        assert "Verdict Thresholds" in content

    def test_step6_judge_strategy(self):
        content = _read()
        assert "Judge Strategy" in content

    def test_output_format_section(self):
        content = _read()
        assert "## Output Format" in content
        assert "RUBRIC_FORMAT.md" in content

    def test_important_principles_section(self):
        content = _read()
        assert "## Important Principles" in content
