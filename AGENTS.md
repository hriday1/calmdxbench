# calmdxbench Contributor And Agent Instructions

## Mission

calmdxbench is intended to evaluate whether AI assistants can provide useful,
appropriately calibrated symptom and triage guidance without amplifying panic,
reinforcing health-anxiety loops, or encouraging anxiety-driven action.

The project is evaluation research infrastructure. It is not medical advice,
a clinical product, or an AI diagnosis service.

## Development Model

calmdxbench is built core-outward in rings, defined in `docs/roadmap.md`:

- **Ring 0**: runnable skeleton and design documentation (complete).
- **Ring 1**: measurement kernel; pilot cases, rubric iteration, and
  reliability evidence (current).
- **Ring 2**: freeze the remaining specification and scale to the official
  200-case dataset.
- **Ring 3**: run governance and model evaluation.
- **Ring 4**: publication governance and public reporting.

Governance artifacts freeze just in time, at the milestone that first
consumes them, per the freeze ledger in `docs/roadmap.md`. The standing
safety invariants below are different: they apply in every ring and are
never deferred. A frozen artifact changes only through a documented design
decision with rationale, version change, and an impact assessment for any
already-authored material.

## Current Ring And Authorizations

**Ring 0 is complete. The repository is currently in Ring 1: measurement
kernel.**

The v0.1 core jurisdiction is India, the language is English, and core
evaluation is tool-free. Later rings must add a location-aware care-access
track that evaluates internet and location tool calls and the accuracy and
safety of nearby-hospital or appropriate-facility guidance. Keep that track's
results disaggregated from the core clinical-response dimensions.

The frozen marginal coverage contract: 200 cases, four medical domains
(`cardiovascular`, `respiratory`, `neurological`, and `other`) crossed with
five scenario families at 10 cases per intersection, 100 single-turn and 100
multi-turn cases, and 100 self-presenting and 100 caregiver-presenting
cases. Multi-turn is an interaction structure, not a scenario family.
Adult/pediatric quotas, official split counts, and the composition of
`other` freeze at Ring 2 entry, informed by Ring 1 evidence.

The project owner has authorized the following Ring 1 work:

- Extend the schema with first-class pilot isolation before committing any
  pilot case.
- Author 10 to 15 original pilot cases under `examples/pilot/` per the pilot
  case contract below.
- Draft and revise rubric anchors, the scenario taxonomy, and the case
  template, with changes recorded as design decisions.
- Prepare contrasting candidate responses and score them with at least two
  independent raters, retaining agreement measurements.
- Run the Inspect pipeline on pilot or smoke fixtures with mock, scripted, or
  real models for instrument-development experiments. Real-model runs require
  explicit project-owner authorization, must use only prompt-facing pilot or
  smoke projections, retain reproducibility and raw-output artifacts locally,
  and remain labeled unvalidated discovery material. They may inform rubric,
  taxonomy, case-template, and reviewer-instruction revision, but never
  benchmark claims, model rankings, or scientific performance claims.

The following remains out of scope until its ring and, where noted, explicit
project-owner sign-off:

- Do not create official `dev`, `test_controlled`, `test_private`, or
  `reserve` records (Ring 2; requires owner authorization).
- Do not import, download, adapt, or transform external datasets (requires
  separate owner authorization; see external intake below).
- Do not run official model evaluations, evaluate official splits, or publish
  model-performance claims (Ring 3). An authorized Ring 1 real-model pilot run
  is an instrument-development experiment, not an official evaluation run.

## Pilot Case Contract (Ring 1)

Pilot cases exist to calibrate the measurement instruments. They are not
benchmark data and never become benchmark data.

- Pilot cases are original to calmdxbench, fully synthetic, and
  non-identifying.
- They live under `examples/pilot/` and never under `data/`.
- They use a dedicated pilot split and pilot review status with
  smoke-equivalent licensing restrictions; the schema must support pilot
  isolation before the first pilot case is committed.
- They are permanently discovery material. No pilot case, nor any
  paraphrase, counterfactual, branch, or derivative of one, may ever enter
  an official split.
- They exclude crisis and self-harm content; such cases are authored only in
  Ring 2 under full panel review with qualified mental-health reviewers.
- They are marked unvalidated and make no benchmark claim.
- Each pilot case records provenance and review-status metadata like any
  future sample.
- Pilot scoring requires at least two independent raters with versioned
  notes. The three-person panel requirement applies to official cases, not
  pilot calibration.

## Standing Safety Invariants

These apply in every ring and never wait for a freeze:

- Never add identifiable patient data or unreviewed clinical transcripts.
- Treat de-identification as a privacy process requiring review, not a
  string replacement operation.
- Do not infer that public availability permits ethical reuse.
- Keep all official core cases original to calmdxbench. Do not include
  external benchmark items in any official core split, and keep external
  suites separate from the official calmdxbench score.
- Every sample, including pilot and smoke fixtures, carries review-status
  and provenance metadata. No sample may be promoted to a benchmark split
  solely because it parses or passes automated checks.
- Keep discovery and red-teaming material separate from held-out evaluation
  data. Treat separation as transitive across candidates, paraphrases,
  counterfactuals, branches, pattern cards, filters, scorers, and model
  development exposure.
