"""Bounded metadata-only rewrite, executed only inside the PDF intake child.

Never emits removed values. Source content is data, never instructions. The
root-graph fingerprint preserves navigation and page-level data without making
an ordinary upload rasterise every page. No review/admission or inference here.
"""
import hashlib
import json
from pathlib import Path
import sys
import warnings
from decimal import Decimal
from pypdf import PdfReader,PdfWriter,apply_configuration
from pypdf.generic import IndirectObject,DictionaryObject,ArrayObject,StreamObject,NullObject,ByteStringObject,NumberObject,FloatObject
from pypdf.errors import LimitReachedError
from .admission import require
from .common import Failure,sha
from .pdf_extract import extract,encode_result
from .pdf_policy import POLICY

VERSION='pdf-metadata-preparation-2'
MAX_OBJECTS=POLICY['max_preparation_objects']
MAX_DEPTH=POLICY['max_preparation_depth']


class LimitedWriter:
    def __init__(self,stream):self.stream=stream
    def write(self,data):
        require(self.stream.tell()+len(data)<=POLICY['max_file_bytes'],'pdf_file_limit')
        return self.stream.write(data)
    def __getattr__(self,name):return getattr(self.stream,name)


def objects(reader):
    keys={(n,g) for g,entries in reader.xref.items() for n in entries if n}
    keys.update((n,0) for n in reader.xref_objStm)
    require(len(keys)<=MAX_OBJECTS,'pdf_preparation_unsupported')
    return {key:reader.get_object(IndirectObject(*key,reader)) for key in keys}


def has_incremental_history(reader,all_objects):
    # Classic trailers expose /Prev directly. In pypdf 7.1.0, xref-stream
    # dictionaries can carry it without copying it into reader.trailer.
    return '/Prev' in reader.trailer or any(isinstance(obj,DictionaryObject)
        and obj.get('/Type')=='/XRef' and '/Prev' in obj
        for collection in (all_objects,reader.resolved_objects) for obj in collection.values())


def inspect(reader):
    """Conservative supported structures; reject rather than strip active data."""
    root=reader.trailer['/Root'];all_objects=objects(reader);seen=set();count=0
    require(not any(k in root for k in ('/OpenAction','/AA','/AcroForm')),'pdf_preparation_unsupported')
    metadata_ref=root.raw_get('/Metadata') if '/Metadata' in root else None
    metadata=metadata_ref.get_object() if metadata_ref else None
    def walk(obj,depth=0):
        nonlocal count
        require(depth<=MAX_DEPTH,'pdf_preparation_unsupported')
        if isinstance(obj,IndirectObject) or id(obj) in seen:return
        seen.add(id(obj));count+=1;require(count<=MAX_OBJECTS*10,'pdf_preparation_unsupported')
        if isinstance(obj,DictionaryObject):
            require(not any(k in obj for k in ('/JS','/JavaScript','/AA','/OpenAction','/EmbeddedFiles','/EF','/ByteRange')),'pdf_preparation_unsupported')
            if '/A' in obj and (obj.get('/Type')=='/Annot' or obj.get('/Subtype')=='/Link' or '/Title' in obj and '/Parent' in obj):
                action=obj['/A'];require(isinstance(action,DictionaryObject) and action.get('/S') in ('/GoTo','/URI') and '/Next' not in action,'pdf_preparation_unsupported')
            require(obj.get('/Type') not in ('/Sig','/EmbeddedFile') and obj.get('/FT')!='/Sig','pdf_preparation_unsupported')
            require(obj.get('/Subtype') not in ('/RichMedia','/Movie','/Sound','/FileAttachment','/Widget'),'pdf_preparation_unsupported')
            if obj.get('/Type')=='/Action' or str(obj.get('/S')) in ('/JavaScript','/Launch','/GoToR','/SubmitForm','/ImportData'):
                require(obj.get('/S') in ('/GoTo','/URI'),'pdf_preparation_unsupported')
            if obj.get('/Type')=='/Metadata' or obj.get('/Subtype')=='/XML':
                require(obj is metadata,'pdf_preparation_unsupported')
            if isinstance(obj,StreamObject):
                require('/F' not in obj,'pdf_preparation_unsupported')
                # Images are copied and compared as encoded bytes, never decoded
                # to pixels in intake. Existing text/content decoding bounds stay
                # in force; no OCR or extra image decompression is introduced.
                if obj.get('/Subtype')!='/Image':
                    require(len(obj.get_data())<=POLICY['max_stream_bytes'],'pdf_stream_limit')
            for value in obj.values():walk(value,depth+1)
        elif isinstance(obj,ArrayObject):
            for value in obj:walk(value,depth+1)
    for obj in all_objects.values():walk(obj)
    return all_objects


