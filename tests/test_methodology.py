"""Tests for context/methodology.md — the heavy eval methodology document."""

import os

FILE_PATH = os.path.join(os.path.dirname(__file__), "..", "context", "methodology.md")


def _read():
    with open(FILE_PATH) as f:
        return f.read()


def _read_lines():
    with open(FILE_PATH) as f:
        return f.readlines()


class TestMethodologyExists:
    def test_file_exists(self):
        assert os.path.isfile(FILE_PATH), "context/methodology.md must exist"


class TestMethodologySections:
    """Must have 12 top-level sections."""

    def test_has_12_top_level_sections(self):
        content = _read()
        h2_sections = [
            line for line in content.splitlines() if line.startswith("## ")
        ]
        assert len(h2_sections) == 12, (
            f"Expected 12 ## sections, got {len(h2_sections)}: {h2_sections}"
        )

    def test_section_titles(self):
        content = _read()
        expected_sections = [
            "## 1. Eval Philosophy",
            "## 2. Rubric Design Principles",
            "## 3. Judge Best Practices",
            "## 4. Bias Mitigation",
            "## 5. Scenario Design",
            "## 6. Calibration",
            "## 7. Agent-Specific Evaluation",
            "## 8. Cost Hierarchy",
            "## 9. The Swiss Cheese Model",
            "## 10. Scoring Approach Decision Tree",
            "## 11. Transition Failure Matrices (Agent-Specific)",
            "## 12. Practical Operational Guidance",
        ]
        for section in expected_sections:
            assert section in content, f"Missing section: {section}"


class TestMethodologyContent:
    """Key content is present."""

    def test_title(self):
        content = _read()
        assert "# Evaluation Methodology" in content

    def test_sources_attribution(self):
        content = _read()
        for source in ["Eugene Yan", "Hamel Husain", "Anthropic", "Braintrust"]:
            assert source in content, f"Missing source attribution: {source}"

    def test_fundamental_law(self):
        content = _read()
        assert "human quality assessment and eval scores disagree" in content

    def test_justification_before_score(self):
        content = _read()
        assert "Justification-Before-Score" in content

    def test_swiss_cheese_model(self):
        content = _read()
        assert "Swiss Cheese" in content

    def test_scoring_decision_tree(self):
        content = _read()
        assert "objectively verifiable" in content

    def test_line_count_reasonable(self):
        lines = _read_lines()
        assert len(lines) >= 250, f"Expected >= 250 lines, got {len(lines)}"
        assert len(lines) <= 450, f"Expected <= 450 lines, got {len(lines)}"
