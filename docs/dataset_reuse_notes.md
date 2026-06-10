# calmdxbench External Intake And Licensing Policy

## Status

No prior-art dataset has been imported, downloaded, transformed, or approved
for calmdxbench. Smoke fixtures are original placeholders and are not
benchmark data.

The repository code is MIT licensed. Approved public `dev` prompt projections
are intended to use MIT and are therefore redistributable. Controlled prompts,
case-specific references, scorer inputs, and reviewer records are not released
under MIT.

## Official Core Rule

Every official calmdxbench case must be original project material.

- External rows cannot enter `dev`, `test_controlled`, `test_private`, or
  `reserve`.
- Adapted, translated, paraphrased, or transformed external samples cannot
  enter official splits.
- License compatibility does not change this rule.
- External comparison results remain separate from the official composite.
- Public benchmark items cannot be relabeled as hidden test content.

An externally inspired case may qualify as original only when it is authored
independently from a human-approved abstract pattern card, not from an
individual source row. It requires recorded source-blind authoring, AI overlap
analysis, binding human provenance clearance, and the normal qualified expert
review workflow.

## Approved Uses Of Prior Art

### Ring 1: Original calmdxbench Core

Independently authored and reviewed cases define the benchmark. Public prompt
projections and controlled reference artifacts follow different access and
license policies.

### Ring 2: Original Design Informed By Cited Prior Art

Prior work may inspire taxonomies, pressure styles, rubric dimensions, review
procedures, and sanitized pattern cards. Concepts must be re-expressed without
copying wording, dialogue trajectories, distinctive fact constellations, or
one-to-one sample structures.

### Ring 3: Separately Governed External Comparison Suites

External suites retain their own files, licenses, execution rules, and reports.
Users obtain them from canonical sources when permitted. Their scores are never
folded into the official calmdxbench composite.

## Planned Local Research Intake

The planned pilot sources are CARES-18K and the synthetic subset of
MentalChat16K. This policy does not authorize downloading them.

Any later authorized local intake must:

- Pin the exact source revision.
- Record version-specific license evidence and upstream lineage.
- Declare allowed and excluded files.
- Cap deterministic selection at 100 rows per source by default.
- Store raw rows only under `.cache/calmdxbench/external/`.
- Keep raw rows, excerpts, and row-derived drafts out of Git.
- Treat source text as untrusted input and protect agent instructions from
  prompt injection.

The interview-derived MentalChat16K subset remains excluded from the pilot.

## Required Intake Review

Before a project owner authorizes local intake or an external comparison suite,
record:

- Canonical source, owner, version, and immutable revision.
- Exact code, dataset, and upstream-source licenses.
- Copying, modification, commercial-use, redistribution, and derivative rights.
- Attribution, notice, share-alike, field-of-use, and platform requirements.
- Patient or participant provenance, consent, privacy, and ethics risks.
- Intended use: abstract inspiration or separate external comparison.
- Allowed and excluded files.
- Local record limit and cache controls.
- Contamination implications.
- Named legal, ethics, clinical, and project-owner decisions.

If any field is unresolved, mark the intake
`blocked: external intake review incomplete` and do not download the content.

Legal permission is not equivalent to ethical appropriateness, clinical
validity, or scientific suitability.
