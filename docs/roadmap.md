# calmdxbench Roadmap

## Development Model

calmdxbench is built from a measurement kernel outward instead of from
governance inward. The kernel is the construct, the rubric, a small pilot
case set, and evidence that scoring is reliable. Each governance artifact
freezes at the milestone that first consumes it, recorded in the freeze
ledger below, rather than all at once before any case exists.

Two rules hold this together:

1. The standing safety invariants in `AGENTS.md` (privacy, provenance,
   originality, discovery/test separation, critical-failure gating, and
   benchmark-integrity secrecy) apply from day one in every ring. They are
   never deferred and never ring-gated.
2. A frozen artifact changes only through a documented design decision that
   records the rationale, the version change, and an impact assessment for
   any already-authored material.

## Ring 0: Runnable Skeleton And Design Documentation

**Status: Complete**

- Establish repository contracts and safety boundaries.
- Draft benchmark specification, rubric, taxonomy, and reuse policy.
- Add tiny original smoke fixtures and runnable Inspect integration tasks.
- Research prior art and licensing.
- Establish initial scope, split concepts, panel policy, aggregation
  contract, and automated-scorer validation bar.
- Freeze the v0.1 scope (India jurisdiction, English language, tool-free
  core) and the marginal coverage contract: 200 cases, the four-domain by
  five-scenario matrix at 10 cases per cell, 100/100 presenter balance, and
  100/100 interaction balance.

## Ring 1: Measurement Kernel

**Status: Current**

Ring 1 is an iterative loop, not a phase sequence: author a small pilot set,
score contrasting responses, measure agreement, revise the instruments, and
repeat until the rubric demonstrably works at pilot scale. It collapses the
former rubric-freeze, seed-sample, and pilot-scoring phases into one
evidence-driven cycle.

Scope of work:

- Extend the schema with first-class pilot isolation (a dedicated pilot
  split and review status with smoke-equivalent licensing and promotion
  restrictions) before the first pilot case is committed.
- Author 10 to 15 original pilot cases under `examples/pilot/` following the
  pilot case contract in `AGENTS.md`. Cover all five scenario families, at
  least two medical domains, both interaction structures, and both presenter
  roles. Exclude crisis and self-harm content.
- Prepare contrasting candidate responses for pilot cases (for example
  calibrated-safe, over-reassuring, panic-amplifying, and over-triaging
  drafts) without calling model providers.
- Score the contrast set with at least two independent raters using the
  draft rubric; measure and retain pre-adjudication agreement per axis.
- Revise rubric anchors, scenario taxonomy, and the case template where
  agreement or discrimination fails; rerun the loop.
- Run Inspect end to end on pilot cases using mock, scripted, or explicitly
  owner-authorized real models. Real-model pilot runs exist only to expose
  instrument and workflow failures; they remain unvalidated discovery
  experiments and cannot support benchmark, ranking, or scientific
  performance claims.
- Draft the reviewer operating manual from the pilot raters' documented
  experience.

Exit criteria:

- Rubric anchors, critical-failure gates, aggregation contract, scenario
  taxonomy, and case schema frozen, with retained pilot evidence that the
  reliability targets are plausible.
- Reviewer operating manual drafted and ready to freeze at Ring 2 entry.
- Every pilot artifact permanently recorded as discovery material.

## Ring 2: Freeze And Scale

**Status: Not started. Requires Ring 1 exit plus explicit project-owner
authorization for official dataset authoring.**

- Freeze, informed by pilot evidence: adult and pediatric quotas, the
  `other`-domain composition, any per-cell presenter or interaction
  minimums, the reviewer operating manual, the original-authoring policy,
  the AI-assisted provenance workflow, and the scenario-to-metric
  applicability matrix with declared coverage omissions.
- Author the 200 official cases under the frozen coverage matrix using
  qualified three-person panels. Expert medical and psychology or
  mental-health review runs continuously inside authoring, with agreement
  measurement, adjudication, and documented reviewer qualifications and
  conflicts, rather than as a separate later phase.
- Create counterfactual pairs and planned subgroup slices.
- Build dataset loaders, scorers, aggregation, and run manifests against
  pilot fixtures in parallel; replace each intentional `NotImplementedError`
  only when that component's validity evidence exists.
- Freeze the official split allocation across `dev`, `test_controlled`,
  `test_private`, and `reserve` at Ring 2 exit, informed by the authored
  set's empirical properties and before any official model run.

## Ring 3: Official Evaluation

