"""Tests for skills/eval-methodology/SKILL.md — the loadable eval methodology skill."""

import os

FILE_PATH = os.path.join(
    os.path.dirname(__file__), "..", "skills", "eval-methodology", "SKILL.md"
)


def _read():
    with open(FILE_PATH) as f:
        return f.read()


def _read_lines():
    with open(FILE_PATH) as f:
        return f.readlines()


class TestSkillExists:
    def test_file_exists(self):
        assert os.path.isfile(FILE_PATH), "skills/eval-methodology/SKILL.md must exist"

    def test_directory_exists(self):
        dir_path = os.path.dirname(FILE_PATH)
        assert os.path.isdir(dir_path), "skills/eval-methodology/ directory must exist"


class TestSkillFrontmatter:
    """YAML frontmatter must have name and description."""

    def test_starts_with_frontmatter(self):
        lines = _read_lines()
        assert lines[0].strip() == "---", "First line must be '---'"

    def test_name_is_eval_methodology(self):
        content = _read()
        assert "name: eval-methodology" in content

    def test_has_description(self):
        content = _read()
        assert "description:" in content

    def test_frontmatter_closes(self):
        lines = _read_lines()
        # Second --- must appear (closing frontmatter)
        frontmatter_markers = [
            i for i, line in enumerate(lines) if line.strip() == "---"
        ]
        assert len(frontmatter_markers) >= 2, (
            "Frontmatter must have opening and closing ---"
        )


class TestSkillContent:
    """Key sections and content present."""

    def test_title(self):
        content = _read()
        assert "# Evaluation Methodology" in content

    def test_core_philosophy_section(self):
        content = _read()
        assert "## Core Philosophy" in content

    def test_rubric_design_section(self):
        content = _read()
        assert "## Rubric Design" in content

    def test_judge_strategies_section(self):
        content = _read()
        assert "## Judge Strategies" in content

    def test_bias_mitigation_section(self):
        content = _read()
        assert "## Bias Mitigation" in content

    def test_scenario_design_section(self):
        content = _read()
        assert "## Scenario Design" in content

    def test_calibration_section(self):
        content = _read()
        assert "## Calibration" in content

    def test_agent_specific_section(self):
        content = _read()
        assert "## Agent-Specific Evaluation" in content

    def test_cost_hierarchy_section(self):
        content = _read()
        assert "## Cost Hierarchy" in content

    def test_key_sources_section(self):
        content = _read()
        assert "## Key Sources" in content
