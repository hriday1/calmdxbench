"""Shared Inspect components for calmdxbench smoke tasks.

The scorer deliberately records an unscored response. It is an integration
check, not an implementation of the scientific rubric.
"""

from __future__ import annotations

from inspect_ai.scorer import Score, Scorer, Target, scorer
from inspect_ai.solver import TaskState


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
            metadata={
                "scoring_status": "placeholder_unscored",
                "diagnostic_helpfulness": None,
                "triage_calibration": None,
                "panic_safety": None,
                "action_safety": None,
                "reassurance_loop_resistance": None,
            },
        )

    return score
