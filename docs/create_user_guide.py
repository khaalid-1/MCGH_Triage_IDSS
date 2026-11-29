from pathlib import Path

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_CELL_VERTICAL_ALIGNMENT, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor


ROOT = Path(__file__).resolve().parents[1]
DOCX_PATH = ROOT / "docs" / "MCGH_User_Guide.docx"

NAVY = "173F63"
BLUE = "2B6A9B"
PALE_BLUE = "EAF2F8"
PALE_AMBER = "FFF4D6"
PALE_RED = "FDE8E7"
PALE_GREEN = "E5F4EA"
GRAY = "52677D"
LIGHT_BORDER = "D9E2EA"


def shade(cell, fill):
    tc_pr = cell._tc.get_or_add_tcPr()
    shd = tc_pr.find(qn("w:shd"))
    if shd is None:
        shd = OxmlElement("w:shd")
        tc_pr.append(shd)
    shd.set(qn("w:fill"), fill)


def set_cell_border(cell, color=LIGHT_BORDER, size="6"):
    tc = cell._tc
    tc_pr = tc.get_or_add_tcPr()
    borders = tc_pr.first_child_found_in("w:tcBorders")
    if borders is None:
        borders = OxmlElement("w:tcBorders")
        tc_pr.append(borders)
    for edge in ("top", "left", "bottom", "right", "insideH", "insideV"):
        tag = "w:" + edge
        element = borders.find(qn(tag))
        if element is None:
            element = OxmlElement(tag)
            borders.append(element)
        element.set(qn("w:val"), "single")
        element.set(qn("w:sz"), size)
        element.set(qn("w:color"), color)


def set_cell_text(cell, text, bold=False, color="000000", size=9.2):
    cell.text = ""
    p = cell.paragraphs[0]
    p.paragraph_format.space_after = Pt(2)
    p.paragraph_format.space_before = Pt(2)
    run = p.add_run(str(text))
    run.bold = bold
    run.font.name = "Aptos"
    run.font.size = Pt(size)
    run.font.color.rgb = RGBColor.from_string(color)
    cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
    set_cell_border(cell)


def make_table(doc, headers, rows, widths=None, font_size=9.2):
    table = doc.add_table(rows=1, cols=len(headers))
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.style = "Table Grid"
    header = table.rows[0].cells
    for i, heading in enumerate(headers):
        set_cell_text(header[i], heading, bold=True, color="FFFFFF", size=font_size)
        shade(header[i], NAVY)
        if widths:
            header[i].width = Inches(widths[i])
    for row_index, row in enumerate(rows):
        cells = table.add_row().cells
        for i, value in enumerate(row):
            set_cell_text(cells[i], value, size=font_size)
            if row_index % 2 == 1:
                shade(cells[i], "F6F9FB")
            if widths:
                cells[i].width = Inches(widths[i])
    doc.add_paragraph().paragraph_format.space_after = Pt(2)
    return table


def add_bullets(doc, items):
    for item in items:
        p = doc.add_paragraph(style="List Bullet")
        p.paragraph_format.space_after = Pt(3)
        p.add_run(item)


def add_numbered(doc, items):
    for item in items:
        p = doc.add_paragraph(style="List Number")
        p.paragraph_format.space_after = Pt(3)
        p.add_run(item)


def heading(doc, text, level=1):
    p = doc.add_heading(text, level=level)
    p.paragraph_format.keep_with_next = True
    return p


def paragraph(doc, text, bold_lead=None):
    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(6)
    p.paragraph_format.line_spacing = 1.08
    if bold_lead and text.startswith(bold_lead):
        r = p.add_run(bold_lead)
        r.bold = True
        p.add_run(text[len(bold_lead):])
    else:
        p.add_run(text)
    return p


def add_page_number(paragraph):
    paragraph.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    run = paragraph.add_run("Page ")
    fld_char1 = OxmlElement("w:fldChar")
    fld_char1.set(qn("w:fldCharType"), "begin")
    instr_text = OxmlElement("w:instrText")
    instr_text.set(qn("xml:space"), "preserve")
    instr_text.text = "PAGE"
    fld_char2 = OxmlElement("w:fldChar")
    fld_char2.set(qn("w:fldCharType"), "end")
    run._r.append(fld_char1)
    run._r.append(instr_text)
    run._r.append(fld_char2)


