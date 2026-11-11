"""Synthetic review regressions and controls; not independent human gold."""
import copy
import tempfile
import unittest
from pathlib import Path, PurePosixPath
from unittest.mock import patch

from horingsklar.admission import admit, bounded_string
from horingsklar.annotations import agree, validate_record
from horingsklar.common import Failure, read_json, reference_clock, text_hash, write_json, sha
from horingsklar.contracts import validate_result, validate_metadata
from horingsklar.evidence import build_ledger
from horingsklar.interpret import interpret
from horingsklar.resolve import resolve
from horingsklar.pipeline import run
from horingsklar.scoring import compare_prediction
from scripts.check_annotations import historical_run_name

ROOT = Path(__file__).resolve().parents[1]
CLOCK = "2026-11-05T12:00:00+01:00"


def evaluate(packet):
    clock = reference_clock(CLOCK)
    admit(packet, clock)
    ledger = build_ledger(packet)
    return ledger, resolve(packet, ledger, interpret(ledger), clock)


def modified(old, new):
    packet = read_json(ROOT / "fixtures/normal.json")
    source = packet["sources"][0]
    source["text"] = source["text"].replace(old, new)
    source["text_sha256"] = text_hash(source["text"])
    return packet


class ReviewRepairs(unittest.TestCase):
    def test_R1_review_deadlines_withheld(self):
        for name in ("negated_before_cue", "negated_after_date", "former_deadline"):
            with self.subTest(name=name):
                ledger, result = evaluate(read_json(ROOT / "evidence/review-repair/before" / name / "input.json"))
                self.assertIsNone(result["deadline"]["value"])
                self.assertNotEqual(result["status"], "ready_for_review")
                self.assertTrue(any(c["kind"] == "date" for c in ledger["candidates"]))

    def test_R1_positive_controls(self):
        original = "Høringsfrist: 20. november 2026 kl. 14.00."
        for text in (original, "Det er ikke folkemøte i dag; " + original,
                     "Det kommer ikke påminnelse. " + original,
                     original + " Det sendes ikke påminnelser.",
                     "Det kommer ikke påminnelse, men " + original):
            with self.subTest(text=text):
                result = evaluate(modified(original, text))[1]
                self.assertEqual(result["deadline"]["value"]["date"], "2026-11-20")
        self.assertEqual(evaluate(read_json(ROOT / "fixtures/normal.json"))[1]["status"], "ready_for_review")

    def test_R2_event_only_and_consultation_controls(self):
        _, result = evaluate(read_json(ROOT / "evidence/review-repair/before/event_only_audience/input.json"))
        self.assertIsNone(result["audience"]["value"])
        self.assertIn("under møtet", result["event_audience"][0]["wording"])
        old = "Høringsinstanser: Kommuner og frivillige organisasjoner i Innlandet, inkludert lokale biblioteklag."
        for wording in ("Kommuner inviteres til å gi uttalelse til høringen.",
                        "Kommuner inviteres til å sende høringssvar."):
            self.assertEqual(evaluate(modified(old, wording))[1]["audience"]["state"], "known")

    def test_R3_cross_reference_retained_but_not_selected(self):
        ledger, result = evaluate(read_json(ROOT / "evidence/review-repair/before/cross_reference/input.json"))
        self.assertIsNone(result["case_reference"]["value"])
        self.assertTrue(any(c["role"] == "cross_reference" and c["value"] == "2025/456" for c in ledger["candidates"]))
        both = modified("Saksnummer: 2026/123.", "Saksnummer: 2026/123; Se også sak 2025/456.")
        self.assertEqual(evaluate(both)[1]["case_reference"]["value"], "2026/123")

    def test_R6_raw_source_metadata_annotation_limits(self):
        with self.assertRaisesRegex(Failure, "invalid_text_size"):
            evaluate(read_json(ROOT / "evidence/review-repair/before/raw_text_bound/input.json"))
        self.assertFalse(bounded_string(" " * 300 + "x", 300))
        self.assertFalse(bounded_string(" \n\t", 300))
        self.assertTrue(bounded_string(" x ", 3))
        packet = read_json(ROOT / "fixtures/normal.json")
        packet["sources"][0]["locator"] = "x" + " " * 300
        with self.assertRaisesRegex(Failure, "missing_provenance"):
            evaluate(packet)
        record = read_json(ROOT / "fixtures/annotations/normal/R1.json")
        record["labels"]["deadline"]["note"] = "x" + " " * 1000
        with self.assertRaisesRegex(Failure, "invalid_annotation_note"):
            validate_record(record)

    def test_R7_both_path_syntaxes_and_portable_identity(self):
        summary = read_json(ROOT / "evidence/phase1-checkpoint/acceptance/summary.json")
        name = historical_run_name(summary)
        self.assertNotEqual(PurePosixPath(summary["normal_run"]).name, name)
        self.assertEqual(historical_run_name({"normal_run": "/tmp/normal/" + name}), name)
        self.assertEqual(historical_run_name({"normal_run_id": name}), name)
        with self.assertRaises(Failure):
            historical_run_name({"normal_run_id": "../escape"})

    def test_R5_full_contract_and_historical_scoring(self):
        (ROOT / "tmp").mkdir(exist_ok=True)
        with tempfile.TemporaryDirectory(dir=ROOT / "tmp") as temp:
            base = Path(temp)
            fixture = ROOT / "fixtures/annotations/normal"
            agree(fixture / "R1.json", fixture / "R2.json", fixture / "adjudication.json", base / "agreement")
            directory = run(fixture / "packet.json", base / "runs", CLOCK)[0]
            original = read_json(directory / "result.json")
            validate_result(original)
            validate_metadata(read_json(directory / "metadata.json"))
            mutations = [lambda r: r.update(schema_version=999), lambda r: r.update(schema_version=True),
                         lambda r: r["deadline"]["value"].update(year_stated="true"),
                         lambda r: r["deadline"]["value"].update(time_stated=1),
                         lambda r: r["deadline"]["value"].update(problem={"bad": 1}),
                         lambda r: r["deadline"]["value"].update(date="2026-02-30"),
                         lambda r: r["deadline"]["value"].update(time="25:00"),
                         lambda r: r["events"][0].update(role="invented"),
                         lambda r: r["publication_dates"][0]["value"].update(time_stated="false"),
                         lambda r: r["subject"].update(category=[]),
                         lambda r: r["audience"].update(value=123),
                         lambda r: r["deadline"]["calendar"].update(days=True),
                         lambda r: r["event_audience"][0].update(problem={}),
                         lambda r: r.update(warnings="warning"), lambda r: r.update(extra="unexpected")]
            for i, mutate in enumerate(mutations):
                result = copy.deepcopy(original)
                mutate(result)
                write_json(directory / "result.json", result)
                manifest = read_json(directory / "manifest.json")
                manifest["result.json"] = sha((directory / "result.json").read_bytes())
                write_json(directory / "manifest.json", manifest)
                with self.subTest(i=i), patch("horingsklar.evidence.build_ledger", side_effect=AssertionError("No extraction")):
                    with self.assertRaises(Failure):
                        compare_prediction(directory, base / "agreement", base / str(i))
                    self.assertEqual(read_json(base / str(i) / "invalid-prediction.json")["status"], "invalid_output")
                    self.assertFalse((base / str(i) / "comparison.json").exists())


if __name__ == "__main__":
    unittest.main()
