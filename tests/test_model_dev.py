"""Artificial test doubles only. No assets, network, server or real budget."""
import copy
import json
import shutil
import tempfile
import threading
import time
import unittest
from pathlib import Path

from horingsklar import v2
from horingsklar.common import Failure, StopControl, canonical, read_json
from horingsklar.model_dev import (FIELDS, MOCK_METHOD, REAL_METHOD, accepted_envelope,
    adapt, load_input, output_schema, prompt, replay, save_mock, verify_mock,prior_attempt,prepare)
from horingsklar.model_attempt import (AttemptJournal, SETTINGS, mock_attempt,
                                       validate_response, validate_tokens)

ROOT=Path(__file__).resolve().parents[1]


def artificial_payload(book):
    """Agent-authored contract exercise, never supplied to a real model."""
    dates=[c for c in book['candidates'] if c['kind']=='date']
    return {'temporal':[{'id':c['id'],'role':'deadline' if c['value']['date']['value']=='2026-11-20' else 'unresolved','reason':None} for c in dates],
            'audience':[],'event_audience':[],'case_reference':[],'subject':None}


class Fake:
    kind='MOCK_TEST'
    def __init__(self,raw,tokens=None):
        self.raw=raw;self.tokens=[11,12,13] if tokens is None else tokens
        self.calls=0;self.closed=False
    def prepare(self,messages,schema,settings):return self.tokens
    def complete(self,tokens,schema,settings):
        self.calls+=1;self.sent_tokens=tokens
        return {'raw':self.raw,'prompt_tokens':len(tokens),'generation_tokens':2,
                'generated_token_ids':[8,9],'stop_reason':'eos','truncated':False}
    def close(self):self.closed=True


