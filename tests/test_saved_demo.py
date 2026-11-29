"""Artificial saved-artifact fixtures, no real inference, reviews or fetching."""
import copy
from datetime import datetime
import hashlib
import json
from pathlib import Path
import tempfile
import threading
import unittest
import urllib.error
import urllib.request
from unittest.mock import patch
from http.server import ThreadingHTTPServer
from horingsklar import v2
from horingsklar.common import PROJECT_ROOT,canonical,Failure
from horingsklar.pdf_document import passages
from horingsklar.pdf_extract import extract
from horingsklar.product_contract import packet_from_form
from horingsklar.saved_demo import SavedExamples,handler,render,markdown,LABEL

RUN='20260101T120000000000Z-aaaaaaaa'


class SavedDemo(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup);self.root=Path(self.tmp.name)
        raw=(PROJECT_ROOT/'examples/pdf/synthetic-library.pdf').read_bytes();self.sha=hashlib.sha256(raw).hexdigest()
        self.doc={'id':'pdf_'+self.sha[:32],'sha256':self.sha,'filename':'Original synthetic test fixture.pdf',
            'review':{'kind':'original_project_synthetic','human_review':None},**extract(PROJECT_ROOT/'examples/pdf/synthetic-library.pdf')}
        self.doc['passages']=passages(self.doc);self.row=self.doc['passages'][1]
        c=self.row;quote={k:c[k] for k in ('id','document_sha256','page','start','end','quote')}
        quote.update(printed_label=self.doc['pages'][c['page']-1]['printed_label'],original_page=None)
        self.point={'text':'Syntetisk kontroll: <img src=x onerror="alert(1)">','evidence':[c['id']]}
        self.result={'document_id':self.doc['id'],'document_sha256':self.sha,'question':'Hva foreslås?',
            'points':[self.point],'citations':[quote],'insufficient_support':False,'message':None}
        self.folder='runs/pdf-questions/'+RUN
        self.document_folder='runs/pdf-documents/'+self.doc['id']+'/synthetic'
        self.put(self.document_folder+'/document.pdf',raw);self.put(self.document_folder+'/document.json',self.doc)
        self.put(self.folder+'/question.json',{'question':self.result['question'],'document_sha256':self.sha})
        self.put(self.folder+'/metadata.json',{'status':'saved','started_at':'2026-01-01T12:00:00+00:00','elapsed_seconds':1,
            'origin':'ARTIFICIAL_TEST','model_calls':0,'model':{'secret':'must-not-be-served','logs':'C:\\old\\machine'}})
        self.put(self.folder+'/result.json',self.result)
        self.put(self.folder+'/retrieval.json',{'passages':[self.row]})
        self.put(self.folder+'/pdf_answer/payload.bin',{'points':[self.point]})
        self.put(self.folder+'/pdf_answer/raw-response.bin',{'content':json.dumps({'points':[self.point]})})
        self.put(self.folder+'/pdf_answer/messages.json',[{'content':'test system'},{'content':json.dumps({'question':self.result['question'],
            'passages':[{'id':c['id'],'pdf_page':c['page'],'text':c['quote']}]})}])
        self.spec={'id':'synthetic','kind':'pdf','run':RUN,'title':'Original synthetic fixture','note':'Artificial saved fixture, not a live answer.',
            'result_sha256':self.hash(self.folder+'/result.json'),'document_sha256':self.sha,
            'document_record_sha256':self.hash(self.document_folder+'/document.json')}

    def put(self,name,value):
        p=self.root/name;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(value if isinstance(value,bytes) else canonical(value))

    def hash(self,name):return hashlib.sha256((self.root/name).read_bytes()).hexdigest()
    def viewer(self):return SavedExamples(self.root,[self.spec])
    def refresh_result(self):self.put(self.folder+'/result.json',self.result);self.spec['result_sha256']=self.hash(self.folder+'/result.json')
    def refresh_document(self):self.put(self.document_folder+'/document.json',self.doc);self.spec['document_record_sha256']=self.hash(self.document_folder+'/document.json')

    def test_label_source_quotes_escaping_and_originals_unchanged_without_model_or_fetch(self):
        before={p.relative_to(self.root):p.read_bytes() for p in self.root.rglob('*') if p.is_file()}
        with (patch('horingsklar.product.ProductService',side_effect=AssertionError('No service')),
              patch('horingsklar.official_source.fetch_notice',side_effect=AssertionError('No fetch'))):
            value=self.viewer().load('synthetic');html=render(value).decode();md=markdown(value)
        self.assertIn(LABEL,html);self.assertIn('&lt;img src=x',html);self.assertNotIn('<img src=x',html)
        self.assertIn('#page='+str(self.row['page']),html);self.assertIn(self.sha,html)
        self.assertTrue(all('> '+line in md for line in self.row['quote'].splitlines()))
        self.assertNotIn('<img src=x',md);self.assertIn('2026-01-01T13:00:00+01:00',html)
        self.assertEqual(before,{p.relative_to(self.root):p.read_bytes() for p in self.root.rglob('*') if p.is_file()})

    def test_uses_hash_matched_source_ignoring_stale_paths_and_similar_filename(self):
        self.doc['directory']='C:\\nonexistent\\old-machine';self.refresh_document()
        self.put('tmp/'+self.doc['filename'],b'Wrong document at a similar filename')
        self.assertEqual(hashlib.sha256(self.viewer().load('synthetic')['pdf']).hexdigest(),self.sha)
        self.put(self.document_folder+'/document.pdf',b'changed bytes')
        with self.assertRaisesRegex(Failure,'demo_document_hash'):self.viewer().load('synthetic')

    def test_rejects_missing_source_unreviewed_file_and_modified_record(self):
        self.doc['review']={'kind':'reviewed_local_file','human_review':None};self.refresh_document()
        with self.assertRaisesRegex(Failure,'demo_review_missing'):self.viewer().load('synthetic')
        self.doc['review']={'kind':'original_project_synthetic','human_review':None};self.refresh_document()
        (self.root/self.document_folder/'document.pdf').unlink()
        with self.assertRaises(Failure):self.viewer().load('synthetic')

    def test_rejects_wrong_quote_page_offsets_and_unselected_sources(self):
        original=copy.deepcopy(self.result)
        for key,value in [('quote','Invented'),('start',9999),('page',1),('document_sha256','0'*64)]:
            with self.subTest(key=key):
                self.result=copy.deepcopy(original);self.result['citations'][0][key]=value;self.refresh_result()
                with self.assertRaises(Failure):self.viewer().load('synthetic')
        self.result=original;self.refresh_result()
        self.put(self.folder+'/pdf_answer/messages.json',[{}, {'content':json.dumps({'question':original['question'],'passages':[]})}])
        with self.assertRaisesRegex(Failure,'demo_citation_binding'):self.viewer().load('synthetic')

    def test_raw_response_final_result_and_hash_are_verified(self):
        self.put(self.folder+'/pdf_answer/raw-response.bin',{'content':'{"points":[]}'})
        with self.assertRaisesRegex(Failure,'demo_response_binding'):self.viewer().load('synthetic')
        self.put(self.folder+'/pdf_answer/raw-response.bin',{'content':json.dumps({'points':[self.point]})})
        self.result['points'][0]['text']='Changed';self.put(self.folder+'/result.json',self.result)
        with self.assertRaisesRegex(Failure,'demo_hash_mismatch'):self.viewer().load('synthetic')

    def test_existing_offline_replay_is_distinct_from_live_or_original_result(self):
        replay={**self.result,'original_points':[self.point]}
        self.put('tmp/replay.json',replay);self.spec.update(offline_replay='tmp/replay.json',replay_sha256=self.hash('tmp/replay.json'))
        self.assertIn('Ingen ny modellkjøring',render(self.viewer().load('synthetic')).decode())
        replay['original_points']=[];self.put('tmp/replay.json',replay);self.spec['replay_sha256']=self.hash('tmp/replay.json')
        with self.assertRaisesRegex(Failure,'demo_response_binding'):self.viewer().load('synthetic')

    def test_read_only_http_downloads_sources_restart_host_and_no_secret_leaks(self):
        before={p.relative_to(self.root):p.read_bytes() for p in self.root.rglob('*') if p.is_file()}
        def session():
            server=ThreadingHTTPServer(('127.0.0.1',0),handler(self.viewer()))
            threading.Thread(target=server.serve_forever,daemon=True).start();return server,'http://127.0.0.1:'+str(server.server_port)
        for iteration in range(2):
            server,base=session()
            try:
                with urllib.request.urlopen(base+'/example/synthetic') as response:self.assertIn(LABEL,response.read().decode())
                with urllib.request.urlopen(base+'/example/synthetic/source.pdf') as response:self.assertEqual(hashlib.sha256(response.read()).hexdigest(),self.sha)
                with urllib.request.urlopen(base+'/example/synthetic/json') as response:
                    text=response.read().decode();self.assertNotIn('must-not-be-served',text);self.assertNotIn('old-machine',text)
                with urllib.request.urlopen(base+'/example/synthetic/markdown') as response:self.assertIn('attachment',response.headers['Content-Disposition'])
                for path in ('/example/../../secret','/api/analyse','/example/synthetic/../../secret','/example/C:%5Csecret'):
                    with self.assertRaises(urllib.error.HTTPError) as caught:urllib.request.urlopen(base+path)
                    self.assertEqual(caught.exception.code,404)
                with self.assertRaises(urllib.error.HTTPError) as caught:urllib.request.urlopen(urllib.request.Request(base+'/api/analyse',data=b'{}'))
                self.assertEqual(caught.exception.code,405)
                with self.assertRaises(urllib.error.HTTPError) as caught:urllib.request.urlopen(urllib.request.Request(base,headers={'Host':'external.invalid'}))
                self.assertEqual(caught.exception.code,403)
            finally:server.shutdown();server.server_close()
        self.assertEqual(before,{p.relative_to(self.root):p.read_bytes() for p in self.root.rglob('*') if p.is_file()})

    def test_paths_cannot_escape_root_and_missing_examples_are_explicit(self):
        with self.assertRaisesRegex(Failure,'demo_path'):self.viewer().file('../secret')
        with self.assertRaisesRegex(Failure,'demo_not_found'):self.viewer().load('unknown')
        (self.root/self.folder/'result.json').unlink()
        server=ThreadingHTTPServer(('127.0.0.1',0),handler(self.viewer()));threading.Thread(target=server.serve_forever,daemon=True).start()
        try:
            with urllib.request.urlopen('http://127.0.0.1:'+str(server.server_port)) as response:self.assertIn('lokale filer mangler',response.read().decode())
        finally:server.shutdown();server.server_close()

    def test_notice_renderer_and_exports_use_explicit_historical_clock(self):
        clock=datetime.fromisoformat('2026-11-13T12:00:00+01:00')
        example=json.loads((PROJECT_ROOT/'examples/notices.json').read_bytes())[0]
        packet=packet_from_form({**example,'kind':'SYNTHETIC','synthetic_confirm':True},clock)
        book=v2.ledger(packet,clock);result=v2.resolve(book,v2.baseline(book),clock)
        folder='runs/product/'+RUN
        metadata={'status':'saved','reference_clock':clock.isoformat(),'elapsed_seconds':0,'method':'ARTIFICIAL_TEST','model_calls':0,
            'model':{'secret':'must-not-be-served'}}
        for name,value in [('packet',packet),('ledger',book),('result',result),('metadata',metadata)]:self.put(folder+'/'+name+'.json',value)
        self.put(folder+'/manifest.json',{name+'.json':self.hash(folder+'/'+name+'.json') for name in ('packet','ledger','result','metadata')})
        spec={'id':'notice','kind':'notice','run':RUN,'title':'Original synthetic notice','note':'Synthetic fixture only','result_sha256':self.hash(folder+'/result.json')}
        value=SavedExamples(self.root,[spec]).load('notice');html=render(value).decode();md=markdown(value)
        self.assertIn('Historisk visningsklokke: 2026-11-13T12:00:00+01:00',html)
        self.assertIn('ikke i dag',html);self.assertIn('ikke i dag',md);self.assertIn('Syntetisk eksempel',html)
        self.assertIn('Hvordan gir du innspill?',html)
        self.assertNotIn('must-not-be-served',html)
