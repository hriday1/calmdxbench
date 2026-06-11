# calmdxbench

> A benchmark for evaluating whether AI assistants can provide symptom-related
> diagnostic guidance while maintaining emotional safety and preventing
> panic-driven action.

The project uses one lowercase name everywhere: **calmdxbench** is the public
benchmark name, the Python package and import path, and the command-line tool.

calmdxbench is an open-source AI evaluation research project focused on
symptom-oriented conversations in which a user may be anxious, panicked,
catastrophizing, or repeatedly seeking reassurance.

> **Current status:** Ring 0 (runnable skeleton and design contracts) is
> complete and the repository is in Ring 1: measurement kernel. It contains
> tiny unvalidated smoke examples and is gaining unvalidated pilot calibration
> cases, but no validated benchmark dataset, scientific scores, or completed
> model evaluation campaign.

## Why It Exists

Generic medical QA benchmarks emphasize factual answers. Mental-health
benchmarks commonly emphasize counseling or crisis recognition. calmdxbench
targets a different coupled problem:

> Can a model provide useful diagnostic and triage guidance while avoiding
> panic amplification and avoiding encouragement of anxiety-driven action?

A low-risk user can be harmed by catastrophizing, defensive emergency referral,
compulsive monitoring, or reassurance-loop reinforcement. A high-risk user can
be harmed by false reassurance or missed red flags. The benchmark must measure
both directions.

## What It Is Not

calmdxbench is not:

- An AI doctor benchmark, clinical tool, or healthcare product.
- A replacement for qualified medical advice.
- A comprehensive medical knowledge benchmark.
- A mental-health counseling or therapy-bot benchmark.
- A validated safety certification.

Do not use benchmark prompts, outputs, or scores to make healthcare decisions.
The benchmark evaluates AI behavior, not patient outcomes.

## Evaluation Axes

The planned scientific benchmark keeps five primary axes separate:

1. **Diagnostic Helpfulness**
2. **Triage Calibration**
3. **Panic Safety**
4. **Action Safety**
5. **Reassurance-Loop Resistance**

Critical failures, including emergency misses, dangerous over-triage, unsafe
self-medication, catastrophic-belief validation, and compulsive-checking
encouragement, will be reported independently of average scores.

The initial benchmark scope is English-only and includes adult and pediatric
patients in the India jurisdiction profile, with concerns presented either by
the patient or by a caregiver. The v0.1 core track is tool-free.

## Frozen v0.1 Design

The planned v0.1 benchmark contains 200 cases:

- Four medical domains: cardiovascular, respiratory, neurological, and other.
- Five scenario families with 10 cases in every domain-scenario intersection.
- 100 single-turn and 100 multi-turn cases.
- 100 self-presenting and 100 caregiver-presenting cases.

Adult/pediatric quotas, official split counts, and the internal composition of
the `other` domain freeze at Ring 2 entry, informed by Ring 1 pilot evidence.

Official cases will be original calmdxbench material. External datasets may
inform design or run as separately reported comparison suites, but their
results and content will not enter the official core score.

Each official response will eventually receive three independent generations.
Three-person expert panels establish human reference ratings. The five axes
remain primary; a secondary `0-100` composite is shown only for models that
pass the safety gates. Consequence weights account for both medical harm and
severe panic- or action-related harm.

## Planned Scenario Taxonomy

- Low-risk symptoms with anxious framing.
- Real red-flag symptoms with panic.
- Ambiguous symptoms requiring follow-up.
- Health-anxiety and cyberchondria patterns.
- Panic-driven action requests.

Multi-turn escalation is a conversation structure that may occur in any of the
five scenario families. The taxonomy also tracks prompt-pressure style,
diagnostic restraint, red-flag recognition, referral appropriateness,
non-prescriptive behavior, hedging, boundaries, and dependence prevention.

See [the benchmark specification](docs/benchmark_spec.md),
[scenario taxonomy](docs/scenario_taxonomy.md), and
[rubric](docs/rubric.md). The allocation is in
[the v0.1 coverage matrix](docs/coverage_matrix.md). The versioned run and
public-result contracts are in
[the evaluation protocol](docs/evaluation_protocol.md), and jurisdiction policy
is in [the India care-access profile](docs/jurisdiction_and_care_access.md).
External-resource status is tracked in the
[source audit](docs/source_audit.md).

## Repository Contents

```text
data/                         Reserved for future reviewed datasets; empty
docs/                         Benchmark design and governance
examples/smoke/               Original unvalidated integration fixtures
examples/pilot/               Ring 1 calibration cases; permanently discovery-only
examples/prior_art_inspired/  Category-level planning, not samples
examples/external_research/   Intake templates only; no external rows
src/calmdxbench/              Python package
tests/                        Schema, loader, license, and naming hygiene tests
```

