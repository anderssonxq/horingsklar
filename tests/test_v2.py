"""v2 contract checks: synthetic development, zero inference/human labels."""
import copy
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from horingsklar import v2
from horingsklar.v2_io import run,validate_result
from horingsklar.verify import verify
from horingsklar.common import Failure,read_json,write_json,reference_clock,sha,StopControl,text_hash
from horingsklar.scoring import compare_prediction
from horingsklar.annotations import agree

ROOT=Path(__file__).resolve().parents[1]
FIX=ROOT/'fixtures/v2'
CLOCK='2026-11-05T12:00:00+01:00'


class V2Tests(unittest.TestCase):
    def setUp(self):
        (ROOT/'tmp').mkdir(exist_ok=True)
        self.temp=tempfile.TemporaryDirectory(dir=ROOT/'tmp'); self.out=Path(self.temp.name)

    def tearDown(self):
        self.temp.cleanup()

    def execute(self,name='normal',supplied=False):
        directory,status,failure=run(FIX/(name+'.json'),self.out/'runs',CLOCK,FIX/(name+'.proposal.json') if supplied else None)
        self.assertIsNone(failure)
        r=read_json(directory/'result.json'); validate_result(r)
        self.assertTrue(verify(directory)['verified'])
        return directory,r

    def test_independent_temporal_components(self):
        expected={'missing_year':('unclear','known',None,'14:00'),'invalid_date':('unclear','known',None,'14:00'),
                  'invalid_time':('known','unclear','2026-11-20',None),'no_time':('known','unspecified','2026-11-20',None),
                  'conflict_time':('known','unclear','2026-11-20',None),'conflict_date':('unclear','unclear',None,None)}
        for name,wanted in expected.items():
            with self.subTest(name=name):
                d,r=self.execute(name); g=r['deadline']
                self.assertEqual((g['date']['state'],g['time']['state'],g['date']['value'],g['time']['value']),wanted)
                self.assertIsNone(g['calendar']['instant'])

    def test_dst_literal_components_remain_known(self):
        for name in ('dst_gap','dst_fold'):
            _,r=self.execute(name)
            self.assertEqual(r['deadline']['date']['state'],'known')
            self.assertEqual(r['deadline']['time']['value'],'02:30')
            self.assertEqual(r['deadline']['calendar']['status'],'ambiguous_or_nonexistent_local_time')

    def test_useful_normal_and_alternative_interpretation(self):
        _,normal=self.execute(); self.assertEqual(normal['status'],'ready_for_review')
        _,base=self.execute('alternative'); _,supplied=self.execute('alternative',True)
        self.assertEqual(base['deadline']['date']['state'],'unspecified')
        self.assertTrue(base['unassigned_dates'])
        self.assertEqual(supplied['deadline']['date']['value'],'2026-11-20')
        self.assertEqual(supplied['deadline']['time']['value'],'14:00')
        self.assertEqual(supplied['audience']['value'],'Vi ber kommuner i Innlandet om skriftlige merknader.')
        self.assertEqual(supplied['unassigned_dates'],[])
        self.assertEqual(supplied['model_calls'],0)
        self.assertNotEqual(base['method'],supplied['method'])

    def test_qualified_deadlines_cannot_establish_current_time(self):
        for name in ('postponed','withdrawn'):
            for supplied in (False,True):
                _,r=self.execute(name,supplied)
                self.assertEqual(r['deadline']['date']['state'],'unclear')
                self.assertEqual(r['deadline']['time']['state'],'unclear')

    def test_event_and_publication_components_follow_roles(self):
        packet=read_json(FIX/'normal.json'); book=v2.ledger(packet,reference_clock(CLOCK)); p=v2.baseline(book)
        p['method']=v2.METHODS[1]
        row=next(r for r in p['temporal'] if r['role']=='meeting'); row['role']='webinar'
        write_json(self.out/'proposal.json',p)
        d,_,f=run(FIX/'normal.json',self.out/'runs',CLOCK,self.out/'proposal.json')
        self.assertIsNone(f); self.assertTrue(verify(d)['verified'])
        self.assertEqual(read_json(d/'result.json')['events'][0]['role'],'webinar')
        for old,new in [('10. november 2026 kl. 18.00','31. november 2026 kl. 18.00'),('2. november 2026','2. november')]:
            q=copy.deepcopy(packet); q['sources'][0]['text']=q['sources'][0]['text'].replace(old,new)
            q['sources'][0]['text_sha256']=text_hash(q['sources'][0]['text'])
            b=v2.ledger(q,reference_clock(CLOCK)); r=v2.resolve(b,v2.baseline(b),reference_clock(CLOCK))
            g=r['events'][0] if old.startswith('10.') else r['publication_dates'][0]
            self.assertEqual(g['date']['state'],'unclear')

    def test_reject_fabricated_inconsistent_and_missing_proposals(self):
        b=v2.ledger(read_json(FIX/'normal.json'),reference_clock(CLOCK)); original=v2.baseline(b)
        changes=[lambda p:p.update(schema_version=999),lambda p:p.update(invented_date='2026-01-01'),
                 lambda p:p['temporal'].pop(),lambda p:p['temporal'].append(copy.deepcopy(p['temporal'][0])),
                 lambda p:p['temporal'][0].update(id='unknown'),lambda p:p['temporal'][0].update(role='fiction'),
                 lambda p:p['binding'].update(packet_sha256='0'*64),
                 lambda p:p['temporal'][0].update(role='excluded',reason='qualified_or_invalid'),
                 lambda p:p.update(audience=[p['temporal'][0]['id']]),
                 lambda p:p['subject'].update(category='transport')]
        for change in changes:
            p=copy.deepcopy(original); change(p)
            with self.assertRaises(Failure): v2.validate_proposal(b,p)

    def test_tampered_artifacts_fail_even_after_rehash(self):
        for field in ('packet.json','ledger.json','decision.json','result.json','card.md'):
            directory,_=self.execute('alternative',True)
            path=directory/field
            if field=='card.md': path.write_bytes(path.read_bytes()+b'changed')
            else:
                data=read_json(path)
                if field=='packet.json': data['sources'][0]['text']+='changed'
                elif field=='ledger.json': data['candidates'][0]['start']+=1
                elif field=='decision.json': data['temporal'][0]['id']='unknown'
                else: data['deadline']['time']['value']='13:00'
                write_json(path,data)
            manifest=read_json(directory/'manifest.json'); manifest[field]=sha(path.read_bytes()); write_json(directory/'manifest.json',manifest)
            with self.assertRaises(Failure): verify(directory)

    def test_candidate_overflow_stop_and_invalid_proposal_retained(self):
        p=read_json(FIX/'normal.json'); s=p['sources'][0]; s['text']='Neutral setning.\n'*130;s['text_sha256']=text_hash(s['text'])
        with self.assertRaisesRegex(Failure,'overflow'): v2.ledger(p,reference_clock(CLOCK))
        (self.out/'STOP').touch()
        d,_,f=run(FIX/'normal.json',self.out/'runs',CLOCK,stop=StopControl(self.out/'STOP'))
        self.assertEqual(f,'stop_requested');self.assertFalse((d/'packet.json').exists())
        write_json(self.out/'bad.json',{'schema_version':2})
        d,_,f=run(FIX/'normal.json',self.out/'runs',CLOCK,self.out/'bad.json')
        self.assertIsNotNone(f);self.assertFalse((d/'decision.json').exists())

    def test_review_byte_bound_and_missing_year_not_excludable(self):
        p=read_json(FIX/'normal.json');s=p['sources'][0]
        s['text']=('Nøytral setning '+ 'a'*128+'\n')*120;s['text_sha256']=text_hash(s['text'])
        with self.assertRaisesRegex(Failure,'byte_overflow'):v2.ledger(p,reference_clock(CLOCK))
        b=v2.ledger(read_json(FIX/'missing_year.json'),reference_clock(CLOCK));proposal=v2.baseline(b)
        row=next(r for r in proposal['temporal'] if r['role']=='deadline');row.update(role='excluded',reason='qualified_or_invalid')
        with self.assertRaisesRegex(Failure,'unsupported_exclusion'):v2.validate_proposal(b,proposal)

    def test_historical_scoring_without_extraction_invalid_attribution(self):
        d,_=self.execute(); fix=ROOT/'fixtures/annotations/normal'
        agree(fix/'R1.json',fix/'R2.json',fix/'adjudication.json',self.out/'agreed')
        with patch('horingsklar.v2.ledger',side_effect=AssertionError('No extraction')):
            report=compare_prediction(d,self.out/'agreed',self.out/'comparison')
        self.assertFalse(report['wrong_asserted_fields'])
        result=read_json(d/'result.json');result['deadline']['time']['value']='25:99';write_json(d/'result.json',result)
        manifest=read_json(d/'manifest.json');manifest['result.json']=sha((d/'result.json').read_bytes());write_json(d/'manifest.json',manifest)
        with self.assertRaises(Failure):compare_prediction(d,self.out/'agreed',self.out/'bad-score')
        self.assertTrue((self.out/'bad-score/invalid-prediction.json').exists())
        agreement=read_json(self.out/'agreed/agreement.json');agreement['labels']['deadline']['value']='2026-11-19';write_json(self.out/'agreed/agreement.json',agreement)
        with self.assertRaises(Failure):compare_prediction(d,self.out/'agreed',self.out/'bad-agreement')
        self.assertFalse((self.out/'bad-agreement').exists())

    def test_historical_unknown_proposal_and_altered_spans_rejected(self):
        fix=ROOT/'fixtures/annotations/normal'
        agree(fix/'R1.json',fix/'R2.json',fix/'adjudication.json',self.out/'agreed')
        for field in ('decision.json','ledger.json'):
            d,_=self.execute()
            value=read_json(d/field)
            if field=='decision.json':value['schema_version']=999
            else:value['candidates'][0]['start']+=1
            write_json(d/field,value)
            manifest=read_json(d/'manifest.json');manifest[field]=sha((d/field).read_bytes());write_json(d/'manifest.json',manifest)
            dest=self.out/field
            with patch('horingsklar.v2.ledger',side_effect=AssertionError('No extraction')):
                with self.assertRaises(Failure):compare_prediction(d,self.out/'agreed',dest)
            self.assertTrue((dest/'invalid-prediction.json').exists())


if __name__=='__main__':unittest.main()