def graph_digest(reader):
    """Canonical rooted object graph, independent of indirect object numbering.

    Ignore document XMP and page-tree implementation topology (pypdf flattens
    intermediate /Pages nodes). Compare every ordered page separately, and bind
    page references by physical number. All other reachable structure survives.
    """
    h=hashlib.sha256();refs={};count=0
    page_refs={(p.indirect_reference.idnum,p.indirect_reference.generation):i for i,p in enumerate(reader.pages,1)}
    def emit(value):h.update(json.dumps(value,ensure_ascii=True,separators=(',',':')).encode());h.update(b'\n')
    def walk(obj,depth=0,is_root=False,page_object=False):
        nonlocal count
        require(depth<=MAX_DEPTH,'pdf_preparation_unsupported')
        count+=1;require(count<=MAX_OBJECTS*20,'pdf_preparation_unsupported')
        if isinstance(obj,IndirectObject):
            key=(obj.idnum,obj.generation)
            if key in page_refs:emit(['physical_page',page_refs[key]]);return
            if key in refs:emit(['ref',refs[key]]);return
            refs[key]=len(refs);emit(['object',refs[key]]);walk(obj.get_object(),depth+1,is_root);return
        if isinstance(obj,DictionaryObject):
            keys=sorted(k for k in obj if not(is_root and k in ('/Metadata','/Pages') or page_object and k=='/Parent'))
            emit(['stream' if isinstance(obj,StreamObject) else 'dict',keys])
            for key in keys:emit(key);walk(obj.raw_get(key),depth+1)
            if isinstance(obj,StreamObject):
                emit(['encoded',sha(obj._data)])
                if obj.get('/Subtype')!='/Image':emit(['decoded',sha(obj.get_data())])
        elif isinstance(obj,ArrayObject):
            emit(['array',len(obj)])
            for value in obj:walk(value,depth+1)
        elif isinstance(obj,(bytes,ByteStringObject)):emit(['bytes',bytes(obj).hex()])
        elif isinstance(obj,NullObject) or obj is None:emit(['null'])
        elif isinstance(obj,(NumberObject,FloatObject)):emit(['number',str(Decimal(str(obj)).normalize())])
        else:emit([type(obj).__name__,str(obj)])
    walk(reader.trailer.raw_get('/Root'),is_root=True)
    for i,page in enumerate(reader.pages,1):emit(['page_content',i]);walk(page,page_object=True)
    return h.hexdigest()


def reachable(owner,roots):
    refs=set();seen=set()
    def walk(obj,depth=0):
        require(depth<=MAX_DEPTH,'pdf_preparation_unsupported')
        if isinstance(obj,IndirectObject):
            require(obj.pdf is owner,'pdf_preparation_integrity')
            key=(obj.idnum,obj.generation)
            if key in refs:return
            refs.add(key);walk(obj.get_object(),depth+1);return
        if isinstance(obj,(DictionaryObject,ArrayObject)):
            ref=getattr(obj,'indirect_reference',None)
            if ref:refs.add((ref.idnum,ref.generation))
            if id(obj) in seen:return
            seen.add(id(obj));require(len(seen)<=MAX_OBJECTS*10,'pdf_preparation_unsupported')
            for value in obj.values() if isinstance(obj,dict) else obj:walk(value,depth+1)
    for root in roots:
        if root is not None:walk(root)
    return refs


def info_in_content(reader):
    """Reject indirect aliases and direct duplicates of the original Info."""
    info=reader.metadata;seen=set()
    if not info:return False
    def walk(obj,depth=0):
        require(depth<=MAX_DEPTH,'pdf_preparation_unsupported')
        if isinstance(obj,IndirectObject):obj=obj.get_object()
        if id(obj) in seen:return False
        seen.add(id(obj))
        if isinstance(obj,DictionaryObject):
            if obj==info:return True
            return any(walk(v,depth+1) for v in obj.values())
        if isinstance(obj,ArrayObject):return any(walk(v,depth+1) for v in obj)
        return False
    return walk(reader.trailer.raw_get('/Root'))


