"""Tests for docs/OUTPUT_SCHEMAS.md — output schemas for all agent contracts."""

import os

FILE_PATH = os.path.join(os.path.dirname(__file__), "..", "docs", "OUTPUT_SCHEMAS.md")


def _read():
    with open(FILE_PATH) as f:
        return f.read()


def _read_lines():
    with open(FILE_PATH) as f:
        return f.readlines()


class TestOutputSchemasExists:
    def test_file_exists(self):
        assert os.path.isfile(FILE_PATH), "docs/OUTPUT_SCHEMAS.md must exist"


class TestOutputSchemasSections:
    """Must have all major schema sections."""

    def test_title(self):
        content = _read()
        assert "# Output Schemas" in content

    def test_scenario_format_section(self):
        content = _read()
        assert "## Scenario File Format" in content

    def test_config_format_section(self):
        content = _read()
        assert "## Config File Format" in content

    def test_round_results_format_section(self):
        # Renamed in v1.1 doc refactor: was "Round Results Format", now "Round Results YAML"
        content = _read()
        assert "## Round Results YAML" in content

    def test_scorecard_csv_format_section(self):
        content = _read()
        assert "## Scorecard CSV Format" in content

    def test_judge_output_contract_section(self):
        content = _read()
        assert "## Judge Output Contract" in content

    def test_facade_recipe_output_section(self):
        # Renamed in v1.1 doc refactor: was "Facade Recipe Output Contract", now "Facade Output JSON"
        content = _read()
        assert "## Facade Output JSON" in content


class TestOutputSchemasContent:
    """Key schema elements present."""

    def test_scenario_has_id(self):
        content = _read()
        assert "scenario:" in content
        assert 'id: "scenario-01"' in content

    def test_config_has_judge_strategy(self):
        content = _read()
        assert 'strategy: "single"' in content

    def test_config_has_jury_models(self):
        content = _read()
        assert "jury:" in content

    def test_round_results_has_verdict(self):
        # v1.1 doc moved verdicts into JSON shape ("verdict": "PASS") and YAML
        # placeholder syntax (verdict: <pass | marginal | fail | ERROR>).
        # Either form is acceptable evidence the verdict field is documented.
        content = _read()
        assert ('"verdict": "PASS"' in content) or ("verdict:" in content)

    def test_scorecard_csv_has_dim_prefix(self):
        content = _read()
        assert "dim_" in content

    def test_judge_output_has_confidence(self):
        content = _read()
        assert '"confidence"' in content

    def test_facade_has_artifacts(self):
        content = _read()
        assert '"artifacts"' in content

    def test_line_count_reasonable(self):
        lines = _read_lines()
        assert len(lines) >= 170, f"Expected >= 170 lines, got {len(lines)}"
        assert len(lines) <= 280, f"Expected <= 280 lines, got {len(lines)}"
