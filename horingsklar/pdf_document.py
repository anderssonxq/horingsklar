"""Reviewed single-file PDF admission, exact source spans and bounded BM25."""
from collections import Counter
from datetime import datetime,timezone
import hashlib
import json
import math
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import time
import unicodedata
from .common import PROJECT_ROOT,Failure,canonical,sha,text_hash
from .admission import require,privacy_backstop,bounded_string
from .pdf_policy import POLICY,limits

# Explicit general Norwegian retrieval aliases; no held-out-answer tuning.
SYNONYMS=[('innspill','merknader','uttalelser'),('sykkelparkering','sykkelstativ'),('adkomst','tilgang')]
STOPWORDS=set('hva hvilken hvilke hvordan hvorfor hvor når er var det de den et en ei til for og i på av om som ved med skal kan vil jeg du vi å'.split())

# A standalone header field, not a general exemption for numbers or case IDs.
# Accept only year-prefixed eight-digit plan references (1900–2099), followed
# by the end of the line or the explicitly labelled next header field.
_PLAN_HEADER=re.compile(
    r'^[ \t]*PLAN-ID[ \t]*:[ \t]*(?P<identifier>(?:19|20)[0-9]{6})'
    r'(?=[ \t]*(?:\r?$|SAKSNUMMER[ \t]*:))',re.I|re.M)


def pdf_privacy_backstop(data):
    """Check PDF extraction without changing any retained text or source spans.

    Only the numeric span of a clearly labelled page-header PLAN-ID is treated
    as a planning reference in a temporary validation copy. Metadata and printed
    labels receive the ordinary guard, even if they contain the same wording.
    This syntactic exception establishes neither public provenance nor review.
    """
    privacy_backstop([data['metadata'],[p['printed_label'] for p in data['pages']]])
    for page in data['pages']:
        def validation_header(match):
            prefix=match.group(0)[:match.start('identifier')-match.start()]
            return prefix+'x'*len(match.group('identifier'))
        privacy_backstop(_PLAN_HEADER.sub(validation_header,page['text']))


def tokens(text):
    words=re.findall(r'[a-zæøå0-9]+',unicodedata.normalize('NFKC',text).casefold())
    aliases={word:group[0] for group in SYNONYMS for word in group}
    return [aliases.get(w,w) for w in words if w not in STOPWORDS]


def passage_id(document_hash,page,start,end,quote):
    return 'p'+str(page)+'_'+sha(canonical([document_hash,page,start,end,text_hash(quote)]))[:20]


def passages(document):
    result=[]
    for page in document['pages']:
        if not page['readable']:continue
        text=page['text'];start=0
        while start<len(text):
            end=min(start+1100,len(text))
            if end<len(text):
                boundaries=[m.end() for m in re.finditer(r'[.!?]\s|\n',text[start:end]) if m.end()>400]
                if boundaries:end=start+boundaries[-1]
            a=start+len(text[start:end])-len(text[start:end].lstrip());b=end-len(text[start:end])+len(text[start:end].rstrip())
            if a<b:
                quote=text[a:b]
                result.append({'id':passage_id(document['sha256'],page['number'],a,b,quote),'document_sha256':document['sha256'],
                    'page':page['number'],'start':a,'end':b,'quote':quote,
                    'retrieval_text':' '.join(tokens(quote))})
            if end==len(text):break
            # Overlap one complete previous sentence/line, retaining conditions at chunk edges.
            previous=list(re.finditer(r'[.!?]\s|\n',text[start:end]))
            next_start=start+previous[-2].end() if len(previous)>1 else end
            start=next_start if next_start>start else end
    return result


def verify_quote(document,passage):
    require(passage['document_sha256']==document['sha256'],'pdf_quote_binding')
    number=passage['page'];require(type(number) is int and 1<=number<=len(document['pages']),'pdf_quote_binding')
    page=document['pages'][number-1];a=passage['start'];b=passage['end']
    require(page['number']==number and type(a) is int and type(b) is int and 0<=a<b<=len(page['text']),'pdf_quote_binding')
    require(page['text'][a:b]==passage['quote'] and passage['id']==passage_id(document['sha256'],number,a,b,passage['quote']),'pdf_quote_binding')
    return {'id':passage['id'],'document_sha256':document['sha256'],'page':number,'printed_label':page['printed_label'],
            'original_page':page.get('original_page'),'start':a,'end':b,'quote':page['text'][a:b]}


def retrieval_tokens(text):
    # Narrow Norwegian terminology equivalence, not arbitrary compound splitting.
    return ['bredde' if word=='vegbredde' else word for word in tokens(text)]


def condition_weight(question,quote):
    """Soft preference only for explicit proposed questions / existing headings.

    Mixed headings and ambiguous questions retain their score. This is not a
    semantic classifier, an evidence filter, or proof that a proposal is current.
    """
    query=set(tokens(question))
    proposed=bool(query & {'planlagt','planlagte','foreslått','foreslåtte'})
    existing=bool(query & {'eksisterende','dagens','nåværende'})
    headings={line.strip().casefold() for line in quote.splitlines()}
    return .8 if proposed and not existing and 'eksisterende situasjon' in headings and not any(
        line.startswith('virkninger av ') for line in headings) else 1.