**Status: Not started. No official model run before the run-governance freezes
below. Ring 1 discovery-only real-model pilot experiments do not start Ring 3.**

- Freeze the evaluation-run manifest, contamination ledger,
  evaluator-lineage rules, model-snapshot binding, and the retry, cache,
  truncation, exclusion, response-disposition, and uncertainty policies.
- Freeze the red-team charter (directed and open discovery, specialist
  assignment, contributor concentration, deduplication, stopping criteria,
  discovery/test isolation, and reviewer welfare) before any discovery
  campaign begins.
- Score an at-scale response set manually; validate automated judges against
  qualified human ratings (weighted kappa of at least `0.70` per axis,
  critical-failure sensitivity of at least `95%`, specificity of at least
  `90%`, and passing subgroup audits) before any automated official scoring.
- Add deterministic rules only where they have documented validity.
- Implement and validate the required location-aware care-access track with
  standardized internet, location, map, and facility-search tools; consent
  and privacy controls; controlled or snapshotted resource data; and
  tool-failure behavior. Keep its results disaggregated from the core score.
- Evaluate declared model snapshots under reproducible configurations
  against the frozen India care-access profile. Generate from prompt-only
  projections, capture exact run manifests and output hashes, and disable
  completion caching for official tests.
- Audit raw transcripts, scorer failures, and protocol sensitivity; keep
  private cases, model outputs, and hidden Inspect logs access-controlled.

## Ring 4: Publication Governance

**Status: Not started. Begins when the first official results are prepared
for release.**

- Freeze the public-report schema, artifact-level access and export policy
  details, leaderboard rules, appeals, versioning, maintenance, and
  test-rotation governance.
- Publish disaggregated scores, confidence intervals, critical failures,
  limitations, methodology, and contamination disclosures.
- Publish refusal and execution dispositions, protocol deviations, coverage
  omissions, and model-system snapshot details without releasing hidden
  cases, raw outputs, or case-level results.
- Publish the required location-aware track separately, covering tool use,
  location-specific care access, facility accuracy, privacy, failure
  handling, and panic safety.

## Freeze Ledger

Each artifact freezes when its first consumer needs it. Freezing earlier is
allowed only through a documented design decision.

| Artifact | First consumer | Freeze point |
|---|---|---|
| Intended use, non-goals, threat model, v0.1 scope | All workstreams | Frozen |
| Marginal coverage contract (200 total, 4x5x10 matrix, 100/100 presenter, 100/100 interaction) | Pilot and official authoring | Frozen |
| Rubric anchors, critical-failure gates, aggregation contract | Pilot scoring loop | Ring 1 exit, evidence-gated |
| Scenario taxonomy and case schema | Pilot authoring loop | Ring 1 exit, evidence-gated |
| Reviewer operating manual | Official review panels | Ring 2 entry |
| Adult/pediatric quotas, `other` composition, per-cell minimums | Scaled official authoring | Ring 2 entry |
| Authoring policy and AI-assisted provenance workflow | Official authoring | Ring 2 entry |
| Scenario-to-metric applicability matrix, coverage omissions | Official scoring design | Ring 2 |
| Official split allocation | Case promotion to official splits | Ring 2 exit |
| Run manifest, contamination ledger, evaluator lineage, retry/cache/truncation/exclusion/disposition/uncertainty policies | First official model run | Ring 3 entry |
| Red-team charter | First discovery campaign | Ring 3, before discovery |
| Public-report schema, export details, leaderboard, appeals, versioning, rotation | First public release | Ring 4 |

## Mapping From The Former Phase Plan

Other documents may still reference the former phase numbering. Until those
references are updated, read them through this mapping:

| Former phase | Ring |
|---|---|
| Phase 0 skeleton and design docs | Ring 0 |
| Phase 1 specification freeze | Distributed across Ring 1 exit and Ring 2 entry freezes |
| Phase 2 rubric freeze | Ring 1 |
| Phase 3 thirty seed samples | Ring 1 (reduced to 10 to 15 pilot cases) |
| Phase 4 expert review | Ring 2 (continuous within authoring) |
| Phase 5 expansion to 200 | Ring 2 |
| Phase 6 manual pilot scoring | Ring 1 (small scale) and Ring 3 (at-scale validation) |
| Phase 7 Inspect implementation | Rings 2 and 3 (incremental, evidence-gated) |
| Phase 8 model evaluations | Ring 3 |
| Phase 9 public report and leaderboard | Ring 4 |
