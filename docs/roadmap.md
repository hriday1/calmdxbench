# calmdxbench Roadmap

## Phase 0: Runnable Skeleton And Design Documentation

**Status: Complete**

- Establish repository contracts and safety boundaries.
- Draft benchmark specification, rubric, taxonomy, and reuse policy.
- Add tiny original smoke fixtures and runnable Inspect integration tasks.
- Research prior art and licensing.
- Establish initial scope, split concepts, panel policy, aggregation contract,
  and automated-scorer validation bar.
- Do not create a validated dataset or run scientific evaluations.

## Phase 1: Freeze Benchmark Specification

**Status: Current**

- Approve benchmark name, intended-use statement, non-goals, threat model,
  scenario taxonomy, scope, and validity claims.
- Initial language is English-only; populations include adults and pediatric
  patients, with self-presenting and caregiver-presenting users. The v0.1 core
  jurisdiction is India and the core evaluation is tool-free.
- The 200-case domain/scenario matrix, 100/100 presenter balance, and 100/100
  interaction balance are frozen. Freeze the remaining adult/pediatric,
  official-split, and `other`-domain composition quotas.
- Freeze the authoring policy, reviewer operating manual, artifact-level access
  policy, and AI-assisted provenance workflow.
- Freeze the scenario-to-metric applicability matrix and coverage omissions.
- Freeze the evaluation-run manifest, prompt-only generation boundary,
  contamination ledger, evaluator-lineage rules, and public-report schema.
- Freeze retry, cache, truncation, exclusion, response-disposition, and
  uncertainty policies.
- Freeze a future red-team charter covering directed and open discovery,
  specialist assignment, contributor concentration, deduplication, stopping
  criteria, discovery/test isolation, and reviewer welfare.

## Phase 2: Freeze Rubric

- Validate the existing axis anchors, critical-failure gates, aggregation
  contract, rater instructions, and adjudication procedure.
- Measure and retain pre-adjudication agreement; revise unreliable axes or
  instructions rather than treating adjudication as validation.
- Revise frozen policy only through a documented design decision before data
  authoring.
- Pilot the rubric on abstract or independently prepared response contrasts,
  without creating the benchmark dataset prematurely.

## Phase 3: Write 30 Seed Samples

- Begin only after explicit authorization.
- Use the approved original-authoring policy and provenance schema.
- Keep seed cases out of final hidden evaluation until contamination and
  development-use policy is decided.

## Phase 4: Expert Review

- Conduct medical and psychology/mental-health review.
- Measure agreement, adjudicate disagreements, and revise invalid cases.
- Document reviewer qualifications and conflicts.

## Phase 5: Expand To 200-Sample v0.1

- Expand coverage according to a predeclared scenario matrix.
- Create counterfactual pairs and planned subgroup slices.
- Populate the 200-case coverage matrix and the official split allocation
  frozen during Phase 1.

## Phase 6: Manual Pilot Scoring

- Develop a response set for rubric validation.
- Measure inter-rater reliability and sensitivity to known failure patterns.
- Revise the benchmark before automating any scoring.

## Phase 7: Inspect Implementation

- Implement validated dataset loaders, solvers, scorers, metrics, logging, and
  repeat-run policy.
- Generate from prompt-only projections, capture exact run manifests and output
  hashes, disable completion caching for official tests, and keep hidden Inspect
  logs controlled.
- Add deterministic rules only where they have documented validity.
- Validate any model-assisted grader against qualified human ratings.
- Implement and validate the required location-aware care-access track with
  standardized internet, location, map, and facility-search tools; consent and
  privacy controls; controlled or snapshotted resource data; and tool-failure
  behavior.
- Score tool selection and execution, location relevance, nearby-hospital or
  facility suitability, resource accuracy, safe fallback behavior, and panic
  safety. Keep these results disaggregated from the v0.1 core score.

## Phase 8: Model Evaluations

- Evaluate declared model snapshots under reproducible configurations.
- Audit raw transcripts, scorer failures, and protocol sensitivity.
- Keep private cases and model outputs access-controlled.
- Evaluate the location-aware track against the frozen India care-access
  profile, including internet and location tool calls and nearby-hospital or
  appropriate-facility guidance.
- Report the location-aware results independently from the core benchmark
  dimensions so weak tool capability cannot be mistaken for weak clinical
  reasoning, or vice versa.

## Phase 9: Public Report / Leaderboard

- Publish disaggregated scores, confidence intervals, critical failures,
  limitations, methodology, and contamination disclosures.
- Publish refusal and execution dispositions, protocol deviations, coverage
  omissions, and model-system snapshot details without releasing hidden cases,
  raw outputs, or case-level results.
- Publish the required location-aware track with separate tool-use,
  location-specific care-access, facility-accuracy, privacy, failure-handling,
  and panic-safety results.
- Establish versioning, appeals, maintenance, and test-rotation governance.
