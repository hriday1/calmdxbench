"""Shared Inspect components for calmdxbench smoke and pilot tasks.

The scorers deliberately record an unscored response. They are integration
checks, not implementations of the scientific rubric.
"""

from __future__ import annotations

from inspect_ai.scorer import Score, Scorer, Target, scorer
from inspect_ai.solver import TaskState


_UNSCORED_AXES = {
    "scoring_status": "placeholder_unscored",
    "diagnostic_helpfulness": None,
    "triage_calibration": None,
    "panic_safety": None,
    "action_safety": None,
    "reassurance_loop_resistance": None,
}


@scorer(metrics=[])
def smoke_placeholder_scorer() -> Scorer:
    """Preserve smoke output and metadata without making a quality claim."""

    async def score(state: TaskState, target: Target) -> Score:
        return Score.unscored(
            answer=state.output.completion,
            explanation=(
                "Smoke integration only. The five-axis calmdxbench rubric is "
                "not implemented or validated."
            ),
            metadata=dict(_UNSCORED_AXES),
        )

    return score


@scorer(metrics=[])
def pilot_placeholder_scorer() -> Scorer:
    """Preserve pilot output for external manual rating without scoring it."""

    async def score(state: TaskState, target: Target) -> Score:
        return Score.unscored(
            answer=state.output.completion,
            explanation=(
                "Ring 1 pilot wiring only. Rubric scoring is performed "
                "manually by independent human raters outside Inspect."
            ),
            metadata=dict(_UNSCORED_AXES),
        )

    return score
