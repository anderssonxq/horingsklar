"""Offline actual-response contract regressions; zero runtime/model operations."""
import copy
import json
from pathlib import Path
import shutil
import tempfile
import unittest
from unittest.mock import patch

from horingsklar.common import Failure,canonical,read_json,sha
from horingsklar.model_dev import REAL_METHOD,adapt
from horingsklar.native_response import validate_native_response
from horingsklar.offline_reassessment import (ORIGINAL_DIRECTORY,ORIGINAL_RESPONSE_SHA,
    load_saved,reassess)
from horingsklar.qwen_live import LiveJournal,budget_audit,validate_live_response

ROOT=Path(__file__).resolve().parents[1]


class NativeResponse(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.directory=ROOT/ORIGINAL_DIRECTORY
        cls.original,cls.binding=load_saved(cls.directory)

    def setUp(self):
        self.data=copy.deepcopy(self.original);self.response=self.data['raw-response.bin']
        self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup)
        self.path=Path(self.tmp.name)

    def validate(self):return validate_native_response(self.response,self.data)

    def test_actual_native_shape_and_original_legacy_verdict(self):
        self.assertNotIn('n_ctx',self.response['generation_settings'])
        payload,accounting=self.validate()
        self.assertEqual(payload,self.response['content'].encode('ascii'))
        self.assertEqual(accounting['prompt_tokens'],3992)
        self.assertEqual(accounting['generated_tokens'],297)
        self.assertEqual(accounting['slot_history_tokens'],4288)
        self.assertEqual(accounting['actual_cache_reuse'],0)
        self.assertEqual(accounting['context'],8192)
        with self.assertRaisesRegex(Failure,'unexpected_prompt_cache_reuse'):
            validate_live_response(self.response,self.data['prompt-tokens.json']['tokens'])

    def test_unchanged_proposal_still_rejected_by_shared_validator(self):
        payload,_=self.validate()
        with self.assertRaisesRegex(Failure,'v2_temporal_coverage'):
            adapt(payload,self.data['ledger.json'],REAL_METHOD)

    def test_nonzero_actual_reuse_is_rejected(self):
        self.response['timings']['cache_n']=1
        with self.assertRaisesRegex(Failure,'native_actual_cache_reuse'):self.validate()

    def test_every_runtime_count_missing_boolean_float_negative_or_string(self):
        for path in (('tokens_cached',),('tokens_evaluated',),('tokens_predicted',),
                     ('timings','cache_n'),('timings','prompt_n'),('timings','predicted_n')):
            for invalid in (None,True,False,1.0,-1,'3992',{},[]):
                with self.subTest(path=path,invalid=invalid):
                    self.data=copy.deepcopy(self.original);self.response=self.data['raw-response.bin']
                    container=self.response
                    for key in path[:-1]:container=container[key]
                    if invalid is None:container.pop(path[-1])
                    else:container[path[-1]]=invalid
                    with self.assertRaises(Failure):self.validate()

    def test_inconsistent_accounting_rejected(self):
        for path,value in [(('tokens_cached',),4287),(('tokens_cached',),4289),
            (('tokens_evaluated',),3991),(('tokens_predicted',),298),
            (('timings','prompt_n'),3991),(('timings','predicted_n'),296),
            (('tokens_predicted',),2049)]:
            with self.subTest(path=path):
                self.data=copy.deepcopy(self.original);self.response=self.data['raw-response.bin']
                container=self.response
                for key in path[:-1]:container=container[key]
                container[path[-1]]=value
                with self.assertRaises(Failure):self.validate()

    def test_context_and_slot_evidence_required_and_strict(self):
        changes=[('slots.json',None),('slots.json',[]),('properties.json',{}),
                 ('slots.json',[{**self.original['slots.json'][0],'n_ctx':True}]),
                 ('slots.json',[{**self.original['slots.json'][0],'n_ctx':8191}]),
                 ('slots.json',[{**self.original['slots.json'][0],'id':False}]),
                 ('slots.json',[{**self.original['slots.json'][0],'id':1}])]
        for file,value in changes:
            with self.subTest(file=file,value=value):
                self.data=copy.deepcopy(self.original);self.response=self.data['raw-response.bin']
                if value is None:self.data.pop(file)
                else:self.data[file]=value
                with self.assertRaises(Failure):self.validate()
        for value in (None,True,8192.0,'8192',4096):
            self.data=copy.deepcopy(self.original);self.response=self.data['raw-response.bin']
            self.data['properties.json']['default_generation_settings']['n_ctx']=value
            with self.assertRaises(Failure):self.validate()
        self.data=copy.deepcopy(self.original);self.response=self.data['raw-response.bin'];self.response['id_slot']=True
        with self.assertRaises(Failure):self.validate()

    def test_request_and_token_lists_cross_checked(self):
        for kind in ('request_id','reply_id','request_tokens','counted_bool','tokenization',
                     'formatted','response_prompt','schema','ready_sampling','model'):
            with self.subTest(kind=kind):
                self.data=copy.deepcopy(self.original);self.response=self.data['raw-response.bin']
                if kind=='request_id':self.data['completion-request.json']['id_slot']=1
                elif kind=='reply_id':self.response['id_slot']=1
                elif kind=='request_tokens':self.data['completion-request.json']['prompt'][0]+=1
                elif kind=='counted_bool':self.data['prompt-tokens.json']['tokens'][0]=True
                elif kind=='tokenization':self.data['tokenization.json']['response']['tokens'][0]['id']+=1
                elif kind=='formatted':self.data['formatted-prompt.json']['prompt']+='extra'
                elif kind=='response_prompt':self.response['prompt']+='extra'
                elif kind=='schema':self.data['completion-request.json']['json_schema']={}
                elif kind=='ready_sampling':self.data['runtime-ready.json']['requested_sampling']['seed']=43
                else:self.data['properties.json']['model_path']='another-model.gguf'
                with self.assertRaises(Failure):self.validate()

    def test_stop_truncation_sampling_types_and_generated_ids_strict(self):
        mutations=[('stop',False),('truncated',True),('stop_type','limit'),('tokens',[True]),('content','æ')]
        for key,value in mutations:
            self.data=copy.deepcopy(self.original);self.response=self.data['raw-response.bin'];self.response[key]=value
            with self.subTest(key=key),self.assertRaises(Failure):self.validate()
        for key,value in [('seed',True),('seed',42.0),('temperature',True),('n_predict',2048.0),
                          ('max_tokens',True),('samplers',['top_k','temperature']),('top_k',40.0)]:
            self.data=copy.deepcopy(self.original);self.response=self.data['raw-response.bin']
            self.response['generation_settings'][key]=value
            with self.subTest(key=key),self.assertRaises(Failure):self.validate()

    def test_file_tampering_detected_before_contract_or_proposal(self):
        for name in ('raw-response.bin','slots.json','properties.json','frozen-manifest.json','completion-request.json'):
            dest=self.path/name.replace('.','-');shutil.copytree(self.directory,dest)
            file=dest/name;file.write_bytes(file.read_bytes()+b' ')
            with self.subTest(name=name),self.assertRaisesRegex(Failure,'offline_artifact_digest'):
                load_saved(dest)

    def test_rehashing_altered_manifest_does_not_replace_original_anchor(self):
        dest=self.path/'modified';shutil.copytree(self.directory,dest)
        slots=read_json(dest/'slots.json');slots[0]['n_ctx']=8191
        (dest/'slots.json').write_bytes(canonical(slots))
        manifest=read_json(dest/'manifest.json');manifest['slots.json']=sha((dest/'slots.json').read_bytes())
        (dest/'manifest.json').write_bytes(canonical(manifest))
        with self.assertRaisesRegex(Failure,'offline_original_manifest_changed'):load_saved(dest)

    def test_reassessment_has_separate_verdict_and_never_launches_runtime(self):
        before={p.name:p.read_bytes() for p in self.directory.iterdir()}
        with patch('horingsklar.qwen_runtime.Runtime.prepare',side_effect=AssertionError('runtime forbidden')),\
             patch('horingsklar.owned_process.OwnedProcess.__init__',side_effect=AssertionError('process forbidden')):
            report=reassess(self.directory,self.path/'audit')
        self.assertEqual(report['original']['execution_verdict'],'unexpected_prompt_cache_reuse')
        self.assertEqual(report['runtime_contract']['status'],'accepted')
        self.assertEqual(report['proposal']['code'],'v2_temporal_coverage')
        self.assertEqual(report['new_model_calls'],0);self.assertEqual(report['budget_remaining'],0)
        inventory=report['proposal']['temporal_inventory']
        self.assertEqual(inventory['duplicates'][0]['roles'],['meeting','webinar'])
        self.assertEqual(inventory['missing_ids'],['ev-e838aa81160ef1ba7d2f85b6'])
        self.assertEqual(before,{p.name:p.read_bytes() for p in self.directory.iterdir()})
        self.assertFalse((self.path/'audit/card.md').exists())

    def test_original_attempt_hash_and_consumed_budget_preserved(self):
        raw=(self.directory/'raw-response.bin').read_bytes();self.assertEqual(sha(raw),ORIGINAL_RESPONSE_SHA)
        attempt=(self.directory/'attempt.json').read_bytes()
        self.assertEqual(read_json(self.directory/'attempt.json')['verdict'],'unexpected_prompt_cache_reuse')
        # Immutable committed evidence alone blocks another request even without
        # ignored task-state or the original machine-specific runs directory.
        copy_root=self.path/'copy';copy_dir=copy_root/'evidence/retained';shutil.copytree(self.directory,copy_dir)
        self.assertTrue(budget_audit(copy_root)['prior_real_or_uncertain_records'])
        journal_path=copy_root/'task-state/task001/attempt.json';journal_path.parent.mkdir(parents=True)
        journal_path.write_bytes(attempt)
        with self.assertRaisesRegex(Failure,'attempt_budget_already_recorded'):
            LiveJournal(journal_path).reserve({},'unused','unused')
        self.assertEqual(journal_path.read_bytes(),attempt)
        durable=ROOT/'task-state/task001/attempt.json'
        if durable.exists():self.assertEqual(durable.read_bytes(),attempt)
