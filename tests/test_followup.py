"""Exact synthetic review follow-up cases, not human evaluation."""
import unittest
from test_review_repairs import evaluate, modified
from horingsklar.common import Failure
from horingsklar.contracts import validate_metadata
from scripts.check_review_repairs import assert_observations


class Followup(unittest.TestCase):
    def test_qualifiers_and_positive(self):
        old = 'Høringsfrist: 20. november 2026 kl. 14.00.'
        for suffix in (' er utsatt.', ' (utgått).'):
            result = evaluate(modified(old, old[:-1] + suffix + '\nNy frist blir kunngjort senere.'))[1]
            self.assertIsNone(result['deadline']['value'])
        self.assertEqual(evaluate(modified(old, 'Det kommer ikke påminnelse; ' + old))[1]['deadline']['state'], 'known')

    def test_roles(self):
        old = 'Høringsinstanser: Kommuner og frivillige organisasjoner i Innlandet, inkludert lokale biblioteklag.'
        r = evaluate(modified(old, 'Kun møtedeltakerne inviteres til å gi uttalelse på folkemøtet.'))[1]
        self.assertIsNone(r['audience']['value'])
        r = evaluate(modified('Saksnummer: 2026/123.', 'Se også vedtaket i sak 2025/456.'))[1]
        self.assertIsNone(r['case_reference']['value'])

    def test_missing_duplicate_probe_ids_fail(self):
        for rows in ([], [{'case':'model_boundary'}]*11):
            with self.assertRaises(RuntimeError):
                assert_observations(rows)
