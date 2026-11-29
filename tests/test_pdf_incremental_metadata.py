"""Pinned original synthetic incremental-history controls; no review or inference."""
import base64
from io import BytesIO
from pathlib import Path
import re
import tempfile
import unittest
import pypdf
from pypdf import PdfReader,PdfWriter
from horingsklar.common import Failure,sha
from horingsklar.pdf_prepare import prepare,graph_digest
from horingsklar.pdf_extract import extract
from horingsklar.pdf_document import intake_pdf,passages,verify_quote
from horingsklar.product import RequestStop

# Exact independently supplied control, not a real document or human gold.
SUPPLIED=base64.b64decode(
    'JVBERi0xLjYKMSAwIG9iago8PCAvVHlwZSAvQ2F0YWxvZyAvUGFnZXMgMiAwIFIgPj4KZW5kb2JqCjIgMCBvYmoKPDwgL1R5cGUgL1BhZ2VzIC9LaWRzIFszIDAgUl0gL0NvdW50IDEgPj4KZW5kb2JqCjMgMCBvYmoKPDwgL1R5cGUgL1BhZ2UgL1BhcmVudCAyIDAgUiAvTWVkaWFCb3ggWzAgMCAzMDAgMzAwXSAvUmVzb3VyY2VzIDw8IC9Gb250IDw8IC9GMSA1IDAgUiA+PiA+PiAvQ29udGVudHMgNCAwIFIgPj4KZW5kb2JqCjQgMCBvYmoKPDwgL0xlbmd0aCA3NCA+PgpzdHJlYW0KQlQgL0YxIDEyIFRmIDMwIDMwIFRkIChPcmlnaW5hbCBzeW50aGV0aWMgdGV4dCBmb3IgbWV0YWRhdGEgcmV2aWV3LikgVGogRVQKZW5kc3RyZWFtCmVuZG9iago1IDAgb2JqCjw8IC9UeXBlIC9Gb250IC9TdWJ0eXBlIC9UeXBlMSAvQmFzZUZvbnQgL0hlbHZldGljYSA+PgplbmRvYmoKNiAwIG9iago8PCAvQXV0aG9yIChTWU5USEVUSUMtT0xELUFVVEhPUi1NQVJLRVIpID4+CmVuZG9iagp4cmVmCjAgNwowMDAwMDAwMDAwIDY1NTM1IGYgCjAwMDAwMDAwMDkgMDAwMDAgbiAKMDAwMDAwMDA1OCAwMDAwMCBuIAowMDAwMDAwMTE1IDAwMDAwIG4gCjAwMDAwMDAyNDEgMDAwMDAgbiAKMDAwMDAwMDM2NSAwMDAwMCBuIAowMDAwMDAwNDM1IDAwMDAwIG4gCnRyYWlsZXIKPDwgL1NpemUgNyAvUm9vdCAxIDAgUiAvSW5mbyA2IDAgUiA+PgpzdGFydHhyZWYKNDk0CiUlRU9GCjYgMCBvYmoKPDwgPj4KZW5kb2JqCnhyZWYKMCAxCjAwMDAwMDAwMDAgNjU1MzUgZiAKNiAxCjAwMDAwMDA3MDkgMDAwMDAgbiAKdHJhaWxlcgo8PCAvU2l6ZSA3IC9Sb290IDEgMCBSIC9JbmZvIDYgMCBSIC9QcmV2IDQ5NCA+PgpzdGFydHhyZWYKNzMwCiUlRU9GCg==')
SUPPLIED_SHA='224ec02b3847e0a5973af68a22f6fd369568d3433fb723dea491ababbd02810c'
MARKER=b'SYNTHETIC-OLD-AUTHOR-MARKER'


def assemble(objects,previous=b'',info=False):
    raw=bytearray(previous or b'%PDF-1.6\n');offsets={}
    for number,value in sorted(objects.items()):
        offsets[number]=len(raw);raw.extend(f'{number} 0 obj\n'.encode()+value+b'\nendobj\n')
    start=len(raw);raw.extend(b'xref\n0 1\n0000000000 65535 f \n')
    for number,offset in offsets.items():raw.extend(f'{number} 1\n{offset:010} 00000 n \n'.encode())
    trailer=f'/Size {max(objects)+1} /Root 1 0 R'.encode()
    if info:trailer+=b' /Info 6 0 R'
    if previous:trailer+=b' /Prev '+re.findall(rb'startxref\s+(\d+)',previous)[-1]
    raw.extend(b'trailer\n<< '+trailer+b' >>\nstartxref\n'+str(start).encode()+b'\n%%EOF\n')
    return bytes(raw)


def visible_incremental(flagged=False):
    text=b'BT /F1 12 Tf 30 30 Td ('+MARKER+(b' 91234567' if flagged else b'')+b') Tj ET\n'
    stream=b'<< /Length '+str(len(text)).encode()+b' >>\nstream\n'+text+b'endstream'
    return assemble({4:stream,6:b'<< >>'},previous=SUPPLIED,info=True)


