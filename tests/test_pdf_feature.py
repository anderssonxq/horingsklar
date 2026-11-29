"""Focused original synthetic PDF controls. Simulated runtime unless explicitly live."""
import base64
import copy
from io import BytesIO
import json
from pathlib import Path
import tempfile
import threading
import time
import unittest
import urllib.request
import urllib.error
from unittest.mock import patch
from pypdf import PdfReader,PdfWriter
from horingsklar.common import PROJECT_ROOT,Failure,canonical,sha
from horingsklar.pdf_extract import extract
from horingsklar.pdf_document import admit_pdf,review_spec,retrieve,verify_quote,POLICY,tokens,pdf_privacy_backstop,passages
from horingsklar.admission import privacy_backstop
from horingsklar.pdf_answer import resolve,answer,INSUFFICIENT,messages
from horingsklar.product import ProductService,RequestStop
from horingsklar.product_web import Application,LocalServer,make_handler
from horingsklar.product_budget import CurrentDevelopmentJournal
from test_product import FakeModel

FILE=PROJECT_ROOT/'examples/pdf/synthetic-library.pdf'


class PdfPlanningPrivacy(unittest.TestCase):
    """Original synthetic text controls for the guard used by PDF admission."""
    def data(self,text,metadata=None):
        return {'metadata':metadata or {},'pages':[{'number':1,'printed_label':'1','text':text,'readable':True}]}

    def test_clearly_labelled_year_prefixed_plan_references_only_in_pdf_page_text(self):
        for header in ['PLAN-ID: 20250002 SAKSNUMMER: xxxx','Plan-ID: 20180473',
                       '  PLAN-ID : 19991234\r\n','PLAN-ID: 20310017\tSAKSNUMMER: xx/yy']:
            with self.subTest(header=header):
                # Reproduce the ordinary guard's false positive, without
                # changing notice admission or treating this as human review.
                with self.assertRaisesRegex(Failure,'privacy_pattern_flagged'):privacy_backstop(header)
                data=self.data(header+'\nOriginal syntetisk bestemmelse om et grøntområde.')
                before=copy.deepcopy(data);pdf_privacy_backstop(data);self.assertEqual(data,before)

    def test_other_numbers_email_and_flagged_content_on_same_page_still_fail(self):
        header='PLAN-ID: 20180473 SAKSNUMMER: xxxx\n'
        for flagged in ['91234567','22887766','20 25 00 02','+47 91234567','12345678901',
                        'syntetisk@example.test','Kontaktperson','telefon']:
            for text in [header+flagged,flagged+'\n'+header,header.rstrip()+' '+flagged]:
                with self.subTest(text=text),self.assertRaisesRegex(Failure,'privacy_pattern_flagged'):
                    pdf_privacy_backstop(self.data(text))

    def test_ambiguous_numeric_text_or_header_shapes_remain_conservative(self):
        for text in ['20250002','Referanse: 20180473','SAKSNUMMER: 20180473',
                     'Planen viser PLAN-ID: 20180473','PLAN-ID: 91234567','PLAN-ID: 18001234',
                     'PLAN-ID: 20180473111','PLAN-ID: 20180473 eller 20310017',
                     'PLAN-ID: 20180473/2','PLAN-ID: 20180473 SAKSNUMMER: 20310017']:
            with self.subTest(text=text),self.assertRaisesRegex(Failure,'privacy_pattern_flagged'):
                pdf_privacy_backstop(self.data(text))

    def test_metadata_printed_labels_filename_and_review_are_not_exempt(self):
        header='PLAN-ID: 20250002 SAKSNUMMER: xxxx'
        for value in [header,'91234567','syntetisk@example.test','Kontaktperson']:
            with self.subTest(metadata=value),self.assertRaisesRegex(Failure,'privacy_pattern_flagged'):
                pdf_privacy_backstop(self.data(header,{'/Title':value}))
        data=self.data(header);data['pages'][0]['printed_label']='20180473'
        with self.assertRaisesRegex(Failure,'privacy_pattern_flagged'):pdf_privacy_backstop(data)
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)
            with self.assertRaisesRegex(Failure,'privacy_pattern_flagged'):
                admit_pdf(FILE.read_bytes(),'PLAN-ID 20180473.pdf',review_spec({},synthetic=True),root,RequestStop(root=root))
        with self.assertRaisesRegex(Failure,'pdf_review_required'):review_spec({'filename':'plan.pdf'})

    def test_original_text_passages_offsets_hash_and_page_binding_are_unchanged(self):
        data=self.data('PLAN-ID: 20310017 SAKSNUMMER: xxxx\nOriginal syntetisk planbestemmelse.\n')
        data['pages'].append({'number':2,'printed_label':'7','text':'Et grøntområde skal beholdes.','readable':True})
        data['sha256']=sha(b'original synthetic control');before=copy.deepcopy(data)
        expected=passages(data);pdf_privacy_backstop(data)
        self.assertEqual(data,before);self.assertEqual(passages(data),expected)
        for row in expected:
            quote=verify_quote(data,row)
            self.assertEqual(quote['quote'],before['pages'][quote['page']-1]['text'][quote['start']:quote['end']])
        self.assertIn('20310017',expected[0]['quote'])


