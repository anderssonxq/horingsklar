"""Read-only saved-answer audit and new offline replay; never calls a model."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import sys

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from horingsklar.pdf_answer import resolve
from horingsklar.pdf_document import retrieve,verify_quote


def digest(path):return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out',type=Path,required=True,help='New ignored replay folder; must not exist')
    args=parser.parse_args();args.out.mkdir(parents=True,exist_ok=False)
    protected=[p for name in ('runs','task-state') for p in (ROOT/name).rglob('*') if p.is_file()]
    protected+=list((ROOT/'tmp').glob('planbeskrivelse*pdf'))
    before={p:digest(p) for p in protected}
    documents=[json.loads(p.read_bytes()) for p in (ROOT/'runs/pdf-documents').rglob('document.json')]
    report={'kind':'agent-prepared offline audit, not independent human evaluation','new_model_calls':0,'runs':[]}
    for name in ('20261114T174551378212Z-f33cc145','20261114T174849070404Z-a0aff691','20261114T182045040319Z-31fe414e'):
        run=ROOT/'runs/pdf-questions'/name
        question=json.loads((run/'question.json').read_bytes());old=json.loads((run/'result.json').read_bytes())
        document=next(d for d in documents if d['sha256']==question['document_sha256'])
        retrieval=json.loads((run/'retrieval.json').read_bytes())['passages']
        raw=json.loads((run/'pdf_answer/raw-response.bin').read_bytes());payload=(run/'pdf_answer/payload.bin').read_bytes()
        original=json.loads(payload);chat=json.loads((run/'pdf_answer/messages.json').read_bytes())
        sent=json.loads(chat[1]['content'])['passages']
        assert json.loads(raw['content'])==original=={'points':old['points']}
        assert [p['id'] for p in sent]==old['retrieved_passage_ids']
        rows=[next(p for p in retrieval if p['id']==r['id']) for r in sent]
        for citation in old['citations']:
            assert verify_quote(document,next(p for p in rows if p['id']==citation['id']))==citation
        new=resolve(payload,document,rows);new['question']=question['question']
        assert new['original_points']==old['points'] and new['citations']==old['citations']
        if name.endswith('31fe414e'):
            assert retrieve(document,question['question'])==retrieval
            assert len(new['points'])==2 and new['point_normalization']['removed_duplicates']==[{'original_index':2,'retained_original_index':0}]
            assert rows[0]['page']==1 and old['citations'][0]['original_page']==4
        else:assert new['points']==old['points']
        rendered={}
        for label,value in [('before',old),('after',new)]:
            local=args.out/(name+'-'+label+'.json')
            with local.open('x',encoding='utf-8') as stream:json.dump(value,stream,ensure_ascii=False,indent=2)
            result=subprocess.run(['node',str(ROOT/'scripts/render_pdf_answer.cjs'),str(local),str(local.with_suffix('.html'))],check=True,capture_output=True,text=True,encoding='utf-8')
            rendered[label]=json.loads(result.stdout)
            assert rendered[label]['answer_paragraphs']==len(value['points'])
            assert rendered[label]['point_texts']==[p['text'] for p in value['points']]
            assert rendered[label]['quote_sections']==len(value['citations'])
        meta=json.loads((run/'metadata.json').read_bytes())
        report['runs'].append({'run':name,'document_sha256':question['document_sha256'],
            'raw_response_sha256':digest(run/'pdf_answer/raw-response.bin'),'payload_sha256':digest(run/'pdf_answer/payload.bin'),
            'original_result_sha256':digest(run/'result.json'),'original_retrieval_sha256':digest(run/'retrieval.json'),
            'observed_original_model_calls':meta['model_calls'],'observed_prompt_tokens':meta['prompt_tokens'],
            'observed_elapsed_seconds':meta['elapsed_seconds'],'raw_payload_saved_points_equal':True,
            'retrieved':[{'rank':i,'id':p['id'],'page':p['page'],'score':p.get('retrieval_score',p['bm25_score']),'method':p.get('retrieval_method','original BM25')} for i,p in enumerate(rows,1)],
            'cited':[{'id':p['id'],'page':p['page'],'original_page':p['original_page']} for p in old['citations']],
            'before_points':len(old['points']),'after_points':len(new['points']),
            'normalization':new['point_normalization'],
            'rendered_before':{k:v for k,v in rendered['before'].items() if k!='point_texts'},
            'rendered_after':{k:v for k,v in rendered['after'].items() if k!='point_texts'},
            'rendering_check':'Existing renderAnswer executed in offline DOM double, not a live browser capture'})
    assert all(digest(p)==h for p,h in before.items())
    report['original_files_preserved']=len(before)
    report['limitations']=['Exact duplicate removal only; overlapping longer points remain.','Automatic citation binding is not semantic verification.','Historical results are not migrated or rewritten.']
    with (args.out/'audit.json').open('x',encoding='utf-8') as stream:json.dump(report,stream,ensure_ascii=False,indent=2)
    print(json.dumps(report,ensure_ascii=False,indent=2))


if __name__=='__main__':main()