class ModelDevelopment(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup)
        self.path=Path(self.tmp.name)
        self.packet,self.book,self.clock=load_input()
        self.payload=artificial_payload(self.book)
        self.raw=canonical(self.payload)
        self.messages=prompt(self.packet,self.book,output_schema(self.book))

    def exercise(self,fake=None,stop=None,limits=SETTINGS):
        fake=fake or Fake(self.raw)
        return mock_attempt(fake,AttemptJournal(self.path/'attempt.json'),self.book['binding'],
                            self.messages,output_schema(self.book),stop,limits=limits)

    def test_strict_adapter_and_honest_methods(self):
        proposal=adapt(self.raw,self.book,REAL_METHOD)
        self.assertEqual(proposal['schema_version'],3)
        self.assertEqual({k:proposal[k] for k in FIELDS},self.payload)
        with self.assertRaises(Failure):v2.validate_proposal(self.book,proposal)
        self.assertEqual(v2.METHODS,('deterministic-v2-1','supplied-synthetic-v2'))
        bads=[b'{}',b'{"temporal":[],"temporal":[]}',b'```json\n{}\n```',
              b'{"NaN":NaN}',self.raw+b' trailing',b'\xff']
        for raw in bads:
            with self.subTest(raw=raw[:20]),self.assertRaises(Failure):adapt(raw,self.book,REAL_METHOD)

    def test_never_repairs_interpretation(self):
        for modification in ('id','role','reason','duplicate','missing','extra'):
            value=copy.deepcopy(self.payload)
            if modification in ('id','role','reason'):value['temporal'][0][modification]='invented'
            elif modification=='duplicate':value['temporal'].append(value['temporal'][0])
            elif modification=='missing':value.pop('audience')
            else:value['deadline']='2026-11-20'
            with self.subTest(modification=modification),self.assertRaises(Failure):
                adapt(canonical(value),self.book,REAL_METHOD)

    def test_shared_resolution_preserves_wrong_assertion(self):
        # Wrong but well-formed role must survive; warnings never erase assertions.
        self.payload['temporal'][0]['role']='deadline'
        proposal=adapt(canonical(self.payload),self.book,MOCK_METHOD)
        result=v2.resolve(self.book,proposal,self.clock,version=3,methods=(MOCK_METHOD,))
        self.assertIn(self.payload['temporal'][0],result['temporal_dispositions'])

    def test_schema_and_prompt_are_not_answer_key(self):
        schema=output_schema(self.book)
        self.assertEqual(set(schema['required']),set(FIELDS))
        content=self.messages[1]['content'];view=json.loads(content)
        self.assertEqual(len(view['candidates']),len(self.book['candidates']))
        for c,original in zip(view['candidates'],self.book['candidates']):
            restored=dict(c,quote=view['source']['text'][c['start']:c['end']],
                          context=view['source']['text'][c['context_start']:c['context_end']])
            self.assertEqual(restored,original)
        self.assertNotIn('baseline',view)

    def test_exclusive_budget_survives_new_instance_and_corruption(self):
        path=self.path/'attempt.json';journal=AttemptJournal(path)
        journal.reserve(self.book['binding'],'LOCAL_MODEL_DEVELOPMENT')
        with self.assertRaisesRegex(Failure,'already_recorded'):
            AttemptJournal(path).reserve(self.book['binding'],'LOCAL_MODEL_DEVELOPMENT')
        journal.transition('send_intent',requests_sent=1)
        journal.transition('unknown')
        with self.assertRaises(Failure):journal.transition('send_intent')
        path.write_bytes(b'broken')
        with self.assertRaisesRegex(Failure,'already_recorded'):
            AttemptJournal(path).reserve({},'LOCAL_MODEL_DEVELOPMENT')

    def test_no_retry_after_transport_error_and_cleanup(self):
        class Broken(Fake):
            def complete(self,*args):self.calls+=1;raise OSError('artificial transport failure')
        fake=Broken(self.raw)
        with self.assertRaises(OSError):self.exercise(fake)
        self.assertTrue(fake.closed);self.assertEqual(fake.calls,1)
        self.assertEqual(read_json(self.path/'attempt.json')['state'],'unknown')
        with self.assertRaises(Failure):self.exercise(fake)
        self.assertEqual(fake.calls,1)

    def test_stop_before_start_and_during_wait_cleanup(self):
        stop_path=self.path/'STOP';stop_path.touch();fake=Fake(self.raw)
        with self.assertRaisesRegex(Failure,'stop_requested'):self.exercise(fake,StopControl(stop_path))
        self.assertTrue(fake.closed);self.assertEqual(fake.calls,0)
        stop_path.unlink()
        class Waiting(Fake):
            def prepare(self,*args):
                stop_path.touch()
                while not self.closed:time.sleep(.005)
                return [1]
        fake=Waiting(self.raw)
        with self.assertRaisesRegex(Failure,'stop_requested'):self.exercise(fake,StopControl(stop_path))
        self.assertTrue(fake.closed);self.assertEqual(fake.calls,0)

    def test_timeout_after_send_consumes_mock_slot_and_cleans_up(self):
        class Waiting(Fake):
            def complete(self,*args):
                self.calls+=1
                while not self.closed:time.sleep(.005)
                return {}
        fake=Waiting(self.raw)
        with self.assertRaisesRegex(Failure,'deadline_exceeded'):
            self.exercise(fake,limits={**SETTINGS,'generation_seconds':.03})
        self.assertTrue(fake.closed);self.assertEqual(fake.calls,1)
        self.assertEqual(read_json(self.path/'attempt.json')['state'],'unknown')

    def test_prompt_token_budget_prevents_reservation(self):
        for tokens in ([],[1]*6145,[True]):
            fake=Fake(self.raw,tokens=tokens)
            with self.assertRaises(Failure):self.exercise(fake)
            self.assertTrue(fake.closed);self.assertEqual(fake.calls,0)
            self.assertFalse((self.path/'attempt.json').exists())

    def test_usage_stop_and_truncation_fail_closed(self):
        base=Fake(self.raw).complete([1,2,3],{},SETTINGS)
        for key,value in [('prompt_tokens',4),('generation_tokens',2049),
                          ('stop_reason','limit'),('truncated',True),('generated_token_ids',[1]),('raw',b'\xff')]:
            with self.subTest(key=key),self.assertRaises(Failure):
                validate_response({**base,key:value},[1,2,3])

    def test_mock_provenance_replay_and_tampering(self):
        fake=Fake(self.raw);response,record=self.exercise(fake)
        envelope=accepted_envelope(self.packet,self.book,response['raw'],record)
        self.assertEqual(envelope['result']['model_calls'],0)
        self.assertEqual(envelope['method'],MOCK_METHOD)
        self.assertEqual(fake.sent_tokens,[11,12,13])
        directory=self.path/'saved';save_mock(directory,self.packet,self.book,envelope)
        report=verify_mock(directory)
        self.assertEqual(report['new_model_calls'],0);self.assertEqual(fake.calls,1)
        self.assertIn('MOCK',report['evidence_class'])
        self.assertNotIn('(decision.json)',envelope['card'])
        self.assertIn('Ingen modellgenerering',envelope['card'])
        (directory/'card.md').write_text('tampered',encoding='utf-8')
        with self.assertRaises(Failure):verify_mock(directory)
        changed=copy.deepcopy(envelope);changed['result']['deadline']['date']['value']='2026-12-31'
        with self.assertRaises(Failure):replay(self.packet,self.book,changed)

    def test_live_backend_and_real_envelope_fail_closed(self):
        fake=Fake(self.raw);fake.kind='LOCAL_MODEL_DEVELOPMENT'
        with self.assertRaisesRegex(Failure,'not_implemented'):self.exercise(fake)
        self.assertEqual(fake.calls,0)
        with self.assertRaisesRegex(Failure,'not_implemented'):
            accepted_envelope(self.packet,self.book,self.raw,{'kind':'LOCAL_MODEL_DEVELOPMENT'})

    def test_stop_persisted_at_send_intent_prevents_dispatch(self):
        stop_path=self.path/'STOP';stop=StopControl(stop_path)
        class StopAtIntent(AttemptJournal):
            def transition(self,state,**fields):
                result=super().transition(state,**fields)
                if state=='send_intent':stop_path.touch()
                return result
        fake=Fake(self.raw)
        with self.assertRaisesRegex(Failure,'stop_requested'):
            mock_attempt(fake,StopAtIntent(self.path/'attempt.json'),self.book['binding'],
                         self.messages,output_schema(self.book),stop)
        self.assertEqual(fake.calls,0);self.assertTrue(fake.closed)
        self.assertEqual(read_json(self.path/'attempt.json')['state'],'unknown')

    def test_prior_record_never_becomes_zero_new_usage(self):
        path=self.path/'attempt.json'
        self.assertFalse(prior_attempt(path)['record_present'])
        journal=AttemptJournal(path);journal.reserve(self.book['binding'],'LOCAL_MODEL_DEVELOPMENT')
        journal.transition('send_intent',requests_sent=1);journal.transition('unknown')
        report=prior_attempt(path)
        self.assertEqual(report['state'],'unknown');self.assertTrue(report['budget_consumed_or_uncertain'])
        self.assertFalse(report['budget_reuse_permitted'])
        path.write_bytes(b'broken')
        self.assertEqual(prior_attempt(path)['state'],'unknown')
        self.assertFalse(prior_attempt(path)['budget_reuse_permitted'])

    def test_empty_candidate_kinds_have_valid_impossible_item_schema(self):
        schema=output_schema({**self.book,'candidates':[]})
        self.assertEqual(schema['properties']['audience']['items'],{'not':{}})

    def test_setup_retains_prior_unknown_without_reserving(self):
        root=self.path/'project'
        for name in ('fixtures/v2/alternative.json','reviews/d6f933e/RUNTIME_PINS.json'):
            dest=root/name;dest.parent.mkdir(parents=True,exist_ok=True)
            shutil.copyfile(ROOT/name,dest)
        path=root/'task-state/task001/attempt.json';path.parent.mkdir(parents=True)
        path.write_bytes(b'uncertain prior state')
        before=path.read_bytes()
        report=prepare(self.path/'setup',root)
        self.assertEqual(report['prior_attempt']['state'],'unknown')
        self.assertTrue(report['prior_attempt']['budget_consumed_or_uncertain'])
        self.assertFalse(report['new_completion_request_reserved'])
        self.assertFalse(report['new_completion_request_sent'])
        self.assertEqual(path.read_bytes(),before)
