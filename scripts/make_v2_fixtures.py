"""Original SYNTHETIC contract fixtures; supplied proposals are not model output."""
import copy
import sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from horingsklar.common import read_json,write_json,text_hash,reference_clock
from horingsklar import v2
CLOCK='2026-11-05T12:00:00+01:00'


def main():
    out=ROOT/'fixtures/v2'; out.mkdir(exist_ok=True)
    base=read_json(ROOT/'fixtures/normal.json')
    old='20. november 2026 kl. 14.00'
    variants={'normal':old,'missing_year':'20. november kl. 14.00','invalid_date':'31. november 2026 kl. 14.00',
              'invalid_time':'20. november 2026 kl. 25.30','no_time':'20. november 2026',
              'dst_gap':'29. mars 2026 kl. 02.30','dst_fold':'25. oktober 2026 kl. 02.30',
              'postponed':old+' er utsatt','withdrawn':old+' (utgått)'}
    for name in list(variants)+['conflict_time','conflict_date','alternative']:
        p=copy.deepcopy(base)
        if name!='normal':
            p['packet_id']='v2_'+name
        s=p['sources'][0]
        if name in variants:
            s['text']=s['text'].replace(old,variants[name])
        elif name.startswith('conflict_'):
            s['text']+='Høringsfrist: '+('20. november 2026 kl. 15.00' if name=='conflict_time' else '21. november 2026 kl. 15.00')+'.\n'
        else:
            s['text']=s['text'].replace('Høringsfrist: '+old+'.','Skriftlige høringssvar må være kommunen i hende innen '+old+'.')
            s['text']=s['text'].replace('Høringsinstanser: Kommuner og frivillige organisasjoner i Innlandet, inkludert lokale biblioteklag.','Vi ber kommuner i Innlandet om skriftlige merknader.')
        s['text_sha256']=text_hash(s['text'])
        write_json(out/(name+'.json'),p)
        book=v2.ledger(p,reference_clock(CLOCK))
        proposal=v2.baseline(book); proposal['method']=v2.METHODS[1]
        if name=='alternative':
            for row in proposal['temporal']:
                c=next(c for c in book['candidates'] if c['id']==row['id'])
                if c['value']['date']['value']=='2026-11-20':
                    row['role']='deadline'
            proposal['audience']=[next(c['id'] for c in book['candidates'] if c['kind']=='passage' and c['quote']=='Vi ber kommuner i Innlandet om skriftlige merknader.')]
        write_json(out/(name+'.proposal.json'),proposal)
    print('Created 12 synthetic v2 packets and 12 supplied-synthetic proposals')


if __name__=='__main__':
    main()