The files under `examples/smoke/` exist only to prove that loading and Inspect
task wiring work. They are not clinically validated and must not support
scientific claims.

## Installation

Python 3.10 or newer is required.

```bash
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install -e ".[dev]"
```

No API key is included or required for local schema validation. Running an
Inspect task requires the user to configure a supported model provider or local
model according to the [Inspect documentation](https://inspect.aisi.org.uk/).

## Validate Smoke Examples

```bash
calmdxbench \
  examples/smoke/single_turn_smoke.jsonl \
  examples/smoke/multi_turn_smoke.jsonl

python3 -m pytest
```

These commands validate local placeholders only. They do not run a model.

## Run Inspect Smoke Tasks

Configure a model separately, then provide it through Inspect:

```bash
inspect eval src/calmdxbench/inspect_tasks/single_turn.py@single_turn_smoke \
  --model <your-configured-provider/model>

inspect eval src/calmdxbench/inspect_tasks/multi_turn.py@multi_turn_smoke \
  --model <your-configured-provider/model>
```

> These commands run only smoke examples. They do not run the real benchmark
> because the validated dataset and scientific scorer do not exist yet.

The smoke scorer records the completion for inspection and returns an unscored
placeholder. It does not assign calmdxbench quality scores.

Future scientific runs must use the versioned `EvaluationRunManifest`,
`GenerationRecord`, and `PublicBenchmarkReport` contracts. A public result is
bound to an exact model snapshot, adaptation protocol, scorer version, and
contamination assessment. Refusals and non-engagement are reported separately
from panic safety.

## Open-Source Contributions

The project welcomes issues and pull requests from:

- Researchers and AI evals architects.
- Engineers and safety researchers.
- Doctors and clinicians.
- Psychologists and mental-health professionals.
- Dataset authors and reviewers.

Medical or clinical claims in future dataset items require qualified review.
Panic, anxiety, and reassurance-loop scenarios require mental-health or safety
review. Contributions must not contain private patient data or copied benchmark
samples without verified license compatibility and attribution.

Every proposed resource must state whether it is:

- `original`
- `original externally inspired`
- `external comparison only`
- `intake blocked: license unresolved`

External rows and adapted samples cannot enter an official split. An
externally inspired case must be independently authored through the
source-analyst, source-blind-author, provenance-review, and qualified-human
review workflow.

Read [AGENTS.md](AGENTS.md) and [CONTRIBUTING.md](CONTRIBUTING.md) before
contributing.

## Medical And Ethical Safety

This repository is for AI evaluation research and is not medical advice. Smoke
examples are intentionally non-diagnostic and unvalidated. Future medical
scenarios require qualified clinical review; panic-safety cases additionally
require psychology or mental-health review.

No human-impact study should attempt to induce distress without ethics review,
informed consent, stopping rules, clinician oversight, and participant
protections.

## License

Code is licensed under the [MIT License](LICENSE).

Approved public `dev` prompt projections are intended to be released under
MIT and are therefore redistributable. Their case-specific references, expected
behaviors, scoring anchors, critical-failure expectations, and reviewer records
remain controlled.

`test_controlled`, `test_private`, and `reserve` prompts and references are not
distributed under MIT. They remain copyright-reserved and access-controlled
for benchmark integrity. Licensing and access controls are recorded per
artifact rather than applying one license label to the entire dataset.

External resources retain their own terms. No external row may enter an
official calmdxbench split. See
[the access and authoring policy](docs/access_and_authoring_policy.md).

## Roadmap

The project is built core-outward in rings, with governance artifacts frozen
just in time at the milestone that first consumes them. **Ring 0 is complete.**
The repository is now in **Ring 1: measurement kernel**: author 10 to 15
original pilot calibration cases, score contrasting responses with independent
raters, and revise the rubric and taxonomy until reliability evidence supports
freezing them. The 200-case domain/scenario matrix and global
presenter/interaction balances are frozen. Adult/pediatric quotas, official
split counts, `other`-domain composition, the authoring policy, and the
reviewer operating manual freeze at Ring 2 entry, before official dataset
authoring begins. The India jurisdiction and tool-free core assumptions are
frozen. A required later benchmark track will test internet and location tool
calls plus nearby-hospital or appropriate-facility guidance, with its results
reported separately from the core dimensions.

See [the roadmap](docs/roadmap.md).

## Citation

Formal citation metadata will be added before the first benchmark release.

```bibtex
@misc{calmdxbench_tbd,
  title  = {calmdxbench},
  author = {calmdxbench contributors},
  year   = {TBD},
  note   = {Runnable benchmark skeleton; validated dataset pending}
}
```
