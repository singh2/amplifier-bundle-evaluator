"""Tests for agents/judge.md — evaluation engine agent."""

import os

FILE_PATH = os.path.join(os.path.dirname(__file__), "..", "agents", "judge.md")


def _read():
    with open(FILE_PATH) as f:
        return f.read()


def _read_lines():
    with open(FILE_PATH) as f:
        return f.readlines()


class TestJudgeExists:
    def test_file_exists(self):
        assert os.path.isfile(FILE_PATH), "agents/judge.md must exist"


class TestJudgeFrontmatter:
    """YAML frontmatter with meta.name, description, model_role, tools."""

    def test_starts_with_frontmatter(self):
        lines = _read_lines()
        assert lines[0].strip() == "---", "First line must be '---'"

    def test_meta_name(self):
        content = _read()
        assert "name: judge" in content

    def test_meta_description(self):
        content = _read()
        assert "description:" in content

    def test_model_role_critique(self):
        content = _read()
        assert "critique" in content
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


class TestJudgeBody:
    """Body content must have required sections."""

    def test_reference_methodology(self):
        content = _read()
        assert "## Reference Methodology" in content
        assert "@evaluator:context/methodology.md" in content

    def test_main_heading(self):
        content = _read()
        assert "# Judge" in content

    def test_description(self):
        content = _read()
        assert "evaluation engine" in content

    def test_non_negotiable_principles(self):
        content = _read()
        assert "## Non-Negotiable Principles" in content

    def test_principle_justification_before_score(self):
        content = _read()
        assert "Justification before score" in content

    def test_principle_adversarial_model(self):
        content = _read()
        assert "different model" in content

    def test_principle_one_dimension_at_a_time(self):
        content = _read()
        assert "One dimension at a time" in content

    def test_principle_evidence_based(self):
        content = _read()
        assert "Evidence-based" in content

    def test_principle_structured_output(self):
        content = _read()
        assert "Structured output" in content

    def test_single_judge_procedure(self):
        content = _read()
        assert "Single Judge" in content

    def test_multi_model_jury_procedure(self):
        content = _read()
        assert "Multi-Model Jury" in content

    def test_adversarial_critics_procedure(self):
        content = _read()
        assert "Adversarial Critics" in content

    def test_output_format_section(self):
        content = _read()
        assert "## Output Format" in content

    def test_output_has_dimension_json_fields(self):
        content = _read()
        assert "dimension_key" in content
        assert "justification" in content
        assert "evidence_positive" in content
        assert "evidence_negative" in content
        assert "confidence" in content

    def test_output_has_aggregate_json_fields(self):
        content = _read()
        assert "scenario_id" in content
        assert "overall_score" in content
        assert "verdict" in content

    def test_bias_awareness_section(self):
        content = _read()
        assert "## Bias Awareness" in content
