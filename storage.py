"""Small, defensive CSV persistence helpers for simulated MCGH data."""

from pathlib import Path
from tempfile import NamedTemporaryFile

import pandas as pd


REGISTRATION_COLUMNS = [
    "patient_id",
    "age",
    "presenting_concern",
    "arrival_time",
    "review_status",
    "suggested_priority",
]

ASSESSMENT_COLUMNS = [
    "assessment_id",
    "patient_id",
    "assessment_time",
    "age",
    "unresponsive",
    "stridor",
    "heavy_bleeding",
    "heart_rate",
    "clinical_concern",
    "outcome",
    "suggested_priority",
    "rule_ids",
    "explanation",
    "missing_information",
    "source_section",
    "source_url",
    "knowledge_base_version",
    "professional_review_required",
    "record_status",
]

REVIEW_COLUMNS = [
    "review_id",
    "assessment_id",
    "patient_id",
    "review_time",
    "reviewer_id",
    "review_action",
    "original_outcome",
    "original_priority",
    "final_priority",
    "review_comment",
]

PROFESSIONAL_COLUMNS = [
    "professional_id",
    "full_name",
    "role",
    "department",
    "registration_time",
    "status",
]


def load_table(path: Path, columns: list[str]) -> pd.DataFrame:
    """Read a CSV and return exactly the requested columns in a safe order."""
    if not path.exists():
        return pd.DataFrame(columns=columns)
    try:
        frame = pd.read_csv(path)
    except (pd.errors.EmptyDataError, OSError, UnicodeDecodeError):
        return pd.DataFrame(columns=columns)
    for column in columns:
        if column not in frame.columns:
            frame[column] = ""
    return frame[columns]


def save_table(frame: pd.DataFrame, path: Path, columns: list[str]) -> None:
    """Atomically replace one simulated-data CSV without touching backups."""
    path.parent.mkdir(parents=True, exist_ok=True)
    output = frame.reindex(columns=columns).copy()
    with NamedTemporaryFile("w", encoding="utf-8", newline="", delete=False, dir=path.parent, suffix=".tmp") as handle:
        temporary = Path(handle.name)
        output.to_csv(handle, index=False)
    temporary.replace(path)


def next_id(frame: pd.DataFrame, column: str, prefix: str) -> str:
    if frame.empty:
        return f"{prefix}-001"
    values = frame[column].astype(str).str.extract(rf"{prefix}-(\d+)")[0]
    numbers = pd.to_numeric(values, errors="coerce")
    next_number = int(numbers.max()) + 1 if numbers.notna().any() else 1
    return f"{prefix}-{next_number:03d}"