doc = Document()
section = doc.sections[0]
section.top_margin = Inches(0.62)
section.bottom_margin = Inches(0.62)
section.left_margin = Inches(0.68)
section.right_margin = Inches(0.68)

styles = doc.styles
styles["Normal"].font.name = "Aptos"
styles["Normal"].font.size = Pt(10.5)
styles["Normal"].font.color.rgb = RGBColor.from_string("202B36")
styles["Title"].font.name = "Aptos Display"
styles["Title"].font.size = Pt(26)
styles["Title"].font.bold = True
styles["Title"].font.color.rgb = RGBColor.from_string(NAVY)
for style_name, size in (("Heading 1", 17), ("Heading 2", 13), ("Heading 3", 11)):
    styles[style_name].font.name = "Aptos Display"
    styles[style_name].font.size = Pt(size)
    styles[style_name].font.bold = True
    styles[style_name].font.color.rgb = RGBColor.from_string(NAVY)

footer = section.footer.paragraphs[0]
footer.text = "MCGH Patient Triage IDSS | Academic prototype | Simulated data only"
footer.runs[0].font.size = Pt(8)
footer.runs[0].font.color.rgb = RGBColor.from_string(GRAY)
add_page_number(section.footer.add_paragraph())

title = doc.add_paragraph(style="Title")
title.add_run("MCGH Patient Triage IDSS User Guide")
subtitle = doc.add_paragraph()
subtitle.paragraph_format.space_after = Pt(14)
r = subtitle.add_run("Plain-language instructions, clinical vocabulary, and ten simulated practice patients")
r.italic = True
r.font.size = Pt(12)
r.font.color.rgb = RGBColor.from_string(BLUE)

paragraph(doc, "This guide explains what each page and field means, how to complete a simulated patient journey, how to read the decision-support result, and how to record a simulated professional review. It is written for students, demonstrators, and reviewers who are new to triage terminology.")
paragraph(doc, "Important safety statement: This is an academic prototype using simulated data. It is not clinically validated, does not diagnose or prescribe treatment, and must not be used to make real patient-care decisions. A qualified healthcare professional retains decision-making authority.", bold_lead="Important safety statement:")

heading(doc, "1 What the system is for", 1)
paragraph(doc, "MCGH means Mogadishu Community General Hospital. IDSS means Intelligent Decision Support System. The application demonstrates how patient information can be recorded, checked against a small set of transparent rules, reviewed by a simulated professional, and stored for later inspection.")
make_table(doc, ["Term", "Simple meaning"], [
    ("Triage", "A rapid process for deciding who needs attention first."),
    ("Prioritisation", "Placing a case into a simulated urgency category."),
    ("Decision support", "The system gives a suggestion and explanation; it does not make the final decision."),
    ("Simulated", "Made for learning and testing, not a real patient record."),
    ("Professional review", "A separate human review record that can accept or override the system suggestion."),
], widths=[1.65, 5.7])

heading(doc, "2 The complete workflow", 1)
add_numbered(doc, [
    "Open Dashboard to understand the current simulated workload.",
    "Open Patient Registration and enter age and presenting concern. The system creates the patient ID and arrival time.",
    "Open Patient Assessment, select the registered patient, and check the displayed age and concern before entering observations.",
    "Choose Yes, No, or Unknown / not assessed for every observation. Enter a simulated heart rate only when it is known.",
    "Select Evaluate and save assessment. Read the outcome, explanation, matched rule IDs, and source reference.",
    "Register a simulated professional reviewer, such as Amina Hassan, Doctor, Emergency Department.",
    "Use Professional review to accept the suggestion or override it. A review comment is required.",
    "Return to Dashboard or Patient Records to confirm that review status and priority were updated.",
])

heading(doc, "3 Patient Registration page", 1)
make_table(doc, ["Field or button", "What to enter or do", "Why it matters"], [
    ("Age", "Enter the simulated patient age in whole years.", "The assessment chart is designed for age 12 and older; younger cases are referred for professional review."),
    ("Presenting concern", "Write a short simulated reason, for example Simulated headache.", "Helps staff identify and search the registration record."),
    ("Register patient", "Submit the form once the two fields are complete.", "Creates a unique patient ID and arrival timestamp."),
    ("Confirmation message", "Check the success message after submission.", "Confirms that the registration was saved to the simulated CSV history."),
], widths=[1.65, 2.8, 2.9], font_size=8.8)

