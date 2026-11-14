"""Browser startup/API contract using artificial model only; no real inference."""
from http.server import ThreadingHTTPServer
import json
from pathlib import Path
import re
import tempfile
import threading
import time
import unittest
import urllib.error
import urllib.request

from horingsklar.product import ProductService
from horingsklar.product_web import Application,make_handler,LocalServer
from test_product import FakeModel
from test_product_privacy import HARMLESS_TEXT


class ProductHTTP(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup)
        self.model=FakeModel(Path(self.tmp.name));self.app=Application(ProductService(Path(self.tmp.name),model=self.model))
        self.server=LocalServer(('127.0.0.1',0),make_handler(self.app))
        threading.Thread(target=self.server.serve_forever,daemon=True).start()
        self.addCleanup(self.server.server_close);self.addCleanup(self.server.shutdown)
        self.base='http://127.0.0.1:'+str(self.server.server_port)

    def request(self,path,data=None,token=True,session=None):
        headers={'Content-Type':'application/json'}
        if token:headers['X-Horingsklar-Token']=self.app.token
        if session:headers['X-Horingsklar-Session']=session
        req=urllib.request.Request(self.base+path,data=json.dumps(data).encode() if data is not None else None,headers=headers)
        return urllib.request.urlopen(req)

    def test_startup_analysis_poll_evidence_and_downloads_do_not_generate_twice(self):
        with self.request('/',token=False) as r:page=r.read().decode()
        self.assertIn('Bekreft teksten og lag oversikt',page);self.assertIn(self.app.token,page)
        with self.request('/api/examples') as r:example=json.load(r)[0]
        body={'action_id':'http-click','form':{**example,'kind':'SYNTHETIC','synthetic_confirm':True,'mode':'model'}}
        with self.request('/api/analyse',body) as r:job=json.load(r)
        deadline=time.monotonic()+3
        while job['status']=='running' and time.monotonic()<deadline:
            time.sleep(.02)
            with self.request('/api/jobs/'+job['id']) as r:job=json.load(r)
        self.assertEqual(job['status'],'saved')
        for kind in ('markdown','json'):
            with self.request('/api/jobs/'+job['id']+'/'+kind) as r:self.assertTrue(r.read())
        with self.request('/api/analyse',body) as r:self.assertEqual(json.load(r)['id'],job['id'])
        self.assertEqual(self.model.calls,1)

    def test_no_token_and_cross_origin_requests_are_rejected_without_inference(self):
        with self.assertRaises(urllib.error.HTTPError) as err:self.request('/api/examples',token=False)
        self.assertEqual(err.exception.code,403)
        req=urllib.request.Request(self.base+'/api/analyse',data=b'{}',headers={
            'X-Horingsklar-Token':self.app.token,'Origin':'https://external.example'})
        with self.assertRaises(urllib.error.HTTPError) as err:urllib.request.urlopen(req)
        self.assertEqual(err.exception.code,403);self.assertEqual(self.model.calls,0)

    def test_second_live_instance_cannot_reuse_the_same_port(self):
        with self.assertRaises(OSError):LocalServer(self.server.server_address,make_handler(self.app))
        self.assertEqual(self.model.calls,0)

    def test_generated_identifier_reproducer_passes_http_while_flagged_title_fails(self):
        form={'text':HARMLESS_TEXT,'title':'Eget syntetisk eksempel','kind':'SYNTHETIC',
              'synthetic_confirm':True,'mode':'baseline'}
        for action,title,status in [('harmless',form['title'],'saved'),('flagged','test@example.invalid','failed')]:
            with self.subTest(action=action):
                with self.request('/api/analyse',{'action_id':action,'form':{**form,'title':title}}) as response:job=json.load(response)
                deadline=time.monotonic()+3
                while job['status']=='running' and time.monotonic()<deadline:
                    time.sleep(.01)
                    with self.request('/api/jobs/'+job['id']) as response:job=json.load(response)
                self.assertEqual(job['status'],status);self.assertEqual(job['metadata']['model_calls'],0)
                if status=='saved':
                    with self.request('/api/jobs/'+job['id']+'/json') as response:data=json.load(response)
                    self.assertEqual(data['packet']['packet_id'],'notice_ef90795482e8c93d')
                    self.assertEqual(data['packet']['sources'][0]['text'],HARMLESS_TEXT)
                    self.assertEqual(data['result']['deadline']['date']['value'],'2026-12-09')
                else:
                    self.assertEqual(job['metadata']['failure_code'],'privacy_pattern_flagged')
                    self.assertIsNone(job['card_html'])
                    folder=Path(self.app.jobs[job['id']]['answer']['directory'])
                    self.assertFalse((folder/'packet.json').exists())
                    for path in folder.iterdir():self.assertNotIn(title,path.read_text(encoding='utf-8'))
        self.assertEqual(self.model.calls,0)

    def test_refresh_recovers_running_progress_cancellation_and_saved_card(self):
        entered=threading.Event();release=threading.Event();complete=self.model.complete
        def blocked(request,out):
            entered.set();release.wait(3);return complete(request,out)
        self.model.complete=blocked;self.addCleanup(release.set)
        example=json.loads((Path(__file__).parents[1]/'examples/notices.json').read_bytes())[0]
        form={**example,'kind':'SYNTHETIC','synthetic_confirm':True,'mode':'model'}
        body={'action_id':'one','revision':1,'example':'library','form':form}
        with self.request('/api/analyse',body,session='tab-one') as r:job=json.load(r)
        self.assertTrue(entered.wait(2))
        for _ in range(2):
            with self.request('/api/session',session='tab-one') as r:state=json.load(r)
            self.assertEqual(state['job']['id'],job['id']);self.assertEqual(state['job']['status'],'running')
            self.assertEqual(state['form'],form);self.assertEqual(state['example'],'library')
            self.assertIn('Modellen',state['job']['message'])
        with self.request('/api/session',session='different-tab') as r:self.assertIsNone(json.load(r)['job'])
        release.set()
        deadline=time.monotonic()+3
        while time.monotonic()<deadline:
            with self.request('/api/session',session='tab-one') as r:state=json.load(r)
            if state['job']['status']!='running':break
            time.sleep(.01)
        self.assertEqual(state['job']['status'],'saved');self.assertTrue(state['job']['card_html'])
        with self.request('/api/analyse',body,session='tab-one') as r:self.assertEqual(json.load(r)['id'],job['id'])
        self.assertEqual(self.model.calls,1)
        changed={**form,'text':form['text'].replace('1. desember','2. desember')}
        with self.request('/api/session',{'revision':2,'form':changed,'example':''},session='tab-one'):pass
        with self.request('/api/session',{'revision':1,'form':form},session='tab-one'):pass
        with self.request('/api/session',session='tab-one') as r:state=json.load(r)
        self.assertEqual(state['form'],changed);self.assertIsNone(state['job'])
        with self.assertRaises(urllib.error.HTTPError):
            self.request('/api/analyse',{**body,'action_id':'stale'},session='tab-one')
        self.assertEqual(self.model.calls,1)

    def test_refreshed_running_job_can_be_cancelled_without_new_generation(self):
        entered=threading.Event()
        def blocked(request,out):
            self.model.calls+=1;entered.set()
            while not self.model.closed:time.sleep(.005)
            raise RuntimeError('artificial cancelled worker')
        self.model.complete=blocked
        example=json.loads((Path(__file__).parents[1]/'examples/notices.json').read_bytes())[0]
        with self.request('/api/analyse',{'action_id':'cancel-one','revision':1,'form':{**example,'kind':'SYNTHETIC','synthetic_confirm':True}},session='cancel-tab') as r:job=json.load(r)
        self.assertTrue(entered.wait(2))
        with self.request('/api/session',session='cancel-tab') as r:self.assertEqual(json.load(r)['job']['id'],job['id'])
        with self.request('/api/cancel/'+job['id'],{}):pass
        deadline=time.monotonic()+3
        while time.monotonic()<deadline:
            with self.request('/api/session',session='cancel-tab') as r:state=json.load(r)
            if state['job']['status']!='running':break
            time.sleep(.01)
        self.assertEqual(state['job']['status'],'cancelled');self.assertIsNone(state['job']['card_html'])
        self.assertTrue(self.model.closed);self.assertEqual(self.model.calls,1)

    def test_server_restart_is_distinguishable_and_drafts_are_memory_only(self):
        form={'text':'unsent private draft','mode':'baseline'}
        with self.request('/api/session',{'revision':3,'form':form},session='tab'):pass
        with self.request('/api/session',session='tab') as r:state=json.load(r)
        replacement=Application(ProductService(Path(self.tmp.name),model=FakeModel(Path(self.tmp.name))))
        restored=replacement.recover('tab')
        self.assertNotEqual(restored['instance'],state['instance'])
        self.assertIsNone(restored['form']);self.assertIsNone(restored['job'])
        self.assertEqual(list(Path(self.tmp.name).iterdir()),[])

    def test_model_status_observes_loaded_process_exit_and_close(self):
        from horingsklar.product_runtime import LocalModel
        from unittest.mock import Mock
        model=LocalModel();self.addCleanup(model.close);self.app.service.model=model
        with self.request('/api/model') as r:self.assertEqual(json.load(r)['state'],'not_loaded')
        model._starting=True
        with self.request('/api/model') as r:self.assertEqual(json.load(r)['state'],'loading')
        model._starting=False;model.process=Mock();model.process.poll.return_value=None
        model.process.cleanup_verified=True;model.properties={'verified':'artificial'}
        with self.request('/api/model') as r:self.assertTrue(json.load(r)['loaded'])
        model.process.poll.return_value=1
        with self.request('/api/model') as r:
            status=json.load(r);self.assertFalse(status['loaded']);self.assertEqual(status['state'],'not_loaded')
        model.close()
        with self.request('/api/model') as r:self.assertFalse(json.load(r)['loaded'])

    def test_new_download_of_recorded_result_keeps_historical_card_bytes(self):
        from horingsklar import v2
        from horingsklar.common import reference_clock
        root=Path(__file__).parents[1];source=root/'evidence/product/uncertain'
        folder=Path(self.tmp.name)/'recorded';folder.mkdir()
        packet=json.loads((source/'packet.json').read_bytes());result=json.loads((source/'result.json').read_bytes())
        book=v2.ledger(packet,reference_clock(result['reference_clock']))
        for name,value in [('packet',packet),('result',result),('ledger',book),('metadata',{'model':{'model_name':'Qwen3-8B Q4_K_M'}})]:
            (folder/(name+'.json')).write_text(json.dumps(value),encoding='utf-8')
        historical=(source/'card.md').read_bytes();(folder/'card.md').write_bytes(historical)
        self.app.jobs['recorded']={'status':'saved','answer':{'directory':str(folder)}}
        with self.request('/api/jobs/recorded/markdown') as r:download=r.read().decode('utf-8')
        self.assertIn('År mangler i teksten',download)
        self.assertNotIn('Uavklarte datoer: 0',download);self.assertNotIn('(ledger.json)',download)
        self.assertNotIn('needs_review',download);self.assertIn('Eksakt støttesitat',download)
        self.assertEqual((folder/'card.md').read_bytes(),historical);self.assertEqual(self.model.calls,0)

    def test_original_compact_examples_reach_the_app_ledger_and_exports(self):
        with self.request('/api/examples') as r:examples=json.load(r)
        for example in (x for x in examples if x['id'] in ('compact-road','compact-uncertain')):
            with self.subTest(example=example['id']):
                form={**example,'kind':'SYNTHETIC','synthetic_confirm':True,'mode':'baseline'}
                with self.request('/api/analyse',{'action_id':example['id'],'form':form}) as r:job=json.load(r)
                deadline=time.monotonic()+3
                while job['status']=='running' and time.monotonic()<deadline:
                    time.sleep(.01)
                    with self.request('/api/jobs/'+job['id']) as r:job=json.load(r)
                self.assertEqual(job['status'],'saved')
                with self.request('/api/jobs/'+job['id']+'/json') as r:data=json.load(r)
                self.assertEqual(data['packet']['sources'][0]['text'],example['text'])
                self.assertEqual(data['result']['model_calls'],0)
                if example['id']=='compact-road':
                    self.assertEqual(data['result']['deadline']['date']['value'],'2026-12-09')
                    self.assertEqual(data['result']['deadline']['time']['value'],'14:30')
                    self.assertEqual(data['result']['events'][0]['date']['value'],'2026-11-23')
                    self.assertEqual(data['result']['case_reference']['value'],'2026/6421')
                else:
                    self.assertIsNone(data['result']['deadline']['date']['value'])
                    self.assertIn('missing_year',data['result']['deadline']['date']['reasons'])
                    self.assertEqual(data['result']['case_reference']['value'],'2027/258')
                for c in data['ledger']['candidates']:
                    self.assertEqual(example['text'][c['start']:c['end']],c['quote'])
                with self.request('/api/jobs/'+job['id']+'/markdown') as r:card=r.read().decode('utf-8')
                self.assertIn('Eksakt støttesitat',card)
                self.assertIn('merkes med' if example['id']=='compact-road' else 'Merk høringssvaret',card)
        self.assertEqual(self.model.calls,0)
