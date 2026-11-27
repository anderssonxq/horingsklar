"""Runner controls use the actual service, with explicitly simulated dependencies."""
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
from horingsklar import evaluate_product as ev


class CurrentProductEvaluation(unittest.TestCase):
    def setUp(self):
        self.manifest=json.loads(ev.MANIFEST.read_bytes())
        self.cases={c['id']:c for c in self.manifest['cases']}

    def test_frozen_inputs_still_match_declared_hashes(self):
        self.assertEqual(len(self.cases),17)
        for c in self.cases.values():self.assertEqual(ev.input_hash(c['input']),c['input_sha256'])
        self.assertEqual(sum(c['max_live_completions'] for c in self.cases.values()),15)
        self.assertEqual(ev.sha((ev.PROJECT_ROOT/self.manifest['pdf_fixture']).read_bytes()),self.manifest['pdf_sha256'])

    def test_summary_failures_keep_facts_without_retry(self):
        with tempfile.TemporaryDirectory() as d:
            for name in ('fault-summary-timeout','fault-summary-malformed'):
                result=ev.dependency_case(self.cases[name],self.cases['notice-normal']['input'],self.manifest['reference_clock'],Path(d)/name)
                self.assertEqual(result['classification'],'fault_propagated')
                self.assertEqual(result['summary_label'],'source_excerpt')
                self.assertTrue(result['valid_facts_survive']);self.assertFalse(result['retry_observed'])
                self.assertEqual(result['actual_model_requests'],0)

    def test_actual_production_input_and_output_guards_with_simulated_transport(self):
        with tempfile.TemporaryDirectory() as d:
            r=ev.bounds_case(None,Path(d)/'bounds')
            self.assertEqual(r['classification'],'bounds_enforced')
            self.assertEqual((r['accepted_formatted_tokens'],r['rejected_formatted_tokens'],r['n_predict']),(6144,6145,2048))

    def test_export_does_not_inherit_parent_git_identity(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d);(root/'requirements.txt').write_text('');(root/'start-horingsklar.cmd').write_text('')
            with patch.object(ev,'PROJECT_ROOT',root),patch.object(ev,'MANIFEST',root/'requirements.txt'),patch.object(ev.subprocess,'check_output',return_value='C:/some/parent\n'):
                # Config reads are real, so supply the two required pins.
                (root/'config').mkdir()
                for name in ('prototype-model.json','pdf-product-policy.json'):(root/'config'/name).write_text('{}')
                self.assertEqual(ev.identity()['git'],{'available':False})

    def test_default_cli_never_constructs_live_model_and_preserves_output(self):
        with tempfile.TemporaryDirectory() as d:
            out=Path(d)/'offline'
            args=['evaluate-product','--out',str(out),'--cases','notice-original-library','notice-rejected']
            with patch('sys.argv',args),patch.object(ev,'ObservedModel',side_effect=AssertionError('Live construction in offline mode')):
                ev.main()
                report=json.loads((out/'evaluation.json').read_bytes())
                self.assertEqual(report['real_completion_intents'],0)
                self.assertEqual([c['classification'] for c in report['cases']],['not_model_evaluated','correct_rejection'])
                with self.assertRaises(FileExistsError):ev.main()
