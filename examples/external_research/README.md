# calmdxbench External Research Templates

This directory contains governance templates only. It contains no downloaded
dataset rows, excerpts, transformed samples, medical cases, or official
calmdxbench records.

The planned first pilot sources are CARES-18K and only the synthetic subset of
MentalChat16K. Intake is not currently authorized.

If local intake is later approved:

- Pin the exact source revision and verify its license.
- Keep at most 100 deterministically selected rows per source by default.
- Store rows only under `.cache/calmdxbench/external/`.
- Never commit raw rows or source-derived drafts.
- Use separate source-analyst, source-blind-author, and provenance-review
  executions.
- Require human provenance and expert approval before official promotion.

The template in this directory is intentionally incomplete and cannot be used
as download authorization.
