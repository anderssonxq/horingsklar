"""Task001 readiness regressions; original synthetic review data only."""
import tempfile
import unittest
from pathlib import Path
from horingsklar.common import MAX_ARTIFACT_BYTES, Failure, read_json
from horingsklar.v2_io import run, write_artifact
from horingsklar.verify import verify

ROOT=Path(__file__).resolve().parents[1]


class Readiness(unittest.TestCase):
    def setUp(self):
        (ROOT/'tmp').mkdir(exist_ok=True)

    def test_original_escaped_card_overflow_rejected(self):
        with tempfile.TemporaryDirectory(dir=ROOT/'tmp') as tmp:
            directory,status,code=run(ROOT/'reviews/d6f933e/contract-confirmation/render-byte-bound-input.json',Path(tmp),'2026-11-05T12:00:00+01:00')
            self.assertEqual((status,code),('rejected','artifact_byte_limit_exceeded'))
            self.assertFalse((directory/'card.md').exists())
            self.assertEqual(read_json(directory/'failure.json')['code'],code)
            self.assertTrue(all(p.stat().st_size<=MAX_ARTIFACT_BYTES for p in directory.iterdir()))

    def test_all_artifact_kinds_bound_before_write(self):
        with tempfile.TemporaryDirectory(dir=ROOT/'tmp') as tmp:
            for name in ('packet.json','ledger.json','decision.json','result.json','metadata.json','manifest.json','card.md'):
                path=Path(tmp)/name
                with self.assertRaisesRegex(Failure,'artifact_byte_limit_exceeded'):
                    write_artifact(path,b'x'*(MAX_ARTIFACT_BYTES+1),raw=True)
                self.assertFalse(path.exists())

    def test_normal_positive_and_original_diagnostics(self):
        with tempfile.TemporaryDirectory(dir=ROOT/'tmp') as tmp:
            directory,status,code=run(ROOT/'fixtures/v2/normal.json',Path(tmp),'2026-11-05T12:00:00+01:00')
            self.assertEqual(status,'ready_for_review');self.assertIsNone(code)
            self.assertTrue(verify(directory)['verified'])
            self.assertTrue(all(p.stat().st_size<=MAX_ARTIFACT_BYTES for p in directory.iterdir()))
        for name in ('reproduce_semantic_residuals.py','reproduce_contract_audit.py'):
            self.assertEqual((ROOT/'diagnostics/original-v1'/name).read_bytes(),(ROOT/'reviews/d6f933e/supplied-v1-diagnostics'/name).read_bytes())
