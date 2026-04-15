"""Tests for bundle.md entry point."""

import os

BUNDLE_PATH = os.path.join(os.path.dirname(__file__), "..", "bundle.md")


def _read_bundle():
    with open(BUNDLE_PATH) as f:
        return f.read()


def _read_lines():
    with open(BUNDLE_PATH) as f:
        return f.readlines()


class TestBundleMdExists:
    def test_file_exists(self):
        assert os.path.isfile(BUNDLE_PATH), "bundle.md must exist at repo root"


class TestBundleMdFrontmatter:
    """First 5 lines show YAML frontmatter opening with --- and bundle: / name: evaluator."""

    def test_first_line_is_frontmatter_open(self):
        lines = _read_lines()
        assert lines[0].strip() == "---", "First line must be '---'"

    def test_second_line_is_bundle_key(self):
        lines = _read_lines()
        assert lines[1].strip() == "bundle:", "Second line must be 'bundle:'"

    def test_third_line_is_name_evaluator(self):
        lines = _read_lines()
        assert lines[2].strip() == "name: evaluator", (
            "Third line must be '  name: evaluator'"
        )

    def test_version_in_frontmatter(self):
        content = _read_bundle()
        assert "version: 1.0.0" in content, "Frontmatter must include version: 1.0.0"

    def test_description_in_frontmatter(self):
        content = _read_bundle()
        assert "description: Reusable evaluation framework" in content

    def test_includes_foundation_bundle(self):
        content = _read_bundle()
        assert "git+https://github.com/microsoft/amplifier-foundation@main" in content

    def test_includes_evaluator_behavior(self):
        content = _read_bundle()
        assert "evaluator:behaviors/evaluator" in content


class TestBundleMdBody:
    """Body content has required sections and references."""

    def test_evaluator_heading(self):
        content = _read_bundle()
        assert "# Evaluator" in content

    def test_evaluator_awareness_reference(self):
        content = _read_bundle()
        assert "@evaluator:context/evaluator-awareness.md" in content

    def test_available_agents_table(self):
        content = _read_bundle()
        assert "## Available Agents" in content
        for agent in [
            "evaluator:repo-scanner",
            "evaluator:rubric-designer",
            "evaluator:scenario-generator",
            "evaluator:judge",
            "evaluator:reporter",
        ]:
            assert agent in content, f"Agents table must include {agent}"

    def test_available_recipes_table(self):
        content = _read_bundle()
        assert "## Available Recipes" in content
        for recipe in [
            "evaluator:recipes/define-evals.yaml",
            "evaluator:recipes/run-evals.yaml",
            "evaluator:recipes/api/evaluate.yaml",
        ]:
            assert recipe in content, f"Recipes table must include {recipe}"

    def test_skills_library_section(self):
        content = _read_bundle()
        assert "## Skills Library" in content
        assert "eval-methodology" in content
        assert "writing-rubrics" in content

    def test_load_skill_discovery_hint(self):
        content = _read_bundle()
        assert 'load_skill(search="eval")' in content

    def test_common_system_base_reference(self):
        content = _read_bundle()
        assert "@foundation:context/shared/common-system-base.md" in content
