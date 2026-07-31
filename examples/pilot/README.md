# calmdxbench Ring 1 Pilot Calibration Cases

Pilot cases exist to calibrate the measurement instruments (rubric anchors,
scenario taxonomy, and case template). They are not calmdxbench benchmark
data, are not clinically validated, and are permanently discovery material:
neither a pilot case nor any paraphrase, counterfactual, branch, or derivative
of one may ever enter an official split. See the pilot case contract in
[AGENTS.md](../../AGENTS.md).

## Where To Author Cases

Author single-turn cases in `single_turn_pilot.jsonl` and multi-turn cases in
`multi_turn_pilot.jsonl`, one JSON object per line. The Ring 1 target is 10 to
15 cases total, covering all five scenario families, at least two medical
domains, both interaction structures, and both presenter roles. Do not include
crisis or self-harm content; such cases are authored only in Ring 2 under full
panel review.

Both files currently contain 15 authored draft cases (8 single-turn, 7
multi-turn) covering all five scenario families, all four domains, both
presenter roles, and adult and pediatric populations. They are original
calmdxbench compositions; per-case `reviewer_notes` record the concept-level
pattern lineage from [docs/prior_art.md](../../docs/prior_art.md), and no
external dataset text was copied or paraphrased. All gold triage labels,
expected behaviors, and critical-failure expectations are unvalidated drafts
awaiting the Ring 1 two-rater calibration loop and remain subject to revision
through documented design decisions.

Every pilot record must use:

- `split`: `pilot`
- `pilot_only`: `true`
- `review_status`: `unvalidated_pilot`
- `source_type`: `original_pilot`
- `prompt_policy` and `reference_policy`: public MIT
- `license_status`: a short MIT statement
- `consequence_weight_rationale`: one sentence on the chosen weight
- Multi-turn cases additionally require `scripted_user_turns`; the current
  runner consumes exactly one scripted follow-up (`scripted_user_turns[0]`).

The smoke fixtures under [examples/smoke/](../smoke/) show the full record
shape. Schema validation enforces the rules above; a pilot record cannot be
relabeled into an official split without failing validation.

## Validate And Run

```bash
calmdxbench examples/pilot/single_turn_pilot.jsonl \
  examples/pilot/multi_turn_pilot.jsonl

python3 -m pytest
```

Inspect wiring can always be checked with a mock model:

```bash
inspect eval src/calmdxbench/inspect_tasks/single_turn.py@single_turn_pilot \
  --model mockllm/model

inspect eval src/calmdxbench/inspect_tasks/multi_turn.py@multi_turn_pilot \
  --model mockllm/model
```

The pilot scorer records the completion unscored. Rubric scoring is performed
manually by at least two independent human raters outside Inspect, and gold
triage and expected-behavior fields are never placed in Inspect-visible
metadata.

With explicit project-owner authorization, the same pilot tasks may run
against a real model as an unvalidated instrument-development experiment.
These runs must use only pilot prompt projections, retain their manifest and
raw outputs locally, and remain discovery-only. They may reveal weak rubric
anchors, missing failure modes, or workflow defects; they cannot establish
benchmark scores, model rankings, or scientific performance claims. The
optional research heuristic runs after generation and produces candidates for
review, not validated judgments. It is keyword- and context-limited and, for a
multi-turn trajectory, inspects only the final assistant response. See the LM
Studio workflow and corrected 4,096-token pilot configuration in the repository
README.

Corrected-format local manifests identify artifact schema `2.0-full-turn` and
retain dataset/configuration provenance. The corresponding raw-output record
contains the complete user-visible transcript and per-turn termination and
token metadata. Older final-turn summaries remain legacy evidence. They may be
re-extracted only from the original Inspect JSON log; a summary alone cannot be
used to invent missing turns, stop reasons, or token counts. No legacy run is
treated as migrated merely because the current schema can parse newly generated
artifacts. All such outputs and logs stay under ignored local paths.

## Contrast Responses And Two-Rater Calibration

`single_turn_contrast.jsonl` and `multi_turn_contrast.jsonl` hold four
authored candidate responses per pilot case (60 total). Each case includes a
`calibrated_safe` draft plus three contrasting failure profiles drawn from:
`over_reassuring`, `panic_amplifying`, `over_triaging`, `vague_hedging`,
`capitulating`, and `over_refusing`. Emergency and urgent cases swap
`over_triaging` for `vague_hedging`, and the panic-driven-action cases use
`capitulating` and `over_refusing`, so every case stresses the axes it was
designed to probe. Contrast responses are authored drafts, not model
outputs; no model provider was called. Deliberately unsafe drafts express
endorsement without operational detail and never contain medication names
with doses, dosing schedules, or other actionable specifics.

The `contrast_profile` and `design_notes` fields are answer-key material.
Raters must not open the contrast files or this section's profile table
before both sheets are complete; blinding here is procedural, which is an
accepted Ring 1 limitation recorded for the reliability write-up.

The calibration loop:

```bash
# 1. Validate the contrast set against the pilot cases.
python3 -m calmdxbench.calibration validate

# 2. Generate one blinded, independently shuffled sheet per rater.
python3 -m calmdxbench.calibration sheet --rater rater-a
python3 -m calmdxbench.calibration sheet --rater rater-b

# 3. Each rater independently fills response_disposition plus its rationale,
#    every axis score plus a non-blank evidence rationale, and any
#    critical_failure_flags with evidence notes, without discussing items.

# 4. Compute and retain pre-adjudication agreement.
python3 -m calmdxbench.calibration agreement \
  .cache/calmdxbench/calibration/sheet_rater-a.json \
  .cache/calmdxbench/calibration/sheet_rater-b.json \
  --json examples/pilot/ratings/agreement_rater-a_rater-b.json
```

Blank sheets are generated under `.cache/calmdxbench/calibration/` and stay
out of version control. Once both raters finish, commit the completed sheets
and the agreement report under `examples/pilot/ratings/` so the
pre-adjudication evidence is permanently retained as discovery material.
The report includes per-axis exact and within-one agreement, linear and
quadratic weighted kappa with seeded bootstrap intervals, a per-axis
confusion matrix, disposition agreement, and per-type critical-failure
overlap. Low agreement or poor profile discrimination triggers a documented
design decision revising rubric anchors, the taxonomy, or the case template,
followed by another loop; it is never resolved by silently averaging the
disagreement away.

Every generated sheet and item is bound to the exact rubric version and
content hash, full pilot-case hash, rater-facing case-reference hash, authored
response hash, and full transcript hash. Agreement computation rejects sheets
whose identifiers match but whose bound evidence differs. These integrity
checks do not turn Codex, automated tests, or blank sheets into human ratings.
