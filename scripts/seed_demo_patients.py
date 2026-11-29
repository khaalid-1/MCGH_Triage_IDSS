"""Seed five linked simulated MCGH patients for classroom demonstration."""

import json
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
sys.path.insert(0, str(ROOT))

from knowledge_base import IITT_URL, KNOWLEDGE_BASE_VERSION
from storage import (
    ASSESSMENT_COLUMNS,
    PROFESSIONAL_COLUMNS,
    REGISTRATION_COLUMNS,
    REVIEW_COLUMNS,
    save_table,
)


patients = [
    {"patient_id": "MCGH-101", "age": 25, "presenting_concern": "Simulated unresponsiveness", "arrival_time": "2026-11-29 09:00:00", "review_status": "Reviewed", "suggested_priority": "High acuity resuscitation area (simulation)"},
    {"patient_id": "MCGH-102", "age": 31, "presenting_concern": "Simulated noisy breathing", "arrival_time": "2026-11-29 09:05:00", "review_status": "Reviewed", "suggested_priority": "High acuity resuscitation area (simulation)"},
    {"patient_id": "MCGH-103", "age": 45, "presenting_concern": "Simulated heavy bleeding", "arrival_time": "2026-11-29 09:10:00", "review_status": "Reviewed", "suggested_priority": "Professional review required"},
    {"patient_id": "MCGH-104", "age": 19, "presenting_concern": "Simulated fast heart rate", "arrival_time": "2026-11-29 09:15:00", "review_status": "Reviewed", "suggested_priority": "High acuity resuscitation area (simulation)"},
    {"patient_id": "MCGH-105", "age": 40, "presenting_concern": "Simulated general concern", "arrival_time": "2026-11-29 09:20:00", "review_status": "Reviewed", "suggested_priority": "Professional review required"},
]

assessments = [
    {"assessment_id": "MCGH-A-101", "patient_id": "MCGH-101", "assessment_time": "2026-11-29 09:02:00", "age": 25, "unresponsive": "Yes", "stridor": "No", "heavy_bleeding": "No", "heart_rate": 80, "clinical_concern": "No", "outcome": "Red criterion matched (simulation)", "suggested_priority": "High acuity resuscitation area (simulation)", "rule_ids": json.dumps(["R01"]), "explanation": json.dumps(["Unresponsive was marked present."]), "missing_information": json.dumps([]), "source_section": "Step 1", "source_url": IITT_URL, "knowledge_base_version": KNOWLEDGE_BASE_VERSION, "professional_review_required": "True", "record_status": "Reviewed"},
    {"assessment_id": "MCGH-A-102", "patient_id": "MCGH-102", "assessment_time": "2026-11-29 09:07:00", "age": 31, "unresponsive": "No", "stridor": "Yes", "heavy_bleeding": "No", "heart_rate": 100, "clinical_concern": "No", "outcome": "Red criterion matched (simulation)", "suggested_priority": "High acuity resuscitation area (simulation)", "rule_ids": json.dumps(["R02"]), "explanation": json.dumps(["Stridor was marked present."]), "missing_information": json.dumps([]), "source_section": "Step 1", "source_url": IITT_URL, "knowledge_base_version": KNOWLEDGE_BASE_VERSION, "professional_review_required": "True", "record_status": "Reviewed"},
    {"assessment_id": "MCGH-A-103", "patient_id": "MCGH-103", "assessment_time": "2026-11-29 09:12:00", "age": 45, "unresponsive": "No", "stridor": "No", "heavy_bleeding": "Yes", "heart_rate": 80, "clinical_concern": "No", "outcome": "Red criterion matched (simulation)", "suggested_priority": "High acuity resuscitation area (simulation)", "rule_ids": json.dumps(["R03"]), "explanation": json.dumps(["Heavy bleeding was marked present."]), "missing_information": json.dumps([]), "source_section": "Step 1", "source_url": IITT_URL, "knowledge_base_version": KNOWLEDGE_BASE_VERSION, "professional_review_required": "True", "record_status": "Reviewed"},
    {"assessment_id": "MCGH-A-104", "patient_id": "MCGH-104", "assessment_time": "2026-11-29 09:17:00", "age": 19, "unresponsive": "No", "stridor": "No", "heavy_bleeding": "No", "heart_rate": 160, "clinical_concern": "No", "outcome": "Red criterion matched (simulation)", "suggested_priority": "High acuity resuscitation area (simulation)", "rule_ids": json.dumps(["R04"]), "explanation": json.dumps(["Heart rate 160 bpm meets the red criterion (<50 or >150 bpm)."]), "missing_information": json.dumps([]), "source_section": "Step 1", "source_url": IITT_URL, "knowledge_base_version": KNOWLEDGE_BASE_VERSION, "professional_review_required": "True", "record_status": "Reviewed"},
    {"assessment_id": "MCGH-A-105", "patient_id": "MCGH-105", "assessment_time": "2026-11-29 09:22:00", "age": 40, "unresponsive": "No", "stridor": "No", "heavy_bleeding": "No", "heart_rate": 90, "clinical_concern": "Yes", "outcome": "Professional review required", "suggested_priority": "Professional review required", "rule_ids": json.dumps([]), "explanation": json.dumps(["Clinical concern was flagged. The prototype uses it as a referral safeguard; this is not an additional WHO rule."]), "missing_information": json.dumps([]), "source_section": "Step 3 (clinical concern), plus prototype safeguard", "source_url": IITT_URL, "knowledge_base_version": KNOWLEDGE_BASE_VERSION, "professional_review_required": "True", "record_status": "Reviewed"},
]

professional = [{"professional_id": "MCGH-P-101", "full_name": "Amina Hassan", "role": "Doctor", "department": "Emergency Department", "registration_time": "2026-11-29 08:55:00", "status": "Active"}]

reviews = []
for number, patient in enumerate(patients, start=1):
    assessment = assessments[number - 1]
    reviews.append({
        "review_id": f"MCGH-R-{100 + number}",
        "assessment_id": assessment["assessment_id"],
        "patient_id": patient["patient_id"],
        "review_time": f"2026-11-29 09:{25 + number:02d}:00",
        "reviewer_id": "MCGH-P-101",
        "review_action": "Accept system suggestion" if number != 3 else "Override suggestion",
        "original_outcome": assessment["outcome"],
        "original_priority": assessment["suggested_priority"],
        "final_priority": patient["suggested_priority"],
        "review_comment": "Simulated training review completed; decision recorded for demonstration." if number != 3 else "Simulated training review completed; professional review priority selected for demonstration.",
    })


def write(name, rows, columns):
    save_table(pd.DataFrame(rows), DATA / name, columns)


write("patients.csv", patients, REGISTRATION_COLUMNS)
write("assessments.csv", assessments, ASSESSMENT_COLUMNS)
write("professional_reviews.csv", reviews, REVIEW_COLUMNS)
write("professionals.csv", professional, PROFESSIONAL_COLUMNS)
print("Seeded 5 simulated patients, 5 assessments, 5 reviews, and 1 simulated professional.")
