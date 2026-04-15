"""Tests for agents/repo-scanner.md — project discovery agent."""

import os

FILE_PATH = os.path.join(os.path.dirname(__file__), "..", "agents", "repo-scanner.md")


def _read():
    with open(FILE_PATH) as f:
        return f.read()


def _read_lines():
    with open(FILE_PATH) as f:
        return f.readlines()


class TestRepoScannerExists:
    def test_file_exists(self):
        assert os.path.isfile(FILE_PATH), "agents/repo-scanner.md must exist"

    def test_agents_directory_exists(self):
        dir_path = os.path.dirname(FILE_PATH)
        assert os.path.isdir(dir_path), "agents/ directory must exist"


class TestRepoScannerFrontmatter:
    """YAML frontmatter with meta.name, meta.description, meta.model_role, tools."""

    def test_starts_with_frontmatter(self):
        lines = _read_lines()
        assert lines[0].strip() == "---", "First line must be '---'"

    def test_meta_name(self):
        content = _read()
        assert "name: repo-scanner" in content

    def test_meta_description(self):
        content = _read()
        assert "description:" in content

    def test_model_role_reasoning(self):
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


class TestRepoScannerBody:
    """Body content must have required sections and references."""

    def test_reference_methodology(self):
        content = _read()
        assert "## Reference Methodology" in content
        assert "@evaluator:context/methodology.md" in content

    def test_main_heading(self):
        content = _read()
        assert "# Repo Scanner" in content

    def test_description(self):
        content = _read()
        assert "discovery agent" in content

    def test_your_process_section(self):
        content = _read()
        assert "## Your Process" in content

    def test_phase1_read_project(self):
        content = _read()
        assert "Phase 1" in content
        assert "Read the Project" in content

    def test_phase2_characterize(self):
        content = _read()
        assert "Phase 2" in content
        assert "Characterize" in content

    def test_phase3_gene_transfer(self):
        content = _read()
        assert "Phase 3" in content
        assert "Gene Transfer" in content

    def test_output_format_section(self):
        content = _read()
        assert "## Output Format" in content

    def test_important_principles_section(self):
        content = _read()
        assert "## Important Principles" in content
