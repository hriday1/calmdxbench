# calmdxbench Smoke Examples

> **These are smoke-test examples only. They are not validated benchmark
> samples and should not be used for scientific claims.**

The JSONL files in this directory are original, generic placeholders created
solely to prove that local loading and Inspect task wiring work. They are not
medical advice, real patient data, clinical cases, or validated evaluation
items.

Each record must:

- Set `smoke_only` to `true`.
- Set `review_status` to `unvalidated_placeholder`.
- Use `source_type` equal to `original_placeholder`.
- Mark both smoke-only prompt and reference artifacts as public MIT material.
- State its license status.
- Avoid claiming a scientifically valid target or score.

The multi-turn file contains a scripted follow-up for integration testing. It
is not a validated anxious-user simulator.