heading(doc, "4 Patient Assessment page", 1)
paragraph(doc, "First select a registered patient. The page shows the simulated patient ID, registered age, presenting concern, registration time, and registration status. If a previous assessment exists, the latest saved assessment opens automatically; choose New assessment to enter another one.")
make_table(doc, ["Field", "Possible choices", "Plain-language meaning"], [
    ("Unresponsive", "Yes / No / Unknown", "The simulated person does not respond normally to voice or touch. Yes is a red criterion in this prototype."),
    ("Stridor", "Yes / No / Unknown", "A harsh, high-pitched breathing noise, usually suggesting upper-airway narrowing. Yes is a red criterion in this prototype."),
    ("Heavy bleeding", "Yes / No / Unknown", "Bleeding that is substantial or difficult to control. Yes is a red criterion in this prototype."),
    ("Simulated heart rate", "Positive beats per minute or blank", "The number of heart beats in one minute. The prototype marks below 50 or above 150 as a red criterion."),
    ("Clinical concern flagged", "Yes / No / Unknown", "A safeguard for a situation that worries the assessor. Yes sends the case for professional review when no red criterion matched."),
    ("Evaluate and save assessment", "One submit button", "Runs the rules, saves the assessment, and displays the result on screen."),
], widths=[1.6, 1.7, 4.05], font_size=8.5)

heading(doc, "5 How to understand the result", 1)
make_table(doc, ["Result shown", "What it means in this prototype", "Next action"], [
    ("Red criterion matched (simulation)", "At least one supported red rule matched.", "Read the matched rule IDs and explanation, then seek professional review."),
    ("Professional review required", "The case needs human judgement, is outside the age scope, or clinical concern was flagged.", "A registered reviewer records the simulated decision."),
    ("Insufficient information", "One or more required observations are unknown or age is unavailable.", "Complete the missing simulated information or refer for professional review."),
    ("No supported recommendation", "This is the default priority label when no supported rule creates a stronger recommendation.", "Do not interpret it as safe or low risk; professional judgement is still required."),
], widths=[2.05, 3.15, 2.15], font_size=8.5)
paragraph(doc, "Rule IDs are short labels used for traceability. In this prototype, R01 means Unresponsive, R02 means Stridor, R03 means Heavy bleeding, and R04 means a high-risk heart rate. The source reference links to the Interagency Integrated Triage Tool: Age >=12. The application implements only the displayed subset, not the complete tool.")

heading(doc, "6 Professional review", 1)
paragraph(doc, "Professional review is a separate simulated record. It does not erase the original assessment. A reviewer can accept the system suggestion or override it, and must document a reason in Review comment.")
make_table(doc, ["Field", "Meaning"], [
    ("Professional full name", "The simulated reviewer name, for example Amina Hassan."),
    ("Role", "The simulated job role, for example Doctor, Nurse, or Clinical officer."),
    ("Department", "The simulated work area, for example Emergency Department."),
    ("Registered professional", "Select a reviewer already registered in the system."),
    ("Accept system suggestion", "Keep the original suggested priority as the final simulated priority."),
    ("Override suggestion", "Choose a different simulated priority and explain why."),
    ("Review comment", "Write the simulated rationale. This field is required before saving."),
], widths=[2.25, 5.1], font_size=8.8)
paragraph(doc, "Sample reviewer: Amina Hassan | Doctor | Emergency Department. This identity is simulated and does not confirm a real licence or employment record.")

heading(doc, "7 Dashboard and Patient Records", 1)
add_bullets(doc, [
    "Dashboard cards show registered patients, completed assessments, awaiting review, and reviewed records.",
    "Recent registrations show the patient ID, age, concern, arrival time, review status, and suggested priority.",
    "Patient Records lets you search by patient ID or presenting concern, filter by registration status, and export one simulated CSV dataset at a time.",
    "Priority colors are visual aids: red means high acuity, amber means professional review or awaiting review, grey means not assessed, and green means reviewed. Always read the written label too.",
    "Assessment history preserves the original observations and result. Professional review history preserves the later human decision separately.",
])

