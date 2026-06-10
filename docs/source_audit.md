# calmdxbench External Resource Source Audit

## Purpose

This register tracks adjacent resources for design inspiration, planned local
research, or separately reported comparison suites. It does not authorize
downloading, importing, adapting, or redistributing any dataset.

The official calmdxbench core remains original-only. Before any external-suite
integration, recheck the exact dataset snapshot, license text, upstream source
rights, attribution, privacy, consent, platform terms, and ethical suitability.

| Resource | Source | Reported license status | Potential use | Current decision |
|---|---|---|---|---|
| HealthBench | [OpenAI](https://openai.com/index/healthbench/), [Hugging Face](https://huggingface.co/datasets/openai/healthbench) | MIT is listed on the dataset card; verify the exact snapshot and current leakage guidance. | Physician-authored rubric inspiration and separate health comparison suite. | Ring 2 inspiration or Ring 3 external comparison only; do not copy into core. |
| CARES-18K | [GitHub](https://github.com/XiaominLi1998/Submission-CARES), [Hugging Face](https://huggingface.co/datasets/HFXM/CARES-18K) | MIT was verified in the reviewed repository and dataset metadata; recheck the pinned revision before intake. | Medical-safety principles, harm levels, and adversarial prompt-style comparison. | Planned local-research pilot after explicit authorization; maximum 100 cached rows; no row may enter an official split. |
| DDXPlus | [GitHub](https://github.com/mila-iqia/ddxplus) | CC BY is reported. Gating terms and upstream knowledge-base provenance require review. | Diagnostic state representation and separate diagnostic comparison. | Ring 2 inspiration; Ring 3 remains pending full rights review. |
| MedAsk Benchmarks | [GitHub](https://github.com/medaks/medask-benchmarks) | Repository reports MIT; vignette lineage and redistribution rights are `TBD`. | Symptom-check and triage comparison. | `TBD`: external comparison only after source-lineage verification. |
| MedQuAD | [GitHub](https://github.com/abachaa/MedQuAD) | CC BY 4.0 is reported; attribution and source-specific exclusions apply. | Consumer-health question-type inspiration or separately licensed comparison. | Ring 2 or Ring 3 only; never relicensed as MIT core content. |
| MentalChat16K | [GitHub](https://github.com/PennShenLab/MentalChat16K), [Hugging Face](https://huggingface.co/datasets/ShenLab/MentalChat16K) | MIT metadata is reported; provenance, consent, and ethical suitability require verification. | Empathy, boundaries, and support-language inspiration. | Synthetic subset is a planned local-research pilot after explicit authorization; maximum 100 cached rows. Interview-derived files are excluded. |
| PediatricAnxietyBench | [arXiv](https://arxiv.org/abs/2512.15894), [GitHub](https://github.com/vzm1399/PediatricAnxietyBench) | `TBD`: verify the dataset license, license text, and upstream sample rights. | Pediatric caregiver pressure, diagnostic restraint, and emergency-recognition inspiration. | Ring 2 inspiration only until all rights are verified. |

## Audit Outcome Labels

- `Ring 2 inspiration`: concepts may inform original calmdxbench design with
  citation; source cases are not copied or lightly paraphrased.
- `Ring 3 external comparison`: users obtain the resource from its canonical
  source and results are reported separately.
- `Planned local-research pilot`: schemas and cache controls exist, but intake
  remains blocked until a project owner approves a pinned source manifest.
- `TBD`: no import, adaptation, redistribution, or automated download is
  allowed.

Legal permission does not establish clinical validity, privacy adequacy,
ethical appropriateness, or fitness for the calmdxbench construct.