class IncrementalMetadata(unittest.TestCase):
    def test_supplied_empty_info_history_is_fresh_written_under_pinned_pypdf(self):
        self.assertEqual(pypdf.__version__,'7.1.0');self.assertEqual(sha(SUPPLIED),SUPPLIED_SHA)
        self.assertEqual(PdfReader(BytesIO(SUPPLIED)).metadata,{})
        self.check_history(SUPPLIED)

    def test_null_current_info_and_omitted_info_inheriting_prior_info(self):
        previous=SUPPLIED[:SUPPLIED.index(b'6 0 obj\n<< >>')]
        null_info=assemble({6:b'null'},previous=previous,info=True)
        self.assertIsNone(PdfReader(BytesIO(null_info)).metadata)
        self.check_history(null_info)
        omitted=assemble({7:b'<< >>'},previous=previous)
        # pypdf inherits earlier Info when the latest trailer omits it.
        self.assertIn('/Author',PdfReader(BytesIO(omitted)).metadata)
        self.check_history(omitted)

    def test_incremental_xref_stream_with_prev_outside_reader_trailer(self):
        previous=SUPPLIED[:SUPPLIED.index(b'6 0 obj\n<< >>')]
        writer=PdfWriter(BytesIO(previous),incremental=True);writer.metadata={}
        out=BytesIO();writer.write(out);raw=out.getvalue();reader=PdfReader(BytesIO(raw))
        self.assertEqual(reader.metadata,{})
        self.assertNotIn('/Prev',reader.trailer)
        self.assertTrue(any(isinstance(obj,dict) and obj.get('/Type')=='/XRef' and '/Prev' in obj for obj in reader.resolved_objects.values()))
        self.check_history(raw)

    def check_history(self,raw):
        with tempfile.TemporaryDirectory() as d:
            source=Path(d)/'source.pdf';out=Path(d)/'prepared.pdf';source.write_bytes(raw)
            original=extract(source);value=prepare(source,out);prepared=out.read_bytes();reader=PdfReader(out)
            self.assertEqual(source.read_bytes(),raw);self.assertEqual(value['pages'],original['pages'])
            self.assertNotEqual(sha(raw),sha(prepared));self.assertNotIn('/Prev',reader.trailer);self.assertNotIn(b'/Prev',prepared);self.assertNotIn(MARKER,prepared)
            self.assertEqual(graph_digest(PdfReader(source)),graph_digest(reader))
            provenance=value['preparation'];self.assertEqual(provenance['version'],'pdf-metadata-preparation-2')
            self.assertTrue(provenance['changed']);self.assertTrue(provenance['fresh_write'])
            self.assertTrue(provenance['incremental_history_detected']);self.assertTrue(provenance['incremental_history_removed'])
            self.assertIn('incremental_history_removed',provenance['changes']);self.assertIn('fresh_metadata_and_reachability',provenance['checks'])
            self.assertEqual(provenance['original_sha256'],sha(raw));self.assertEqual(provenance['prepared_sha256'],sha(prepared))
            document={'sha256':sha(prepared),'pages':value['pages']}
            for row in passages(document):self.assertEqual(verify_quote(document,row)['document_sha256'],sha(prepared))

    def test_genuinely_clean_nonincremental_control_has_truthful_unchanged_provenance(self):
        objects={int(n):body for n,body in re.findall(rb'(?m)^([1-5]) 0 obj\n(.*?)\nendobj',SUPPLIED,re.S)}
        raw=assemble(objects)
        with tempfile.TemporaryDirectory() as d:
            source=Path(d)/'clean.pdf';out=Path(d)/'prepared.pdf';source.write_bytes(raw)
            self.assertIsNone(PdfReader(source).metadata);self.assertNotIn('/Prev',PdfReader(source).trailer)
            value=prepare(source,out);p=value['preparation'];self.assertEqual(out.read_bytes(),raw)
            self.assertFalse(p['changed']);self.assertFalse(p['fresh_write']);self.assertFalse(p['incremental_history_detected']);self.assertFalse(p['incremental_history_removed'])
            self.assertEqual(p['changes'],[]);self.assertNotIn('fresh_metadata_and_reachability',p['checks']);self.assertIn('unchanged_bytes',p['checks'])

    def test_visible_marker_is_preserved_and_visible_flag_still_rejects_in_worker(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d);source=root/'visible.pdf';source.write_bytes(visible_incremental());out=root/'prepared.pdf'
            value=prepare(source,out)
            self.assertIn(MARKER,out.read_bytes());self.assertIn(MARKER.decode(),value['pages'][0]['text'])
            self.assertEqual(value['pages'],extract(source)['pages'])
            with self.assertRaisesRegex(Failure,'privacy_pattern_flagged'):
                intake_pdf(visible_incremental(flagged=True),'synthetic-visible.pdf',root,RequestStop(root=root),prepare=True)
            self.assertFalse((root/'runs').exists());self.assertEqual(list((root/'tmp/pdf-intake').iterdir()),[])
