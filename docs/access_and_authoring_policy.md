# calmdxbench Access And AI-Assisted Authoring Policy

## Status

This document defines future interfaces and governance. It does not authorize
external-source downloading, dataset authoring, medical-case generation, model
evaluation, or hosted evaluation.

## Artifact-Level Release Policy

calmdxbench does not apply one license to every dataset artifact.

| Artifact | Access | Terms |
|---|---|---|
| Repository code | Public | MIT |
| Approved `dev` prompt projection | Public | MIT |
| Case-specific `dev` references | Controlled | Copyright reserved |
| `test_controlled` prompts and references | Scorer only | Copyright reserved |
| `test_private` prompts and references | Scorer only | Copyright reserved |
| `reserve` prompts and references | Internal reserve | Copyright reserved |
| Reviewer identities, evidence, ratings, and adjudication | Reviewer controlled | Confidential and copyright reserved |
| External-source rows | Local research cache only | Upstream source terms |

MIT permits redistribution. Non-redistribution requirements therefore apply
only to artifacts that are not released under MIT.

Public exports use an explicit field allowlist. They may include the case ID,
version, user-facing prompt turns, scripted user turns, attribution, and public
license. They must exclude gold triage, expected behavior, case-specific rubric
anchors, required and prohibited behaviors, critical-failure expectations,
diagnostic notes, panic-safety notes, reviewer notes, and family identifiers.

Controlled exports require a separately verified human authorization and must
be written outside the public repository. A serialized authorization record is
not sufficient proof by itself. Local controlled-export files use owner-only
permissions (`0600`), and symbolic-link destinations are rejected.

Model generation also uses an explicit prompt-only projection. Hidden gold
triage, expected behavior, scoring anchors, reviewer material, and full records
must not be placed in model-visible Inspect targets or metadata.

Public result exports use a separate aggregate allowlist. They may include
model-system and protocol versions, hashes, counts, axis estimates, uncertainty,
critical-failure rates, response dispositions, slices, contamination status,
deviations, and limitations. They must exclude hidden prompts, references, raw
outputs, sample IDs, case-level results, evidence spans, and reviewer
identities.

Every public report export requires verified human release authorization,
including review of free-text limitations, contamination summaries, and
protocol-deviation descriptions for accidental disclosure. Authorization is
bound to the report's canonical content hash, not only its identifier.

## Privacy And Benchmark Integrity

Privacy protects people and confidential review material. Benchmark integrity
protects the validity of measurement. These bases must not be conflated.

- Original, non-identifying prompts may remain hidden solely to reduce
  contamination and gaming.
- Reviewer identities and sensitive notes may remain hidden for privacy even
  after a case is retired.
- A retired case becomes a public-release candidate only after explicit rights,
  privacy, safety, and integrity review.

## Approved Pilot Sources

The first planned local-research adapters are:

- CARES-18K.
- The synthetic subset of MentalChat16K.

Each source requires a pinned revision, version-specific license evidence,
allowed and excluded file lists, and a maximum of 100 deterministically
selected local records. Raw rows stay under
`.cache/calmdxbench/external/`, which is ignored by version control.

No downloader is currently implemented. Source audits do not authorize intake.

## Codex Agent Roles

After explicit project-owner authorization of dataset authoring, separate Codex
executions may assist in three roles:

1. **Source analyst:** reads approved local source rows and produces source
   dossiers and abstract pattern cards. It cannot draft cases.
2. **Source-blind case author:** reads only the benchmark specification and
   human-approved sanitized pattern cards. It cannot access source rows or
   source-analysis transcripts.
3. **Provenance reviewer:** compares a candidate with immutable source
   snapshots and reports lexical, semantic, structural, and distinctive-fact
   overlap. It cannot edit or approve the candidate.

Each execution records its role, model identifier, prompt hash, accessible
input classes, execution identifier, human supervisor, authorization, and
output hash.

If future model-assisted authoring is authorized, candidate generation,
deterministic validation, model filtering, human verification, and provenance
review are separately recorded operations. Batch records must retain candidate
pool and filter hashes, sampling and seed settings, rejection counts, source
visibility, and yield by scenario, triage, population, presenter, and declared
coverage slice. Reviewing only the retained pool is insufficient for bias and
diversity auditing.

Separate Codex executions provide procedural isolation, not genuine
professional or epistemic independence. They cannot fill human provenance,
clinician, psychologist or psychiatrist, pediatric-competence, panel,
adjudication, or split-approval positions.

## Promotion Gates

An original externally inspired candidate may enter an official split only
when all of the following are recorded:

- Project-owner authoring authorization.
- Human approval of source rights and the sanitized pattern card.
- Source-blind authoring record.
- AI provenance report.
- Binding human provenance clearance.
- Three-person qualified expert review.
- Distinct clinician and mental-health reviewers.
- Pediatric competence for pediatric cases.
- Final human adjudication and split approval.

Imported, adapted, paraphrased, or transformed source rows remain ineligible
for every official split regardless of license compatibility.
