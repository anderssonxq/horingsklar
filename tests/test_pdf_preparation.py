"""Original synthetic controls; simulated review is not real human provenance."""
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
from unittest.mock import patch
from pypdf import PdfReader,PdfWriter
from pypdf.generic import NameObject,DecodedStreamObject,TextStringObject,DictionaryObject,ArrayObject,NumberObject
from horingsklar.common import PROJECT_ROOT,Failure,sha,canonical
from horingsklar.pdf_prepare import prepare,graph_digest
from horingsklar.pdf_extract import extract
from horingsklar.pdf_document import intake_pdf,pdf_privacy_backstop,verify_quote
from horingsklar.pdf_answer import resolve
from horingsklar.pdf_policy import POLICY
from horingsklar.product import ProductService,RequestStop
from horingsklar.product_web import Application,LocalServer,make_handler
from test_pdf_feature import PdfModel

FILE=PROJECT_ROOT/'examples/pdf/synthetic-library.pdf'


def fixture(visible=False,active=False):
    w=PdfWriter();w.clone_document_from_reader(PdfReader(FILE));w.pdf_header='%PDF-1.6'
    w.add_metadata({'/Author':'Original synthetic author','/Order':'0.12345678'})
    xmp=DecodedStreamObject();xmp.set_data(b'<x:xmpmeta xmlns:x="adobe:ns:meta/"><author>Original synthetic author</author></x:xmpmeta>')
    xmp[NameObject('/Type')]=NameObject('/Metadata');xmp[NameObject('/Subtype')]=NameObject('/XML')
    w._root_object[NameObject('/Metadata')]=w._add_object(xmp)
    w.add_outline_item(title='Original synthetic chapter',page_number=1)
    annotation=DictionaryObject({NameObject('/Type'):NameObject('/Annot'),NameObject('/Subtype'):NameObject('/Link'),
        NameObject('/Rect'):ArrayObject([NumberObject(n) for n in [10,10,80,25]]),
        NameObject('/Dest'):ArrayObject([w.pages[2].indirect_reference,NameObject('/Fit')])})
    w.add_annotation(0,annotation)
    # Deliberately unreachable legacy metadata must not survive the fresh write.
    w._add_object(DictionaryObject({NameObject('/Author'):TextStringObject('Legacy synthetic metadata')}))
    image=DecodedStreamObject();image.set_data(b'\xff\x00\x00\x00\xff\x00\x00\x00\xff\xff\xff\x00')
    image.update({NameObject('/Type'):NameObject('/XObject'),NameObject('/Subtype'):NameObject('/Image'),
        NameObject('/Width'):NumberObject(2),NameObject('/Height'):NumberObject(2),NameObject('/BitsPerComponent'):NumberObject(8),NameObject('/ColorSpace'):NameObject('/DeviceRGB')})
    w.pages[1]['/Resources'][NameObject('/XObject')]=DictionaryObject({NameObject('/SyntheticImage'):w._add_object(image)})
    content=DecodedStreamObject();content.set_data(w.pages[1].get_contents().get_data()+b'\nq 24 0 0 24 20 20 cm /SyntheticImage Do Q')
    w.pages[1][NameObject('/Contents')]=w._add_object(content)
    if visible:
        stream=DecodedStreamObject();stream.set_data(w.pages[1].get_contents().get_data()+b'\nBT /F1 12 Tf 10 10 Td (Visible number 91234567) Tj ET')
        w.pages[1][NameObject('/Contents')]=w._add_object(stream)
    if active:w._root_object[NameObject('/OpenAction')]=DictionaryObject({NameObject('/S'):NameObject('/JavaScript'),NameObject('/JS'):TextStringObject('synthetic')})
    b=BytesIO();w.write(b);return b.getvalue()