class PdfModel(FakeModel):
    def __init__(self,root):super().__init__(root);self.abstain=False;self.entered=threading.Event();self.release=None
    def complete(self,request,out):
        self.entered.set()
        if self.release:self.release.wait(3)
        self.calls+=1
        response={'tokens_predicted':2,'tokens_evaluated':3,'tokens':[1,2],'tokens_cached':4,
            'timings':{'cache_n':0,'prompt_n':3,'predicted_n':2},'stop':True,'stop_type':'eos','truncated':False,'id_slot':0,
            'generation_settings':{'seed':42,'n_predict':2048,'temperature':.2,'samplers':['temperature']}}
        rows=json.loads(self.messages[1]['content'])['passages']
        response['content']=json.dumps({'points':[] if self.abstain else [{'text':'Et nytt leserom foreslås ved biblioteket.','evidence':[rows[0]['id']]}]})
        return response


class PdfFeature(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup);self.root=Path(self.tmp.name)
        self.doc=admit_pdf(FILE.read_bytes(),FILE.name,review_spec({},synthetic=True),self.root,RequestStop(root=self.root))

    def test_original_text_physical_pages_printed_labels_hash_and_normalization_are_separate(self):
        self.assertEqual(self.doc['sha256'],sha(FILE.read_bytes()));self.assertEqual([p['number'] for p in self.doc['pages']],[1,2,3])
        self.assertEqual([p['printed_label'] for p in self.doc['pages']],['i','1','2'])
        self.assertIn('ikke',tokens('Det er ikke adgang.'))
        for p in self.doc['passages']:
            q=verify_quote(self.doc,p);self.assertEqual(q['quote'],self.doc['pages'][q['page']-1]['text'][q['start']:q['end']])
            self.assertNotEqual(p['retrieval_text'],p['quote'])
        self.assertIsNone(self.doc['review']['human_review'])

    def test_bm25_is_bounded_relevant_and_keeps_negation_conditions(self):
        rows=retrieve(self.doc,'Hvilke vilkår gjelder for å bruke verkstedet?')
        self.assertEqual(rows[0]['page'],3);self.assertIn('ikke adgang til drop-in',rows[0]['quote']);self.assertIn('bare sammen med en voksen',rows[0]['quote'])
        self.assertLessEqual(len(rows),POLICY['max_passages']);self.assertLessEqual(sum(len(r['quote']) for r in rows),POLICY['max_context_chars'])
        self.assertEqual(retrieve(self.doc,'xyzzqq'),[])
        self.assertIn('untrusted data',messages('Spørsmål',rows)[0]['content'])

    def test_quote_binding_rejects_wrong_document_page_positions_or_ids(self):
        row=self.doc['passages'][1]
        for field,value in [('document_sha256','0'*64),('page',1),('start',1),('end',1),('quote','Oppdiktet'),('id','bad')]:
            p={**row,field:value}
            with self.subTest(field=field),self.assertRaises(Failure):verify_quote(self.doc,p)
        rows=retrieve(self.doc,'biblioteket');raw=canonical({'points':[{'text':'Et leserom foreslås.','evidence':['not_selected']}]})
        with self.assertRaises(Failure):resolve(raw,self.doc,rows)

    def test_empty_support_is_not_a_document_absence_claim(self):
        result=resolve(b'{"points":[]}',self.doc,[]);self.assertEqual(result['message'],INSUFFICIENT)
        model=PdfModel(self.root);service=ProductService(self.root,model,True)
        result=answer(service,self.doc,'xyzzqq',RequestStop(root=self.root))
        self.assertEqual(result['metadata']['model_calls'],0);self.assertEqual(model.calls,0)
        model.abstain=True;result=answer(service,self.doc,'Hva koster leserommet?',RequestStop(root=self.root))
        self.assertTrue(result['result']['insufficient_support']);self.assertEqual(model.calls,1)
        self.assertEqual(service.allowance.used(),1)
        intent=next(service.allowance.directory.glob('*.intent.json'));record=json.loads(intent.read_bytes())
        self.assertEqual(record['stage'],'pdf_answer');self.assertEqual(record['request_contract'],'pdf-answer-1')

    def test_one_completion_and_shared_notice_generation_lock(self):
        model=PdfModel(self.root);service=ProductService(self.root,model,True)
        value=answer(service,self.doc,'Hva foreslås ved biblioteket?',RequestStop(root=self.root))
        self.assertEqual(value['metadata']['status'],'saved');self.assertEqual(model.calls,1)
        self.assertEqual(value['result']['citations'][0]['page'],2)
        service.lock.acquire()
        try:
            with self.assertRaisesRegex(Failure,'product_busy'):answer(service,self.doc,'biblioteket',RequestStop(root=self.root))
        finally:service.lock.release()
        self.assertEqual(model.calls,1)

    def test_context_fitting_prepares_fewer_passages_without_completion_retries(self):
        model=PdfModel(self.root);prepare=model.prepare;calls=[]
        def fit(chat,schema,stop,out):
            count=len(json.loads(chat[1]['content'])['passages']);calls.append(count)
            if count>1:raise Failure('notice_exceeds_model_context')
            return prepare(chat,schema,stop,out)
        model.prepare=fit;service=ProductService(self.root,model,True)
        value=answer(service,self.doc,'biblioteket leserom verkstedet',RequestStop(root=self.root))
        self.assertEqual(value['metadata']['status'],'saved');self.assertGreater(len(calls),1);self.assertEqual(model.calls,1)
        self.assertFalse(model.closed)

    def test_cancellation_before_dispatch_and_while_running_never_retries(self):
        model=PdfModel(self.root);service=ProductService(self.root,model,True);event=threading.Event();event.set()
        value=answer(service,self.doc,'biblioteket',RequestStop(event,self.root))
        self.assertEqual(value['metadata']['status'],'cancelled');self.assertEqual(model.calls,0)
        # A sent completion may finish after cancellation; retain its consumed/unknown attempt, never retry.
        event.clear();model.release=threading.Event();holder=[]
        worker=threading.Thread(target=lambda:holder.append(answer(service,self.doc,'biblioteket',RequestStop(event,self.root))));worker.start()
        self.assertTrue(model.entered.wait(2));event.set();model.release.set();worker.join(3)
        self.assertEqual(holder[0]['metadata']['status'],'cancelled');self.assertLessEqual(model.calls,1)
        self.assertEqual(service.allowance.used(),1);self.assertIsNone(holder[0]['result'])

    def test_real_review_is_never_automatic_and_excerpt_mapping_is_explicit(self):
        with self.assertRaisesRegex(Failure,'pdf_review_required'):review_spec({'filename':'reviewed.pdf'})
        with self.assertRaises(Failure):review_spec({'review_confirm':True},development=True)
        spec=review_spec({'filename':'reviewed.pdf','review_confirm':True,'is_excerpt':True,'coverage':'Originalt syntetisk kontrollutdrag','original_pages':'8,10,12'})
        doc=admit_pdf(FILE.read_bytes(),'reviewed.pdf',spec,self.root,RequestStop(root=self.root))
        self.assertEqual([p['original_page'] for p in doc['pages']],[8,10,12]);self.assertEqual(doc['review']['human_review']['document_sha256'],doc['sha256'])
        # Mechanical simulated user confirmation in temporary test data, not a real-document human review.
        with self.assertRaises(Failure):review_spec({'review_confirm':True,'is_excerpt':True})

    def test_scanned_mixed_encrypted_and_limits(self):
        blank=PdfWriter();blank.add_blank_page(width=500,height=500);buf=BytesIO();blank.write(buf)
        with self.assertRaisesRegex(Failure,'pdf_no_readable_text'):admit_pdf(buf.getvalue(),'blank.pdf',review_spec({},synthetic=True),self.root,RequestStop(root=self.root))
        mixed=PdfWriter();mixed.add_page(PdfReader(FILE).pages[1]);mixed.add_blank_page(width=500,height=500)
        out=BytesIO();mixed.write(out);doc=admit_pdf(out.getvalue(),'mixed.pdf',review_spec({},synthetic=True),self.root,RequestStop(root=self.root))
        self.assertEqual([p['readable'] for p in doc['pages']],[True,False]);self.assertEqual({p['page'] for p in doc['passages']},{1})
        mixed.encrypt('secret');out=BytesIO();mixed.write(out)
        with self.assertRaisesRegex(Failure,'pdf_encrypted'):admit_pdf(out.getvalue(),'locked.pdf',review_spec({},synthetic=True),self.root,RequestStop(root=self.root))
        with self.assertRaisesRegex(Failure,'pdf_file_limit'):admit_pdf(b'x'*(POLICY['max_file_bytes']+1),'big.pdf',{},self.root,RequestStop(root=self.root))
        with patch.dict(POLICY,extraction_seconds=-1):
            with self.assertRaisesRegex(Failure,'pdf_extraction_timeout'):admit_pdf(FILE.read_bytes(),'test.pdf',review_spec({},synthetic=True),self.root,RequestStop(root=self.root))


