from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import (
    BaseDocTemplate, Frame, PageTemplate, Paragraph, Spacer, Table, TableStyle,
    PageBreak, KeepTogether,
)


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "output" / "pdf" / "MCGH_User_Guide.pdf"
OUT.parent.mkdir(parents=True, exist_ok=True)

NAVY = colors.HexColor("#173F63")
BLUE = colors.HexColor("#2B6A9B")
GRAY = colors.HexColor("#52677D")
PALE_BLUE = colors.HexColor("#EAF2F8")
LIGHT_BORDER = colors.HexColor("#D9E2EA")

styles = getSampleStyleSheet()
styles.add(ParagraphStyle(name="GuideTitle", parent=styles["Title"], fontName="Helvetica-Bold", fontSize=24, leading=29, textColor=NAVY, spaceAfter=6))
styles.add(ParagraphStyle(name="Subtitle", parent=styles["Normal"], fontName="Helvetica-Oblique", fontSize=11, leading=14, textColor=BLUE, spaceAfter=14))
styles.add(ParagraphStyle(name="H1x", parent=styles["Heading1"], fontName="Helvetica-Bold", fontSize=16, leading=20, textColor=NAVY, spaceBefore=12, spaceAfter=6, keepWithNext=True))
styles.add(ParagraphStyle(name="H2x", parent=styles["Heading2"], fontName="Helvetica-Bold", fontSize=12.5, leading=15, textColor=NAVY, spaceBefore=8, spaceAfter=4, keepWithNext=True))
styles.add(ParagraphStyle(name="Bodyx", parent=styles["BodyText"], fontName="Helvetica", fontSize=9.5, leading=12.5, textColor=colors.HexColor("#202B36"), spaceAfter=6))
styles.add(ParagraphStyle(name="Smallx", parent=styles["BodyText"], fontName="Helvetica", fontSize=8, leading=10, textColor=colors.HexColor("#202B36")))
styles.add(ParagraphStyle(name="TableHead", parent=styles["BodyText"], fontName="Helvetica-Bold", fontSize=7.8, leading=9.5, textColor=colors.white))
styles.add(ParagraphStyle(name="TableBody", parent=styles["BodyText"], fontName="Helvetica", fontSize=7.7, leading=9.4, textColor=colors.HexColor("#202B36")))
styles.add(ParagraphStyle(name="Bulletx", parent=styles["BodyText"], fontName="Helvetica", fontSize=9.3, leading=12, leftIndent=13, firstLineIndent=-8, spaceAfter=3))


def P(text, style="Bodyx"):
    return Paragraph(text, styles[style])


def table(headers, rows, widths, font=7.7):
    data = [[P(h, "TableHead") for h in headers]]
    data += [[P(str(v), "TableBody") for v in row] for row in rows]
    t = Table(data, colWidths=[w * inch for w in widths], repeatRows=1, hAlign="LEFT")
    commands = [
        ("BACKGROUND", (0, 0), (-1, 0), NAVY),
        ("GRID", (0, 0), (-1, -1), 0.35, LIGHT_BORDER),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("LEFTPADDING", (0, 0), (-1, -1), 5),
        ("RIGHTPADDING", (0, 0), (-1, -1), 5),
        ("TOPPADDING", (0, 0), (-1, -1), 4),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
    ]
    for r in range(1, len(data)):
        if r % 2 == 0:
            commands.append(("BACKGROUND", (0, r), (-1, r), colors.HexColor("#F6F9FB")))
    t.setStyle(TableStyle(commands))
    return t


def bullets(items):
    return [P("• " + item, "Bulletx") for item in items]


