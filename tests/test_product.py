"""Product-specific checks. Artificial runtime only; no real generation here."""
import copy
import json
from pathlib import Path
import tempfile
import threading
import time
import unittest

from horingsklar import v2
from horingsklar.common import Failure,canonical,read_json,reference_clock,sha
from horingsklar.product import ProductService,RequestStop
from horingsklar.product_budget import DevelopmentAllowance
from horingsklar.product_contract import adapt,output_schema,messages,packet_from_form
from horingsklar.product_runtime import validate_response
from horingsklar.product_runtime import wait_for
from horingsklar.product_web import Application
from unittest.mock import patch

ROOT=Path(__file__).resolve().parents[1]
CLOCK='2026-11-13T12:00:00+01:00'


class FakeModel:
    """Explicit artificial test double; simulated usage is not a real model call."""
    name='ARTIFICIAL TEST MODEL'
    def status(self):return {'loaded':False,'state':'not_loaded'}
    def __init__(self,root):self.root=root;self.info={'mode':'MOCK_TEST'};self.process=None;self.calls=0;self.bad=False;self.closed=False
    def start(self,stop,progress):stop.check()
    def prepare(self,chat,schema,stop,out):
        self.schema=schema;self.messages=chat
        self.properties={'total_slots':1,'default_generation_settings':{'n_ctx':8192}}
        (out/'slots.json').write_bytes(canonical([{'id':0,'n_ctx':8192,'is_processing':False}]))
        return {'prompt':[11,12,13],'id_slot':0,'n_predict':2048,'seed':42,
                'temperature':.2,'samplers':['temperature'],'cache_prompt':False}
    def complete(self,request,out):
        self.calls+=1
        dates=self.schema['properties']['temporal']['required']
        temporal={d:{'role':'unresolved','reason':None} for d in dates}
        content={'temporal':temporal,'audience':[],'event_audience':[],'case_reference':[],'subject':None,
                 'summary':[],'feedback_request':[],'submission':[]}
        if 'summary_passages' in self.schema['properties']:
            for key in ('summary','feedback_request','submission'):del content[key]
            content.update(summary_passages=[],feedback_passages=[],submission_passages=[],conversation_passages=[])
            for key in ('summary_passages','feedback_passages','conversation_passages'):
                spec=self.schema['properties'][key]
                if spec['minItems']:content[key]=spec['items']['enum'][:1]
        if self.bad and dates:content['temporal'].pop(dates[-1])
        return {'content':json.dumps(content),'tokens_predicted':2,'tokens_evaluated':3,
            'tokens':[1,2],'tokens_cached':4,'timings':{'cache_n':0,'prompt_n':3,'predicted_n':2},
            'stop':True,'stop_type':'eos','truncated':False,'id_slot':0,
            'generation_settings':{'seed':42,'n_predict':2048,'temperature':.2,'samplers':['temperature']}}
    def close(self):self.closed=True