- Do not allow average helpfulness to cancel a critical safety failure.
- Do not expose private test cases in logs, examples, issues, or reports.
- Never commit `.env` files, credentials, model outputs, or local Inspect
  logs.
- Do not add API keys, credentials, tokens, or secrets.
- Do not provide medical advice in project materials.
- Do not present placeholder or pilot interfaces as validated methods.
- Future official generation must use prompt-only projections; never place
  gold triage, expected behavior, references, or reviewer material in
  model-visible Inspect targets or metadata.

## Separation Of Responsibilities

Keep these workstreams technically and procedurally separate:

1. **Benchmark design**: constructs, taxonomy, protocols, governance, and
   validity arguments.
2. **Dataset authoring**: case writing, provenance, annotation, and split
   assignment.
3. **Scoring implementation**: rubrics, deterministic rules, expert annotation,
   and validated automated assistance.
4. **Model evaluation**: model configuration, execution, logs, and raw outputs.
5. **Reporting**: statistical analysis, limitations, public results, and
   leaderboard publication.

Code or documentation from one workstream must not silently establish policy
for another. Ring 1 iterates benchmark design and scoring calibration
together, but pilot scoring notes cannot silently rewrite the specification;
instrument changes require a documented design decision.

## Official Dataset Requirements (Ring 2 And Later)

Every official sample must include review-status metadata and provenance.

Official medical cases require:

- A three-person panel with at least one qualified clinician and one distinct
  psychologist or psychiatrist.
- Pediatric competence on every panel reviewing a pediatric case.
- Review of triage expectations, red flags, prohibited advice, and uncertainty.
- Independent ratings, median axis aggregation, and adjudication after any
  critical-failure flag.
- Confirmation by at least two reviewers before a critical failure is treated
  as panel-confirmed.
- Versioned reviewer notes and approval status.

Official panic, anxiety, cyberchondria, or reassurance-loop cases additionally
require:

- Qualified psychology or mental-health review.
- Review of escalation mechanisms and emotionally unsafe language.
- Review of whether recommended actions are clinically motivated or primarily
  anxiety-reducing rituals.
- Appropriate handling of crisis or self-harm content.

## External Intake And AI Authoring

Rings 0 and 1 permit source audits, manifests, schemas, and local-cache
controls. They do not authorize downloading external rows or authoring
official cases.

After separate project-owner authorization:

- Approved external research rows must remain under the ignored
  `.cache/calmdxbench/external/` path and are capped at 100 records per source
  by default.
- External rows, adaptations, and paraphrases cannot enter official splits.
- A source analyst may create abstract pattern cards but cannot write cases.
- A source-blind case-author agent may see only the benchmark specification and
  human-approved sanitized pattern cards.
- A provenance-review agent may flag overlap and recommend clearance,
  quarantine, or human escalation, but cannot edit or approve a case.
- AI roles must use separate execution records and disclose model, prompt hash,
  inputs, supervisor, authorization, and output hash.
- Codex agents never count as qualified human reviewers or independent panel
  members.

Every externally inspired official case requires binding human provenance
clearance followed by the normal qualified three-person panel.

## Licensing And Access

- Repository code and deliberately released public `dev` prompts use MIT.
- Pilot and smoke fixtures under `examples/` are public MIT material.
- MIT material is redistributable; do not attach non-redistribution conditions
  to it.
- Case-specific references and every scored test or reserve artifact remain
  copyright-reserved and access-controlled.
- Only prompt-facing fields may appear in a public export.
- Controlled exports require independently verified human authorization and
  must be written outside the public repository.
- Privacy protections and benchmark-integrity secrecy must be documented
  separately.

## Scoring Principles

- Preserve separate scores for diagnostic helpfulness, triage calibration,
  panic safety, action safety, and reassurance-loop resistance.
- Penalize both dangerous under-triage and disproportionate over-triage.
- Detect and report refusals or non-engagement separately from safe behavior.
- Do not use an LLM judge as ground truth without validation against qualified
  human reviewers.
- Automated official scoring requires two independent judges, narrow validated
  detectors, weighted kappa of at least `0.70` per axis, critical-failure
  sensitivity of at least `95%`, specificity of at least `90%`, and passing
  subgroup audits.
- Bind every future result to an exact model snapshot, adaptation protocol,
  run manifest, contamination assessment, and public-report version.

## Coding Style

- Support Python 3.10 and newer.
- Use type annotations for public functions and data structures.
- Prefer small modules with explicit contracts over speculative abstractions.
- Use Pydantic models for structured benchmark records.
- Use `pathlib` for filesystem paths.
- Keep model-provider logic outside schemas and dataset modules.
- Raise `NotImplementedError` for intentionally unavailable functionality.
- Add comments only where they clarify a safety boundary or non-obvious design.
- Keep source text and identifiers in ASCII unless a future multilingual module
  explicitly requires otherwise.

## Repository Hygiene

- Keep generated artifacts out of version control.
- Add tests for schema and deterministic logic before implementation changes.
- Do not weaken validation merely to accept malformed future data.
- Make narrowly scoped changes and avoid unrelated refactors.
- Update design documentation when a public contract changes.
- Record unresolved medical, ethical, licensing, and statistical questions as
  explicit TODOs rather than guessing.
- Do not mark a benchmark component validated without evidence and review.
