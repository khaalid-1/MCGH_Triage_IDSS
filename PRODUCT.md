# Product

<!-- impeccable:product-schema 1 -->

## Platform

web

## Users

Inferred from the supplied brief: academic reviewers and learners evaluating a simulated emergency-department triage workflow.

## Product Purpose

Inferred from the supplied brief and existing code: demonstrate how a patient registration, assessment and prioritisation decision-support workflow can be made transparent and explainable in a hospital operations interface.

## Positioning

The prototype keeps assessment decisions deterministic, source-linked and explainable while clearly separating simulated outputs from professional clinical judgement.

## Operating Context

The app is a local Streamlit interface backed by a CSV dataset. Users move between dashboard monitoring, simulated patient registration, assessment, record search/export and project information.

## Capabilities and Constraints

Registration, ID generation, CSV persistence, search, status filtering, CSV export, persistent assessment history, source-linked explanations and simulated professional acceptance/override history are implemented. The registration CSV schema and backup file remain intact. Assessment and review histories are stored separately. The demonstrated inference subset preserves the existing outcomes and thresholds, and all data is simulated.

## Brand Commitments

Mogadishu Community General Hospital (MCGH). The supplied brief requires a professional light hospital-operations interface with pale blue-grey background, white surfaces, navy text, muted blue accents and readable amber prototype warnings.

## Evidence on Hand

Existing source files: `app.py`, `patient_assessment.py`, `inference_engine.py`, `knowledge_base.py`, `storage.py`, `data/patients.csv`, `data/patients_backup.csv`, `tests/` and `docs/architecture.md`. The WHO adult IITT PDF is the source for the four demonstrated red criteria. No screenshot file was present in the repository's `screenshots/` directory during inspection.

## Product Principles

- Keep simulated records visibly separate from clinical care.
- Make decision outputs explainable and source-linked.
- Preserve the existing academic workflow and CSV contract.
- Prioritise scanability for hospital operations.
- Preserve original recommendations when professional review creates an override.

## Accessibility & Inclusion

Labels, text outcomes, readable contrast, explicit unknown states, keyboard focus visibility and empty states are required by the supplied brief.

## Architecture

Input and registration flow through `app.py` and `storage.py` into `data/patients.csv`. Assessment observations flow through `patient_assessment.py` into `inference_engine.py`, which retrieves metadata from `knowledge_base.py` and returns a structured decision. Original results are saved to `data/assessments.csv`; simulated professional decisions are appended to `data/professional_reviews.csv`. The diagrams in `docs/architecture.md` are maintained against this implementation.
