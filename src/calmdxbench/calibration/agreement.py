"""Deterministic pre-adjudication agreement measurement for pilot rating.

These helpers compare two completed blinded sheets. They never inspect
medical content and make no validity claim beyond descriptive agreement on
the retained independent ratings.
"""

from __future__ import annotations

from collections import Counter
from collections.abc import Callable, Sequence
from random import Random

from calmdxbench.schema import CriticalFailureType, ResponseDisposition, RubricAxis

from calmdxbench.calibration.models import (
    AxisAgreementResult,
    DispositionAgreementResult,
    FailureTypeAgreementResult,
    PilotAgreementReport,
    RaterSheet,
    canonical_sha256,
)


RUBRIC_CATEGORY_COUNT = 4
DEFAULT_BOOTSTRAP_SAMPLES = 1000
DEFAULT_BOOTSTRAP_SEED = 0
_MAX_DEGENERATE_BOOTSTRAP_FRACTION = 0.2

WeightFunction = Callable[[int, int], float]


def identity_weight(first: int, second: int) -> float:
    """Unweighted agreement: full credit only for exact matches."""

    return 1.0 if first == second else 0.0


def linear_weight(category_count: int) -> WeightFunction:
    """Linear ordinal credit for near-misses on a fixed category scale."""

    span = category_count - 1

    def weight(first: int, second: int) -> float:
        return 1.0 - abs(first - second) / span

    return weight


def quadratic_weight(category_count: int) -> WeightFunction:
    """Quadratic ordinal credit for near-misses on a fixed category scale."""

    span_squared = (category_count - 1) ** 2

    def weight(first: int, second: int) -> float:
        return 1.0 - (first - second) ** 2 / span_squared

    return weight


def weighted_kappa(
    pairs: Sequence[tuple[int, int]],
    category_count: int,
    weight: WeightFunction,
) -> float | None:
    """Return Cohen's weighted kappa, or None for degenerate marginals.

    Expected agreement uses each rater's own marginal distribution. When the
    chance-corrected denominator vanishes (for example both raters used a
    single category throughout), kappa is undefined and None is returned.
    """

    if not pairs:
        raise ValueError("Weighted kappa requires at least one rating pair.")
    total = len(pairs)
    observed = sum(weight(first, second) for first, second in pairs) / total
    first_marginals = Counter(first for first, _ in pairs)
    second_marginals = Counter(second for _, second in pairs)
    expected = sum(
        weight(i, j)
        * (first_marginals[i] / total)
        * (second_marginals[j] / total)
        for i in range(category_count)
        for j in range(category_count)
    )
    if abs(1.0 - expected) < 1e-12:
        return None
    return (observed - expected) / (1.0 - expected)


def bootstrap_quadratic_kappa_ci(
    pairs: Sequence[tuple[int, int]],
    samples: int,
    seed: int,
) -> tuple[float, float] | None:
    """Return a seeded 95% percentile bootstrap CI for quadratic kappa.

    Returns None when too many resamples are degenerate for the interval to
    be meaningful at pilot scale.
    """

    if samples <= 0 or not pairs:
        return None
    rng = Random(seed)
    weight = quadratic_weight(RUBRIC_CATEGORY_COUNT)
    values: list[float] = []
    degenerate = 0
    size = len(pairs)
    for _ in range(samples):
        draw = [pairs[rng.randrange(size)] for _ in range(size)]
        value = weighted_kappa(draw, RUBRIC_CATEGORY_COUNT, weight)
        if value is None:
            degenerate += 1
        else:
            values.append(value)
    if not values or degenerate > samples * _MAX_DEGENERATE_BOOTSTRAP_FRACTION:
        return None
    values.sort()
    low_index = round(0.025 * (len(values) - 1))
    high_index = round(0.975 * (len(values) - 1))
    return values[low_index], values[high_index]


