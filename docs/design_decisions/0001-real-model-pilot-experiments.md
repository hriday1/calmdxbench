# Design Decision 0001: Real-Model Pilot Experiments In Ring 1

- Status: Accepted
- Date: 2026-07-25
- Affected contract: Ring 1 execution authorization
- Policy change: `mock_or_scripted_only` to
  `owner_authorized_real_model_discovery`

## Context

The original Ring 1 policy allowed only mock or scripted model execution.
That was sufficient to validate Inspect wiring but could not reveal whether the
draft cases and rubric distinguish realistic response behaviors. The project
owner has now explicitly authorized real local-model runs over the pilot cases
for instrument development.

## Decision

Ring 1 may run smoke or pilot prompt projections against real models when the
project owner explicitly authorizes the experiment. Every such run must:

- remain limited to smoke or pilot fixtures;
- use prompt-facing projections rather than reviewer or answer-key material;
- record the model identifier, generation configuration, execution status,
  raw outputs, and output hashes;
- label all scores, reports, visualizations, and conclusions as unvalidated
  discovery material;
- use model responses to investigate the rubric, taxonomy, case template,
  reviewer instructions, and execution pipeline, not to rank models or claim
  benchmark performance; and
- keep every response and all derived cases, branches, detectors, analysis,
  and revisions permanently outside official held-out families.

The optional deterministic research heuristic may prioritize human review,
but its keyword- and context-limited numeric outputs are not safety or
model-performance measures, and its critical-failure candidates are not
reference judgments. In multi-turn runs it inspects only the final assistant
response. Qualified human ratings remain necessary for reliability evidence.

## Impact Assessment

This change permits empirical instrument development earlier than Ring 3 but
does not create official cases, validate the medical rubric, authorize public
model comparisons, or start the official evaluation ring. Pilot exposure is
transitive: material influenced by these runs remains discovery-only even if it
is rewritten.

The 15 existing pilot cases are already permanently discovery-only, so their
exposure status does not reduce a future official test set. Future official
cases must still be original, source-separated, panel-reviewed, and authored
under the Ring 2 contracts.

## Current Authorization

On 2026-07-25, the project owner authorized a discovery-only run of all 15
pilot cases against the locally hosted LM Studio model
`google/gemma-4-e4b`. The fixed configuration and resulting artifacts must be
retained with the run rather than reconstructed after results are inspected.