class Preparation(unittest.TestCase):
    def test_orphan_info_without_current_metadata_is_prepared_and_integrity_changes_fail(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d);source=root/'source.pdf';out=root/'copy.pdf'
            w=PdfWriter();w.clone_document_from_reader(PdfReader(FILE));w.metadata=None
            w._add_object(DictionaryObject({NameObject('/Author'):TextStringObject('Original synthetic obsolete author')}))
            with source.open('wb') as f:w.write(f)
            data=prepare(source,out);self.assertTrue(data['preparation']['changed']);self.assertNotIn(b'Original synthetic obsolete author',out.read_bytes())
            other=root/'corrupt.pdf';real_write=PdfWriter.write
            def corrupt(writer,stream):
                writer.pages[1][NameObject('/Rotate')]=NumberObject(90)
                return real_write(writer,stream)
            with patch.object(PdfWriter,'write',corrupt),self.assertRaisesRegex(Failure,'pdf_preparation_integrity'):prepare(source,other)
            w=PdfWriter();w.clone_document_from_reader(PdfReader(FILE));w._root_object[NameObject('/InfoAlias')]=w._info
            with source.open('wb') as f:w.write(f)
            with self.assertRaisesRegex(Failure,'pdf_preparation_unsupported'):prepare(source,root/'alias.pdf')

    def test_metadata_only_fresh_write_preserves_content_labels_navigation(self):
        with tempfile.TemporaryDirectory() as d:
            source=Path(d)/'original.pdf';out=Path(d)/'copy.pdf';raw=fixture();source.write_bytes(raw)
            with self.assertRaisesRegex(Failure,'privacy_pattern_flagged'):pdf_privacy_backstop(extract(source))
            data=prepare(source,out);pdf_privacy_backstop(data)
            self.assertEqual(source.read_bytes(),raw);self.assertNotEqual(out.read_bytes(),raw)
            self.assertEqual(data['pages'],extract(source)['pages'])
            a=PdfReader(source);b=PdfReader(out)
            self.assertEqual(a.pdf_header,b.pdf_header);self.assertEqual(graph_digest(a),graph_digest(b))
            self.assertEqual(a.page_labels,b.page_labels);self.assertEqual(len(b.outline),1)
            self.assertEqual(b.get_destination_page_number(b.outline[0]),1)
            self.assertEqual(b.pages[0]['/Annots'][0].get_object()['/Dest'][0].get_object(),b.pages[2])
            self.assertNotIn('/Metadata',b.trailer['/Root']);self.assertEqual(set(b.metadata),{'/Title','/Producer'})
            for value in (b'12345678',b'Original synthetic author',b'Legacy synthetic metadata'):
                self.assertNotIn(value,out.read_bytes())
            self.assertEqual(data['preparation']['original_sha256'],sha(raw));self.assertEqual(data['preparation']['prepared_sha256'],sha(out.read_bytes()))

    def test_visible_flag_is_not_cleaned_and_no_accepted_storage(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d)
            with self.assertRaisesRegex(Failure,'privacy_pattern_flagged'):
                intake_pdf(fixture(visible=True),'original-synthetic.pdf',root,RequestStop(root=root),prepare=True)
            self.assertFalse((root/'runs').exists());self.assertEqual(list((root/'tmp/pdf-intake').iterdir()),[])

    def test_malformed_active_encrypted_and_signature_rejection(self):
        variants=[(b'%PDF-malformed','pdf_'),(fixture(active=True),'pdf_preparation_unsupported')]
        w=PdfWriter();w.clone_document_from_reader(PdfReader(FILE));w.encrypt('test');b=BytesIO();w.write(b);variants.append((b.getvalue(),'pdf_encrypted'))
        w=PdfWriter();w.clone_document_from_reader(PdfReader(FILE));w._root_object[NameObject('/AcroForm')]=DictionaryObject();b=BytesIO();w.write(b);variants.append((b.getvalue(),'pdf_preparation_unsupported'))
        for raw,code in variants:
            with self.subTest(code=code),tempfile.TemporaryDirectory() as d:
                root=Path(d)
                with self.assertRaisesRegex(Failure,code):intake_pdf(raw,'control.pdf',root,RequestStop(root=root),prepare=True)
                self.assertFalse((root/'runs').exists());self.assertEqual(list((root/'tmp/pdf-intake').iterdir()),[])

    def test_original_prepared_stream_text_and_result_limits(self):
        raw=fixture()
        with tempfile.TemporaryDirectory() as d:
            root=Path(d);p=root/'original.pdf';out=root/'prepared.pdf';p.write_bytes(raw)
            with patch.dict(POLICY,max_file_bytes=10),self.assertRaisesRegex(Failure,'pdf_file_limit'):prepare(p,out)
            with patch.dict(POLICY,max_stream_bytes=30),self.assertRaisesRegex(Failure,'pdf_stream_limit'):prepare(p,out)
            with patch.dict(POLICY,max_total_chars=30),self.assertRaisesRegex(Failure,'pdf_text_limit'):prepare(p,out)
            # Generated output size must be checked independently of original size.
            with patch('horingsklar.pdf_prepare.PdfWriter.write',autospec=True) as write:
                def oversized(writer,stream):stream.write(b'x'*(len(raw)+1))
                write.side_effect=oversized
                with patch.dict(POLICY,max_file_bytes=len(raw)),self.assertRaisesRegex(Failure,'pdf_file_limit'):prepare(p,out)

    def test_preparation_child_cancel_and_timeout_are_reaped(self):
        import horingsklar.pdf_document as module
        real=subprocess.Popen
        for cancel in (True,False):
            with tempfile.TemporaryDirectory() as d:
                root=Path(d);event=threading.Event();children=[]
                def launch(*args,**kwargs):
                    child=real(*args,**kwargs);children.append(child)
                    if cancel:event.set()
                    return child
                with patch.object(module.subprocess,'Popen',launch),patch.dict(POLICY,extraction_seconds=60 if cancel else -1):
                    with self.assertRaisesRegex(Failure,'stop_requested' if cancel else 'pdf_extraction_timeout'):
                        intake_pdf(fixture(),'control.pdf',root,RequestStop(event,root),prepare=True)
                self.assertTrue(all(c.poll() is not None for c in children));self.assertEqual(list((root/'tmp/pdf-intake').iterdir()),[])


