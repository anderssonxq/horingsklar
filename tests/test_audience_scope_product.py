"""Original role-conflict and wrapped-qualification regression; no inference."""
import json
import unittest
from horingsklar import v2
from horingsklar.common import PROJECT_ROOT,canonical,reference_clock,Failure
from horingsklar.product_selection import packet_from_form,selection_evidence,output_schema,adapt,resolve_proposal
import test_split_product


class ProductAudienceScope(unittest.TestCase):
    def book(self,text):
        self.clock=reference_clock('2026-11-27T12:00:00+01:00')
        packet=packet_from_form({'title':'Original synthetic role control','text':text,'kind':'SYNTHETIC','synthetic_confirm':True},self.clock)
        return packet,v2.ledger(packet,self.clock)

    def test_original_library_has_separate_role_eligible_spans_and_keeps_source(self):
        original=json.loads((PROJECT_ROOT/'examples/notices.json').read_bytes())[0]
        packet,book=self.book(original['text']);eligible=selection_evidence(book);byid={c['id']:c for c in book['candidates']}
        self.assertTrue(eligible['audience']);self.assertTrue(eligible['event_audience'])
        self.assertFalse(set(eligible['audience'])&set(eligible['event_audience']))
        for ident in eligible['audience']:
            self.assertIn('inkludert lokale biblioteklag',byid[ident]['quote']);self.assertNotIn('Folkemøtet',byid[ident]['quote'])
        for ident in eligible['event_audience']:
            self.assertIn('alle interesserte',byid[ident]['quote']);self.assertNotIn('Høringsinstanser',byid[ident]['quote'])
        p=test_split_product.SplitProduct.empty_selection(book);p['audience']=list(eligible['audience'])[:1];p['event_audience']=list(eligible['event_audience'])[:1]
        result=resolve_proposal(book,adapt(canonical(p),book),self.clock)
        self.assertIn('Kommuner',result['audience']['value']);self.assertEqual(packet['sources'][0]['text'],original['text'])
        for c in book['candidates']:self.assertEqual(original['text'][c['start']:c['end']],c['quote'])
        self.assertEqual(set(output_schema(book)['properties']['audience']['items']['enum']),set(eligible['audience']))

    def test_wrapped_qualification_is_not_lost_at_next_role(self):
        text=('SYNTHETIC – original utviklingstekst.\nHøringsinstanser: Kommuner og lag,\n'
              'unntatt lag uten aktivitet i området.\nFolkemøtet er åpent for alle interesserte.\n')
        _,book=self.book(text);eligible=selection_evidence(book);cs={c['id']:c for c in book['candidates']}
        self.assertTrue(eligible['audience'])
        for ident in eligible['audience']:
            self.assertIn('unntatt lag uten aktivitet',cs[ident]['quote']);self.assertNotIn('Folkemøtet',cs[ident]['quote'])

    def test_shared_id_conflict_guard_is_not_disabled(self):
        _,book=self.book('SYNTHETIC\nHøringsinstanser: Kommuner.\nFolkemøtet er åpent for alle interesserte.')
        p=test_split_product.SplitProduct.empty_selection(book);ident=next(c['id'] for c in book['candidates'] if c['kind']=='passage')
        p['audience']=[ident];p['event_audience']=[ident]
        with self.assertRaisesRegex(Failure,'v2_conflicting_audience_roles'):adapt(canonical(p),book)