class PdfHTTP(unittest.TestCase):
    def test_explicit_actions_duplicate_buttons_binding_viewer_and_session_isolation(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp);model=PdfModel(root);app=Application(ProductService(root,model,True))
            server=LocalServer(('127.0.0.1',0),make_handler(app));threading.Thread(target=server.serve_forever,daemon=True).start()
            base='http://127.0.0.1:'+str(server.server_port)
            def req(path,body=None,session='pdf-tab',raw=False):
                r=urllib.request.urlopen(urllib.request.Request(base+path,data=canonical(body) if body is not None else None,
                    headers={'X-Horingsklar-Token':app.token,'X-Horingsklar-Session':session,'Content-Type':'application/json'}))
                with r:return r.read() if raw else json.load(r)
            def finish(job):
                end=time.monotonic()+4
                while job['status']=='running' and time.monotonic()<end:time.sleep(.02);job=req('/api/jobs/'+job['id'])
                return job
            try:
                upload={'action_id':'upload','synthetic_example':True};job=req('/api/pdf/upload',upload);self.assertEqual(req('/api/pdf/upload',upload)['id'],job['id'])
                self.assertEqual(finish(job)['status'],'saved');state=req('/api/pdf/session');doc=state['document'];self.assertEqual(model.calls,0)
                self.assertEqual(req(doc['viewer_url'],raw=True),FILE.read_bytes())
                self.assertEqual(req('/api/pdf/upload',upload)['id'],job['id'])
                question={'action_id':'question','document_id':doc['id'],'question':'Hva foreslås ved biblioteket?'}
                job=req('/api/pdf/ask',question);self.assertEqual(req('/api/pdf/ask',question)['id'],job['id']);job=finish(job)
                self.assertEqual(job['status'],'saved');self.assertEqual(model.calls,1)
                self.assertEqual(req('/api/pdf/ask',question)['id'],job['id']);self.assertEqual(req('/api/pdf/session')['job']['id'],job['id'])
                result=req('/api/jobs/'+job['id']+'/json')['result'];self.assertEqual(result['document_sha256'],doc['sha256'])
                self.assertIsNone(req('/api/session')['job']);self.assertEqual(model.calls,1)
                with self.assertRaises(urllib.error.HTTPError):req('/api/jobs/'+job['id'],session='other-tab')
                with self.assertRaises(urllib.error.HTTPError):req('/api/pdf/ask',{**question,'action_id':'foreign'},session='other-tab')
            finally:server.shutdown();server.server_close();app.service.close()
