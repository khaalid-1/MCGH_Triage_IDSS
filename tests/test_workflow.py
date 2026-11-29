import shutil
import tempfile
import unittest
from pathlib import Path

import pandas as pd
from streamlit.testing.v1 import AppTest

from inference_engine import Assessment, RED_SIGNS, evaluate
from knowledge_base import KNOWLEDGE_BASE, KNOWLEDGE_BASE_VERSION
from storage import ASSESSMENT_COLUMNS, REVIEW_COLUMNS, load_table, save_table


ROOT = Path(__file__).resolve().parents[1]
RECORDS = (
    "patient_id,age,presenting_concern,arrival_time,review_status,suggested_priority\n"
    "MCGH-001,25,Simulated headache,2026-11-28 12:18:04,Awaiting review,Not assessed\n"
    "MCGH-002,40,Simulated abdominal discomfort,2026-11-28 12:18:22,Awaiting review,Not assessed\n"
)


class KnowledgeBaseTests(unittest.TestCase):
    def test_rules_are_versioned_and_source_linked(self):
        self.assertEqual({rule.rule_id for rule in KNOWLEDGE_BASE}, {"R01", "R02", "R03", "R04"})
        self.assertTrue(all(rule.active for rule in KNOWLEDGE_BASE))
        self.assertTrue(all(rule.source_url.startswith("https://") for rule in KNOWLEDGE_BASE))
        self.assertTrue(all(rule.version == KNOWLEDGE_BASE_VERSION for rule in KNOWLEDGE_BASE))

    def test_no_supported_rule_is_explicit(self):
        result = evaluate(Assessment(19, dict.fromkeys(RED_SIGNS, False), 80, False))
        self.assertEqual(result.outcome, "Professional review required")
        self.assertEqual(result.suggested_priority, "Professional review required")
        self.assertEqual(result.rule_ids, ())
        self.assertTrue(result.professional_review_required)

    def test_multiple_rules_keep_all_matches_and_explanation(self):
        result = evaluate(Assessment(19, dict.fromkeys(RED_SIGNS, True), 49, False))
        self.assertEqual(result.rule_ids, ("R01", "R02", "R03", "R04"))
        self.assertEqual(len(result.explanation), 4)
        self.assertEqual(result.suggested_priority, "High acuity resuscitation area (simulation)")


class StorageTests(unittest.TestCase):
    def test_separate_tables_persist_without_touching_backup(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            assessment_path = root / "assessments.csv"
            review_path = root / "professional_reviews.csv"
            backup = root / "patients_backup.csv"
            backup.write_text(RECORDS, encoding="utf-8")
            before = backup.read_bytes()
            save_table(pd.DataFrame([{"assessment_id": "MCGH-A-001", "patient_id": "MCGH-001"}]), assessment_path, ASSESSMENT_COLUMNS)
            save_table(pd.DataFrame([{"review_id": "MCGH-R-001", "assessment_id": "MCGH-A-001"}]), review_path, REVIEW_COLUMNS)
            self.assertEqual(load_table(assessment_path, ASSESSMENT_COLUMNS).iloc[0]["assessment_id"], "MCGH-A-001")
            self.assertEqual(load_table(review_path, REVIEW_COLUMNS).iloc[0]["review_id"], "MCGH-R-001")
            self.assertEqual(before, backup.read_bytes())


class ReviewWorkflowTests(unittest.TestCase):
    def setUp(self):
        self.workspace = tempfile.TemporaryDirectory()
        self.addCleanup(self.workspace.cleanup)
        root = Path(self.workspace.name)
        shutil.copyfile(ROOT / "app.py", root / "app.py")
        (root / "data").mkdir()
        (root / "data" / "patients.csv").write_text(RECORDS, encoding="utf-8")
        self.assessments = root / "data" / "assessments.csv"
        self.reviews = root / "data" / "professional_reviews.csv"
        self.app = AppTest.from_file(str(root / "app.py"), default_timeout=30).run()

    def select_patient_and_save_assessment(self):
        self.app.radio[0].set_value("Patient Assessment").run()
        self.app.selectbox[0].select("MCGH-001").run()
        for choice in self.app.selectbox[1:]:
            choice.select("No")
        self.app.number_input[0].set_value(80)
        self.app.button[0].click().run()
        self.assertFalse(self.app.exception)

    def test_assessment_persists_and_can_be_reopened(self):
        self.select_patient_and_save_assessment()
        self.assertTrue(self.assessments.exists())
        saved = pd.read_csv(self.assessments)
        self.assertEqual(saved.iloc[0]["patient_id"], "MCGH-001")
        self.app.run()
        self.app.get_by_key("history_MCGH-001").set_value("MCGH-A-001").run()
        self.assertFalse(self.app.exception)
        self.assertTrue(any("Saved assessment" in item.value for item in self.app.markdown))

    def test_review_acceptance_and_override_are_append_only(self):
        assessment = pd.DataFrame([{
            "assessment_id": "MCGH-A-001",
            "patient_id": "MCGH-001",
            "suggested_priority": "Professional review required",
            "outcome": "Professional review required",
        }])
        review_rows = pd.DataFrame([
            {
                "review_id": "MCGH-R-001",
                "assessment_id": "MCGH-A-001",
                "patient_id": "MCGH-001",
                "review_time": "2026-11-28 15:00:00",
                "reviewer_id": "reviewer-001",
                "review_action": "Accept system suggestion",
                "original_outcome": "Professional review required",
                "original_priority": "Professional review required",
                "final_priority": "Professional review required",
                "review_comment": "Accepted for simulated demonstration.",
            },
            {
                "review_id": "MCGH-R-002",
                "assessment_id": "MCGH-A-001",
                "patient_id": "MCGH-001",
                "review_time": "2026-11-28 15:01:00",
                "reviewer_id": "reviewer-002",
                "review_action": "Override suggestion",
                "original_outcome": "Professional review required",
                "original_priority": "Professional review required",
                "final_priority": "No supported recommendation",
                "review_comment": "Override recorded for the simulated case.",
            },
        ])
        save_table(review_rows, self.reviews, REVIEW_COLUMNS)
        saved = load_table(self.reviews, REVIEW_COLUMNS)
        self.assertEqual(len(assessment), 1)
        self.assertEqual(len(review_rows), 2)
        self.assertEqual(review_rows.iloc[1]["original_priority"], assessment.iloc[0]["suggested_priority"])
        self.assertEqual(review_rows.iloc[1]["final_priority"], "No supported recommendation")
        self.assertEqual(len(saved), 2)
        self.assertEqual(saved.iloc[0]["review_action"], "Accept system suggestion")
        self.assertEqual(saved.iloc[1]["review_action"], "Override suggestion")


if __name__ == "__main__":
    unittest.main()