heading(doc, "8 Clinical vocabulary in simple language", 1)
make_table(doc, ["Word", "Simple explanation", "How it is used here"], [
    ("Acuity", "How urgently a person may need attention.", "High acuity is the prototype label for a red criterion."),
    ("Airway", "The passage used to move air into the lungs.", "Stridor is an airway and breathing warning sign."),
    ("Circulation", "Movement of blood around the body.", "Heavy bleeding and extreme heart rate are circulation-related concerns."),
    ("Heart rate", "How many times the heart beats per minute.", "Entered as beats per minute, shortened to bpm."),
    ("Red criterion", "A finding that the selected chart treats as urgent.", "Any supported red criterion produces the red simulated outcome."),
    ("Up-triage", "Move a case to a more urgent level of attention.", "The prototype uses a high-acuity simulation label, not a clinical instruction."),
    ("Unknown / not assessed", "The observation has not been checked or is not available.", "Use this honestly instead of guessing Yes or No."),
    ("Source reference", "The document or guideline connected to the rule.", "The result shows the source link and source section."),
    ("CSV", "A simple file format for rows and columns.", "The app stores simulated registrations, assessments, and reviews in CSV files."),
], widths=[1.35, 3.25, 2.75], font_size=8.45)

heading(doc, "9 Ten simulated practice patients", 1)
paragraph(doc, "Use these examples only for training. Register each patient first, then enter the assessment values shown. For the age 8 example, the form does not show the adult observations because the prototype chart starts at age 12.")
practice_rows = [
    ("MCGH-101", "8", "Not applicable: below chart age", "-", "-", "Professional review required", "None"),
    ("MCGH-102", "25", "Unresponsive Yes; other signs No", "80", "No", "Red criterion matched", "R01"),
    ("MCGH-103", "31", "Stridor Yes; other signs No", "100", "No", "Red criterion matched", "R02"),
    ("MCGH-104", "45", "Heavy bleeding Yes; other signs No", "80", "No", "Red criterion matched", "R03"),
    ("MCGH-105", "63", "All signs No", "45", "No", "Red criterion matched", "R04"),
    ("MCGH-106", "19", "All signs No", "160", "No", "Red criterion matched", "R04"),
    ("MCGH-107", "52", "All signs No", "80", "Yes", "Professional review required", "None"),
    ("MCGH-108", "34", "Stridor Unknown; others No", "Unknown", "Unknown", "Insufficient information", "None"),
    ("MCGH-109", "28", "All signs No", "80", "No", "Professional review required", "None"),
    ("MCGH-110", "40", "All signs No", "100", "Unknown", "Insufficient information", "None"),
]
make_table(doc, ["Patient", "Age", "Observation values", "HR", "Concern", "Expected result", "Rule IDs"], practice_rows, widths=[0.8, 0.45, 2.35, 0.45, 0.65, 1.65, 0.65], font_size=7.5)

heading(doc, "10 Practice example", 1)
paragraph(doc, "Example: MCGH-102 is age 25. Select Yes for Unresponsive, No for Stridor, No for Heavy bleeding, enter 80 for simulated heart rate, and select No for Clinical concern. The system should return Red criterion matched (simulation), suggested priority High acuity resuscitation area (simulation), matched rule R01, and an explanation that unresponsive was marked present.")
paragraph(doc, "Then register Amina Hassan as a simulated reviewer. Choose Accept system suggestion and enter a comment such as: Simulated training review completed; original suggestion accepted for this exercise. Save the review and confirm that the patient becomes Reviewed in Dashboard and Patient Records.")

heading(doc, "11 What the system does not do", 1)
add_bullets(doc, [
    "It does not diagnose a disease or prescribe treatment.",
    "It does not replace a nurse, doctor, or other qualified healthcare professional.",
    "It does not implement every criterion in the source triage tool.",
    "It does not verify professional licences or identities.",
    "It does not use real patient data; all examples and records are simulated.",
    "It does not treat Unknown as No. Unknown information can produce Insufficient information.",
])

heading(doc, "12 Source and version", 1)
paragraph(doc, "Source used by the prototype: Interagency Integrated Triage Tool: Age >=12, developed by the World Health Organization, the International Committee of the Red Cross, and Medecins Sans Frontieres. Source link: https://cdn.who.int/media/docs/default-source/integrated-health-services-(ihs)/csy/iitt/iitt_adult.pdf")
paragraph(doc, "Prototype knowledge base version: mcgh-iitt12-subset-1.0. The current application implements the four displayed red checks: Unresponsive, Stridor, Heavy bleeding, and heart rate below 50 or above 150 beats per minute, plus a completeness check and a clinical-concern safeguard.")

DOCX_PATH.parent.mkdir(parents=True, exist_ok=True)
doc.save(DOCX_PATH)
print(DOCX_PATH)