def footer(canvas, doc):
    canvas.saveState()
    canvas.setStrokeColor(LIGHT_BORDER)
    canvas.line(0.68 * inch, 0.5 * inch, 7.82 * inch, 0.5 * inch)
    canvas.setFont("Helvetica", 7.5)
    canvas.setFillColor(GRAY)
    canvas.drawString(0.68 * inch, 0.32 * inch, "MCGH Patient Triage IDSS | Academic prototype | Simulated data only")
    canvas.drawRightString(7.82 * inch, 0.32 * inch, f"Page {doc.page}")
    canvas.restoreState()


doc = BaseDocTemplate(str(OUT), pagesize=letter, leftMargin=0.68 * inch, rightMargin=0.68 * inch, topMargin=0.62 * inch, bottomMargin=0.66 * inch)
frame = Frame(doc.leftMargin, doc.bottomMargin, doc.width, doc.height, id="normal")
doc.addPageTemplates([PageTemplate(id="guide", frames=frame, onPage=footer)])
story = []
story += [P("MCGH Patient Triage IDSS User Guide", "GuideTitle"), P("Plain-language instructions, clinical vocabulary, and ten simulated practice patients", "Subtitle")]
story += [P("This guide explains what each page and field means, how to complete a simulated patient journey, how to read the decision-support result, and how to record a simulated professional review."), P("<b>Important safety statement:</b> This is an academic prototype using simulated data. It is not clinically validated, does not diagnose or prescribe treatment, and must not be used to make real patient-care decisions. A qualified healthcare professional retains decision-making authority.")]

story += [P("1 What the system is for", "H1x"), P("MCGH means Mogadishu Community General Hospital. IDSS means Intelligent Decision Support System. The application demonstrates how patient information can be recorded, checked against a small set of transparent rules, reviewed by a simulated professional, and stored for later inspection."), table(["Term", "Simple meaning"], [
    ("Triage", "A rapid process for deciding who needs attention first."), ("Prioritisation", "Placing a case into a simulated urgency category."), ("Decision support", "The system gives a suggestion and explanation; it does not make the final decision."), ("Simulated", "Made for learning and testing, not a real patient record."), ("Professional review", "A separate human review record that can accept or override the system suggestion."),
], [1.65, 5.7])]

story += [P("2 The complete workflow", "H1x")]
story += [P(f"{i}. {item}", "Bodyx") for i, item in enumerate([
    "Open Dashboard to understand the current simulated workload.", "Open Patient Registration and enter age and presenting concern. The system creates the patient ID and arrival time.", "Open Patient Assessment, select the registered patient, and check the displayed age and concern before entering observations.", "Choose Yes, No, or Unknown / not assessed for every observation. Enter a simulated heart rate only when it is known.", "Select Evaluate and save assessment. Read the outcome, explanation, matched rule IDs, and source reference.", "Register a simulated professional reviewer, such as Amina Hassan, Doctor, Emergency Department.", "Use Professional review to accept the suggestion or override it, and write a review comment.", "Return to Dashboard or Patient Records to confirm that review status and priority were updated.",
], 1)]

story += [P("3 Patient Registration page", "H1x"), table(["Field or button", "What to enter or do", "Why it matters"], [
    ("Age", "Enter the simulated patient age in whole years.", "The assessment chart is designed for age 12 and older; younger cases are referred for professional review."),
    ("Presenting concern", "Write a short simulated reason, for example Simulated headache.", "Helps staff identify and search the registration record."),
    ("Register patient", "Submit the form once the two fields are complete.", "Creates a unique patient ID and arrival timestamp."),
    ("Confirmation message", "Check the success message after submission.", "Confirms that the registration was saved to the simulated CSV history."),
], [1.65, 2.8, 2.9])]

