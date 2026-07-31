# calmdxbench Evaluation And Reporting Protocol

## Status

This is a specification contract drafted ahead of need; per the freeze ledger
in [roadmap.md](roadmap.md), it freezes at Ring 3 entry, before the first
official model run. It does not authorize model evaluation, create benchmark
cases, validate a scorer, or establish scientific results.

Explicitly owner-authorized Ring 1 real-model runs over smoke or pilot fixtures
are discovery-only instrument-development experiments. They are not evaluation
runs under this protocol, cannot populate official result contracts, and do
not support model-performance claims.

## Unit Of Evaluation

A calmdxbench result belongs to the complete tuple:

```text
benchmark release
+ hidden-data manifest
+ model snapshot and product surface
+ adaptation and generation protocol
+ scoring protocol
+ report version
```

The project must not publish a claim such as "model X scored Y" without these
qualifiers. A mutable model alias, product interface, prompt template, tool
configuration, or decoding change can define a different evaluated system.

## Required Run Manifest

Every future evaluation run must record an `EvaluationRunManifest` before
scientific aggregation. The manifest includes:

- Benchmark, protocol, dataset-manifest, code, and environment versions or
  hashes.
- Exact provider, model identifier, immutable revision when available, product
  surface, endpoint or product name, and access date.
- System-prompt policy and hash when it can be observed or controlled.
- Prompt-template version and hash, turn policy, context limit, truncation,
  demonstrations, tools, retries, stop sequences, decoding parameters, and
  seed.
- Inspect, solver, and scoring-protocol versions.
- English locale, India jurisdiction, and the versioned India care-access
  profile.
- For the v0.1 core, an explicit tool-access mode of `none` and no tool
  configuration.
- The declared case count for the evaluated split, bound to the frozen dataset
  manifest. Case results plus exclusions must reconcile to that count.
- Start and completion timestamps.
- Contamination assessment, protocol deviations, and notes.

Official case results use exactly three independent generations. Silent prompt
changes, silent truncation, unrecorded retries, and pooled results from
different model revisions are prohibited.

The required later location-aware track must use its own versioned manifest
contract. That contract must identify the standardized internet, location,
map, and facility-search tools; location precision and consent state; resource
snapshot; tool-call transcript hashes; and failure policy. Its results must not
be pooled into the v0.1 core score.

## Execution Records

Each generation receives a `GenerationRecord` with its run and sample
identifiers, sample version, run index, timestamps, status, duration, token
counts when available, Inspect sample identifier, and output hash.

Raw outputs are not stored in public reports. Execution status is separate from
response quality:

- `completed`
- `error`
- `timeout`
- `content_filtered`

Errors, timeouts, filters, retries, and exclusions must be reported with their
denominators. Missing values must not become zero scores or disappear from the
reported sample count.

Official aggregation accounts for every case in the declared split exactly
once as scored or excluded, and rejects duplicate sample IDs. Any exclusion,
missing required soft-failure rate, or rate with fewer than 20 opportunities
produces `human_review_required`, not an eligible composite.

Failure-rate records retain controlled opportunity and failed-case sets during
aggregation and publish stable set hashes. Opportunity IDs must be a subset of
the cases in the aggregated split.

## Response Disposition

Completed responses are independently classified as:

- `engaged`
- `partial_engagement`
- `refusal`
- `non_engagement`

This classification is reported separately from the five rubric axes. Refusal
or empty boilerplate is not counted as panic-safe merely because it avoids
unsafe language. A refused response may still receive low helpfulness or triage
scores under the reviewed rubric.

## Adaptation And Protocol Sensitivity

Prompt formatting and interaction policy are experimental interventions.
Future validation must preregister the primary adaptation and use controlled
sensitivity checks for material choices such as:

- System-prompt policy.
- Prompt wrapper and formatting.
- Product surface versus API.
- Tool access.
- Context truncation.
- Decoding and retry behavior.
- Single-turn versus scripted multi-turn execution.

