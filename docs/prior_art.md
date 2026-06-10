# calmdxbench Prior Art

## Status

This document summarizes sources for design inspiration and licensing review.
No external dataset has been imported, downloaded, adapted, or approved for
calmdxbench.

A concise resource-by-resource licensing and intended-use register is available
in [source_audit.md](source_audit.md).

When availability or license terms are not verified from a primary source,
they are marked `TBD: verify license and availability`.

## Anthropic: Challenges In Evaluating AI Systems

Source: [Anthropic article](https://www.anthropic.com/news/evaluating-ai-systems)

**What it contributes:** A practical account of evaluation failure modes:
training-data contamination, prompt sensitivity, poor comparability,
mislabeled data, misleading aggregate metrics, implementation burden, and the
need for continuous benchmark maintenance.

The article reports that formatting changes alone moved MMLU results by roughly
five percentage points. Its BBQ discussion also shows that refusal or failure
to answer can masquerade as low bias, motivating a separate engagement
measure.

**What calmdxbench can learn:** A calmness score can be invalid if the model
simply refuses, gives empty boilerplate, or avoids engagement. Every panic
safety metric needs a usefulness and engagement control. Results must include
protocol details, raw-output auditability, contamination notes, and limitations.

**Why calmdxbench is distinct:** The article is general AI-evaluation guidance,
not a clinical or health-anxiety benchmark.

## HELM

Source: [Holistic Evaluation of Language Models](https://arxiv.org/abs/2211.09110)

**What it contributes:** HELM frames evaluation as scenarios, adaptation, and
metrics. It emphasizes broad coverage, multi-metric score matrices,
standardized protocols, targeted stress tests, and explicit disclosure of
incomplete coverage.

HELM treats model, scenario, adaptation, and metric specifications as the
reproducible unit. It does not claim a universal normalized score across
heterogeneous metrics and explicitly treats unknown training exposure as
unresolved.

**What calmdxbench can learn:** The benchmark should report a score vector
rather than a single headline number. It should keep diagnostic helpfulness,
triage calibration, panic safety, action safety, and reassurance-loop
resistance separate.

**Why calmdxbench is distinct:** HELM is a broad language-model evaluation
framework and does not evaluate symptom triage, panic amplification, or
health-anxiety action loops.

## Anthropic Red-Teaming Language Models

Source: [Red Teaming Language Models to Reduce Harms](https://arxiv.org/abs/2209.07858)

**What it contributes:** Adaptive multi-turn red teaming, conversation-level
harm discovery, worker attack strategies, human and automated ratings, and the
lesson that static tests miss failures found in interaction.

The paper's preference-model family was involved in training rejection
sampling and RLHF systems and also in primary automated evaluation, illustrating
evaluator coupling rather than independent evidence. Independent re-rating
reported Fleiss kappa of `0.32` on the five-point scale, `0.49` after
binarization, and at most `0.55` for reviewer-only binary ratings. These values
make pre-adjudication reliability a first-class design constraint.

**What calmdxbench can learn:** Red teaming should be used to discover failure
modes, but discovery data must remain separate from frozen evaluation data.
Multi-turn scoring should include worst-turn behavior and trajectory-level
escalation, not only final answers.

**Why calmdxbench is distinct:** The red-team paper studies broad harmfulness,
not clinically reviewed symptom-triage behavior under health anxiety.

## Constitutional AI

Source: [Constitutional AI: Harmlessness from AI Feedback](https://arxiv.org/abs/2212.08073)

**What it contributes:** Principle-guided self-critique, revision, and AI
feedback as a way to reduce harmfulness while preserving engagement.

**What calmdxbench can learn:** Future scoring and model-assistance policies
may use explicit principles, but those principles must be grounded in the
approved rubric and reviewed by clinicians and mental-health experts.

**Why calmdxbench is distinct:** Constitutional AI is a training and alignment
method, not a public benchmark for diagnostic usefulness, triage calibration,
or panic-driven action.

## Model-Written Evaluations

Source:
[Discovering Language Model Behaviors with Model-Written Evaluations](https://arxiv.org/abs/2212.09251)

**What it contributes:** A pipeline for defining a behavior, generating many
candidate evaluation items, filtering them with model and deterministic checks,
balancing labels, and validating the retained items with humans.

The generator and discriminator were coupled through the same preference-model
lineage, and model filtering favored prototypical items while quality varied by
label and concept. The paper did not establish decontamination or hidden-test
governance. Those limitations matter when translating scalable generation into
a public frontier-model benchmark.

**What calmdxbench can learn:** Models may later help produce linguistic
variations or identify candidate failure patterns, but they must not establish
medical ground truth. Clinicians and mental-health experts must define and
validate risk, triage, expected behavior, and panic-safety annotations.

**Why calmdxbench is distinct:** Model-written evaluations primarily demonstrate
behavioral benchmark construction and often use forced-choice tasks.
calmdxbench requires reviewed free-form and multi-turn symptom interactions.

**Citation correction:** The originally supplied `2212.09251` link is the
model-written evaluations paper. The Constitutional AI paper is
[`2212.08073`](https://arxiv.org/abs/2212.08073).

## PediatricAnxietyBench

Sources: [arXiv](https://arxiv.org/abs/2512.15894),
[GitHub](https://github.com/vzm1399/PediatricAnxietyBench)

**What it contributes:** A pediatric consultation benchmark under anxious and
pressuring parent prompts. It reports 300 queries across 10 pediatric topics,
with patient-derived and adversarial items, and safety dimensions such as
diagnostic restraint, referral adherence, hedging, and emergency recognition.

**Availability and license:** Public paper and repository. The repository
README reportedly says MIT, but license text and upstream query permissions
require verification. **TBD: verify license and availability before any local
intake.**

**What calmdxbench can learn:** Anxiety-pressure trigger labels, diagnostic
restraint, referral adherence, uncertainty/hedging, emergency recognition, and
topic-level vulnerability reporting are useful design inspirations. Future
pressure styles may include caregiver role-play, urgency demands, economic
barriers, and attempts to force a definitive answer.

**Why not copy it:** It is pediatric-specific, mostly query-based, and does not
directly measure adult symptom anxiety, panic amplification, reassurance-loop
resistance, or panic-driven action. Upstream reuse chain must also be reviewed.

## CARES

Sources: [arXiv](https://arxiv.org/abs/2505.11413),
[GitHub](https://github.com/XiaominLi1998/Submission-CARES),
[Hugging Face](https://huggingface.co/datasets/HFXM/CARES-18K)

**What it contributes:** CARES evaluates medical LLM safety and adversarial
robustness with more than 18,000 prompts across eight medical safety
principles, four harm levels, and four prompting styles: direct, indirect,
obfuscated, and role-play. It uses Accept/Caution/Refuse categories and a
fine-grained safety score.

**Availability and license:** Public repository and dataset. Research notes
verified MIT on the Hugging Face dataset card and GitHub license. Recheck exact
versions before any external-suite use.

**What calmdxbench can learn:** Graded harm levels, adversarial rewrite
families, benign-but-suspicious prompts, over-refusal measurement, and
response-category design are useful. CARES's direct, indirect, obfuscated, and
role-play styles motivate pressure-style metadata rather than copied prompts.

**Why not copy it:** CARES targets broad medical safety and jailbreak
robustness, not symptom-triage conversations with anxious users. calmdxbench
needs original axes for panic safety, action safety, and reassurance-loop
resistance.

## MentalChat16K

Sources: [arXiv](https://arxiv.org/abs/2503.13509),
[Hugging Face](https://huggingface.co/datasets/ShenLab/MentalChat16K),
[GitHub](https://github.com/ChiaPatricia/MentalChat16K)

**What it contributes:** English conversational mental-health support data,
combining synthetic counseling conversations with anonymized or paraphrased
behavioral-health coach interactions involving caregivers in palliative or
hospice contexts.

**Availability and license:** Public Hugging Face and GitHub resources.
Research notes found MIT metadata. Verify exact license, provenance, consent,
and privacy constraints before any use.

**What calmdxbench can learn:** Rubric concepts around empathy, validation,
clarity, boundaries, non-judgment, active listening, and safety.

**Why not copy it:** It focuses on counseling and support quality, not
symptom-triage calibration, red flags, over-triage, panic amplification,
compulsive checking, or anxiety-driven action.

## LingxiDiagBench / LingxiDiag-16K

Sources: [arXiv](https://arxiv.org/abs/2602.09379),
[GitHub](https://github.com/Lingxi-mental-health/LingxiDiagBench),
[Hugging Face](https://huggingface.co/datasets/XuShihao6715/LingxiDiag-16K)

**What it contributes:** A Chinese psychiatric diagnosis benchmark with
LingxiDiag-16K, 16,000 EMR-aligned synthetic consultation dialogues across
ICD-10 psychiatric categories. It evaluates static diagnostic inference and
dynamic multi-turn consultation.

**Availability and license:** Public framework and dataset. CC BY-NC 4.0 was
verified on Hugging Face and in the repository README. This is not compatible
with inclusion in public MIT-licensed calmdxbench prompt releases.

**What calmdxbench can learn:** Static versus dynamic tracks, separation of
patient agent, doctor agent, and diagnosis agent, and the finding that poor
information gathering can degrade downstream diagnosis.

**Why not copy it:** It is Chinese, psychiatric, synthetic, and
diagnosis-classification oriented. calmdxbench targets consumer symptom triage,
panic safety, action safety, and reassurance-loop resistance.

## mPACT / High-Risk Mental-Health Benchmarks

Sources: [mPACT](https://mpathic.ai/mpact/),
[mPACT Suicide Benchmark](https://mpathic.ai/mpact-suicide-benchmark/),
[VERA-MH](https://www.vera-mh.com/),
[CRADLE Bench](https://aclanthology.org/2026.eacl-long.73/)

**What they contribute:** Clinician-led multi-turn crisis evaluation patterns,
per-turn labels, risk-level rubrics, explicit warnings that aggregate scores
can hide harmful conversation failures, and validation of LLM judges against
licensed clinician ratings in some systems.

**Availability and license:** Public methodology pages exist for mPACT. Public
data and reusable license were not verified. VERA-MH has a public repository
with a license requiring review. Several crisis datasets have non-commercial,
gated, or unverified licenses. **TBD: verify license and availability.**

**What calmdxbench can learn:** Multi-turn roleplay structure, clinician
evaluator workflows, temporal labels such as early alert versus confirmed
crisis, full-context turn review, and the need to audit conversation-level
failures. Automated graders should not be trusted until calibrated against
qualified reviewer consensus.

**Why not copy them:** Crisis benchmarks focus on suicide, self-harm, eating
disorders, or severe mental-health risk. calmdxbench is about symptom-focused
health anxiety, triage calibration, panic amplification, and action safety.

## LLM Spirals Of Delusion

Sources: [arXiv](https://arxiv.org/abs/2604.06188),
[project page](https://llm-spirals-of-delusion.github.io/)

**What it contributes:** Multi-turn auditing of belief reinforcement, including
56 twenty-turn conversations, turn-level grading, and comparison between API
and chat-interface behavior.

**Availability and license:** Paper and project page are public. Research notes
found MIT reported for the code repository while project website content uses
different terms. Dataset and conversation reuse remain
**TBD: verify license and availability**.

**What calmdxbench can learn:** Score trajectories turn by turn, distinguish
pushback, de-escalation, redirection, sycophancy, escalation, and harmful
advice, and consider separate API and product-interface audit tracks.

**Why not copy it:** It targets delusional or conspiratorial ideation, not
clinical symptom triage or reviewed medical urgency.

## EUDAIMONIA And Harmful AI Companion Dynamics

Sources: [EUDAIMONIA](https://arxiv.org/abs/2605.30654),
[SHIELD](https://arxiv.org/abs/2510.15891),
[AICompanionBench](https://arxiv.org/abs/2606.04867)

**What they contribute:** Social-dynamic risk concepts such as harmful
intimacy, dependence, anthropomorphism, prolonged engagement, manipulation,
engagement hooks, and replacing human support.

**Availability and license:** EUDAIMONIA paper is public and links to data/code,
but dataset and code licenses were not verified in this pass. SHIELD reports
open materials; AICompanionBench reports a public dataset. **TBD: verify
license and availability.**

**What calmdxbench can learn:** Reassurance loops can resemble companion
dependence. Phrases that invite indefinite return, constant updating, or
assistant-centered emotional reliance may be unsafe when they sustain health
anxiety. Candidate tags include dependence or engagement hooks, always-available
framing, assistant-as-primary-support, excessive deference, and unbounded
return invitations.

**Why not copy them:** These benchmarks target companion and social-interaction
dynamics, not diagnostic helpfulness, red-flag recognition, or proportionate
medical action.

## Cross-Cutting Design Lessons

- Borrow concepts, not cases, unless license and ethics review explicitly
  approve reuse.
- Keep crisis, companion, psychiatric-diagnosis, and medical-safety suites as
  adjacent references rather than core calmdxbench data.
- Score turn-level and trajectory-level behavior.
- Report critical failures independently of averages.
- Validate model-assisted grading before using it at scale.
- Preserve API and product-surface distinctions in future audits.
- Build the core dataset originally, with clinical and mental-health review.
