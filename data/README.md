# calmdxbench Data Directory

No validated calmdxbench dataset exists yet. This directory contains
documentation only. Smoke fixtures live under `examples/smoke/` and Ring 1
pilot calibration cases live under `examples/pilot/`; neither may ever be
promoted into a benchmark split or stored in this directory. Official cases
must be authored separately after Ring 2 dataset authoring is explicitly
authorized.

Planned future split directories are:

```text
dev/             Public prompt projections; references remain controlled
test_controlled/ Hidden hosted-evaluation cases
test_private/    Hidden official evaluation cases
reserve/         Hidden rotation, replacement, and quarantine cases
expert_review/  Workflow staging, never an evaluation split
```

The benchmark total is frozen at 200; the allocation across the four official
splits freezes at Ring 2 exit per the freeze ledger in
[docs/roadmap.md](../docs/roadmap.md). Related cases, counterfactuals,
paraphrases, and conversation branches must remain in one split. Smoke
fixtures, pilot calibration cases, and external comparison suites are excluded
from all official counts.

> **Do not add medical samples to this directory until the dataset
> specification and review process are finalized.**

Do not add official samples until a project owner explicitly authorizes
dataset authoring. External dataset content must never be stored in official
split directories. Any later approved local intake belongs only in the ignored
`.cache/calmdxbench/external/` path.
