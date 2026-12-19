import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from deid import Span, detect, evaluate_spans, redact  # noqa: E402
from deid.evaluate import load  # noqa: E402


class TestDetect(unittest.TestCase):
    def test_structured_identifiers(self):
        text = ("Patient Dr. Alice Morgan, 72-year-old, seen 05/12/2023 at 123 Main St, "
                "Boston, MA. Phone (617) 555-0123, email a.morgan@example.org, "
                "MRN: 1234567, SSN 123-45-6789, ZIP 02115, https://portal.example.org/r/1")
        labels = {s.label for s in detect(text)}
        for label in ["NAME", "AGE", "DATE", "ADDRESS", "LOCATION", "PHONE", "EMAIL", "MRN", "SSN", "ZIP", "URL"]:
            self.assertIn(label, labels)

    def test_redaction_replaces_phi(self):
        out = redact("Email a.morgan@example.org or call 617-555-0123.")
        self.assertEqual(out, "Email [EMAIL] or call [PHONE].")

    def test_mrn_reports_value_span(self):
        spans = [s for s in detect("MRN: 1234567") if s.label == "MRN"]
        self.assertEqual(len(spans), 1)
        self.assertEqual(spans[0].text, "1234567")
        self.assertEqual((spans[0].start, spans[0].end), (5, 12))

    def test_title_context_name(self):
        spans = [s for s in detect("Reviewed by Dr. Alice Morgan today.") if s.label == "NAME"]
        self.assertEqual([s.text for s in spans], ["Alice Morgan"])

    def test_clinical_numbers_not_redacted(self):
        text = ("Started metformin 500 mg daily; HbA1c 7.4%, BP 130/85, grade 2 fatty liver, "
                "Room 415, weight 82 kg, follow up in 3 months.")
        self.assertEqual(detect(text), [])

    def test_lexicon_name_anywhere(self):
        spans = [s for s in detect("Alice Morgan called the clinic.") if s.label == "NAME"]
        self.assertEqual([s.text for s in spans], ["Alice Morgan"])


class TestEvaluation(unittest.TestCase):
    def test_perfect_match(self):
        gold = [Span(0, 5, "NAME", "Alice"), Span(6, 10, "DATE", "2023")]
        pred = [Span(0, 5, "NAME", "Alice"), Span(6, 10, "DATE", "2023")]
        m = evaluate_spans([gold], [pred])
        self.assertEqual((m["tp"], m["fp"], m["fn"]), (2, 0, 0))
        self.assertEqual(m["f1"], 1.0)
        self.assertEqual(m["leakage"], 0.0)

    def test_missed_entity_counts_as_leakage(self):
        gold = [Span(0, 5, "NAME", "Alice"), Span(6, 10, "DATE", "2023")]
        pred = [Span(0, 5, "NAME", "Alice")]
        m = evaluate_spans([gold], [pred])
        self.assertEqual((m["tp"], m["fp"], m["fn"]), (1, 0, 1))
        self.assertAlmostEqual(m["leakage"], 4 / 9)

    def test_wrong_label_is_fp_and_fn(self):
        gold = [Span(0, 5, "NAME", "Alice")]
        pred = [Span(0, 5, "ORG", "Alice")]
        m = evaluate_spans([gold], [pred])
        self.assertEqual((m["tp"], m["fp"], m["fn"]), (0, 1, 1))

    def test_benchmark_regression(self):
        data = Path(__file__).resolve().parent.parent / "data" / "benchmark.jsonl"
        notes = load(data)
        gold = [g for _, _, g in notes]
        pred = [detect(t) for _, t, _ in notes]
        m = evaluate_spans(gold, pred)
        self.assertGreaterEqual(m["recall"], 0.98)
        self.assertGreaterEqual(m["precision"], 0.98)
        self.assertLessEqual(m["leakage"], 0.01)


if __name__ == "__main__":
    unittest.main(verbosity=2)
