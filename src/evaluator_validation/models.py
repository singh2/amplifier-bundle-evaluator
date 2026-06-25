"""Pydantic models for experiment and rubric manifests."""

from __future__ import annotations

from pydantic import BaseModel, Field


# Experiment Manifest Models


class ExperimentBaseline(BaseModel):
    """Baseline model configuration for an experiment."""

    orchestrator_model: str | None = None
    generator_model: str | None = None
    judge_model: str | None = None


class ExperimentVariant(BaseModel):
    """A single variant in an experiment matrix."""

    id: str = Field(..., description="Unique identifier for this variant")
    orchestrator_model: str | None = None
    generator_model: str | None = None
    judge_model: str | None = None


class ExperimentBudget(BaseModel):
    """Budget constraints for an experiment."""

    max_cells: int = 50
    max_judge_calls: int = 200


class Experiment(BaseModel):
    """Experiment manifest model.
    
    Based on docs/EXPERIMENT_FORMAT.md schema.
    """

    id: str = Field(..., description="Unique experiment identifier (kebab-case)")
    hypothesis: str = Field(..., description="One-sentence description of what the experiment tests")
    baseline: ExperimentBaseline | None = None
    variants: list[ExperimentVariant] = Field(..., min_length=1, description="At least one variant required")
    adversarial: bool = False
    repeats: int = 1
    scenarios: list[str] | None = None
    budget: ExperimentBudget = Field(default_factory=ExperimentBudget)


# Rubric Manifest Models


class RubricInvariant(BaseModel):
    """A hard invariant check in a rubric."""

    key: str
    judge: str
    check: str
    pass_criteria: str
    fail_criteria: str
    skip_when: str | None = None


class DimensionDisqualifier(BaseModel):
    """A disqualifier rule for a rubric dimension."""

    id: str
    rule: str


class RubricDimension(BaseModel):
    """A quality dimension in a rubric."""

    name: str
    key: str
    weight: int
    judge: str | None = None
    levels: dict[int, str]
    disqualifiers: list[DimensionDisqualifier] = Field(default_factory=list)


class RubricVerdict(BaseModel):
    """Verdict thresholds for a rubric."""

    pass_: int = Field(..., alias="pass")
    marginal: int
    fail_if_any_below: int


class Rubric(BaseModel):
    """Rubric manifest model.
    
    Based on docs/RUBRIC_FORMAT.md schema.
    """

    name: str
    version: str | None = None
    invariants: list[RubricInvariant] = Field(default_factory=list)
    dimensions: list[RubricDimension]
    verdict: RubricVerdict

    class Config:
        """Pydantic configuration."""

        populate_by_name = True  # Allow using both "pass" and "pass_"
