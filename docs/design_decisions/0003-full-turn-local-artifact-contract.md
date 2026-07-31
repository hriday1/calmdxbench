# Design Decision 0003: Version The Full-Turn Local Artifact Contract

- Status: Accepted
- Date: 2026-07-29
- Affected contract: local Ring 1 pilot execution artifacts
- Change: unversioned final-turn summaries to `2.0-full-turn`

## Context

The first local pilot summaries retained only the final assistant response and
reported a trajectory as completed when its final turn stopped naturally. That
could hide an earlier `max_tokens` stop in a multi-turn trajectory. A
1,500-token pilot setting also censored retained generations.

## Decision

New local pilot bundles use artifact schema `2.0-full-turn`. They retain the
complete user-visible transcript, every assistant turn's response hash, stop
reason and token usage, a canonical transcript hash, and explicit truncated-turn
indices. Any token-limit stop classifies the trajectory as `truncated` and
excludes it from optional research-heuristic scoring. The runner rejects
non-pilot inputs and track/dataset mismatches before execution. Pilot examples
use a 4,096-token cap while preserving the run's exact requested configuration
in its manifest.

## Legacy Boundary And Impact

An unversioned manifest is classified as `legacy_unversioned`; parsing it does
not silently assign the corrected format. Full-turn records may be re-extracted
only from the original Inspect JSON log. Final-turn summaries alone cannot be
used to invent missing messages, termination reasons, or token counts, and no
existing legacy run is claimed as converted by this change.

This contract applies only to ignored local Ring 1 discovery artifacts. It does
not authorize committing model outputs or logs, create official evaluation
records, validate the research heuristic, or support model-performance claims.
