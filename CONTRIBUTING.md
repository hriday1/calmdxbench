# Contributing To calmdxbench

calmdxbench is open source and welcomes contributions from researchers, AI
evals architects, engineers, doctors, clinicians, psychologists and other
mental-health professionals, safety researchers, and dataset reviewers.

Propose work through an issue or pull request. During the current ring
(Ring 1: measurement kernel), contributions should improve architecture,
documentation, schemas, validation, smoke-only integration, or the Ring 1
pilot-calibration loop without creating an official benchmark dataset or model
evaluation campaign.

The initial scope is English-only and covers adult and pediatric patients,
including caregiver-presented concerns. Ring 1 contributions may refine the
rubric, scenario taxonomy, case template, authoring policy, domain matrix,
jurisdiction assumptions, or reviewer manual, and may author pilot calibration
cases under the pilot case contract in [AGENTS.md](AGENTS.md), but must not
add official benchmark cases.

## Contribution Labels

Any proposed example or external resource must identify itself as one of:

- `original`
- `original externally inspired`
- `external comparison only`
- `intake blocked: license unresolved`

Include the source, license, attribution, modification history, and intended
use where applicable. If license compatibility is unclear, use
`license pending` and do not add the content.

## Review Guardrails

- Medical or clinical claims in dataset items require qualified review.
- Panic, anxiety, reassurance-loop, and dependence scenarios require
  mental-health or safety review.
- Do not include private or identifiable patient data.
- Do not add copied, adapted, paraphrased, or transformed external benchmark
  samples to official calmdxbench splits.
- License review may authorize bounded local research or a separately reported
  comparison suite, but it never authorizes core inclusion by itself.
- Externally inspired cases must be independently authored through the
  documented clean-room workflow and receive human provenance clearance.
- AI agents may draft or audit candidates but cannot supply clinical,
  mental-health, provenance, or split-promotion approval.
- Do not commit model credentials, private test cases, or model outputs.
- Do not describe smoke fixtures as validated cases.

## Development

```bash
python3 -m pip install -e ".[dev]"
python3 -m pytest
calmdxbench examples/smoke/single_turn_smoke.jsonl
```

Read [AGENTS.md](AGENTS.md) before editing. Cite primary sources for factual or
licensing claims and mark unresolved questions explicitly instead of guessing.
Changes to model execution, scoring, or reporting contracts must also preserve
the provenance, contamination, evaluator-independence, and disclosure rules in
[docs/evaluation_protocol.md](docs/evaluation_protocol.md).
