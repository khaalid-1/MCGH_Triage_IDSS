"""Versioned, source-linked rule metadata for the academic MCGH prototype."""

from dataclasses import dataclass


IITT_TITLE = "Interagency Integrated Triage Tool: Age ≥12"
IITT_URL = "https://cdn.who.int/media/docs/default-source/integrated-health-services-%28ihs%29/csy/iitt/iitt_adult.pdf"
KNOWLEDGE_BASE_VERSION = "mcgh-iitt12-subset-1.0"


@dataclass(frozen=True)
class Rule:
    rule_id: str
    description: str
    condition: str
    priority_outcome: str
    explanation: str
    source_reference: str
    source_url: str
    source_section: str
    version: str
    active: bool = True


KNOWLEDGE_BASE = (
    Rule(
        "R01",
        "Unresponsive patient",
        "Unresponsive is marked present",
        "High acuity resuscitation area (simulation)",
        "Unresponsive is a red criterion in the selected adult IITT Step 1 subset.",
        IITT_TITLE,
        IITT_URL,
        "Step 1 — Red criteria",
        KNOWLEDGE_BASE_VERSION,
    ),
    Rule(
        "R02",
        "Stridor",
        "Stridor is marked present",
        "High acuity resuscitation area (simulation)",
        "Stridor is a red criterion in the selected adult IITT Step 1 subset.",
        IITT_TITLE,
        IITT_URL,
        "Step 1 — Airway and breathing",
        KNOWLEDGE_BASE_VERSION,
    ),
    Rule(
        "R03",
        "Heavy bleeding",
        "Heavy bleeding is marked present",
        "High acuity resuscitation area (simulation)",
        "Heavy bleeding is a red criterion in the selected adult IITT Step 1 subset.",
        IITT_TITLE,
        IITT_URL,
        "Step 1 — Circulation",
        KNOWLEDGE_BASE_VERSION,
    ),
    Rule(
        "R04",
        "High-risk heart rate",
        "Heart rate is below 50 or above 150 beats per minute",
        "High acuity resuscitation area (simulation)",
        "The selected adult IITT Step 1 subset identifies HR <50 or >150 as a red criterion.",
        IITT_TITLE,
        IITT_URL,
        "Step 1 — Circulation",
        KNOWLEDGE_BASE_VERSION,
    ),
)


RULES_BY_ID = {rule.rule_id: rule for rule in KNOWLEDGE_BASE}
