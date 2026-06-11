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

Wiring verification uses Inspect's mock model only; Ring 1 does not authorize
real model-provider evaluations:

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