story += [P("4 Patient Assessment page", "H1x"), P("First select a registered patient. The page shows the simulated patient ID, registered age, presenting concern, registration time, and registration status. If a previous assessment exists, the latest saved assessment opens automatically; choose New assessment to enter another one."), table(["Field", "Possible choices", "Plain-language meaning"], [
    ("Unresponsive", "Yes / No / Unknown", "The simulated person does not respond normally to voice or touch. Yes is a red criterion in this prototype."),
    ("Stridor", "Yes / No / Unknown", "A harsh, high-pitched breathing noise, usually suggesting upper-airway narrowing. Yes is a red criterion in this prototype."),
    ("Heavy bleeding", "Yes / No / Unknown", "Bleeding that is substantial or difficult to control. Yes is a red criterion in this prototype."),
    ("Simulated heart rate", "Positive beats per minute or blank", "The number of heart beats in one minute. The prototype marks below 50 or above 150 as a red criterion."),
    ("Clinical concern flagged", "Yes / No / Unknown", "A safeguard for a situation that worries the assessor. Yes sends the case for professional review when no red criterion matched."),
    ("Evaluate and save assessment", "One submit button", "Runs the rules, saves the assessment, and displays the result on screen."),
], [1.6, 1.7, 4.05])]

story += [P("5 How to understand the result", "H1x"), table(["Result shown", "What it means in this prototype", "Next action"], [
    ("Red criterion matched (simulation)", "At least one supported red rule matched.", "Read the matched rule IDs and explanation, then seek professional review."),
    ("Professional review required", "The case needs human judgement, is outside the age scope, or clinical concern was flagged.", "A registered reviewer records the simulated decision."),
    ("Insufficient information", "One or more required observations are unknown or age is unavailable.", "Complete the missing simulated information or refer for professional review."),
    ("No supported recommendation", "The default priority label when no supported rule creates a stronger recommendation.", "Do not interpret it as safe or low risk; professional judgement is still required."),
], [2.05, 3.15, 2.15]), P("Rule IDs are short labels used for traceability. In this prototype, R01 means Unresponsive, R02 means Stridor, R03 means Heavy bleeding, and R04 means a high-risk heart rate. The source reference links to the Interagency Integrated Triage Tool: Age >=12. The application implements only the displayed subset, not the complete tool.")]

story += [P("6 Professional review", "H1x"), P("Professional review is a separate simulated record. It does not erase the original assessment. A reviewer can accept the system suggestion or override it, and must document a reason in Review comment."), table(["Field", "Meaning"], [
    ("Professional full name", "The simulated reviewer name, for example Amina Hassan."), ("Role", "The simulated job role, for example Doctor, Nurse, or Clinical officer."), ("Department", "The simulated work area, for example Emergency Department."), ("Registered professional", "Select a reviewer already registered in the system."), ("Accept system suggestion", "Keep the original suggested priority as the final simulated priority."), ("Override suggestion", "Choose a different simulated priority and explain why."), ("Review comment", "Write the simulated rationale. This field is required before saving."),
], [2.25, 5.1]), P("Sample reviewer: Amina Hassan | Doctor | Emergency Department. This identity is simulated and does not confirm a real licence or employment record.")]

story += [P("7 Dashboard and Patient Records", "H1x")] + bullets([
    "Dashboard cards show registered patients, completed assessments, awaiting review, and reviewed records.", "Recent registrations show the patient ID, age, concern, arrival time, review status, and suggested priority.", "Patient Records lets you search by patient ID or presenting concern, filter by registration status, and export one simulated CSV dataset at a time.", "Priority colors are visual aids: red means high acuity, amber means professional review or awaiting review, grey means not assessed, and green means reviewed. Always read the written label too.", "Assessment history preserves the original observations and result. Professional review history preserves the later human decision separately.",
])