def rank_passages(document,question):
    query=Counter(retrieval_tokens(question));rows=document['passages'];n=len(rows)
    # Derive terms from immutable quotations so already loaded/saved indexes get
    # the same matching as new documents. Never rewrite their retrieval_text.
    terms=[Counter(retrieval_tokens(p['quote'])) for p in rows];lengths=[sum(t.values()) for t in terms];avg=sum(lengths)/max(n,1)
    df={w:sum(w in row for row in terms) for w in query};ranked=[]
    for p,tf,length in zip(rows,terms,lengths):
        score=sum(math.log(1+(n-df[w]+.5)/(df[w]+.5))*tf[w]*2.5/(tf[w]+1.5*(.25+.75*length/max(avg,1))) for w in query if tf[w])
        score*=condition_weight(question,p['quote'])
        if score>0:ranked.append((score,p))
    ranked.sort(key=lambda x:(-x[0],x[1]['page'],x[1]['start']))
    result=[]
    for score,p in ranked:
        weight=condition_weight(question,p['quote'])
        result.append({**p,'bm25_score':round(score/weight,6),
            'retrieval_score':round(score,6),'condition_weight':weight,
            'retrieval_method':'BM25/width-alias/existing-heading-0.8-v1'})
    return result


def select_passages(ranked):
    selected=[];seen=set();chars=0
    for row in ranked:
        if len(selected)>=POLICY['max_passages']:break
        if row['id'] in seen or chars+len(row['quote'])>POLICY['max_context_chars']:continue
        selected.append(row);seen.add(row['id']);chars+=len(row['quote'])
    return selected


def retrieve_single(document,question):
    return select_passages(rank_passages(document,question))


def question_clauses(question):
    """Recognise only comma + og + explicit interrogative restarts.

    Quotes, parentheses, negations and conditions are deliberately left whole;
    this is a conservative coverage heuristic, not Norwegian syntax analysis.
    """
    whole=[question]
    if not question.rstrip().endswith('?') or any(c in question for c in '\"\'«»“”‘’()'):
        return whole
    if re.search(r'\b(?:ikke|aldri|uten|hvis|dersom|forutsatt|enten|verken)\b|\bmed mindre\b|\bså lenge\b|\bselv om\b',question,re.I):
        return whole
    parts=re.split(r',\s+og\s+(?=(?:hva|hvilken|hvilket|hvilke|hvordan|hvorfor|hvor|når)\b)',question,flags=re.I)
    if not 2<=len(parts)<=3 or not re.match(r'^(?:hva|hvilken|hvilket|hvilke|hvordan|hvorfor|hvor|når|er|kan|skal|vil)\b',question,re.I):
        return whole
    if any(len(set(retrieval_tokens(part)))<2 for part in parts):return whole
    return [part.strip() for part in parts]


def retrieve(document,question):
    baseline=rank_passages(document,question);clauses=question_clauses(question)
    if len(clauses)==1 or not baseline:return select_passages(baseline)
    # Preserve the strongest whole-question evidence. Reserve up to two per need
    # for two clauses (one for three), then fill from the unchanged ranking.
    selected=select_passages(baseline[:1]);by_id={p['id']:(i,p) for i,p in enumerate(baseline,1)}
    rankings=[rank_passages(document,clause) for clause in clauses]
    for turn in range(2 if len(clauses)==2 else 1):
        for index,candidates in enumerate(rankings):
            if len(candidates)<=turn:continue
            candidate=candidates[turn]
            if candidate['id'] in {p['id'] for p in selected}:continue
            rank,row=by_id.get(candidate['id'],(None,candidate))
            promoted={**row,'coverage_clause':index,'clause_rank':turn+1,
                'clause_score':candidate['retrieval_score'],'baseline_rank':rank}
            attempt=select_passages(selected+[promoted])
            if len(attempt)>len(selected):selected=attempt
    result=select_passages(selected+baseline)
    if [p['id'] for p in result]==[p['id'] for p in select_passages(baseline)]:return select_passages(baseline)
    return [{**p,'retrieval_method':'BM25/explicit-clause-coverage-v1'} for p in result]


def review_spec(form,development=False,synthetic=False):
    if synthetic:return {'kind':'original_project_synthetic','human_review':None}
    require(not development and form.get('review_confirm') is True,'pdf_review_required')
    coverage=form.get('coverage','').strip();mapping=form.get('original_pages','').strip()
    require(len(coverage)<=500 and len(mapping)<=limits()['max_mapping_chars'],'pdf_review_invalid')
    require(not form.get('is_excerpt') or bool(coverage),'pdf_excerpt_coverage_required')
    privacy_backstop([form.get('filename',''),coverage,mapping])
    require(not mapping or re.fullmatch(r'[1-9]\d*(?:\s*,\s*[1-9]\d*)*',mapping),'pdf_page_mapping_invalid')
    numbers=[int(x) for x in mapping.split(',')] if mapping else None
    require(numbers is None or len(numbers)<=POLICY['max_pages'] and all(n<=POLICY['max_original_page_number'] for n in numbers),'pdf_page_mapping_invalid')
    return {'kind':'reviewed_local_file','human_review':{'actor':'user','confirmed_at':datetime.now(timezone.utc).isoformat(),
        'scope':'selected_file_privacy_rights_and_coverage','is_excerpt':form.get('is_excerpt') is True,'coverage':coverage,
        'original_pages':numbers}}


