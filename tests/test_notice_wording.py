"""Original synthetic wording controls; no real excerpts or model calls."""
import unittest

from horingsklar import v2
from horingsklar.admission import admit
from horingsklar.common import Failure,canonical,reference_clock,text_hash
from horingsklar.evidence import build_ledger
from horingsklar.product_contract import adapt,output_schema,messages

CLOCK=reference_clock('2026-11-13T14:00:00+01:00')


class NoticeWording(unittest.TestCase):
    def packet(self,text):
        text='SYNTHETIC – egen utviklingstekst.\n'+text
        return admit({'schema_version':1,'input_kind':'SYNTHETIC','packet_id':'synthetic_wording',
                      'sources':[{'source_id':'s1','text':text,'text_sha256':text_hash(text),'url':None,
                                  'locator':'Eget syntetisk eksempel','publisher':'Egen syntetisk utviklingstekst',
                                  'captured_on':CLOCK.date().isoformat(),'review':None}]},CLOCK)

    def books(self,text):
        packet=self.packet(text);original=packet['sources'][0]['text']
        self.assertEqual(packet['sources'][0]['text_sha256'],text_hash(original))
        books=(build_ledger(packet),v2.ledger(packet,CLOCK))
        for book in books:
            for c in book['candidates']:
                self.assertEqual(original[c['start']:c['end']],c['quote'])
                self.assertEqual(original[c['context_start']:c['context_end']],c['context'])
        return books

    def test_compact_spaced_numeric_and_iso_dates_preserve_exact_original_spans(self):
        for written in ('8.mars 2027 klokken 07.45','8. mars 2027 klokken 07.45',
                        '8 mars 2027 klokken 07.45','08.03.2027 klokken 07.45','2027-03-08 klokken 07.45'):
            with self.subTest(written=written):
                v1,book=self.books('Æøå 🧭 Høringsfrist: '+written+'.\n')
                for b in (v1,book):
                    dates=[c for c in b['candidates'] if c['kind']=='date']
                    self.assertEqual(len(dates),1);self.assertEqual(dates[0]['quote'],written)
                c=next(c for c in book['candidates'] if c['kind']=='date')
                self.assertEqual(c['value']['date']['value'],'2027-03-08')
                self.assertEqual(c['value']['time']['value'],'07:45')

    def test_compact_missing_year_and_invalid_date_keep_components_unknown(self):
        for written,reason in [('3.desember kl. 09.05','missing_year'),('31.april 2027 kl. 09.05','invalid_date')]:
            with self.subTest(written=written):
                _,book=self.books('Svarfrist: '+written+'.\nSaksnummer: 2028/423.\n')
                c=next(c for c in book['candidates'] if c['kind']=='date')
                self.assertIsNone(c['value']['date']['value']);self.assertIn(reason,c['value']['date']['reasons'])
                self.assertEqual(c['value']['time']['value'],'09:05')
        for malformed in ('8mars 2027','8.marsipanen 2027','abc8.mars 2027'):
            self.assertFalse(any(c['kind']=='date' for c in self.books(malformed)[1]['candidates']))

    def test_marking_variants_and_quotes_are_current_references_not_bare_numbers(self):
        for wording in ('Innspill og merknader merkes med «2030/812».',
                        'Høringssvar skal merkes med "2029/ABC-17".',
                        'Uttalelser må merkes med referanse “28/521”.',
                        "Merk uttalelsen med '2027/714'.",
                        'Merk deres høringssvar med nummer 2028/459.',
                        'Innspill, merknader og uttalelser bør merkes med saksnummer «2031/482».'):
            with self.subTest(wording=wording):
                v1,book=self.books('Æøå 🧭 '+wording+'\n')
                refs=[c for c in v1['candidates'] if c['kind']=='reference']
                self.assertEqual(len(refs),1);self.assertEqual(refs[0]['role'],'current')
                self.assertEqual(refs[0]['quote'],wording.rstrip('.'))
                self.assertEqual([c['hint'] for c in book['candidates'] if c['kind']=='reference'],['current'])
        for wording in ('Dokumenter merkes med «2028/459».','Et tilfeldig nummer er 2027/714.',
                        'Se også 2025/644.','Innspill skal ikke merkes med «2030/812».',
                        'Ikke merk høringssvaret med «2030/812».'):
            self.assertFalse(any(c['kind']=='reference' for c in self.books(wording)[1]['candidates']),wording)

    def test_response_marking_keeps_current_and_cross_reference_separate(self):
        _,book=self.books('Se også sak 2023/517; innspill og merknader merkes med «2027/934».\n'
                         'Jf. saksnummer 2021/842.\nTidligere innspill merkes med «2020/713».\n'
                         'I forrige høring skulle innspill merkes med «2019/612».\n')
        refs=[c for c in book['candidates'] if c['kind']=='reference']
        self.assertEqual([(c['value'],c['hint']) for c in refs],
                         [('2023/517','cross_reference'),('2027/934','current'),
                          ('2021/842','cross_reference'),('2020/713','cross_reference'),('2019/612','cross_reference')])
        self.assertEqual(v2.resolve(book,v2.baseline(book),CLOCK)['case_reference']['value'],'2027/934')

    def test_new_wording_reaches_the_existing_model_contract_without_parser_answers(self):
        import json
        packet=self.packet('Svarfrist: 11.august 2027.\nInnspill og merknader merkes med «2027/934».\n')
        book=v2.ledger(packet,CLOCK);schema=output_schema(book);data=json.loads(messages(packet,book,schema)[1]['content'])
        for kind,quote in [('date','11.august 2027'),('reference','Innspill og merknader merkes med «2027/934»')]:
            c=next(c for c in book['candidates'] if c['kind']==kind)
            shown=next(c for c in data['candidates'] if c['kind']==kind)
            self.assertEqual(shown['quote'],quote);self.assertNotIn('hint',shown)
            if kind=='date':self.assertIn(c['id'],schema['properties']['temporal']['required'])
            else:self.assertIn(c['id'],schema['properties']['case_reference']['items']['enum'])

    def test_known_cross_reference_cannot_be_returned_as_current_by_the_product_model(self):
        import json
        packet=self.packet('Innspill merkes med «2027/934».\nSe også sak 2023/517.\n')
        book=v2.ledger(packet,CLOCK);schema=output_schema(book)
        refs={c['hint']:c['id'] for c in book['candidates'] if c['kind']=='reference'}
        self.assertEqual(schema['properties']['case_reference']['items']['enum'],[refs['current']])
        shown=json.loads(messages(packet,book,schema)[1]['content'])['candidates']
        self.assertIn(refs['cross_reference'],[c['id'] for c in shown])
        payload={'temporal':{},'audience':[],'event_audience':[],'subject':None,'case_reference':[refs['cross_reference']],
                 'summary':[],'feedback_request':[],'submission':[]}
        with self.assertRaisesRegex(Failure,'product_cross_reference_not_current'):adapt(canonical(payload),book)
        payload['case_reference']=[];self.assertEqual(adapt(canonical(payload),book)['case_reference'],[])
        payload['case_reference']=[refs['current']];self.assertEqual(adapt(canonical(payload),book)['case_reference'],[refs['current']])