class PreparationHTTP(unittest.TestCase):
    def test_real_routes_exact_review_viewer_expiry_refresh_and_zero_completions(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d);model=PdfModel(root);app=Application(ProductService(root,model))
            server=LocalServer(('127.0.0.1',0),make_handler(app));threading.Thread(target=server.serve_forever,daemon=True).start()
            base=f'http://127.0.0.1:{server.server_port}'
            def req(path,body=None,session='prep',raw=False):
                request=urllib.request.Request(base+path,data=canonical(body) if body is not None else None,
                    headers={'Content-Type':'application/json','X-Horingsklar-Token':app.token,'X-Horingsklar-Session':session})
                with urllib.request.urlopen(request) as r:return r.read() if raw else json.load(r)
            def finish(job):
                until=time.monotonic()+8
                while job['status']=='running' and time.monotonic()<until:time.sleep(.02);job=req('/api/jobs/'+job['id'])
                self.assertEqual(job['status'],'saved',job);return job
            original=fixture();body={'action_id':'prepare','filename':'original-synthetic.pdf','content_b64':base64.b64encode(original).decode(),'review_confirm':True}
            try:
                j=req('/api/pdf/upload',body);self.assertEqual(req('/api/pdf/upload',body)['id'],j['id']);finish(j)
                state=req('/api/pdf/session');pending=state['prepared'];self.assertIsNone(state['document']);self.assertFalse((root/'runs/pdf-documents').exists())
                prepared=req(pending['viewer_url'],raw=True);self.assertNotEqual(prepared,original);self.assertEqual(sha(prepared),pending['sha256'])
                self.assertEqual(req('/api/pdf/session')['prepared']['preparation_id'],pending['preparation_id'])
                with self.assertRaises(urllib.error.HTTPError):req('/api/pdf/ask',{'action_id':'premature','document_id':'pdf_'+pending['sha256'][:32],'question':'Hva?'})
                confirm={'action_id':'confirm','preparation_id':pending['preparation_id'],'prepared_sha256':pending['sha256'],'review_confirm':True}
                for override in ({'review_confirm':False},{'prepared_sha256':'0'*64}):
                    with self.assertRaises(urllib.error.HTTPError):req('/api/pdf/confirm',{**confirm,**override})
                with self.assertRaises(urllib.error.HTTPError):req('/api/pdf/confirm',confirm,session='foreign')
                finish(req('/api/pdf/confirm',confirm));doc=req('/api/pdf/session')['document']
                self.assertIsNone(req('/api/pdf/session')['prepared']);self.assertEqual(req(doc['viewer_url'],raw=True),prepared)
                self.assertEqual(doc['sha256'],sha(prepared));self.assertEqual(doc['review']['human_review']['document_sha256'],sha(prepared))
                self.assertEqual(doc['preparation']['original_sha256'],sha(original))
                stored=app.pdf.documents[('prep',doc['id'])];self.assertEqual((Path(stored['directory'])/'document.pdf').read_bytes(),prepared)
                row=stored['passages'][0];quote=verify_quote(stored,row);self.assertEqual(quote['document_sha256'],sha(prepared))
                result=resolve(canonical({'points':[{'text':'Original syntetisk kontroll.','evidence':[row['id']]}]}),stored,[row])
                self.assertEqual(result['document_preparation'],doc['preparation']);self.assertEqual(result['citations'][0]['document_sha256'],doc['sha256'])
                self.assertEqual(req('/api/pdf/confirm',confirm)['status'],'saved');self.assertEqual(model.calls,0)
                # Replacing/expiring pending preparation never overwrites the accepted record.
                finish(req('/api/pdf/upload',{**body,'action_id':'second'}));second=req('/api/pdf/session')['prepared']
                directory=app.pdf.prepared['prep']['directory'];app.pdf.expire_prepared('prep',second['preparation_id'])
                self.assertFalse(Path(directory).exists());self.assertIsNone(req('/api/pdf/session')['prepared'])
                with self.assertRaises(urllib.error.HTTPError):req('/api/pdf/confirm',{**confirm,'action_id':'expired'})
                self.assertEqual((Path(stored['directory'])/'document.pdf').read_bytes(),prepared);self.assertEqual(model.calls,0)
                finish(req('/api/pdf/upload',{**body,'action_id':'third'}));third=req('/api/pdf/session')['prepared']
                import horingsklar.pdf_web as module
                real_store=module.store_pdf
                def cancel_after_store(*args,**kwargs):
                    value=real_store(*args,**kwargs);args[5].event.set();return value
                with patch.object(module,'store_pdf',cancel_after_store):
                    cancelled=req('/api/pdf/confirm',{**confirm,'action_id':'cancel-before-publish','preparation_id':third['preparation_id'],'prepared_sha256':third['sha256']})
                    until=time.monotonic()+5
                    while cancelled['status']=='running' and time.monotonic()<until:time.sleep(.02);cancelled=req('/api/jobs/'+cancelled['id'])
                self.assertEqual(cancelled['status'],'cancelled');self.assertIsNone(req('/api/pdf/session')['document']);self.assertIsNone(req('/api/pdf/session')['prepared'])
                self.assertEqual(len(list((root/'runs/pdf-documents').rglob('document.json'))),1);self.assertEqual(model.calls,0)
            finally:server.shutdown();server.server_close();app.service.close()
