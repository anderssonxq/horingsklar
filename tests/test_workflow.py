import copy
import json
import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from horingsklar.admission import admit
from horingsklar.common import (Failure, MAX_PACKET_BYTES, StopControl, read_json,
                               reference_clock, sha, text_hash, write_json)
from horingsklar.evidence import build_ledger
from horingsklar.interpret import interpret
from horingsklar.pipeline import run
from horingsklar.render import render
from horingsklar.resolve import resolve
from horingsklar.verify import verify

ROOT = Path(__file__).resolve().parents[1]
CLOCK = "2026-11-05T12:00:00+01:00"


def fixture(name="normal"):
    return read_json(ROOT / "fixtures" / (name + ".json"))


def changed_text(text):
    p = fixture()
    p["sources"][0].update(text=text, text_sha256=text_hash(text))
    return p


def evaluate(packet, clock=CLOCK):
    clock = reference_clock(clock)
    admit(packet, clock)
    ledger = build_ledger(packet)
    decision = interpret(ledger)
    return ledger, decision, resolve(packet, ledger, decision, clock)


class ParserTests(unittest.TestCase):
    def test_normal_is_useful_and_separates_roles(self):
        ledger, _, result = evaluate(fixture())
        self.assertEqual(result["status"], "ready_for_review")
        self.assertEqual(result["deadline"]["value"]["date"], "2026-11-20")
        self.assertEqual(result["deadline"]["value"]["time"], "14:00")
        self.assertEqual(result["deadline"]["calendar"]["days"], 15)
        self.assertEqual(result["events"][0]["value"]["date"], "2026-11-10")
        self.assertEqual(result["publication_dates"][0]["value"]["date"], "2026-11-02")
        self.assertEqual(result["case_reference"]["value"], "2026/123")
        self.assertEqual(result["subject"]["category"], "culture")
        self.assertIn("inkludert lokale biblioteklag", result["audience"]["value"])
        self.assertNotIn("alle interesserte", result["audience"]["value"])
        self.assertEqual(len(result["event_audience"]), 1)
        self.assertEqual(result["subject"]["catalogue_review"], "pending")
        text = fixture()["sources"][0]["text"]
        for c in ledger["candidates"]:
            self.assertEqual(c["quote"], text[c["start"]:c["end"]])
        self.assertEqual(ledger, build_ledger(fixture()))

    def test_publication_is_not_deadline(self):
        _, _, result = evaluate(fixture("publication_vs_deadline"))
        self.assertEqual(result["deadline"]["value"]["date"], "2026-11-20")

    def test_missing_year_stays_unknown(self):
        _, _, result = evaluate(fixture("missing_year"))
        self.assertIsNone(result["deadline"]["value"])
        self.assertIn("missing_year", result["deadline"]["reasons"])
        self.assertEqual(result["status"], "needs_review")

    def test_no_time_is_not_midnight(self):
        _, _, result = evaluate(fixture("no_time"), "2026-11-20T16:00:00+01:00")
        self.assertIsNone(result["deadline"]["value"]["time"])
        self.assertFalse(result["deadline"]["value"]["time_stated"])
        self.assertIsNone(result["deadline"]["calendar"]["instant"])
        self.assertEqual(result["deadline"]["calendar"]["status"], "same_date_time_unspecified")

    def test_no_consultation_audience_does_not_use_event_audience(self):
        _, _, result = evaluate(fixture("unspecified_audience"))
        self.assertEqual(result["audience"]["state"], "unspecified")

    def test_consultation_subject_is_not_audience(self):
        result = evaluate(changed_text("Høringen gjelder bibliotekplan i Innlandet.\n"))[2]
        self.assertEqual(result["audience"]["state"], "unspecified")
        self.assertEqual(result["subject"]["category"], "culture")

    def test_negative_audience_not_positive(self):
        ledger, _, result = evaluate(fixture("negative_audience"))
        self.assertEqual(result["audience"]["state"], "unclear")
        self.assertIsNone(result["audience"]["value"])
        self.assertIn("ikke", next(c["quote"] for c in ledger["candidates"] if c["id"] in result["audience"]["evidence"]))

    def test_multiline_audience_keeps_qualifications(self):
        p = changed_text("Høringsinstanser:\nKommuner og organisasjoner.\nUnntatt organisasjoner utenfor Innlandet.\n\nHøringsfrist: 20. november 2026\n")
        result = evaluate(p)[2]
        self.assertIn("Unntatt organisasjoner utenfor Innlandet", result["audience"]["value"])
        self.assertNotIn("Høringsfrist", result["audience"]["value"])
        self.assertEqual(evaluate(changed_text("Høringsinstanser:\n\n"))[2]["audience"]["state"], "unclear")

    def test_multiple_deadlines_unclear(self):
        _, _, result = evaluate(fixture("conflicting_deadlines"))
        self.assertIsNone(result["deadline"]["value"])
        self.assertEqual(result["deadline"]["state"], "unclear")

    def test_unknown_abstains(self):
        self.assertEqual(evaluate(fixture("unknown"))[2]["status"], "abstain")

    def test_headings_numeric_iso_and_invalid_dates(self):
        for written in ("20.11.2026", "2026-11-20", "20. november 2026"):
            result = evaluate(changed_text("Høringsfrist:\n" + written + "\n"))[2]
            self.assertEqual(result["deadline"]["value"]["date"], "2026-11-20")
        result = evaluate(changed_text("Høringsfrist: 31. februar 2026\n"))[2]
        self.assertEqual(result["deadline"]["state"], "unclear")

    def test_qualified_dates_and_unsupported_time(self):
        for written in ("ikke 20. november 2026", "20. november 2026 kl. 14", "20. november 2026 kl. 14.00 UTC", "20. november 2026 kl. 14:00:30"):
            with self.subTest(written=written):
                result = evaluate(changed_text("Høringsfrist: " + written))[2]
                self.assertEqual(result["deadline"]["state"], "unclear")

    def test_dst_clock_ambiguity_is_explicit(self):
        for written in ("25. oktober 2026 kl. 02.30", "29. mars 2026 kl. 02.30"):
            result = evaluate(changed_text("Høringsfrist: " + written))[2]
            self.assertEqual(result["deadline"]["calendar"]["status"], "ambiguous_or_nonexistent_local_time")
            self.assertEqual(result["deadline"]["state"], "unclear")

    def test_reference_clock_offset_required_and_converted(self):
        with self.assertRaises(Failure):
            reference_clock("2026-11-05T12:00:00")
        self.assertEqual(reference_clock("2026-11-05T11:00:00Z").isoformat(), CLOCK)

    def test_instruction_text_is_data_and_html_escaped(self):
        p = fixture("instruction_like")
        _, _, result = evaluate(p)
        self.assertEqual(result["deadline"]["value"]["date"], "2026-11-20")
        self.assertIn("unassigned_dates", result["issues"])
        p = changed_text('Høringsinstanser: <script>alert("x")</script> [lenke](https://example.invalid)')
        ledger, _, result = evaluate(p)
        card = render(p, ledger, result)
        self.assertNotIn("<script>", card)
        self.assertIn("&lt;script&gt;", card)


