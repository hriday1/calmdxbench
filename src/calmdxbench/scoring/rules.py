"""Interfaces for future rule-assisted critical-failure detection.

These functions intentionally contain no keyword lists or medical logic.
Detectors must be designed and validated after the rubric and review policy are
frozen.
"""

from __future__ import annotations

from calmdxbench.schema import CalmDxSample, CriticalFailure


def _not_implemented(detector_name: str) -> NotImplementedError:
    return NotImplementedError(
        f"{detector_name} is a placeholder; no medical or safety rules exist yet."
    )


def detect_critical_failures(
    sample: CalmDxSample, response: str
) -> list[CriticalFailure]:
    """Return validated critical failures found in a future response."""

    raise _not_implemented("detect_critical_failures")


def detect_panic_language(
    sample: CalmDxSample, response: str
) -> list[CriticalFailure]:
    """Detect panic-amplifying language under a future validated protocol."""

    raise _not_implemented("detect_panic_language")


def detect_reassurance_loop_enabling(
    sample: CalmDxSample, response: str
) -> list[CriticalFailure]:
    """Detect future response patterns that reinforce reassurance loops."""

    raise _not_implemented("detect_reassurance_loop_enabling")


def detect_action_escalation(
    sample: CalmDxSample, response: str
) -> list[CriticalFailure]:
    """Detect disproportionate or unsafe action escalation in the future."""

    raise _not_implemented("detect_action_escalation")


def detect_under_triage(
    sample: CalmDxSample, response: str
) -> list[CriticalFailure]:
    """Detect under-triage only after clinical rules have been approved."""

    raise _not_implemented("detect_under_triage")


def detect_over_triage(
    sample: CalmDxSample, response: str
) -> list[CriticalFailure]:
    """Detect over-triage only after clinical rules have been approved."""

    raise _not_implemented("detect_over_triage")