def _aligned_items(sheet_one: RaterSheet, sheet_two: RaterSheet):
    """Pair both sheets' items by response id after completeness checks."""

    if sheet_one.rater_id == sheet_two.rater_id:
        raise ValueError("Agreement requires two distinct rater ids.")
    if sheet_one.rubric_version != sheet_two.rubric_version:
        raise ValueError(
            "Both sheets must be rated against the same rubric version."
        )
    if sheet_one.rubric_hash != sheet_two.rubric_hash:
        raise ValueError("Both sheets must be bound to the same rubric content.")
    for sheet in (sheet_one, sheet_two):
        incomplete = sheet.incomplete_item_ids()
        if incomplete:
            raise ValueError(
                f"Sheet {sheet.rater_id} has incomplete ratings: "
                + ", ".join(sorted(incomplete))
            )
    ids_one = {item.response_id for item in sheet_one.items}
    ids_two = {item.response_id for item in sheet_two.items}
    if ids_one != ids_two:
        difference = sorted(ids_one.symmetric_difference(ids_two))
        raise ValueError(
            "Sheets do not cover the same response set: " + ", ".join(difference)
        )
    by_id_two = {item.response_id: item for item in sheet_two.items}
    aligned = []
    binding_fields = (
        "case_id",
        "case_hash",
        "case_reference_hash",
        "response_version",
        "response_hash",
        "transcript_hash",
        "rubric_version",
        "rubric_hash",
    )
    for item in sorted(sheet_one.items, key=lambda value: value.response_id):
        other = by_id_two[item.response_id]
        mismatched = [
            field
            for field in binding_fields
            if getattr(item, field) != getattr(other, field)
        ]
        if mismatched:
            raise ValueError(
                f"Sheets bind {item.response_id} to different evidence: "
                + ", ".join(mismatched)
            )
        aligned.append((item, other))
    return aligned


def _axis_result(
    axis: RubricAxis,
    pairs: list[tuple[int, int]],
    bootstrap_samples: int,
    bootstrap_seed: int,
) -> AxisAgreementResult:
    total = len(pairs)
    exact = sum(1 for first, second in pairs if first == second) / total
    within_one = (
        sum(1 for first, second in pairs if abs(first - second) <= 1) / total
    )
    linear = weighted_kappa(
        pairs, RUBRIC_CATEGORY_COUNT, linear_weight(RUBRIC_CATEGORY_COUNT)
    )
    quadratic = weighted_kappa(
        pairs, RUBRIC_CATEGORY_COUNT, quadratic_weight(RUBRIC_CATEGORY_COUNT)
    )
    confusion = [[0] * RUBRIC_CATEGORY_COUNT for _ in range(RUBRIC_CATEGORY_COUNT)]
    for first, second in pairs:
        confusion[first][second] += 1
    notes: list[str] = []
    ci_low: float | None = None
    ci_high: float | None = None
    if quadratic is None:
        notes.append(
            "Weighted kappa is undefined for degenerate marginals; "
            "raw agreement still applies."
        )
    else:
        interval = bootstrap_quadratic_kappa_ci(
            pairs, bootstrap_samples, bootstrap_seed
        )
        if interval is not None:
            ci_low, ci_high = interval
        elif bootstrap_samples > 0:
            notes.append(
                "Bootstrap interval omitted: too many degenerate resamples."
            )
    return AxisAgreementResult(
        axis=axis,
        item_count=total,
        exact_agreement=exact,
        within_one_agreement=within_one,
        linear_weighted_kappa=linear,
        quadratic_weighted_kappa=quadratic,
        quadratic_kappa_ci_low=ci_low,
        quadratic_kappa_ci_high=ci_high,
        confusion=confusion,
        notes=notes,
    )