story += [P("8 Clinical vocabulary in simple language", "H1x"), table(["Word", "Simple explanation", "How it is used here"], [
    ("Acuity", "How urgently a person may need attention.", "High acuity is the prototype label for a red criterion."), ("Airway", "The passage used to move air into the lungs.", "Stridor is an airway and breathing warning sign."), ("Circulation", "Movement of blood around the body.", "Heavy bleeding and extreme heart rate are circulation-related concerns."), ("Heart rate", "How many times the heart beats per minute.", "Entered as beats per minute, shortened to bpm."), ("Red criterion", "A finding that the selected chart treats as urgent.", "Any supported red criterion produces the red simulated outcome."), ("Up-triage", "Move a case to a more urgent level of attention.", "The prototype uses a high-acuity simulation label, not a clinical instruction."), ("Unknown / not assessed", "The observation has not been checked or is not available.", "Use this honestly instead of guessing Yes or No."), ("Source reference", "The document or guideline connected to the rule.", "The result shows the source link and source section."), ("CSV", "A simple file format for rows and columns.", "The app stores simulated registrations, assessments, and reviews in CSV files."),
], [1.35, 3.25, 2.75])]

story += [P("9 Ten simulated practice patients", "H1x"), P("Use these examples only for training. Register each patient first, then enter the assessment values shown. For the age 8 example, the form does not show the adult observations because the prototype chart starts at age 12."), table(["Patient", "Age", "Observation values", "HR", "Concern", "Expected result", "Rule IDs"], [
    ("MCGH-101", "8", "Not applicable: below chart age", "-", "-", "Professional review required", "None"), ("MCGH-102", "25", "Unresponsive Yes; other signs No", "80", "No", "Red criterion matched", "R01"), ("MCGH-103", "31", "Stridor Yes; other signs No", "100", "No", "Red criterion matched", "R02"), ("MCGH-104", "45", "Heavy bleeding Yes; other signs No", "80", "No", "Red criterion matched", "R03"), ("MCGH-105", "63", "All signs No", "45", "No", "Red criterion matched", "R04"), ("MCGH-106", "19", "All signs No", "160", "No", "Red criterion matched", "R04"), ("MCGH-107", "52", "All signs No", "80", "Yes", "Professional review required", "None"), ("MCGH-108", "34", "Stridor Unknown; others No", "Unknown", "Unknown", "Insufficient information", "None"), ("MCGH-109", "28", "All signs No", "80", "No", "Professional review required", "None"), ("MCGH-110", "40", "All signs No", "100", "Unknown", "Insufficient information", "None"),
], [0.8, 0.45, 2.35, 0.45, 0.65, 1.65, 0.65])]

story += [P("10 Practice example", "H1x"), P("Example: MCGH-102 is age 25. Select Yes for Unresponsive, No for Stridor, No for Heavy bleeding, enter 80 for simulated heart rate, and select No for Clinical concern. The system should return Red criterion matched (simulation), suggested priority High acuity resuscitation area (simulation), matched rule R01, and an explanation that unresponsive was marked present."), P("Then register Amina Hassan as a simulated reviewer. Choose Accept system suggestion and enter a comment such as: Simulated training review completed; original suggestion accepted for this exercise. Save the review and confirm that the patient becomes Reviewed in Dashboard and Patient Records.")]

story += [P("11 What the system does not do", "H1x")] + bullets([
    "It does not diagnose a disease or prescribe treatment.", "It does not replace a nurse, doctor, or other qualified healthcare professional.", "It does not implement every criterion in the source triage tool.", "It does not verify professional licences or identities.", "It does not use real patient data; all examples and records are simulated.", "It does not treat Unknown as No. Unknown information can produce Insufficient information.",
])
story += [P("12 Source and version", "H1x"), P("Source used by the prototype: Interagency Integrated Triage Tool: Age >=12, developed by the World Health Organization, the International Committee of the Red Cross, and Medecins Sans Frontieres. Source link: https://cdn.who.int/media/docs/default-source/integrated-health-services-(ihs)/csy/iitt/iitt_adult.pdf"), P("Prototype knowledge base version: mcgh-iitt12-subset-1.0. The current application implements the four displayed red checks: Unresponsive, Stridor, Heavy bleeding, and heart rate below 50 or above 150 beats per minute, plus a completeness check and a clinical-concern safeguard.")]

doc.build(story)
print(OUT)
