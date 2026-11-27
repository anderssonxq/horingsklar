"""Bounded engineering controls, not real review or model-accuracy evidence."""
import base64
from io import BytesIO
import json
from pathlib import Path
import subprocess
import tempfile
import threading
import time
import unittest
import urllib.request
import urllib.error
import http.client
from unittest.mock import patch
from pypdf import PdfReader,PdfWriter
from horingsklar.common import PROJECT_ROOT,Failure,canonical,sha
from horingsklar.pdf_policy import POLICY,limits
from horingsklar.pdf_extract import extract,encode_result
from horingsklar.pdf_document import admit_pdf,review_spec,retrieve,verify_quote
from horingsklar.pdf_web import PdfFeature,decode_upload
from horingsklar.product import ProductService,RequestStop
from horingsklar.product_web import Application,LocalServer,make_handler
from scripts.serve_large_pdf_validation import ValidationPdf
import test_pdf_feature

FILE=PROJECT_ROOT/'examples/pdf/synthetic-library.pdf'


def repeated(pages):
    w=PdfWriter();p=PdfReader(FILE).pages[1]
    for _ in range(pages):w.add_page(p)
    b=BytesIO();w.write(b);return b.getvalue()


class PdfCapacity(unittest.TestCase):
    def test_policy_encoded_capacity_and_mapping_represent_200_pages(self):
        p=limits();self.assertEqual(p['max_base64_chars'],26_666_668)
        self.assertEqual(p['max_upload_body_bytes'],26_683_052)
        mapping=','.join(str(n) for n in range(1001,1201));self.assertGreater(len(mapping),500)
        # Pure mechanical review-form validation, no human record/admission.
        spec=review_spec({'review_confirm':True,'is_excerpt':True,'coverage':'Original syntetisk kontroll','original_pages':mapping})
        self.assertEqual(len(spec['human_review']['original_pages']),200)
        for text in (mapping+',1201',str(POLICY['max_original_page_number']+1)):
            with self.assertRaises(Failure):review_spec({'review_confirm':True,'original_pages':text})

    def test_actual_200_pages_and_201_rejection_no_truncation(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'pages.pdf';p.write_bytes(repeated(200));data=extract(p)
            self.assertEqual(len(data['pages']),200);self.assertIn('leserom',data['pages'][-1]['text'])
            p.write_bytes(repeated(201))
            with self.assertRaisesRegex(Failure,'pdf_page_limit'):extract(p)

    def test_distinct_text_and_result_limits_with_small_artificial_bounds(self):
        for field,code in [('max_page_chars','pdf_page_text_limit'),('max_total_chars','pdf_text_limit')]:
            with patch.dict(POLICY,{field:30}),self.assertRaisesRegex(Failure,code):extract(FILE)
        with patch.dict(POLICY,max_extract_result_bytes=20),self.assertRaisesRegex(Failure,'pdf_extraction_result_limit'):encode_result({'text':'x'*30})
        with patch.dict(POLICY,max_file_bytes=3):
            self.assertEqual(decode_upload({'content_b64':base64.b64encode(b'abc').decode(),'filename':'x.pdf'})[0],b'abc')
            with self.assertRaisesRegex(Failure,'pdf_file_limit'):decode_upload({'content_b64':base64.b64encode(b'abcd').decode()})

    def test_actual_owned_extraction_cancellation_and_timeout_cleanup(self):
        from horingsklar import pdf_document
        real=subprocess.Popen
        for cancel in (True,False):
            with tempfile.TemporaryDirectory() as d:
                root=Path(d);event=threading.Event();children=[]
                def launch(*args,**kwargs):
                    child=real(*args,**kwargs);children.append(child)
                    if cancel:event.set()
                    return child
                with patch.object(pdf_document.subprocess,'Popen',launch),patch.dict(POLICY,extraction_seconds=60 if cancel else -1):
                    with self.assertRaisesRegex(Failure,'stop_requested' if cancel else 'pdf_extraction_timeout'):
                        admit_pdf(FILE.read_bytes(),FILE.name,review_spec({},synthetic=True),root,RequestStop(event,root))
                self.assertEqual(len(children),1);self.assertIsNotNone(children[0].poll())
                self.assertEqual(list((root/'tmp/pdf-intake').iterdir()),[])

    def test_parent_rejects_extraction_json_before_parsing(self):
        from horingsklar import pdf_document
        class Child:
            def __init__(self,args,**kwargs):Path(args[-1]).write_bytes(b'x'*101)
            def poll(self):return 0
            def wait(self,timeout):return 0
        with tempfile.TemporaryDirectory() as d,patch.object(pdf_document.subprocess,'Popen',Child),patch.dict(POLICY,max_extract_result_bytes=100):
            with self.assertRaisesRegex(Failure,'pdf_extraction_result_limit'):
                admit_pdf(FILE.read_bytes(),FILE.name,review_spec({},synthetic=True),Path(d),RequestStop())

    def test_retained_stream_guard_and_metadata_allowance(self):
        from pypdf.generic import DecodedStreamObject,NameObject
        writer=PdfWriter();page=writer.add_blank_page(width=100,height=100)
        stream=DecodedStreamObject();stream.set_data(b'%'+b'x'*POLICY['max_stream_bytes'])
        page[NameObject('/Contents')]=writer._add_object(stream);data=BytesIO();writer.write(data)
        with tempfile.TemporaryDirectory() as d:
            root=Path(d)
            with self.assertRaisesRegex(Failure,'pdf_stream_limit'):
                admit_pdf(data.getvalue(),'synthetic-stream.pdf',review_spec({},synthetic=True),root,RequestStop(root=root))
            app=Application(ProductService(root,test_pdf_feature.PdfModel(root)))
            with self.assertRaisesRegex(Failure,'pdf_upload_metadata_limit'):
                app.pdf.begin({'action_id':'metadata','synthetic_example':True,'extra':'x'*(POLICY['upload_metadata_bytes']+1)},'synthetic',True)
            app.service.close()

    def test_harness_requires_exact_fixture_production_still_requires_review(self):
        fixture={'id':'large-pdf-original-1','filename':FILE.name,'sha256':sha(FILE.read_bytes()),'bytes':FILE.stat().st_size}
        with tempfile.TemporaryDirectory() as d:
            app=Application(ProductService(Path(d),test_pdf_feature.PdfModel(Path(d))));harness=ValidationPdf(app,fixture)
            body={'filename':FILE.name,'content_b64':base64.b64encode(FILE.read_bytes()).decode(),'review_confirm':False,'synthetic_validation_fixture':fixture['id']}
            # Normal uploads may now prepare temporarily, never admit without review.
            pending=app.pdf.upload_input(body)[2]
            self.assertEqual(pending['kind'],'pending_prepared_review');self.assertIsNone(pending['human_review'])
            self.assertIsNone(harness.upload_input(body)[2]['human_review'])
            with self.assertRaisesRegex(Failure,'pdf_validation_fixture_mismatch'):harness.upload_input({**body,'content_b64':base64.b64encode(b'%PDF-wrong').decode()})
            app.service.close()

    def test_http_limits_lazy_page_session_binding_and_friendly_async_error(self):
        with tempfile.TemporaryDirectory() as d:
            app=Application(ProductService(Path(d),test_pdf_feature.PdfModel(Path(d))));server=LocalServer(('127.0.0.1',0),make_handler(app))
            threading.Thread(target=server.serve_forever,daemon=True).start();base=f'http://127.0.0.1:{server.server_port}'
            def request(path,body=None,session='capacity'):
                req=urllib.request.Request(base+path,data=canonical(body) if body else None,headers={'Content-Type':'application/json','X-Horingsklar-Token':app.token,'X-Horingsklar-Session':session})
                with urllib.request.urlopen(req) as r:return json.load(r)
            def finish(job):
                end=time.monotonic()+5
                while job['status']=='running' and time.monotonic()<end:time.sleep(.02);job=request('/api/jobs/'+job['id'])
                return job
            try:
                self.assertEqual(request('/api/pdf/limits')['max_file_bytes'],20_000_000)
                job=finish(request('/api/pdf/upload',{'action_id':'fixture','synthetic_example':True}));self.assertEqual(job['status'],'saved')
                doc=request('/api/pdf/session')['document'];self.assertTrue(all('text' not in p for p in doc['pages']))
                route='/api/pdf/documents/'+doc['id']+'/pages/2';page=request(route)
                self.assertIn('120 kvadratmeter',page['text']);self.assertEqual(page['document_sha256'],doc['sha256'])
                with self.assertRaises(urllib.error.HTTPError):request(route,session='different')
                with patch('horingsklar.pdf_web.admit_pdf',side_effect=Failure('pdf_page_limit')):
                    failed=finish(request('/api/pdf/upload',{'action_id':'reject','synthetic_example':True}))
                self.assertEqual(failed['failure_code'],'pdf_page_limit');self.assertIn('200 fysiske sider',failed['message'])
                c=http.client.HTTPConnection('127.0.0.1',server.server_port)
                c.request('POST','/api/pdf/upload',headers={'Content-Length':str(limits()['max_upload_body_bytes']+1),'X-Horingsklar-Token':app.token})
                response=c.getresponse();self.assertEqual(response.status,400);self.assertEqual(json.loads(response.read())['code'],'pdf_file_limit');c.close()
                c=http.client.HTTPConnection('127.0.0.1',server.server_port);c.request('POST','/api/pdf/ask',headers={'Content-Length':'65537','X-Horingsklar-Token':app.token})
                response=c.getresponse();self.assertEqual(json.loads(response.read())['code'],'input_too_large');c.close()
            finally:server.shutdown();server.server_close();app.service.close()