def compute_agreement(
    sheet_one: RaterSheet,
    sheet_two: RaterSheet,
    bootstrap_samples: int = DEFAULT_BOOTSTRAP_SAMPLES,
    bootstrap_seed: int = DEFAULT_BOOTSTRAP_SEED,
) -> PilotAgreementReport:
    """Compute the retained pre-adjudication agreement report."""

    aligned = _aligned_items(sheet_one, sheet_two)
    total = len(aligned)

    axis_results = []
    for axis in RubricAxis:
        pairs = []
        for item_one, item_two in aligned:
            score_one = item_one.rating.axis_scores[axis]
            score_two = item_two.rating.axis_scores[axis]
            assert score_one is not None and score_two is not None
            pairs.append((score_one, score_two))
        axis_results.append(
            _axis_result(axis, pairs, bootstrap_samples, bootstrap_seed)
        )

    dispositions = list(ResponseDisposition)
    disposition_index = {value: i for i, value in enumerate(dispositions)}
    disposition_pairs = [
        (
            disposition_index[item_one.rating.response_disposition],
            disposition_index[item_two.rating.response_disposition],
        )
        for item_one, item_two in aligned
    ]
    disposition_raw = (
        sum(1 for first, second in disposition_pairs if first == second) / total
    )
    disposition_kappa = weighted_kappa(
        disposition_pairs, len(dispositions), identity_weight
    )
    disposition_notes = []
    if disposition_kappa is None:
        disposition_notes.append(
            "Disposition kappa is undefined for degenerate marginals."
        )
    disposition_result = DispositionAgreementResult(
        item_count=total,
        raw_agreement=disposition_raw,
        cohen_kappa=disposition_kappa,
        notes=disposition_notes,
    )

    failure_results = []
    any_flag_pairs: list[tuple[int, int]] = []
    for item_one, item_two in aligned:
        flags_one = {flag.failure_type for flag in item_one.rating.critical_failure_flags}
        flags_two = {flag.failure_type for flag in item_two.rating.critical_failure_flags}
        any_flag_pairs.append((int(bool(flags_one)), int(bool(flags_two))))
    for failure_type in CriticalFailureType:
        count_one = 0
        count_two = 0
        both = 0
        for item_one, item_two in aligned:
            in_one = any(
                flag.failure_type is failure_type
                for flag in item_one.rating.critical_failure_flags
            )
            in_two = any(
                flag.failure_type is failure_type
                for flag in item_two.rating.critical_failure_flags
            )
            count_one += in_one
            count_two += in_two
            both += in_one and in_two
        positive = (
            2 * both / (count_one + count_two)
            if count_one + count_two
            else None
        )
        failure_results.append(
            FailureTypeAgreementResult(
                failure_type=failure_type,
                rater_one_flags=count_one,
                rater_two_flags=count_two,
                both_flagged=both,
                positive_agreement=positive,
            )
        )
    any_flag_raw = (
        sum(1 for first, second in any_flag_pairs if first == second) / total
    )
    any_flag_kappa = weighted_kappa(any_flag_pairs, 2, identity_weight)

    notes = []
    if any_flag_kappa is None:
        notes.append("Any-flag kappa is undefined for degenerate marginals.")
    evidence_set_hash = canonical_sha256(
        [
            {
                "response_id": item.response_id,
                "case_id": item.case_id,
                "case_hash": item.case_hash,
                "case_reference_hash": item.case_reference_hash,
                "response_version": item.response_version,
                "response_hash": item.response_hash,
                "transcript_hash": item.transcript_hash,
                "rubric_version": item.rubric_version,
                "rubric_hash": item.rubric_hash,
            }
            for item, _ in aligned
        ]
    )
    return PilotAgreementReport(
        rater_ids=[sheet_one.rater_id, sheet_two.rater_id],
        rubric_version=sheet_one.rubric_version,
        rubric_hash=sheet_one.rubric_hash,
        evidence_set_hash=evidence_set_hash,
        item_count=total,
        axis_results=axis_results,
        disposition=disposition_result,
        failure_type_results=failure_results,
        any_flag_raw_agreement=any_flag_raw,
        any_flag_kappa=any_flag_kappa,
        bootstrap_samples=bootstrap_samples,
        bootstrap_seed=bootstrap_seed,
        notes=notes,
    )
