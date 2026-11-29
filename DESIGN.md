# MCGH Patient Triage IDSS design system

This is a code-led replacement visual world for the academic hospital-operations interface.

## Mode

Operate: users scan status, register a simulated patient, complete an assessment and inspect/export records.

## Visual direction

Calm clinical operations: pale blue-grey application ground, white bordered surfaces, navy text, muted blue controls and a high-contrast amber educational warning. Use restraint, clear grouping and native Streamlit affordances.

## Tokens

- Background: `#EEF3F7`
- Sidebar: `#F8FAFC`
- Surface: `#FFFFFF`
- Text: `#102A43`
- Muted text: `#52677D`
- Border: `#D7E0E8`
- Primary: `#1E5A8A`
- Warning surface: `#FFF4D6`
- Warning text: `#5B3A00`

## Components

Metric cards use consistent bordered white surfaces. Tables retain the CSV field names in the data model while exposing readable display headings. Results pair a text outcome with a semantic alert, an assessed-observations table and an explanation panel with source metadata. Review forms save accept/override decisions separately. Warnings must remain readable and controls must retain visible keyboard focus.

## Responsive behavior

Desktop uses fixed metric and information grids; narrow widths rely on Streamlit column wrapping and reduced page padding. Tables remain horizontally scrollable rather than hiding required fields.

## Data surfaces

The registration table remains the primary patient list. Assessment history and professional review history are intentionally separate tables and CSV files so an override never silently rewrites the original system recommendation.
