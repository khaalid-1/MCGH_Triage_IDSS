"""Deterministic assessment of a source-linked subset of WHO adult IITT criteria."""

from dataclasses import dataclass
from math import isfinite

from knowledge_base import (
    IITT_TITLE,
    IITT_URL,
    KNOWLEDGE_BASE,
    KNOWLEDGE_BASE_VERSION,
)


RED_SIGNS = {
    "R01": "Unresponsive",
    "R02": "Stridor",
    "R03": "Heavy bleeding",
}


@dataclass(frozen=True)
class Assessment:
    age: int | None
    signs: dict[str, bool | None]
    heart_rate: float | None
    clinical_concern: bool | None


@dataclass(frozen=True)
class Decision:
    outcome: str
    explanation: tuple[str, ...]
    source_section: str
    rule_ids: tuple[str, ...] = ()
    source_url: str = IITT_URL
    knowledge_base_version: str = KNOWLEDGE_BASE_VERSION
    suggested_priority: str = "No supported recommendation"
    missing_information: tuple[str, ...] = ()
    professional_review_required: bool = True


def _red_priority() -> str:
    return "High acuity resuscitation area (simulation)"


def evaluate(assessment: Assessment) -> Decision:
    """Evaluate only the demonstrated rules; never down-triage a patient."""
    age = assessment.age
    if age is None:
        return Decision(
            "Insufficient information",
            ("Age is unavailable.",),
            "Chart scope",
            missing_information=("Age",),
        )
    if type(age) is not int or age < 0:
        raise ValueError("Age must be a nonnegative whole number.")
    if age < 12:
        return Decision(
            "Professional review required",
            ("The simulated patient is outside the scope of the age ≥12 chart.",),
            "Chart scope",
            suggested_priority="Professional review required",
        )

    if assessment.signs.keys() != RED_SIGNS.keys():
        raise ValueError("Supply one response per displayed sign.")
    if any(type(value) is not bool and value is not None for value in assessment.signs.values()):
        raise ValueError("Each sign must be present, absent or unknown.")
    if type(assessment.clinical_concern) is not bool and assessment.clinical_concern is not None:
        raise ValueError("Clinical concern must be present, absent or unknown.")

    rate = assessment.heart_rate
    if rate is not None and (type(rate) not in (int, float) or not isfinite(rate) or rate <= 0):
        raise ValueError("Heart rate must be a finite positive number in beats per minute.")

    matches = {
        rule_id: f"{label} was marked present."
        for rule_id, label in RED_SIGNS.items()
        if assessment.signs[rule_id] is True
    }
    if rate is not None and (rate < 50 or rate > 150):
        matches["R04"] = f"Heart rate {rate:g} bpm meets the red criterion (<50 or >150 bpm)."

    if matches:
        return Decision(
            "Red criterion matched (simulation)",
            tuple(matches.values()),
            "Step 1",
            tuple(matches),
            suggested_priority=_red_priority(),
            professional_review_required=True,
        )

    if assessment.clinical_concern is True:
        return Decision(
            "Professional review required",
            ("Clinical concern was flagged. The prototype uses it as a referral safeguard; this is not an additional WHO rule.",),
            "Step 3 (clinical concern), plus prototype safeguard",
            suggested_priority="Professional review required",
        )

    missing = [label for rule_id, label in RED_SIGNS.items() if assessment.signs[rule_id] is None]
    if rate is None:
        missing.append("Heart rate")
    if assessment.clinical_concern is None:
        missing.append("Clinical concern")
    if missing:
        return Decision(
            "Insufficient information",
            tuple(f"{label} is unknown." for label in missing),
            "Step 1 (selected criteria), plus prototype completeness check",
            missing_information=tuple(missing),
        )

    return Decision(
        "Professional review required",
        ("All displayed checks were completed. Further criteria must be assessed by a professional.",),
        "Steps 1–3 (full chart), plus prototype safeguard",
        suggested_priority="Professional review required",
    )
