"""Pydantic models for Resolve manifest files (experiments and rubrics)."""

from typing import Any, Optional

from pydantic import BaseModel, Field


# ===== Rubric Manifest Models =====


class Invariant(BaseModel):
    """A Tier 1 hard invariant check (binary, deterministic, with veto)."""

    key: str
    judge: str
    check: str
    pass_criteria: str
    fail_criteria: str
    skip_when: Optional[str] = None


class Disqualifier(BaseModel):
    """A disqualifier rule that caps achievable scores for a dimension."""

    id: str
    rule: str


class Dimension(BaseModel):
    """A Tier 2 scaled quality dimension (1-5), judged by LLM."""

    name: str
    key: str
    weight: int
    judge: str
    levels: dict[int, str]
    disqualifiers: Optional[list[Disqualifier]] = None


class Verdict(BaseModel):
    """Verdict thresholds and veto rule."""

    # Use 'pass_' to avoid shadowing Python keyword, alias allows 'pass' in YAML
    pass_: float = Field(alias="pass")
    marginal: float
    fail_if_any_below: float
    veto_rule: str


class RubricManifest(BaseModel):
    """Schema for rubric.yaml files."""

    name: str
    version: str
    invariants: list[Invariant]
    dimensions: list[Dimension]
    verdict: Verdict

    class Config:
        """Pydantic config to allow field alias population."""

        populate_by_name = True


# ===== Experiment Manifest Models =====


class Baseline(BaseModel):
    """Baseline configuration for an experiment."""

    generator_model: str


class Budget(BaseModel):
    """Resource budget constraints for an experiment."""

    max_cells: int
    max_judge_calls: int


class ExperimentManifest(BaseModel):
    """Schema for experiment/*.yaml files."""

    id: str
    hypothesis: str
    baseline: Baseline
    variants: list[dict[str, Any]]
    adversarial: bool
    repeats: int
    budget: Budget
