"""Tests for skills/writing-rubrics/SKILL.md — the tactical rubric writing skill."""

import os

FILE_PATH = os.path.join(
    os.path.dirname(__file__), "..", "skills", "writing-rubrics", "SKILL.md"
)


def _read():
    with open(FILE_PATH) as f:
        return f.read()


def _read_lines():
    with open(FILE_PATH) as f:
        return f.readlines()


class TestSkillExists:
    def test_file_exists(self):
        assert os.path.isfile(FILE_PATH), "skills/writing-rubrics/SKILL.md must exist"

    def test_directory_exists(self):
        dir_path = os.path.dirname(FILE_PATH)
        assert os.path.isdir(dir_path), "skills/writing-rubrics/ directory must exist"


class TestSkillFrontmatter:
    """YAML frontmatter must have name and description."""

    def test_starts_with_frontmatter(self):
        lines = _read_lines()
        assert lines[0].strip() == "---", "First line must be '---'"

    def test_name_is_writing_rubrics(self):
        content = _read()
        assert "name: writing-rubrics" in content

    def test_has_description(self):
        content = _read()
        assert "description:" in content

    def test_frontmatter_closes(self):
        lines = _read_lines()
        frontmatter_markers = [
            i for i, line in enumerate(lines) if line.strip() == "---"
        ]
        assert len(frontmatter_markers) >= 2, (
            "Frontmatter must have opening and closing ---"
        )


class TestSkillContent:
    """Key sections and examples present."""

    def test_title(self):
        content = _read()
        assert "# Writing Evaluation Rubrics" in content

    def test_step1_identify(self):
        content = _read()
        assert "## Step 1: Identify What Matters" in content

    def test_step2_score_levels(self):
        content = _read()
        assert "## Step 2: Write Score-Level Definitions" in content

    def test_step3_weights(self):
        content = _read()
        assert "## Step 3: Assign Weights" in content

    def test_step4_validate(self):
        content = _read()
        assert "## Step 4: Validate the Rubric" in content

    def test_real_examples_section(self):
        content = _read()
        assert "## Real Examples" in content

    def test_example_presentation_builder(self):
        content = _read()
        assert "Presentation Builder" in content

    def test_example_infographic_builder(self):
        content = _read()
        assert "Infographic Builder" in content

    def test_example_coding_agent(self):
        content = _read()
        assert "Coding Agent" in content

    def test_rubric_yaml_format_section(self):
        content = _read()
        assert "## Rubric YAML Format" in content

    def test_preflight_checklist(self):
        content = _read()
        assert "Pre-Flight Checklist" in content