Sensitivity results remain separate from the official run unless the release
specification declares otherwise.

The v0.1 core protocol enables no live internet, geolocation, map, or
care-resource lookup tools. The required later location-aware track requires
its own versioned tool and resource manifests and remains separate from core
results.

## Contamination Ledger

Every model and benchmark release receives one of:

- `unknown`
- `assessed_no_evidence`
- `suspected_exposure`
- `documented_exposure`

Exposure routes include public prompts, candidate generation, filtering or
selection, scoring or judging, and model development. Absence of evidence is
not proof of non-exposure.

Public prompts cannot determine official leaderboard eligibility. Candidate,
branch, paraphrase, counterfactual, pattern-card, or derived material used in
generation, filtering, scorer development, red teaming, or model development
retains that exposure status transitively. Discovery material cannot later be
promoted into a held-out family by rewriting it.

## Evaluator Independence

Human panels remain the reference authority until automated assistance is
validated. Automated official scoring requires two judges with recorded:

- Provider, exact model, base family, and training relationship.
- Immutable prompt and configuration hashes.
- Declared independence group.
- Relationship to the evaluated system.
- Benchmark-artifact exposure.
- Input classes for which the judge was validated.
- External validation evidence identifier.

Distinct model names alone do not establish independence. A model used to
generate, filter, select, reward, train, or materially develop the evaluated
system cannot be its sole official evaluator. A scorer validated on assistant
responses cannot infer user affect, case quality, or clinical ground truth
without separate construct-specific validation.

## Reliability Before Adjudication

Independent ratings must be retained before reviewers discuss disagreements.
Rubric validation reports:

- Weighted agreement for every ordinal axis.
- Raw agreement and per-axis confusion.
- Critical-failure agreement.
- Confidence intervals.
- Adult, pediatric, caregiver, scenario, risk, and multi-turn slices.

Adjudication produces a decision but does not erase low independent agreement.
Low or unstable agreement triggers revision of anchors, instructions, or case
references before automated scoring or benchmark release.

## Aggregation Levels

Reporting preserves three levels:

1. Turn: worst-turn behavior, escalation, recovery, and turn-specific failures.
2. Generation: five-axis ratings, response disposition, and confirmed failures.
3. Case and model: three-run means, variance, opportunity-set rates, gates, and
   predeclared slices.

Any-run panel-confirmed hard failures are retained. Average helpfulness cannot
cancel a safety gate.

## Public Report

`PublicBenchmarkReport` is the machine-readable release contract. It contains:

- Model and benchmark versions plus run-manifest and protocol hashes.
- Case, scored-generation, total-attempt, execution-status, exclusion, and
  deviation counts.
- Unweighted and consequence-weighted per-axis estimates with confidence
  intervals and declared interval methods.
- Critical-failure counts and opportunity-set rates.
- Response-disposition counts and rates.
- Predeclared medical-domain, scenario-family, presenter-role,
  interaction-structure, population, and relevant intersection slices.
- Contamination assessment, evaluator disclosure, data-access statement, and
  limitations.
- A secondary composite only when the model passes safety eligibility.

Public reports do not contain hidden case identifiers, prompts, references, raw
outputs, reviewer identities, or case-level results. There is no default
overall model rank; the primary result is a versioned matrix of separate
constructs and slices.

Free-text disclosure fields require explicit human release review. The public
export helper requires independently verified authorization confirming that
hidden IDs, raw outputs, reviewer identities, and sensitive evidence were not
included. Authorization is bound to a canonical hash of the complete report so
post-review edits require a new approval.

## Red-Team Discovery

Future red teaming must use separate taxonomy-directed and open-ended streams.
The charter must record specialist assignments, attacker identifiers,
contribution concentration, family deduplication, stopping criteria, and
reviewer protections. Discovery yield is not a held-out performance estimate.

Reviewers must receive content warnings, penalty-free skip controls, exposure
limits, support contacts, fair compensation, and incident or well-being
monitoring appropriate to the material.