def intake_pdf(raw,filename,root,stop,progress=lambda _:None,prepare=False):
    require(isinstance(raw,bytes) and 0<len(raw)<=POLICY['max_file_bytes'],'pdf_file_limit')
    require(bounded_string(filename,200) and '/' not in filename and '\\' not in filename and filename.lower().endswith('.pdf'),'pdf_filename')
    privacy_backstop(filename);stop.check()
    started=time.monotonic()
    temp=root/'tmp/pdf-intake';temp.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(dir=temp) as folder:
        folder=Path(folder);source=folder/'input.pdf';output=folder/'extracted.json';source.write_bytes(raw)
        prepared=folder/'prepared.pdf'
        flags={'creationflags':subprocess.CREATE_NO_WINDOW} if os.name=='nt' else {}
        progress('Klargjør dokumentmetadata og kontrollerer sideinnhold …' if prepare else 'Henter tekst fra PDF …')
        command=[sys.executable,'-m','horingsklar.pdf_prepare',str(source),str(prepared),str(output)] if prepare else [sys.executable,'-m','horingsklar.pdf_extract',str(source),str(output)]
        process=subprocess.Popen(command,cwd=PROJECT_ROOT,
            stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,**flags)
        try:
            while process.poll() is None:
                stop.check();require(time.monotonic()-started<POLICY['extraction_seconds'],'pdf_extraction_timeout');time.sleep(.03)
            stop.check();require(time.monotonic()-started<POLICY['extraction_seconds'],'pdf_extraction_timeout')
            require(output.is_file(),'pdf_invalid')
            require(output.stat().st_size<=POLICY['max_extract_result_bytes'],'pdf_extraction_result_limit')
            data=json.loads(output.read_bytes());require('error' not in data,data.get('error','pdf_invalid'))
        finally:
            if process.poll() is None:process.kill()
            process.wait(timeout=5)
        stop.check()
        extraction_elapsed=round(time.monotonic()-started,3)
        extraction_bytes=output.stat().st_size
        progress('Kontrollerer tekst og kildeopplysninger …')
        # Filename was checked above. Only page-header planning references have
        # a scoped exception; all other text/metadata retain the ordinary guard.
        pdf_privacy_backstop(data)
        if prepare:
            require(prepared.is_file() and 0<prepared.stat().st_size<=POLICY['max_file_bytes'],'pdf_file_limit')
            raw=prepared.read_bytes();require(sha(raw)==data['preparation']['prepared_sha256'],'pdf_preparation_integrity')
        stop.check();require(time.monotonic()-started<POLICY['extraction_seconds'],'pdf_extraction_timeout')
        return raw,data,extraction_elapsed,extraction_bytes


def store_pdf(raw,filename,review,data,root,stop,elapsed,extraction_bytes):
    # Review is bound only here, after the user has seen the prepared file.
    stop.check();pdf_privacy_backstop(data)
    mapping=(review.get('human_review') or {}).get('original_pages')
    require(mapping is None or len(mapping)==len(data['pages']),'pdf_page_mapping_invalid')
    for i,page in enumerate(data['pages']):page['original_page']=mapping[i] if mapping else None
    digest=sha(raw)
    if 'preparation' in data:require(data['preparation']['prepared_sha256']==digest,'pdf_preparation_binding')
    if review.get('human_review'):review['human_review']['document_sha256']=digest
    document={'schema_version':1,'id':'pdf_'+digest[:32],'sha256':digest,'filename':filename,
        'bytes':len(raw),'extracted_at':datetime.now(timezone.utc).isoformat(),'review':review,
        'extraction_elapsed_seconds':elapsed,'extraction_result_bytes':extraction_bytes,**data}
    document['passages']=passages(document)
    require(document['passages'],'pdf_no_readable_text')
    destination=root/'runs/pdf-documents'/document['id'];destination.mkdir(parents=True,exist_ok=True)
    # Same bytes may be selected with a different explicit coverage review; keep both records.
    import uuid
    final=destination/uuid.uuid4().hex
    # Publish both files together; cancellation/failure removes only this staging directory.
    with tempfile.TemporaryDirectory(dir=destination) as folder:
        stage=Path(folder);(stage/'document.pdf').write_bytes(raw);(stage/'document.json').write_bytes(canonical(document))
        stop.check();stage.rename(final)
        # TemporaryDirectory tolerates a moved directory on cleanup.
    document['directory']=str(final)
    return document


def admit_pdf(raw,filename,review,root,stop,progress=lambda _:None):
    # Existing direct/synthetic route retains its bytes and historical contract.
    raw,data,elapsed,size=intake_pdf(raw,filename,root,stop,progress)
    return store_pdf(raw,filename,review,data,root,stop,elapsed,size)