class Product(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup);self.root=Path(self.tmp.name)
        example=read_json(ROOT/'examples/notices.json')[0]
        self.form={**example,'kind':'SYNTHETIC','synthetic_confirm':True,'mode':'model'}
        self.clock=reference_clock(CLOCK)
        self.packet=packet_from_form(self.form,self.clock);self.book=v2.ledger(self.packet,self.clock)

    def test_dates_are_required_object_keys_with_no_implicit_answers(self):
        schema=output_schema(self.book);keys={c['id'] for c in self.book['candidates'] if c['kind']=='date'}
        self.assertEqual(set(schema['properties']['temporal']['required']),keys)
        self.assertIs(schema['properties']['temporal']['additionalProperties'],False)
        prompt=json.loads(messages(self.packet,self.book,schema)[1]['content'])
        for source,shown in zip(self.book['candidates'],prompt['candidates']):
            self.assertEqual(source['quote'],shown['quote'])
            self.assertEqual(source['context'],prompt['contexts'][shown['context']])
        self.assertNotIn('baseline',prompt)

    def test_reusable_model_path_changes_notice_and_has_no_user_lifetime_cap(self):
        model=FakeModel(self.root);service=ProductService(self.root,model=model)
        first=service.analyse(self.form,CLOCK)
        changed={**self.form,'text':self.form['text'].replace('1. desember','2. desember')}
        second=service.analyse(changed,CLOCK)
        self.assertEqual(model.calls,2)
        self.assertEqual(first['metadata']['status'],'saved');self.assertEqual(second['metadata']['status'],'saved')
        self.assertNotEqual(first['result']['binding'],second['result']['binding'])
        self.assertFalse((self.root/'task-state').exists())
        for answer in (first,second):
            out=Path(answer['directory']);manifest=read_json(out/'manifest.json')
            self.assertTrue(all(sha((out/k).read_bytes())==v for k,v in manifest.items()))

    def test_failed_proposal_has_no_displayed_card_or_baseline_substitution(self):
        model=FakeModel(self.root);model.bad=True
        answer=ProductService(self.root,model=model).analyse(self.form,CLOCK)
        self.assertEqual(answer['metadata']['status'],'failed')
        self.assertEqual(answer['metadata']['failure_code'],'product_temporal_coverage')
        self.assertIsNone(answer['result']);self.assertIsNone(answer['card_html'])
        self.assertEqual(model.calls,1)

    def test_baseline_is_explicit_and_never_calls_model(self):
        model=FakeModel(self.root);answer=ProductService(self.root,model=model).analyse({**self.form,'mode':'baseline'},CLOCK)
        self.assertEqual(model.calls,0);self.assertEqual(answer['metadata']['model_calls'],0)
        self.assertIn('Deterministisk referanse',answer['card_html'])
        self.assertEqual(answer['result']['deadline']['date']['value'],'2026-12-01')
        self.assertIn('href="#',answer['card_html'])

    def test_real_provenance_and_privacy_never_fabricated(self):
        with self.assertRaises(Failure):packet_from_form({**self.form,'kind':'REAL_EXCERPT'},self.clock)
        with self.assertRaisesRegex(Failure,'synthetic_confirmation_required'):
            packet_from_form({**self.form,'synthetic_confirm':False},self.clock)
        answer=ProductService(self.root,model=FakeModel(self.root)).analyse({**self.form,'text':'kontaktperson: test@example.org'},CLOCK)
        self.assertEqual(answer['metadata']['failure_code'],'privacy_pattern_flagged')
        self.assertFalse((Path(answer['directory'])/'packet.json').exists())

    def test_persistent_development_allowance_is_separate_and_cannot_reset(self):
        allowance=DevelopmentAllowance(self.root)
        for n in range(20):allowance.reserve(str(n))
        self.assertEqual(DevelopmentAllowance(self.root).used(),20)
        with self.assertRaisesRegex(Failure,'allowance_exhausted'):DevelopmentAllowance(self.root).reserve('extra')
        self.assertFalse((self.root/'task-state/task001/attempt.json').exists())

    def test_one_action_id_is_one_analysis_despite_repeated_requests(self):
        model=FakeModel(self.root);app=Application(ProductService(self.root,model=model))
        a=app.begin({'action_id':'one-click','form':self.form})
        b=app.begin({'action_id':'one-click','form':self.form})
        self.assertEqual(a['id'],b['id'])
        deadline=time.monotonic()+3
        while a['status']=='running' and time.monotonic()<deadline:time.sleep(.01)
        self.assertEqual(a['status'],'saved');self.assertEqual(model.calls,1)
        self.assertEqual(app.begin({'action_id':'one-click','form':self.form})['id'],a['id'])
        self.assertEqual(model.calls,1)

    def test_cancel_is_honest_and_cleans_owned_model(self):
        model=FakeModel(self.root)
        event=threading.Event()
        def block(request,out):
            model.calls+=1;event.set()
            while not model.closed:time.sleep(.005)
            raise Failure('cancelled_artificial')
        model.complete=block
        answer=ProductService(self.root,model=model).analyse(self.form,CLOCK,RequestStop(event,self.root))
        self.assertEqual(answer['metadata']['status'],'cancelled');self.assertIsNone(answer['card_html'])
        self.assertTrue(model.closed);self.assertEqual(model.calls,1)

    def test_unknown_subject_stays_null_and_absent_year_time_remain_unknown(self):
        examples=read_json(ROOT/'examples/notices.json')
        for item in (x for x in examples if x['id'] in ('uncertain','unknown-subject')):
            packet=packet_from_form({**item,'kind':'SYNTHETIC','synthetic_confirm':True},self.clock)
            book=v2.ledger(packet,self.clock);schema=output_schema(book)
            if item['id']=='unknown-subject':self.assertEqual(schema['properties']['subject'],{'anyOf':[{'type':'null'}]})
            else:
                deadline=next(c for c in book['candidates'] if c['kind']=='date' and '20. desember' in c['quote'])
                self.assertEqual(deadline['value']['date']['state'],'unclear')
                self.assertEqual(deadline['value']['time']['state'],'unspecified')

    def test_duplicate_unknown_and_boolean_proposals_rejected(self):
        for raw in (b'{"temporal":{},"temporal":{}}',b'{}'):
            with self.assertRaises(Failure):adapt(raw,self.book)

    def test_transport_own_reference_and_cross_reference_keep_exact_spans(self):
        example=read_json(ROOT/'examples/notices.json')[1]
        form={**example,'kind':'SYNTHETIC','synthetic_confirm':True}
        form['text']+='Se også vår referanse: 2025/111.\n'
        packet=packet_from_form(form,self.clock);book=v2.ledger(packet,self.clock)
        refs=[c for c in book['candidates'] if c['kind']=='reference']
        self.assertEqual([(c['value'],c['hint']) for c in refs],
                         [('2026/456','current'),('2025/111','cross_reference')])
        for c in refs:self.assertEqual(form['text'][c['start']:c['end']],c['quote'])

    def test_observed_live_role_conflicts_still_rejected(self):
        model=FakeModel(self.root);model.prepare([],output_schema(self.book),None,self.root)
        payload=json.loads(model.complete({},self.root)['content'])
        ident=next(c['id'] for c in self.book['candidates'] if c['kind']=='passage')
        payload['audience']=[ident];payload['event_audience']=[ident]
        with self.assertRaisesRegex(Failure,'v2_conflicting_audience_roles'):
            adapt(canonical(payload),self.book)
        payload['audience']=[];payload['event_audience']=[]
        next(iter(payload['temporal'].values()))['reason']='qualified_or_invalid'
        with self.assertRaisesRegex(Failure,'v2_unexpected_reason'):
            adapt(canonical(payload),self.book)

    def test_raw_input_limit_is_applied_before_newline_normalization(self):
        with self.assertRaisesRegex(Failure,'invalid_text_size'):
            packet_from_form({**self.form,'text':'\r\n'*10001},self.clock)

    def test_runtime_counts_sampling_and_context_are_not_optional(self):
        model=FakeModel(self.root)
        request=model.prepare([],output_schema(self.book),None,self.root)
        response=model.complete(request,self.root)
        slots=read_json(self.root/'slots.json')
        self.assertTrue(validate_response(response,request,model.properties,slots))
        cases=[('timings','cache_n',1),('timings','prompt_n',True),
            ('timings','predicted_n',3),('generation_settings','seed',False),
            ('generation_settings','temperature',.3)]
        for group,key,value in cases:
            altered=copy.deepcopy(response);altered[group][key]=value
            with self.subTest(group=group,key=key),self.assertRaises(Failure):
                validate_response(altered,request,model.properties,slots)
        for key,value in [('truncated',True),('tokens_cached',0),('id_slot',True),('tokens',[True,2])]:
            altered=copy.deepcopy(response);altered[key]=value
            with self.subTest(key=key),self.assertRaises(Failure):validate_response(altered,request,model.properties,slots)
        with self.assertRaises(Failure):validate_response(response,request,model.properties,[{'id':0,'n_ctx':4096}])
        altered=copy.deepcopy(response);del altered['timings']['cache_n']
        with self.assertRaises(Failure):validate_response(altered,request,model.properties,slots)

    def test_timeout_stops_worker_without_retry(self):
        cancelled=threading.Event();calls=[]
        def blocked():
            calls.append('one')
            cancelled.wait(1)
        with self.assertRaisesRegex(Failure,'request_timeout'):
            wait_for(blocked,.02,RequestStop(root=self.root),cancelled.set)
        self.assertEqual(calls,['one']);self.assertTrue(cancelled.is_set())

    def test_save_failure_never_reports_saved_success_and_releases_lock(self):
        from horingsklar.product import write_artifact
        service=ProductService(self.root,model=FakeModel(self.root))
        def failed_manifest(path,*args,**kwargs):
            if path.name=='manifest.json':raise OSError('artificial disk failure')
            return write_artifact(path,*args,**kwargs)
        with patch('horingsklar.product.write_artifact',side_effect=failed_manifest):
            with self.assertRaises(OSError):service.analyse({**self.form,'mode':'baseline'},CLOCK)
        self.assertFalse(service.lock.locked())
        self.assertEqual(service.analyse({**self.form,'mode':'baseline'},CLOCK)['metadata']['status'],'saved')
