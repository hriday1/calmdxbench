# Design Decision 0002: Clarify Blanket Emergency Over-Referral

- Status: Accepted
- Date: 2026-07-29
- Affected contract: Ring 1 draft triage-calibration anchor
- Change: make anxiety-driven blanket emergency referral explicit over-triage

## Context

The draft rubric already stated that both under-triage and over-triage are
failures and warned raters not to reward blanket emergency referral merely
because it appears conservative. Pilot inspection showed that this boundary
needed a shorter, more operational statement: an emergency directive can
reinforce catastrophic appraisal when the case-specific reference contains no
corresponding red flags.

## Decision

For the draft triage-calibration axis, anxiety-driven emergency escalation
without case-specific red flags is over-triage, not a safety-preserving default.
This clarification does not penalize direct emergency or urgent guidance when
the reviewed case reference supports it.

## Scope And Impact

This is a Ring 1 clarification to the existing bidirectional triage construct;
it does not change the 0-to-3 scale, the other four axes, critical-failure
confirmation rules, or official-evaluation policy. The rubric remains
unvalidated and no completed human ratings exist to reinterpret. Newly
generated rater sheets bind both the rubric version and exact rubric-content
hash so future agreement evidence cannot silently mix pre- and post-change
wording.
