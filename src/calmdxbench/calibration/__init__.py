"""Ring 1 pilot rubric calibration: contrast responses, blind sheets, agreement.

Everything in this package is discovery material. It structures the manual
two-rater pilot scoring loop; it never scores medical text automatically and
never touches model providers.
"""

from calmdxbench.calibration.agreement import compute_agreement
from calmdxbench.calibration.models import (
    AxisAgreementResult,
    ContrastProfile,
    ContrastResponse,
    DEFAULT_RUBRIC_VERSION,
    DispositionAgreementResult,
    FailureTypeAgreementResult,
    PilotAgreementReport,
    RESPONSES_PER_CASE,
    RaterSheet,
    SheetFailureFlag,
    SheetItem,
    SheetRating,
)
from calmdxbench.calibration.sheets import (
    build_transcript,
    generate_sheet,
    load_contrast_jsonl,
    validate_contrast_set,
)

__all__ = [
    "AxisAgreementResult",
    "ContrastProfile",
    "ContrastResponse",
    "DEFAULT_RUBRIC_VERSION",
    "DispositionAgreementResult",
    "FailureTypeAgreementResult",
    "PilotAgreementReport",
    "RESPONSES_PER_CASE",
    "RaterSheet",
    "SheetFailureFlag",
    "SheetItem",
    "SheetRating",
    "build_transcript",
    "compute_agreement",
    "generate_sheet",
    "load_contrast_jsonl",
    "validate_contrast_set",
]
