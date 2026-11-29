"""Actual HTTP routes with original synthetic PDF data; model calls forbidden."""
import base64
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
from pypdf.generic import NameObject,DecodedStreamObject
from horingsklar.common import PROJECT_ROOT,canonical
from horingsklar.product import ProductService
from horingsklar.product_web import Application,LocalServer,make_handler
from horingsklar.pdf_privacy import PrivacyPatternFailure,pdf_privacy_backstop
from test_pdf_feature import PdfModel


def prose_pdf(text):
    writer=PdfWriter();writer.clone_document_from_reader(PdfReader(PROJECT_ROOT/'examples/pdf/synthetic-library.pdf'))
    stream=DecodedStreamObject()
    stream.set_data(writer.pages[1].get_contents().get_data()+b'\nBT /F1 12 Tf 30 30 Td ('+text.encode('ascii')+b') Tj ET')
    writer.pages[1][NameObject('/Contents')]=writer._add_object(stream)
    result=BytesIO();writer.write(result);return result.getvalue()


class PrivacyHTTP(unittest.TestCase):
    def test_intake_failure_no_publication_safe_fields_refresh_recovery_question_and_form(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d);model=PdfModel(root);app=Application(ProductService(root,model))
            server=LocalServer(('127.0.0.1',0),make_handler(app));threading.Thread(target=server.serve_forever,daemon=True).start()
            base=f'http://127.0.0.1:{server.server_port}'
            def req(path,body=None):
                request=urllib.request.Request(base+path,data=canonical(body) if body is not None else None,
                    headers={'Content-Type':'application/json','X-Horingsklar-Token':app.token,'X-Horingsklar-Session':'privacy'})
                with urllib.request.urlopen(request) as response:return json.load(response)
            def finish(job):
                until=time.monotonic()+8
                while job['status']=='running' and time.monotonic()<until:
                    time.sleep(.02);job=req('/api/jobs/'+job['id'])
                self.assertNotEqual(job['status'],'running');return job
            def upload(action,text,filename='synthetic.pdf'):
                return finish(req('/api/pdf/upload',{'action_id':action,'filename':filename,'content_b64':base64.b64encode(prose_pdf(text)).decode()}))
            def failed(value,location):
                self.assertEqual(value['failure_code'],'privacy_pattern_flagged');self.assertIsNone(value['result'])
                self.assertIn(location,[r['location'] for r in value['privacy_diagnostics']['items']])
                encoded=json.dumps(value)
                for secret in ('91234567','secret@example.test','mobil forbrenning','private-secret'):self.assertNotIn(secret,encoded)
            try:
                with patch.object(model,'start',side_effect=AssertionError('model forbidden')):
                    bad=upload('bad','Annen mobil forbrenning. secret@example.test 91234567 Telefon')
                    failed(bad,'pdf_page');items=bad['privacy_diagnostics']['items']
                    self.assertEqual({r['page'] for r in items},{2});self.assertEqual(len(items),3)
                    self.assertEqual({r['count'] for r in items},{1})
                    state=req('/api/pdf/session');self.assertIsNone(state['document']);self.assertIsNone(state['prepared'])
                    self.assertEqual(state['job']['privacy_diagnostics'],bad['privacy_diagnostics'])
                    self.assertFalse(app.pdf.viewer);self.assertFalse(app.pdf.documents)
                    self.assertFalse((root/'runs/pdf-documents').exists());self.assertEqual(list((root/'tmp/pdf-intake').iterdir()),[])
                    failed(upload('name','Original synthetic prose.','private-secret-91234567.pdf'),'filename')
                    good=upload('good','Annen mobil forbrenning.');self.assertEqual(good['status'],'saved')
                    pending=req('/api/pdf/session')['prepared'];self.assertIsNotNone(pending)
                    # Simulated form boundary only; it must reject before any review/admission.
                    with self.assertRaises(urllib.error.HTTPError) as form:
                        req('/api/pdf/confirm',{'action_id':'form','preparation_id':pending['preparation_id'],
                            'prepared_sha256':pending['sha256'],'review_confirm':True,'coverage':'mobil forbrenning'})
                    payload=json.load(form.exception);self.assertEqual(payload['code'],'privacy_pattern_flagged')
                    self.assertEqual(payload['privacy_diagnostics']['items'][0]['location'],'review_fields')
                    self.assertIsNone(req('/api/pdf/session')['document'])
                    # Unknown metadata key never reflected; actual worker catch/public route.
                    data={'metadata':{'/private-secret':'91234567'},'pages':[]}
                    with self.assertRaises(PrivacyPatternFailure) as exc:pdf_privacy_backstop(data)
                    with patch('horingsklar.pdf_web.intake_pdf',side_effect=exc.exception):
                        failed(upload('unknown','Original synthetic prose.'),'document_metadata')
                    self.assertFalse(app.pdf.viewer);self.assertIsNone(req('/api/pdf/session')['prepared'])
                    # Bundled synthetic route has no human review and remains usable.
                    synthetic=finish(req('/api/pdf/upload',{'action_id':'example','synthetic_example':True}))
                    self.assertEqual(synthetic['status'],'saved');doc=req('/api/pdf/session')['document']
                    self.assertIsNone(doc['review']['human_review'])
                    question=finish(req('/api/pdf/ask',{'action_id':'question','document_id':doc['id'],'question':'mobil forbrenning. Telefon?'}))
                    failed(question,'question');self.assertEqual(question['metadata']['model_calls'],0)
                    self.assertEqual(model.calls,0);self.assertFalse((root/'runs/pdf-questions').exists())
            finally:
                server.shutdown();server.server_close();app.pdf.close();app.service.close()