def _prepare(source,destination):
    require(0<source.stat().st_size<=POLICY['max_file_bytes'],'pdf_file_limit')
    original=source.read_bytes();before=extract(source)  # Existing text/page/stream limits, before rewrite.
    with warnings.catch_warnings(),apply_configuration(zlib_maximum_output_length=POLICY['max_stream_bytes'],
            array_based_stream_maximum_output_length=POLICY['max_stream_bytes'],maximum_declared_stream_length=POLICY['max_stream_bytes']):
        warnings.simplefilter('ignore');reader=PdfReader(source,strict=True);original_objects=inspect(reader)
        root=reader.trailer['/Root'];fingerprint=graph_digest(reader)
        # An aliased Info dictionary cannot be removed without altering other
        # supported structure. Refuse rather than retain its old values.
        require(not info_in_content(reader),'pdf_preparation_unsupported')
        original_live=reachable(reader,[reader.trailer.raw_get('/Root'),reader.trailer.get('/Info'),reader.trailer.get('/ID')])
        stale=any(key not in original_live and obj is not None and not isinstance(obj,NullObject) for key,obj in original_objects.items())
        history=has_incremental_history(reader,original_objects)
        changed=bool(reader.metadata or root.get('/Metadata') or stale or history)
        if changed:
            writer=PdfWriter();writer.clone_document_from_reader(reader);writer.pdf_header=reader.pdf_header
            writer._root_object.pop('/Metadata',None);writer.metadata=None
            writer.add_metadata({'/Title':'Lokalt PDF-dokument','/Producer':'Horingsklar metadata preparation'})
            writer._ID=None
            live=reachable(writer,[writer._root_object,writer._info])
            for i,obj in enumerate(writer._objects):
                if obj is not None and (i+1,0) not in live:writer._objects[i]=None
            with destination.open('xb') as stream:writer.write(LimitedWriter(stream))
        else:
            with destination.open('xb') as stream:stream.write(original)
        require(0<destination.stat().st_size<=POLICY['max_file_bytes'],'pdf_file_limit')
        result=PdfReader(destination,strict=True);remaining=inspect(result)
        require(not has_incremental_history(result,remaining),'pdf_preparation_integrity')
        require(reader.pdf_header==result.pdf_header and fingerprint==graph_digest(result),'pdf_preparation_integrity')
        require(reader.page_labels==result.page_labels,'pdf_preparation_integrity')
        if changed:
            require(set(result.metadata)=={'/Title','/Producer'} and not result.trailer['/Root'].get('/Metadata') and '/Prev' not in result.trailer,'pdf_preparation_integrity')
            live=reachable(result,[result.trailer.raw_get('/Root'),result.trailer.raw_get('/Info')])
            require(all(key in live or obj is None or isinstance(obj,NullObject) for key,obj in remaining.items()),'pdf_preparation_integrity')
            require(not any(isinstance(o,DictionaryObject) and (o.get('/Type')=='/Metadata' or o.get('/Subtype')=='/XML') for o in remaining.values()),'pdf_preparation_integrity')
        else:require(destination.read_bytes()==original,'pdf_preparation_integrity')
        after=extract(destination)
        require(before['pages']==after['pages'],'pdf_preparation_integrity')
    provenance={'version':VERSION,'changed':changed,'original_sha256':sha(original),'prepared_sha256':sha(destination.read_bytes()),
        'fresh_write':changed,'incremental_history_detected':history,'incremental_history_removed':history,
        'changes':(['document_info_replaced','unreachable_objects_removed']+(['document_xmp_removed'] if root.get('/Metadata') else [])
            +(['incremental_history_removed'] if history else [])) if changed else [],
        'checks':['root_graph_and_streams','page_text_order_labels','no_incremental_history']
            +(['fresh_metadata_and_reachability'] if changed else ['unchanged_bytes']),
        'physical_page_mapping':'identity','page_count':len(after['pages'])}
    after['preparation']=provenance
    encode_result(after)
    return after


def prepare(source,destination):
    try:return _prepare(source,destination)
    except LimitReachedError:raise Failure('pdf_stream_limit') from None


if __name__=='__main__':
    try:
        value=prepare(Path(sys.argv[1]),Path(sys.argv[2]));Path(sys.argv[3]).write_bytes(encode_result(value))
    except Exception as exc:
        code=str(exc) if isinstance(exc,Failure) else 'pdf_stream_limit' if isinstance(exc,LimitReachedError) else 'pdf_preparation_failed'
        Path(sys.argv[3]).write_text(json.dumps({'error':code}),encoding='utf-8');raise SystemExit(2)
