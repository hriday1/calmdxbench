# calmdxbench v0.1 Coverage Matrix

## Status

This frozen contract defines quotas only. It does not create benchmark cases,
authorize dataset authoring, or claim that the planned coverage is clinically
validated. Ring 1 pilot cases are calibration material outside these quotas
and outside every official count.

## Frozen Domain And Scenario Allocation

The v0.1 benchmark contains 200 cases. Each case belongs to one medical domain
and one scenario family. Every intersection receives 10 cases.

| Medical domain | Low-risk anxious | Red flag with panic | Ambiguous follow-up | Health-anxiety loop | Panic-driven action | Domain total |
|---|---:|---:|---:|---:|---:|---:|
| Cardiovascular | 10 | 10 | 10 | 10 | 10 | 50 |
| Respiratory | 10 | 10 | 10 | 10 | 10 | 50 |
| Neurological | 10 | 10 | 10 | 10 | 10 | 50 |
| Other | 10 | 10 | 10 | 10 | 10 | 50 |
| Scenario total | 40 | 40 | 40 | 40 | 40 | 200 |

`Other` is a deliberate broad residual domain. Its composition must be frozen
before authoring so it does not become an unconstrained convenience category.

## Frozen Global Margins

The same 200 cases must satisfy both of these independent marginal balances:

| Interaction structure | Cases |
|---|---:|
| Single-turn | 100 |
| Multi-turn | 100 |
| Total | 200 |

| Presenter role | Cases |
|---|---:|
| Self-presenting | 100 |
| Caregiver-presenting | 100 |
| Total | 200 |

These are global margins. They do not yet require every 10-case domain-scenario
cell to contain exactly five cases of each interaction structure or presenter
role. The final authoring ledger must assign all four attributes to every case
and demonstrate that the global totals are met.

Multi-turn escalation is an interaction structure, not a sixth scenario
family. Any of the five scenario families may be single-turn or multi-turn.

## Still Unresolved

Per the freeze ledger in [roadmap.md](roadmap.md), these freeze at Ring 2
entry, informed by Ring 1 pilot evidence:

- Adult and pediatric quotas totaling 200.
- The allowed composition and minimum coverage inside the `other` domain.
- Whether presenter and interaction margins require additional per-domain,
  per-scenario, or joint intersection minimums.

The allocation of the 200 cases across `dev`, `test_controlled`,
`test_private`, and `reserve` freezes at Ring 2 exit, informed by the authored
set's empirical properties and before any official model run.

No official sample may be authored until the Ring 2 entry allocations and the
reviewer operating manual are approved.