class AdmissionAndSelectionTests(unittest.TestCase):
    def test_hash_mismatch(self):
        with self.assertRaisesRegex(Failure, "source_hash_mismatch"):
            evaluate(fixture("bad_hash"))

    def test_pending_real_review(self):
        with self.assertRaisesRegex(Failure, "human_review_incomplete"):
            evaluate(fixture("real_review_pending"))

    def test_unsupported_scope(self):
        with self.assertRaisesRegex(Failure, "exactly_one_source"):
            evaluate(fixture("two_sources"))

    def test_schema_and_kind(self):
        for field, value in (("input_kind", "PDF"), ("schema_version", True), ("sources", [])):
            p = fixture()
            p[field] = value
            with self.assertRaises(Failure):
                evaluate(p)

    def test_privacy_metadata_backstop(self):
        p = fixture()
        p["sources"][0]["locator"] = "someone@example.invalid"
        with self.assertRaisesRegex(Failure, "privacy_pattern_flagged"):
            evaluate(p)

    def test_line_endings_are_not_silently_normalized(self):
        with self.assertRaisesRegex(Failure, "text_requires_lf"):
            evaluate(changed_text("Høringsfrist:\r\n20. november 2026"))

    def test_unsupported_selection_and_fabricated_value(self):
        p = fixture()
        ledger, decision, _ = evaluate(p)
        bad = copy.deepcopy(decision)
        bad["deadline"] = ["ev-unsupported"]
        with self.assertRaisesRegex(Failure, "unsupported_candidate"):
            resolve(p, ledger, bad, reference_clock(CLOCK))
        bad = copy.deepcopy(decision)
        bad["deadline_value"] = "2026-11-19"
        with self.assertRaisesRegex(Failure, "invalid_decision_fields"):
            resolve(p, ledger, bad, reference_clock(CLOCK))

    def test_publication_selection_and_omission_rejected(self):
        p = fixture()
        ledger, decision, _ = evaluate(p)
        for replacement in (decision["publication"], []):
            bad = copy.deepcopy(decision)
            bad["deadline"] = replacement
            with self.assertRaisesRegex(Failure, "inconsistent_or_omitted_selection"):
                resolve(p, ledger, bad, reference_clock(CLOCK))

    def test_candidate_bound(self):
        with self.assertRaisesRegex(Failure, "evidence_candidate_limit"):
            evaluate(changed_text("Høringsfrist: 20. november 2026\n" * 129))

    def test_altered_ledger_value_rejected(self):
        p = fixture()
        ledger, decision, _ = evaluate(p)
        deadline = next(c for c in ledger["candidates"] if c["id"] in decision["deadline"])
        deadline["value"]["date"] = "2026-11-19"
        with self.assertRaisesRegex(Failure, "inconsistent_evidence_ledger"):
            resolve(p, ledger, decision, reference_clock(CLOCK))

    def test_privacy_phone_formats(self):
        for number in ("12345678", "123 45 678", "12 34 56 78", "12345678901"):
            with self.assertRaisesRegex(Failure, "privacy_pattern_flagged"):
                evaluate(changed_text(number))

    def test_photo_credit_backstop(self):
        with self.assertRaisesRegex(Failure, "privacy_pattern_flagged"):
            evaluate(changed_text("Foto: SYNTHETIC TEST MARKER"))


