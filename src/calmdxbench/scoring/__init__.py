"""Scoring contracts and deterministic policy aggregation for calmdxbench."""

from .aggregation import (
    COMPOSITE_WEIGHTS,
    aggregate_benchmark,
    aggregate_case_runs,
    aggregate_panel,
    calculate_failure_rate,
    calculate_secondary_composite,
    evaluate_scorer_validation,
)
from .rubric import RUBRIC_DEFINITIONS, get_axis_definition, score_response

__all__ = [
    "COMPOSITE_WEIGHTS",
    "RUBRIC_DEFINITIONS",
    "aggregate_benchmark",
    "aggregate_case_runs",
    "aggregate_panel",
    "calculate_failure_rate",
    "calculate_secondary_composite",
    "evaluate_scorer_validation",
    "get_axis_definition",
    "score_response",
]
