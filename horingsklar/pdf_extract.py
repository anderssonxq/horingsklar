"""Bounded child-process extraction. No inference, OCR, network or normalization."""
import json
from pathlib import Path
import sys
import warnings
from .common import PROJECT_ROOT,Failure
from .admission import require
from .pdf_policy import POLICY


def extract(path):
    from pypdf import PdfReader,apply_configuration
    from pypdf.errors import LimitReachedError
    policy=POLICY
    require(0<path.stat().st_size<=policy['max_file_bytes'],'pdf_file_limit')
    require(path.read_bytes()[:5]==b'%PDF-','pdf_invalid')
    with warnings.catch_warnings(),apply_configuration(zlib_maximum_output_length=policy['max_stream_bytes'],
            array_based_stream_maximum_output_length=policy['max_stream_bytes'],maximum_declared_stream_length=policy['max_stream_bytes']):
        warnings.simplefilter('ignore')
        reader=PdfReader(path,strict=True)
        require(not reader.is_encrypted,'pdf_encrypted')
        require(0<len(reader.pages)<=policy['max_pages'],'pdf_page_limit')
        labels=reader.page_labels
        metadata={str(k):str(v) for k,v in (reader.metadata or {}).items()}
        require(len(json.dumps(metadata))<=16000,'pdf_metadata_limit')
        pages=[];total=0
        for number,page in enumerate(reader.pages,1):
            content=page.get_contents()
            require(content is None or len(content.get_data())<=policy['max_stream_bytes'],'pdf_stream_limit')
            try:text=page.extract_text() or ''
            except LimitReachedError:
                raise Failure('pdf_stream_limit')
            except Exception:text=''  # Disclosed unreadable page, never OCR or guessed text.
            require(len(text)<=policy['max_page_chars'],'pdf_page_text_limit')
            total+=len(text);require(total<=policy['max_total_chars'],'pdf_text_limit')
            readable=sum(c.isalpha() for c in text)>=15 and '\ufffd' not in text
            resources=page.get('/Resources') or {};resources=resources.get_object() if hasattr(resources,'get_object') else resources
            objects=resources.get('/XObject') or {};objects=objects.get_object() if hasattr(objects,'get_object') else objects
            has_images=any(obj.get_object().get('/Subtype')=='/Image' for obj in objects.values())
            pages.append({'number':number,'printed_label':str(labels[number-1]),'text':text,'readable':readable,'has_images':has_images})
    require(any(p['readable'] for p in pages),'pdf_no_readable_text')
    return {'extractor':'pypdf-7.1.0/plain','metadata':metadata,'pages':pages}


def encode_result(result):
    raw=json.dumps(result,ensure_ascii=False).encode('utf-8')
    require(len(raw)<=POLICY['max_extract_result_bytes'],'pdf_extraction_result_limit')
    return raw


if __name__=='__main__':
    try:
        result=extract(Path(sys.argv[1]));raw=encode_result(result)
        Path(sys.argv[2]).write_bytes(raw)
    except Exception as exc:
        # Raw rejected PDF text / exception messages never enter logs.
        from pypdf.errors import LimitReachedError
        code=str(exc) if isinstance(exc,Failure) else 'pdf_stream_limit' if isinstance(exc,LimitReachedError) else 'pdf_invalid'
        Path(sys.argv[2]).write_text(json.dumps({'error':code}),encoding='utf-8')
        raise SystemExit(2)
