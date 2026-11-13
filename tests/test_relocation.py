"""Small artificial filesystem tests; never moves/deletes the actual checkout."""
import importlib.util
from pathlib import Path
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('relocate_project', ROOT / 'scripts/relocate_project.py')
move = importlib.util.module_from_spec(spec)
spec.loader.exec_module(move)


class Relocation(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.source = Path(self.tmp.name) / 'source'
        self.destination = Path(self.tmp.name) / 'destination'
        for name, data in {'.git/objects/example': b'git object\x00\xff',
                           'task-state/task001/attempt.json': b'{"state":"consumed"}',
                           'model-assets/example.gguf.part': b'partial bytes',
                           'untracked.txt': b'uncommitted local content'}.items():
            path = self.source / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(data)

    def test_hidden_state_untracked_and_partial_bytes_are_preserved(self):
        before = move.snapshot(self.source)
        move.copy_verified(self.source, self.destination, before)
        self.assertEqual(move.snapshot(self.destination), before)
        self.assertEqual(move.snapshot(self.source), before)
        move.copy_verified(self.source, self.destination, before)
        self.assertEqual(move.snapshot(self.destination), before)

    def test_differing_destination_is_not_overwritten(self):
        self.destination.mkdir()
        (self.destination / 'untracked.txt').write_bytes(b'unrelated work')
        before = move.snapshot(self.source)
        with self.assertRaisesRegex(RuntimeError, 'Differing destination preserved'):
            move.copy_verified(self.source, self.destination, before)
        self.assertEqual((self.destination / 'untracked.txt').read_bytes(), b'unrelated work')
        self.assertEqual(move.snapshot(self.source), before)

    def test_source_mutation_is_detected_without_deleting_either_copy(self):
        before = move.snapshot(self.source)
        (self.source / 'untracked.txt').write_bytes(b'later work')
        with self.assertRaisesRegex(RuntimeError, 'Copy verification failed'):
            move.copy_verified(self.source, self.destination, before)
        self.assertEqual((self.source / 'untracked.txt').read_bytes(), b'later work')
        self.assertEqual((self.destination / 'untracked.txt').read_bytes(), b'later work')