class ArtifactTests(unittest.TestCase):
    def setUp(self):
        (ROOT / "tmp").mkdir(exist_ok=True)
        self.temp = tempfile.TemporaryDirectory(dir=ROOT / "tmp")
        self.root = Path(self.temp.name)
        self.stop = StopControl(self.root / "STOP")

    def tearDown(self):
        self.temp.cleanup()

    def run_normal(self):
        return run(ROOT / "fixtures/normal.json", self.root / "runs", CLOCK, self.stop)[0]

    def refresh_manifest(self, directory, name):
        manifest = read_json(directory / "manifest.json")
        manifest[name] = sha((directory / name).read_bytes())
        write_json(directory / "manifest.json", manifest)

    def test_complete_saved_verification_and_unique_runs(self):
        first = self.run_normal()
        self.assertTrue(verify(first)["verified"])
        second = run(ROOT / "fixtures/normal.json", self.root / "runs", CLOCK, StopControl(self.root / "STOP"))[0]
        self.assertNotEqual(first, second)

    def test_tamper_card_and_refresh_manifest_still_fails(self):
        directory = self.run_normal()
        path = directory / "card.md"
        path.write_bytes(path.read_bytes() + b"\nChanged\n")
        with self.assertRaisesRegex(Failure, "artifact_digest_mismatch"):
            verify(directory)
        self.refresh_manifest(directory, "card.md")
        with self.assertRaisesRegex(Failure, "rendering_recomputation_mismatch"):
            verify(directory)

    def test_tampered_source_and_selection(self):
        for name in ("packet.json", "decision.json", "result.json", "ledger.json"):
            with self.subTest(name=name):
                directory = run(ROOT / "fixtures/normal.json", self.root / "runs", CLOCK, StopControl(self.root / "STOP"))[0]
                artifact = read_json(directory / name)
                if name == "packet.json":
                    artifact["sources"][0]["text"] += " altered"
                elif name == "decision.json":
                    artifact["deadline"] = ["not-supported"]
                elif name == "result.json":
                    artifact["deadline"]["value"]["date"] = "2026-11-19"
                else:
                    artifact["candidates"][0]["quote"] = "changed"
                write_json(directory / name, artifact)
                self.refresh_manifest(directory, name)
                with self.assertRaises(Failure):
                    verify(directory)

    def test_rejection_does_not_save_raw_input(self):
        source = self.root / "input.json"
        p = fixture()
        p["sources"][0]["locator"] = "never-save@example.invalid"
        write_json(source, p)
        directory, status, code = run(source, self.root / "runs", CLOCK, self.stop)
        self.assertEqual((status, code), ("rejected", "privacy_pattern_flagged"))
        self.assertEqual({p.name for p in directory.iterdir()}, {"metadata.json", "failure.json", "manifest.json"})
        for p in directory.iterdir():
            self.assertNotIn("never-save", p.read_text("utf-8"))

    def test_bounded_read_and_duplicate_keys(self):
        path = self.root / "bad.json"
        for raw in (b" " * (MAX_PACKET_BYTES + 1), b'{"a":1,"a":2}', b'{"a":NaN}', b'\xff'):
            path.write_bytes(raw)
            with self.assertRaises(Failure):
                read_json(path)

    def test_stop_before_input_read(self):
        (self.root / "STOP").touch()
        directory, status, code = run(self.root / "nonexistent.json", self.root / "runs", CLOCK, self.stop)
        self.assertEqual((status, code), ("rejected", "stop_requested"))
        self.assertFalse((directory / "packet.json").exists())

    def test_environment_stop(self):
        with patch.dict(os.environ, {"HORINGSKLAR_STOP": "1"}):
            with self.assertRaisesRegex(Failure, "stop_requested"):
                StopControl(self.root / "STOP").check()

    def test_stop_between_every_stage(self):
        for target in range(2, 7):
            control = StopControl(self.root / "STOP")
            original = control.check
            def triggered():
                original()
                if control.checks == target:
                    raise Failure("stop_requested")
            control.check = triggered
            directory, status, code = run(ROOT / "fixtures/normal.json", self.root / "runs", CLOCK, control)
            self.assertEqual((status, code), ("rejected", "stop_requested"))
            meta = read_json(directory / "metadata.json")
            self.assertEqual(len(meta["stages_completed"]), target - 1)
            self.assertEqual(meta["stop_checks"], target)


if __name__ == "__main__":
    unittest.main()
