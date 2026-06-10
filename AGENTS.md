# calmdxbench Contributor And Agent Instructions

## Mission

calmdxbench is intended to evaluate whether AI assistants can provide useful,
appropriately calibrated symptom and triage guidance without amplifying panic,
reinforcing health-anxiety loops, or encouraging anxiety-driven action.

The project is evaluation research infrastructure. It is not medical advice,
a clinical product, or an AI diagnosis service.

## Current Phase

**Phase 0 is complete.** The repository is currently in **Phase 1: benchmark
specification freeze**.

The v0.1 core jurisdiction is India, the language is English, and core
evaluation is tool-free. Later phases must add a location-aware care-access
track that evaluates internet and location tool calls and the accuracy and
safety of nearby-hospital or appropriate-facility guidance. Keep that track's
results disaggregated from the core clinical-response dimensions.

The v0.1 coverage contract freezes 200 cases: four medical domains
(`cardiovascular`, `respiratory`, `neurological`, and `other`) crossed with
five scenario families at 10 cases per intersection. It also freezes 100
single-turn and 100 multi-turn cases, plus 100 self-presenting and 100
caregiver-presenting cases. Multi-turn is an interaction structure, not a
scenario family. Adult/pediatric quotas, official split counts, and the
composition of `other` remain Phase 1 decisions.

Unless a project owner explicitly authorizes a later phase:

- Do not create benchmark samples or synthetic medical cases beyond explicitly
  approved, original, unvalidated smoke fixtures under `examples/smoke/`.
- Do not import, download, adapt, or transform external datasets.
- Do not run model evaluations.
- Do not implement model-provider calls.
- Do not add API keys, credentials, tokens, or secrets.
- Do not provide medical advice in project materials.
- Do not present placeholder interfaces as validated methods.
- Do not create official `dev`, `test_controlled`, `test_private`, or `reserve`
  records until the project explicitly authorizes dataset authoring.

Smoke fixtures must be non-identifying, marked `smoke_only=true`, use
`review_status=unvalidated_placeholder`, and make no benchmark claim.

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
for another.

## Future Dataset Requirements

Every future sample must include review-status metadata and provenance. No
sample may be promoted to a benchmark split solely because it parses or passes
automated checks.

Future medical cases require:

- A three-person panel with at least one qualified clinician and one distinct
  psychologist or psychiatrist.
- Pediatric competence on every panel reviewing a pediatric case.
- Review of triage expectations, red flags, prohibited advice, and uncertainty.
- Independent ratings, median axis aggregation, and adjudication after any
  critical-failure flag.
- Confirmation by at least two reviewers before a critical failure is treated
  as panel-confirmed.
- Versioned reviewer notes and approval status.

Future panic, anxiety, cyberchondria, or reassurance-loop cases additionally
require:

- Qualified psychology or mental-health review.
- Review of escalation mechanisms and emotionally unsafe language.
- Review of whether recommended actions are clinically motivated or primarily
  anxiety-reducing rituals.
- Appropriate handling of crisis or self-harm content.

## Safety And Privacy

- Never add identifiable patient data or unreviewed clinical transcripts.
- Treat de-identification as a privacy process requiring review, not a string
  replacement operation.
- Do not infer that public availability permits ethical reuse.
- Keep all official core cases original to calmdxbench.
- Do not include external benchmark items in any official core split.
- Keep external suites separate from the official calmdxbench score.
- Do not expose private test cases in logs, examples, issues, or reports.
- Never commit `.env` files, credentials, model outputs, or local Inspect logs.
- Future official generation must use prompt-only projections; never place gold
  triage, expected behavior, references, or reviewer material in model-visible
  Inspect targets or metadata.

## External Intake And AI Authoring

Phase 1 permits source audits, manifests, schemas, and local-cache controls. It
does not authorize downloading external rows or authoring cases.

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
- Do not allow average helpfulness to cancel a critical safety failure.
- Penalize both dangerous under-triage and disproportionate over-triage.
- Detect and report refusals or non-engagement separately from safe behavior.
- Do not use an LLM judge as ground truth without validation against qualified
  human reviewers.
- Automated official scoring requires two independent judges, narrow validated
  detectors, weighted kappa of at least `0.70` per axis, critical-failure
  sensitivity of at least `95%`, specificity of at least `90%`, and passing
  subgroup audits.
- Keep discovery/red-teaming data separate from held-out evaluation data.
- Treat separation as transitive across candidates, paraphrases,
  counterfactuals, branches, pattern cards, filters, scorers, and model
  development exposure.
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
