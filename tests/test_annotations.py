import copy
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from horingsklar.annotations import (FIELDS, agree, disagreements, generate_templates,
                                    load_agreement, template, validate_record)
from horingsklar.common import Failure, StopControl, read_json, reference_clock, sha, write_json
from horingsklar.evidence import build_ledger
from horingsklar.pipeline import run
from horingsklar.scoring import compare_prediction, differences, projected

ROOT = Path(__file__).resolve().parents[1]
FIXTURES = ROOT / "fixtures" / "annotations"
CLOCK = "2026-11-05T12:00:00+01:00"


class AnnotationTests(unittest.TestCase):
    def setUp(self):
        (ROOT / "tmp").mkdir(exist_ok=True)
        self.temp = tempfile.TemporaryDirectory(dir=ROOT / "tmp")
        self.root = Path(self.temp.name)
        self.normal = FIXTURES / "normal"

    def tearDown(self):
        self.temp.cleanup()

    def agreement(self, name="normal"):
        fixture = FIXTURES / name
        output = self.root / (name + "-agreement")
        agree(fixture / "R1.json", fixture / "R2.json", fixture / "adjudication.json", output)
        return output

    def prediction(self, name="normal", clock=CLOCK):
        return run(FIXTURES / name / "packet.json", self.root / "runs", clock)[0]

    def test_templates_blank_independent_and_no_parser_calls(self):
        with patch("horingsklar.evidence.build_ledger", side_effect=AssertionError("No extraction")), patch("horingsklar.interpret.interpret", side_effect=AssertionError("No predictions")):
            generate_templates(self.normal / "packet.json", CLOCK, self.root / "blank")
        for code in ("R1", "R2"):
            r = read_json(self.root / "blank" / (code + ".json"))
            validate_record(r, complete=False)
            self.assertEqual(r["reviewer_code"], code)
            self.assertEqual(r["record_kind"], "HUMAN")
            self.assertEqual(r["completion"], "pending")
            self.assertEqual(r["packet"], read_json(self.normal / "packet.json"))
            for label in r["labels"].values():
                self.assertEqual(label, {"state": "unannotated", "value": None, "evidence": [], "note": None})
        with self.assertRaisesRegex(Failure, "annotation_incomplete"):
            disagreements(self.root / "blank/R1.json", self.root / "blank/R2.json", self.root / "pending-check")

    def test_hash_catalogue_and_clock_binding(self):
        for key in ("packet_sha256", "catalogue_sha256", "reference_clock"):
            r = read_json(self.normal / "R1.json")
            r["binding"][key] = "2026-11-05T13:00:00+01:00" if key == "reference_clock" else "0" * 64
            if key == "reference_clock":
                # Clock is part of record context; changing it changes pair compatibility.
                write_json(self.root / "r1.json", r)
                with self.assertRaisesRegex(Failure, "reviewer_context_mismatch"):
                    disagreements(self.root / "r1.json", self.normal / "R2.json", self.root / "bad")
            else:
                with self.assertRaises(Failure):
                    validate_record(r)

    def test_evidence_missed_by_machine_can_be_labelled(self):
        r = read_json(FIXTURES / "missed_audience/R1.json")
        self.assertFalse(any(c["kind"] == "audience" and c["role"] == "consultation" for c in build_ledger(r["packet"])["candidates"]))
        validate_record(r)
        output = self.root / "comparison"
        report = compare_prediction(self.prediction("missed_audience"), self.agreement("missed_audience"), output)
        audience = next(x for x in report["fields"] if x["field"] == "audience")
        self.assertEqual(audience["outcome"], "missing_information")

    def test_bad_spans_values_and_pending_answers_rejected(self):
        changes = [lambda r: r["labels"]["deadline"]["evidence"][0].update(start=True),
                   lambda r: r["labels"]["deadline"]["evidence"][0].update(quote="not original"),
                   lambda r: r["labels"]["deadline"].update(value="2026-02-30"),
                   lambda r: r["labels"]["deadline"].update(state="unannotated"),
                   lambda r: r["labels"]["audience"]["value"]["qualifications"].append("invented qualification"),
                   lambda r: r["labels"]["subject"].update(value="invented category")]
        for change in changes:
            r = read_json(self.normal / "R1.json")
            change(r)
            with self.assertRaises(Failure):
                validate_record(r)

    def test_disagreements_preserve_exact_originals(self):
        output = self.root / "check"
        report = disagreements(self.normal / "R1.json", self.normal / "R2.json", output)
        self.assertEqual(report["status"], "awaiting_human_adjudication")
        self.assertFalse(report["labels_agreed"])
        self.assertEqual([d["field"] for d in report["differences"]], ["deadline"])
        for code in ("R1", "R2"):
            self.assertEqual((output / (code + ".json")).read_bytes(), (self.normal / (code + ".json")).read_bytes())
        for value in read_json(output / "adjudication-template.json")["labels"].values():
            self.assertEqual(value["state"], "unannotated")
        with self.assertRaisesRegex(Failure, "human_adjudication_required"):
            agree(output / "R1.json", output / "R2.json", output / "adjudication-template.json", self.root / "bad")

    def test_identical_records_still_need_adjudication(self):
        fixtures = FIXTURES / "missing_year"
        report = disagreements(fixtures / "R1.json", fixtures / "R2.json", self.root / "check")
        self.assertEqual(report["differences"], [])
        self.assertFalse(report["labels_agreed"])

    def test_adjudication_bound_to_originals(self):
        changed = self.root / "R1.json"
        changed.write_bytes((self.normal / "R1.json").read_bytes() + b"\n")
        with self.assertRaisesRegex(Failure, "adjudication_originals_mismatch"):
            agree(changed, self.normal / "R2.json", self.normal / "adjudication.json", self.root / "bad")

    def test_tampered_agreement_rejected(self):
        directory = self.agreement()
        a = read_json(directory / "agreement.json")
        a["labels"]["deadline"]["value"] = "2026-11-19"
        write_json(directory / "agreement.json", a)
        with self.assertRaisesRegex(Failure, "agreement_artifact_mismatch"):
            load_agreement(directory)

    def test_scoring_does_not_extract_and_accepts_historical_engine(self):
        prediction, agreement = self.prediction(), self.agreement()
        meta = read_json(prediction / "metadata.json")
        meta["engine_sha256"] = "0" * 64
        write_json(prediction / "metadata.json", meta)
        manifest = read_json(prediction / "manifest.json")
        manifest["metadata.json"] = sha((prediction / "metadata.json").read_bytes())
        write_json(prediction / "manifest.json", manifest)
        with patch("horingsklar.verify.build_ledger", side_effect=AssertionError("No extraction")), patch("horingsklar.evidence.build_ledger", side_effect=AssertionError("No extraction")):
            report = compare_prediction(prediction, agreement, self.root / "score")
        self.assertEqual(report["wrong_asserted_fields"], [])
        self.assertTrue(all(r["outcome"] == "correct_value" for r in report["fields"]))
        self.assertFalse(report["extraction_rerun"])
        self.assertEqual(report["record_kind"], "ARTIFICIAL_DEVELOPMENT")

    def test_prediction_packet_and_clock_must_match(self):
        agreement = self.agreement()
        for name, clock in (("missing_year", CLOCK), ("normal", "2026-11-06T12:00:00+01:00")):
            with self.assertRaisesRegex(Failure, "prediction_annotation_context_mismatch"):
                compare_prediction(self.prediction(name, clock), agreement, self.root / "bad")

    def test_wrong_assertion_not_erased_by_needs_review(self):
        result = read_json(self.prediction() / "result.json")
        result["status"] = "needs_review"
        result["deadline"]["state"] = "unclear"
        result["deadline"]["value"]["date"] = "2026-11-19"
        result["audience"]["value"] = "Wrong artificial wording"
        rows = differences(projected(result), read_json(self.normal / "R1.json")["labels"])
        self.assertEqual(next(r for r in rows if r["field"] == "deadline")["outcome"], "wrong_asserted_value")
        audience = next(r for r in rows if r["field"] == "audience")
        self.assertEqual(audience["outcome"], "wrong_asserted_value")
        self.assertEqual(audience["missing_qualifications"], ["inkludert lokale biblioteklag"])

    def test_appropriate_uncertainty_and_missing_information(self):
        report = compare_prediction(self.prediction("missing_year"), self.agreement("missing_year"), self.root / "score")
        self.assertEqual(next(r for r in report["fields"] if r["field"] == "deadline")["outcome"], "appropriate_uncertainty")
        label = read_json(self.normal / "R1.json")["labels"]
        prediction = projected(read_json(self.prediction() / "result.json"))
        prediction["deadline"] = {"state": "not_stated", "value": None}
        self.assertEqual(differences(prediction, label)[0]["outcome"], "missing_information")

    def test_output_not_overwritten_and_stop_checked(self):
        (self.root / "occupied").mkdir()
        with self.assertRaisesRegex(Failure, "annotation_output_already_exists"):
            generate_templates(self.normal / "packet.json", CLOCK, self.root / "occupied")
        (self.root / "STOP").touch()
        with self.assertRaisesRegex(Failure, "stop_requested"):
            generate_templates(self.normal / "packet.json", CLOCK, self.root / "blank", stop=StopControl(self.root / "STOP"))

    def test_event_order_not_scored_as_semantic_disagreement(self):
        labels = read_json(self.normal / "R1.json")["labels"]
        p = projected(read_json(self.prediction() / "result.json"))
        e = copy.deepcopy(labels["events"]["value"][0])
        e["role"] = "webinar"
        labels["events"]["value"].append(e)
        p["events"]["value"].insert(0, {k: v for k, v in e.items() if k != "evidence"})
        self.assertEqual(next(r for r in differences(p, labels) if r["field"] == "events")["outcome"], "correct_value")


if __name__ == "__main__":
    unittest.main()
